"""Run a system over the eval items and normalise its output to one record shape.

The baseline is run unmodified (baseline.handle_message); only its Provider is subclassed so
every call is attributed to a step with input / cached / output tokens kept apart. SDK-level
retries are disabled for both systems so every billed attempt is visible.
"""

from __future__ import annotations

import json
import sys
import time

from engine.config import ROOT, Settings, load_dotenv
from engine.pipeline import Engine
from engine.providers import Pricing
from engine.schemas import InboundMessage, StepUsage

RECORD_FIELDS = (
    "id",
    "system",
    "reply",
    "lead_fields",
    "answerable_pred",
    "context_doc_ids",
    "cited_doc_ids",
    "steps",
    "provider_calls",
    "latency_s",
    "cost_usd",
    "extra",
)


def _cost_total(steps: list[dict]) -> float | None:
    costs = [s["cost_usd"] for s in steps]
    return None if any(c is None for c in costs) else round(sum(costs), 6)


# --------------------------------------------------------------------------- engine


def run_engine(items: list[dict], mock: bool) -> tuple[list[dict], dict]:
    settings = Settings.from_env(mock=mock)
    engine = Engine(settings)
    records = []
    for i, it in enumerate(items, 1):
        res = engine.handle(
            InboundMessage(conversation_id=it["id"], message=it["message"], history=it.get("history") or [])
        )
        steps = [s.model_dump() for s in res.steps]
        records.append(
            {
                "id": it["id"],
                "system": "engine",
                "reply": res.reply,
                "lead_fields": res.lead_fields_turn.model_dump(),
                "answerable_pred": res.answerable,
                "context_doc_ids": res.context_doc_ids,
                "cited_doc_ids": res.used_doc_ids,
                "steps": steps,
                "provider_calls": res.provider_calls,
                "latency_s": res.latency_s,
                "cost_usd": _cost_total(steps),
                "extra": {
                    "intent": res.intent,
                    "ask_for": res.ask_for,
                    "lang_mode_pred": res.lang_mode_pred,
                    "issues": [x.model_dump() for x in res.issues],
                    "used_fallback": res.used_fallback,
                    "lead_candidates": [c.model_dump() for c in res.lead_candidates],
                    "node_timings_s": res.node_timings_s,
                },
            }
        )
        print(f"  [{i}/{len(items)}] {it['id']} calls={res.provider_calls} {res.latency_s}s", flush=True)
    meta = {
        "provider": settings.provider,
        "model": settings.model,
        "context": settings.context,
        "validation_mode": settings.validation_mode,
        "temperature": settings.temperature,
        "reasoning_effort": settings.reasoning_effort,
        "config_kb_conflicts": engine.config_warnings,
    }
    return records, meta


# --------------------------------------------------------------------------- baseline


def _baseline_step(prompt: str) -> str:
    if "You are a data extraction assistant" in prompt:
        return "extract"
    if "What language is this message written in" in prompt:
        return "detect_language"
    if prompt.startswith("Translate the reply below"):
        return "translate"
    if prompt.startswith("Rewrite the reply below"):
        return "shorten"
    return "reply"


def _lenient_json(raw: str) -> dict:
    """Parse a JSON object even when the model wraps it in ```json fences or adds prose."""
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end < start:
        return {}
    try:
        value = json.loads(raw[start : end + 1])
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def run_baseline(items: list[dict], mock: bool, fixed: bool = False) -> tuple[list[dict], dict]:
    """fixed=False: their pipeline exactly. fixed=True: one change only, extract_fields parses
    fenced JSON (gpt-4o answers ```json ...```, which baseline's json.loads rejects, silently
    returning no lead). Everything else, including temperature 0.7 and no validation, is unchanged."""
    load_dotenv()
    sys.path.insert(0, str(ROOT))
    import baseline  # noqa: E402  (their file, imported as-is)

    original_extract = baseline.extract_fields

    def extract_fields_fixed(provider, conversation, message, usage):
        prompt = baseline.EXTRACT_PROMPT % (baseline.format_history(conversation.history), message)
        return _lenient_json(provider.complete(prompt, usage, temperature=0.7))

    baseline.extract_fields = extract_fields_fixed if fixed else original_extract

    pricing = Pricing(ROOT / "config" / "pricing.json")

    class MeteredProvider(baseline.Provider):
        def __init__(self) -> None:
            super().__init__(mock=mock)
            self.steps: list[StepUsage] = []
            if not mock:
                # Same model and parameters as baseline.py; only retries are made visible and bounded.
                self._client = self._client.with_options(max_retries=0, timeout=30.0)

        def complete(self, prompt, usage, temperature=0.7):  # same signature as baseline
            step = _baseline_step(prompt)
            for attempt in range(3):
                rec = StepUsage(
                    step=step if attempt == 0 else f"{step}_retry{attempt}", provider=self.name, model=self.model
                )
                t0 = time.perf_counter()
                try:
                    text = self._metered_call(prompt, usage, temperature, rec)
                except Exception as exc:
                    rec.ok, rec.error = False, f"{type(exc).__name__}: {exc}"[:300]
                    rec.latency_s = round(time.perf_counter() - t0, 3)
                    self.steps.append(rec)
                    if attempt == 2:
                        raise
                    continue
                rec.latency_s = round(time.perf_counter() - t0, 3)
                rec.cost_usd = pricing.cost(rec)
                self.steps.append(rec)
                return text

        def _metered_call(self, prompt, usage, temperature, rec: StepUsage) -> str:
            if self.mock:
                text = baseline.Provider.complete(self, prompt, usage, temperature)
                rec.input_tokens, rec.output_tokens = baseline._approx_tokens(prompt), 40
                return text
            if self.name == "openai":
                resp = self._client.chat.completions.create(
                    model=self.model, temperature=temperature, messages=[{"role": "user", "content": prompt}]
                )
                u = resp.usage
                rec.input_tokens, rec.output_tokens = u.prompt_tokens, u.completion_tokens
                details = getattr(u, "prompt_tokens_details", None)
                rec.cached_input_tokens = getattr(details, "cached_tokens", 0) or 0
                usage.add(u.total_tokens)
                return (resp.choices[0].message.content or "").strip()
            resp = self._client.messages.create(
                model=self.model,
                max_tokens=1024,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}],
            )
            u = resp.usage
            read = getattr(u, "cache_read_input_tokens", 0) or 0
            write = getattr(u, "cache_creation_input_tokens", 0) or 0
            rec.input_tokens, rec.cached_input_tokens, rec.cache_write_tokens = (
                u.input_tokens + read + write,
                read,
                write,
            )
            rec.output_tokens = u.output_tokens
            usage.add(u.input_tokens + u.output_tokens)
            return "".join(b.text for b in resp.content if b.type == "text").strip()

    provider = MeteredProvider()
    kb = baseline.load_kb()
    records = []
    for i, it in enumerate(items, 1):
        provider.steps = []
        conv = baseline.Conversation(history=list(it.get("history") or []))
        t0 = time.perf_counter()
        out = baseline.handle_message(provider, kb, conv, it["message"])
        latency = round(time.perf_counter() - t0, 3)
        steps = [s.model_dump() for s in provider.steps]
        retrieved = [r.strip("[]").split("#")[0] for r in out["retrieved"]]
        records.append(
            {
                "id": it["id"],
                "system": "baseline_fixed" if fixed else "baseline",
                "reply": out["reply"],
                "lead_fields": out["lead_fields"],
                "answerable_pred": None,
                "context_doc_ids": list(dict.fromkeys(retrieved)),
                "cited_doc_ids": None,
                "steps": steps,
                "provider_calls": sum(1 for s in steps if s["ok"]),
                "latency_s": latency,
                "cost_usd": _cost_total(steps),
                "extra": {"detected_language": out["detected_language"], "retrieved_chunks": out["retrieved"]},
            }
        )
        print(f"  [{i}/{len(items)}] {it['id']} calls={records[-1]['provider_calls']} {latency}s", flush=True)
    meta = {
        "provider": provider.name,
        "model": provider.model,
        "context": "keyword top-5 chunks",
        "variant": "extract_fields parses fenced JSON; nothing else changed" if fixed else "as shipped",
        "temperature": 0.7,
    }
    return records, meta


RUNNERS = {
    "engine": run_engine,
    "baseline": run_baseline,
    "baseline_fixed": lambda items, mock: run_baseline(items, mock, fixed=True),
}
