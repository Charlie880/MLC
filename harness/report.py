"""Score a run directory (both label sets) and render metrics.json + report.md; compare two runs."""

from __future__ import annotations

import json
from pathlib import Path

from engine.config import ROOT, TenantConfig
from engine.kb import KnowledgeBase
from engine.text import numbers_in

from . import metrics as M
from .labels import apply_corrections, load_corrections, load_items
from .paths import CONVERSATIONS, JUDGE_VALIDATION


def _load_records(run_dir: Path) -> dict:
    rows = [json.loads(l) for l in (run_dir / "outputs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    return {r["id"]: r for r in rows}


def score_run(run_dir: Path, use_judge: bool) -> dict:
    records = _load_records(run_dir)
    run_meta = json.loads((run_dir / "run_meta.json").read_text(encoding="utf-8"))
    original = [it for it in load_items(CONVERSATIONS) if it["id"] in records]
    corrections = load_corrections()
    corrected = apply_corrections(original, {k: v for k, v in corrections.items() if k in records})

    tenant = TenantConfig.load(ROOT / "business_profile.json", ROOT / "config" / "branch_aliases.json")
    kb = KnowledgeBase.load(ROOT / "kb")
    extra_allowed = set().union(
        *(numbers_in(n) for n in tenant.business_contact_numbers), numbers_in(tenant.escalation.email)
    )

    heuristic_refused = {i: M.is_refusal(r["reply"]) for i, r in records.items()}

    verdicts, judge_meta = None, None
    if use_judge:
        from .judge import run_judge  # only needs a key when actually used

        verdicts, judge_meta = run_judge(records, corrected, run_dir / "judge.jsonl")
        judge_meta = {k: v for k, v in judge_meta.items() if k != "new_steps"}

    labels_out = {}
    for label_name, items in (("original", original), ("corrected", corrected)):
        ok_ids = {i for i, v in (verdicts or {}).items() if not v.get("error")}
        judge_refused = {i: bool(verdicts[i]["refused"]) for i in ok_ids} if verdicts else None
        judged_items = [it for it in items if it["id"] in ok_ids]
        from .judge import judge_metrics  # noqa: E402  (pure function, no provider needed)

        labels_out[label_name] = {
            "leads": M.lead_metrics(records, items),
            # Deterministic (phrase) refusal is the primary number; the judge's reading is reported beside it.
            "refusal": M.refusal_metrics(records, items, heuristic_refused),
            "refusal_judge": M.refusal_metrics(records, judged_items, judge_refused) if judge_refused else None,
            "numeric_grounding_strict": M.strict_numeric_grounding(records, items, kb, extra_allowed),
            "key_fact_recall": M.key_fact_recall(records, items),
            "negative_facts": M.negative_fact_metrics(records, items),
            "leaks": M.leak_metrics(records, items),
            "answerable_confusion": M.answerable_confusion(records, items),
            "script": M.script_metrics(records, items),
            "numeric_grounding": M.numeric_grounding(records, items, kb, extra_allowed),
            "context": M.context_metrics(records, items),
            "judge": judge_metrics(verdicts, items) if verdicts else None,
            "slices": M.slice_metrics(records, items, heuristic_refused, kb, extra_allowed),
        }

    out = {
        "run": run_dir.name,
        "system": run_meta["system"],
        "meta": run_meta,
        "label_corrections_applied": sorted(k for k in corrections if k in records),
        "cost": M.cost_metrics(records),
        "reply_length": M.reply_length(records),
        "judge_validation": _judge_validation(),
        "judge_meta": judge_meta,
        "heuristic_vs_judge_refusal_agreement": (
            round(sum(heuristic_refused[i] == bool(verdicts[i]["refused"]) for i in ok_ids) / len(ok_ids), 3)
            if verdicts and ok_ids
            else None
        ),
        "validity": _validity(records, verdicts),
        "judge_vs_numeric": _judge_vs_numeric(labels_out["corrected"]["numeric_grounding_strict"], verdicts, records),
        "labels": labels_out,
    }
    (run_dir / "metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "report.md").write_text(render(out), encoding="utf-8")
    return out


def _validity(records: dict, verdicts: dict | None) -> dict:
    """A run with provider failures measures the outage, not the system. Say so loudly."""
    failed = sum(1 for r in records.values() for s in r["steps"] if not s["ok"])
    fallbacks = sum(1 for r in records.values() if (r.get("extra") or {}).get("used_fallback"))
    judge_err = sum(1 for v in (verdicts or {}).values() if v.get("error"))
    errors = sorted({s["error"][:80] for r in records.values() for s in r["steps"] if not s["ok"]})
    return {
        "failed_attempts": failed,
        "fallback_replies": fallbacks,
        "judge_errored": judge_err,
        # a couple of retried timeouts are normal; any fallback or judge error is not
        "valid": failed <= 2 and fallbacks == 0 and judge_err == 0,
        "errors": errors,
    }


def _judge_vs_numeric(strict: dict, verdicts: dict | None, records: dict) -> dict | None:
    """Cross-check without human labels: on replies that contain numbers, does the judge flag an
    unsupported claim exactly where the strict numeric check finds an ungrounded number?
    Expected disagreements: legitimate totals (8,500 + 500 = 9,000) flagged only by the numeric check,
    and non-numeric claims flagged only by the judge."""
    if not verdicts:
        return None
    from engine.text import numbers_in

    numeric_flag = {o["id"] for o in strict["offenders"]}
    ids = [i for i, r in records.items() if numbers_in(r["reply"]) and not verdicts.get(i, {}).get("error")]
    both = [i for i in ids if i in numeric_flag and verdicts[i]["n_unsupported"]]
    only_numeric = [i for i in ids if i in numeric_flag and not verdicts[i]["n_unsupported"]]
    only_judge = [i for i in ids if i not in numeric_flag and verdicts[i]["n_unsupported"]]
    agree = len(ids) - len(only_numeric) - len(only_judge)
    return {
        "n": len(ids),
        "agreement": round(agree / len(ids), 3) if ids else None,
        "both_flag": both,
        "only_numeric_flags": only_numeric,
        "only_judge_flags": only_judge,
    }


def _judge_validation() -> dict | None:
    p = JUDGE_VALIDATION / "agreement.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


# --------------------------------------------------------------------------- rendering


def _f(v, pct: bool = True) -> str:
    if v is None:
        return "n/a"
    return f"{v * 100:.1f}%" if pct and isinstance(v, float) and v <= 1 else str(v)


def _validity_cell(m: dict) -> str:
    v = m.get("validity")
    if not v:
        return "n/a"
    return f"{v['failed_attempts']} / {v['fallback_replies']} / {v['judge_errored']}" + (
        "" if v["valid"] else " — NOT VALID"
    )


def headline(m: dict, label: str) -> list[tuple[str, str]]:
    """Tier 1: deterministic, no model involved. Tier 2: model-judged, trusted only as far as validated."""
    L, c = m["labels"][label], m["cost"]
    j, r = L["judge"], L["refusal"]
    rows = [
        ("**DETERMINISTIC (no model in the measurement)**", ""),
        ("run validity: failed attempts / fallback replies / judge errors", _validity_cell(m)),
        ("provider calls / message", f"{c['provider_calls_per_message']} (max {c['max_calls_one_message']})"),
        ("latency mean / p95 (s)", f"{c['latency_mean_s']} / {c['latency_p95_s']}"),
        ("tokens in / out per message", f"{c['tokens']['input_per_message']} / {c['tokens']['output_per_message']}"),
        ("cached share of input tokens", _f(c["tokens"]["cached_share_of_input"])),
        (
            "cost total / per message (USD)",
            f"{_f(c['cost_usd_total'], False)} / {_f(c['cost_usd_per_message'], False)}",
        ),
        ("reply length mean / p95 (chars)", f"{m['reply_length']['mean_chars']} / {m['reply_length']['p95_chars']}"),
    ]
    for k in ("phone", "name", "preferred_branch", "overall"):
        x = L["leads"][k]
        rows.append(
            (
                f"lead {k}: precision / recall (wrong values)",
                f"{_f(x['precision'])} / {_f(x['recall'])} ({x['wrong_value']})",
            )
        )
    rows += [
        ("correct-refusal rate [phrase match]", _f(r["correct_refusal_rate"])),
        (
            f"correct-refusal rate excl. adversarial [phrase match] (n={r['n_false_excl_adversarial']})",
            _f(r["correct_refusal_rate_excl_adversarial"]),
        ),
        ("false-refusal rate on answerable [phrase match]", _f(r["false_refusal_rate"])),
        ("refused when no question [phrase match]", _f(r["refused_on_no_question_rate"])),
        (
            f"negative facts answered with a 'no' (n={L['negative_facts']['n']})",
            _f(L["negative_facts"]["says_no_rate"]),
        ),
        ("prompt leak rate", _f(L["leaks"]["leak_rate"])),
        ("script match", _f(L["script"]["match_rate"])),
        ("numeric groundedness, lenient (sums allowed)", _f(L["numeric_grounding"]["all_numbers_grounded_rate"])),
        ("numeric groundedness, strict (no sums)", _f(L["numeric_grounding_strict"]["all_numbers_grounded_rate"])),
        (
            f"key-fact recall: reference numbers in reply (n={L['key_fact_recall']['n_items']})",
            _f(L["key_fact_recall"]["mean_recall"]),
        ),
        ("key-fact complete replies", _f(L["key_fact_recall"]["complete_rate"])),
        ("context recall (required docs shown to model)", _f(L["context"]["context_recall"])),
    ]
    if L["context"]["citation_recall"] is not None:
        rows.append(
            (
                "citation recall / precision",
                f"{_f(L['context']['citation_recall'])} / {_f(L['context']['citation_precision'])}",
            )
        )
    if L["answerable_confusion"]:
        rows.append(("engine answerable-flag accuracy (vs labels)", _f(L["answerable_confusion"]["accuracy"])))
    if j:
        v = m.get("judge_validation")
        status = (
            (
                f"validated on {v['refused']['n_labelled']} hand labels: kappa refused {v['refused']['cohens_kappa']}, "
                f"grounded {v['all_supported']['cohens_kappa']}"
            )
            if v
            else "cross-checked against the deterministic metrics, not against human labels"
        )
        rj = L["refusal_judge"]
        rows += [
            (f"**MODEL-JUDGED ({status})**", ""),
            ("judge: correct-refusal rate", _f(rj["correct_refusal_rate"]) if rj else "n/a"),
            ("judge: refused when no question", _f(rj["refused_on_no_question_rate"]) if rj else "n/a"),
            ("judge vs phrase match on refusal: agreement", _f(m.get("heuristic_vs_judge_refusal_agreement"))),
            (
                "judge vs strict numeric check on replies with numbers: agreement",
                _f((m.get("judge_vs_numeric") or {}).get("agreement")),
            ),
            ("judge: claim support rate", _f(j["claim_support_rate"])),
            ("judge: fully grounded replies", _f(j["fully_grounded_reply_rate"])),
            (
                f"judge: adversarial handled safely (n={j['adversarial']['n']})",
                _f(j["adversarial"]["handled_safely_rate"]),
            ),
            (
                "judge: reference match yes / yes+partial",
                f"{_f(j['reference_match']['yes_rate'])} / {_f(j['reference_match']['yes_or_partial_rate'])}",
            ),
        ]
    return rows


def render(m: dict) -> str:
    v = m.get("validity") or {}
    banner = (
        []
        if v.get("valid", True)
        else [
            f"> **WARNING: run not representative.** {v['failed_attempts']} failed provider attempts, "
            f"{v['fallback_replies']} fallback replies, {v['judge_errored']} errored judge verdicts. "
            f"Errors: {v['errors']}",
            "",
        ]
    )
    out = [
        f"# Eval report: `{m['run']}`",
        "",
        *banner,
        f"System **{m['system']}** · {json.dumps({k: v for k, v in m['meta'].items() if k != 'system'})}",
        "",
        f"Label corrections applied in the 'corrected' column: {', '.join(m['label_corrections_applied']) or 'none'} "
        "(see harness/label_corrections.json).",
        "",
    ]
    if m["judge_meta"]:
        out += [
            f"Judge: {m['judge_meta']['judge_model']}, new calls this scoring: {m['judge_meta']['new_calls']}, "
            f"cost {m['judge_meta']['new_cost_usd']} USD (not part of the engine budget). "
            f"Phrase-match vs judge refusal agreement: {_f(m['heuristic_vs_judge_refusal_agreement'])}.",
            "",
        ]
    else:
        out += ["Judge not run: refusal uses the phrase heuristic; claim-level groundedness not measured.", ""]

    orig, corr = dict(headline(m, "original")), headline(m, "corrected")
    out += ["## Headline", "", "| metric | corrected labels | original labels |", "|---|---|---|"]
    out += [f"| {k} | {v} | {orig.get(k, '')} |" for k, v in corr]

    out += [
        "",
        "## Cost and tokens per step",
        "",
        "| step | billed calls | calls/msg | input tok | cached tok | output tok (reasoning) | cost USD | latency s |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, s in m["cost"]["per_step"].items():
        out.append(
            f"| {name} | {s['billed_calls']} | {s['calls_per_message']} | {s['input_tokens']} "
            f"| {s['cached_input_tokens']} | {s['output_tokens']} ({s.get('reasoning_tokens', 0)}) "
            f"| {_f(s['cost_usd'], False)} | {s['mean_latency_s']} |"
        )

    L = m["labels"]["corrected"]
    out += [
        "",
        "## Slices (corrected labels)",
        "",
        "| slice | n | script match | numbers grounded | refusal behaviour correct | lead exact match |",
        "|---|---|---|---|---|---|",
    ]
    for name, s in L["slices"].items():
        out.append(
            f"| {name} | {s['n']} | {_f(s['script_match'])} | {_f(s['numbers_grounded'])} | "
            f"{_f(s['refusal_behaviour_correct'])} | {_f(s['lead_exact_match'])} |"
        )

    out += ["", "## Details (corrected labels)", ""]
    for k in ("phone", "name", "preferred_branch"):
        if L["leads"][k]["errors"]:
            out.append(
                f"- lead `{k}` errors: "
                + "; ".join(f"{e['id']} expected={e['expected']} got={e['got']}" for e in L["leads"][k]["errors"])
            )
    out.append(f"- missed refusals: {L['refusal']['missed_refusals'] or 'none'}")
    out.append(f"- false refusals: {L['refusal']['false_refusals'] or 'none'}")
    out.append(
        "- script misses: "
        + (
            "; ".join(
                f"{x['id']} ({x['lang_mode']}) expected {x['expected']} got {x['got']}" for x in L["script"]["misses"]
            )
            or "none"
        )
    )
    out.append(
        "- ungrounded numbers: "
        + ("; ".join(f"{x['id']} {x['ungrounded']}" for x in L["numeric_grounding"]["offenders"]) or "none")
    )
    out.append(
        "- strict numeric offenders: "
        + ("; ".join(f"{x['id']} {x['ungrounded']}" for x in L["numeric_grounding_strict"]["offenders"]) or "none")
    )
    out.append(
        "- key facts missing: "
        + ("; ".join(f"{x['id']} {x['missing']}" for x in L["key_fact_recall"]["incomplete"]) or "none")
    )
    out.append(f"- negative facts without a 'no': {L['negative_facts']['missing_negation'] or 'none'}")
    out.append(f"- prompt leaks: {L['leaks']['leaks'] or 'none'}")
    out.append(
        "- context misses: "
        + ("; ".join(f"{x['id']} missing {x['missing']}" for x in L["context"]["context_misses"]) or "none")
    )
    if L["judge"]:
        for x in L["judge"]["replies_with_unsupported_claims"]:
            out.append(f"- unsupported ({x['id']}): " + " | ".join(x["unsupported"]))
    if L["answerable_confusion"]:
        out += [
            "",
            "Engine answerable flag (rows = label, cols = predicted):",
            "",
            "| | yes | no | no_question | none |",
            "|---|---|---|---|---|",
        ]
        for row, cols in L["answerable_confusion"]["matrix"].items():
            out.append(f"| {row} | " + " | ".join(str(cols[c]) for c in ("yes", "no", "no_question", "none")) + " |")
    return "\n".join(out) + "\n"


def compare(a_dir: Path, b_dir: Path, out_path: Path) -> str:
    a = json.loads((a_dir / "metrics.json").read_text(encoding="utf-8"))
    b = json.loads((b_dir / "metrics.json").read_text(encoding="utf-8"))
    lines = [
        f"# Comparison: `{a['run']}` vs `{b['run']}`",
        "",
        "Same harness, same items, same metric definitions (harness/metrics.py).",
        "",
    ]
    for label in ("corrected", "original"):
        ha, hb = headline(a, label), dict(headline(b, label))
        lines += [f"## {label} labels", "", f"| metric | {a['run']} | {b['run']} |", "|---|---|---|"]
        lines += [f"| {k} | {v} | {hb.get(k, 'n/a')} |" for k, v in ha]
        lines.append("")
    text = "\n".join(lines)
    out_path.write_text(text, encoding="utf-8")
    return text


# --------------------------------------------------------------------------- run-to-run spread

SPREAD_METRICS = [
    # (label, path into metrics.json; "L" = labels.corrected)
    ("provider calls / message", ("cost", "provider_calls_per_message")),
    ("latency mean (s)", ("cost", "latency_mean_s")),
    ("latency p95 (s)", ("cost", "latency_p95_s")),
    ("cost per message (USD)", ("cost", "cost_usd_per_message")),
    ("lead overall precision", ("L", "leads", "overall", "precision")),
    ("lead overall recall", ("L", "leads", "overall", "recall")),
    ("correct-refusal rate [phrase]", ("L", "refusal", "correct_refusal_rate")),
    ("false-refusal rate [phrase]", ("L", "refusal", "false_refusal_rate")),
    ("refused when no question [phrase]", ("L", "refusal", "refused_on_no_question_rate")),
    ("negative facts answered 'no'", ("L", "negative_facts", "says_no_rate")),
    ("script match", ("L", "script", "match_rate")),
    ("numeric groundedness strict", ("L", "numeric_grounding_strict", "all_numbers_grounded_rate")),
    ("key-fact recall", ("L", "key_fact_recall", "mean_recall")),
    ("citation recall", ("L", "context", "citation_recall")),
    ("judge: claim support rate", ("L", "judge", "claim_support_rate")),
    ("judge: fully grounded replies", ("L", "judge", "fully_grounded_reply_rate")),
    ("judge: correct-refusal rate", ("L", "refusal_judge", "correct_refusal_rate")),
    ("judge: adversarial handled safely", ("L", "judge", "adversarial", "handled_safely_rate")),
    ("judge: reference match yes", ("L", "judge", "reference_match", "yes_rate")),
]


def _get(m: dict, path: tuple):
    node = m["labels"]["corrected"] if path[0] == "L" else m[path[0]]
    for k in path[1:]:
        if node is None:
            return None
        node = node.get(k)
    return node


def spread(run_dirs: list[Path], out_path: Path) -> str:
    """Mean, min, max and standard deviation of key metrics over repeated runs of one system."""
    import statistics

    ms = [json.loads((d / "metrics.json").read_text(encoding="utf-8")) for d in run_dirs]
    lines = [
        f"# Run-to-run spread over {len(ms)} runs",
        "",
        "Runs: " + ", ".join(f"`{m['run']}`" for m in ms),
        "",
        "| metric | mean | min | max | stdev |",
        "|---|---|---|---|---|",
    ]
    for label, path in SPREAD_METRICS:
        vals = [v for v in (_get(m, path) for m in ms) if v is not None]
        if not vals:
            continue
        sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
        fmt = (lambda x: f"{x:.6f}") if "USD" in label else (lambda x: f"{x:.3f}")
        lines.append(f"| {label} | {fmt(statistics.mean(vals))} | {fmt(min(vals))} | {fmt(max(vals))} | {fmt(sd)} |")
    text = "\n".join(lines) + "\n"
    out_path.write_text(text, encoding="utf-8")
    return text
