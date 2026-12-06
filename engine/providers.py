"""Provider clients. Each call returns its text plus a StepUsage, so cost is attributed per step.

SDK-level automatic retries are disabled (max_retries=0): every attempt is made, counted and
logged by the engine itself, so the call count in the results is the real one.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from .config import Settings
from .schemas import StepUsage
from .text import DEVANAGARI


class Pricing:
    def __init__(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        self.as_of = data.get("as_of")
        self.models: dict[str, dict[str, float]] = data["models"]

    def cost(self, u: StepUsage) -> float | None:
        p = self.models.get(u.model)
        if p is None:
            return None
        fresh = max(0, u.input_tokens - u.cached_input_tokens - u.cache_write_tokens)
        return (
            fresh * p["input"]
            + u.cached_input_tokens * p.get("cached_input", p["input"])
            + u.cache_write_tokens * p.get("cache_write", p["input"])
            + u.output_tokens * p["output"]
        ) / 1_000_000


class Provider:
    name = "base"

    def __init__(self, settings: Settings, pricing: Pricing) -> None:
        self.settings = settings
        self.pricing = pricing

    def complete_json(self, step: str, system: str, user: str) -> tuple[str, StepUsage]:
        t0 = time.perf_counter()
        usage = StepUsage(step=step, provider=self.name, model=self.settings.model)
        try:
            text = self._call(system, user, usage)
        except Exception as exc:  # network / API errors: logged as a failed attempt
            usage.ok, usage.error, text = False, f"{type(exc).__name__}: {exc}"[:300], ""
        usage.latency_s = round(time.perf_counter() - t0, 3)
        usage.cost_usd = self.pricing.cost(usage)
        return text, usage

    def _call(self, system: str, user: str, usage: StepUsage) -> str:
        raise NotImplementedError


class OpenAIProvider(Provider):
    name = "openai"

    def __init__(self, settings: Settings, pricing: Pricing) -> None:
        super().__init__(settings, pricing)
        from openai import OpenAI

        self._client = OpenAI(max_retries=0, timeout=settings.request_timeout_s)

    def _call(self, system: str, user: str, usage: StepUsage) -> str:
        s = self.settings
        kwargs: dict = {
            "model": s.model,
            # System (instructions + KB) first and byte-identical every call: OpenAI caches the prefix.
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "response_format": {"type": "json_object"},
            "max_completion_tokens": s.max_output_tokens,
        }
        if s.temperature is not None:
            kwargs["temperature"] = s.temperature
        if s.reasoning_effort:
            kwargs["reasoning_effort"] = s.reasoning_effort
        resp = self._client.chat.completions.create(**kwargs)
        if resp.usage:
            usage.input_tokens = resp.usage.prompt_tokens
            usage.output_tokens = resp.usage.completion_tokens
            details = getattr(resp.usage, "prompt_tokens_details", None)
            usage.cached_input_tokens = getattr(details, "cached_tokens", 0) or 0
            out_details = getattr(resp.usage, "completion_tokens_details", None)
            usage.reasoning_tokens = getattr(out_details, "reasoning_tokens", 0) or 0
        return resp.choices[0].message.content or ""


class AnthropicProvider(Provider):
    name = "anthropic"

    def __init__(self, settings: Settings, pricing: Pricing) -> None:
        super().__init__(settings, pricing)
        import anthropic

        self._client = anthropic.Anthropic(max_retries=0, timeout=settings.request_timeout_s)

    def _call(self, system: str, user: str, usage: StepUsage) -> str:
        s = self.settings
        kwargs: dict = {
            "model": s.model,
            "max_tokens": s.max_output_tokens,
            # Explicit cache breakpoint on the stable system block (instructions + KB).
            "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
            "messages": [{"role": "user", "content": user}],
        }
        if s.temperature is not None:
            kwargs["temperature"] = s.temperature
        resp = self._client.messages.create(**kwargs)
        u = resp.usage
        read = getattr(u, "cache_read_input_tokens", 0) or 0
        write = getattr(u, "cache_creation_input_tokens", 0) or 0
        usage.input_tokens = u.input_tokens + read + write  # normalise to "total prompt tokens"
        usage.cached_input_tokens = read
        usage.cache_write_tokens = write
        usage.output_tokens = u.output_tokens
        return "".join(b.text for b in resp.content if b.type == "text")


class MockProvider(Provider):
    """Offline stand-in: valid JSON, approximate token counts, no network. Pipeline checks only."""

    name = "mock"

    def _call(self, system: str, user: str, usage: StepUsage) -> str:
        message = user.rsplit("<<<", 1)[-1]
        usage.input_tokens = (len(system) + len(user)) // 4
        usage.cached_input_tokens = len(system) // 4
        reply = "[mock] नमस्ते, यो परीक्षण जवाफ हो।" if DEVANAGARI.search(message) else "[mock] Placeholder reply."
        usage.output_tokens = 40
        return json.dumps(
            {
                "reply": reply,
                "intent": "question",
                "answerable": "yes",
                "name": None,
                "ask_for": None,
                "used_doc_ids": [],
            },
            ensure_ascii=False,
        )


def make_provider(settings: Settings) -> Provider:
    pricing = Pricing(settings.pricing_path)
    cls = {"openai": OpenAIProvider, "anthropic": AnthropicProvider, "mock": MockProvider}[settings.provider]
    return cls(settings, pricing)
