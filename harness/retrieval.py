"""Retrieval probe and cost break-even: why the engine puts the whole KB in a cached prompt.

No provider calls. Scored against the labels' kb_doc_ids (English/Nepali doc pairs count as one
family) on the answerable items, corrected labels.

1. Recall@k of the retrieval options, including the baseline's own retrieve() run unmodified.
2. Why lexical retrieval is capped: Devanagari questions whose answer lives only in English docs.
3. Cost break-even: retrieval saves the cached KB tokens but adds uncached retrieved tokens.
   With cached input at 1/10 the price of fresh input, retrieval only pays off once the KB is
   about (fresh/cached price ratio) x (retrieved tokens) in size. Computed from a real run's
   token counts and config/pricing.json.
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from collections.abc import Callable

from engine.config import ROOT
from engine.prompts import build_system

from .labels import DOC_PAIRS, apply_corrections, family, load_corrections, load_items
from .paths import CONVERSATIONS, RUNS

Chunk = tuple[str, str]  # (doc_id, text)
Scorer = Callable[[str], list[float]]

_WORD_FIXED = re.compile(r"[\wऀ-ॿ]+")  # \w alone splits Devanagari at vowel signs


def _tokens(text: str) -> list[str]:
    return [w.lower() for w in _WORD_FIXED.findall(text)]


def _docs() -> list[Chunk]:
    return [(p.name, p.read_text(encoding="utf-8")) for p in sorted((ROOT / "kb").glob("*.md"))]


def fixed_chunks(docs: list[Chunk], size: int = 800) -> list[Chunk]:
    return [(n, t[i : i + size]) for n, t in docs for i in range(0, len(t), size)]


def section_chunks(docs: list[Chunk]) -> list[Chunk]:
    """Split on '## ' headings; each section keeps its document title for context."""
    out = []
    for name, text in docs:
        title, *_ = text.splitlines()
        parts = re.split(r"\n(?=## )", text)
        out.append((name, parts[0]))
        out += [(name, f"{title}\n{p}") for p in parts[1:]]
    return out


def tfidf(chunks: list[Chunk]) -> Scorer:
    tf = [Counter(_tokens(c)) for _, c in chunks]
    df = Counter(w for t in tf for w in t)
    idf = {w: math.log(len(tf) / df[w]) for w in df}
    vecs = [{w: (1 + math.log(c)) * idf[w] for w, c in t.items()} for t in tf]
    norms = [math.sqrt(sum(v * v for v in vec.values())) or 1.0 for vec in vecs]

    def score(q: str) -> list[float]:
        qv = {w: idf.get(w, 0.0) for w in set(_tokens(q))}
        return [sum(qv[w] * vec.get(w, 0.0) for w in qv) / n for vec, n in zip(vecs, norms, strict=True)]

    return score


def bm25(chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> Scorer:
    tf = [Counter(_tokens(c)) for _, c in chunks]
    lens = [sum(t.values()) for t in tf]
    avg = sum(lens) / len(lens)
    df = Counter(w for t in tf for w in t)
    idf = {w: math.log(1 + (len(tf) - df[w] + 0.5) / (df[w] + 0.5)) for w in df}

    def score(q: str) -> list[float]:
        qs = set(_tokens(q))
        return [
            sum(idf[w] * t[w] * (k1 + 1) / (t[w] + k1 * (1 - b + b * n / avg)) for w in qs if w in t)
            for t, n in zip(tf, lens, strict=True)
        ]

    return score


def _recall(items: list[dict], retrieve: Callable[[str], set[str]]) -> dict:
    """Mean share of each item's required doc families that the retriever returned."""
    per_lang: dict[str, list[float]] = {}
    for it in items:
        need = {family(d) for d in it["kb_doc_ids"]}
        got = {family(d) for d in retrieve(it["message"])}
        per_lang.setdefault(it["lang_mode"], []).append(len(need & got) / len(need))
    every = [r for rs in per_lang.values() for r in rs]
    return {"all": sum(every) / len(every), **{k: sum(v) / len(v) for k, v in sorted(per_lang.items())}}


def _top_k(chunks: list[Chunk], scorer: Scorer, k: int) -> Callable[[str], set[str]]:
    def retrieve(q: str) -> set[str]:
        s = scorer(q)
        top = sorted(range(len(chunks)), key=lambda i: -s[i])[:k]
        return {chunks[i][0] for i in top if s[i] > 0}

    return retrieve


def _baseline_top_k(k: int) -> Callable[[str], set[str]]:
    """The baseline's own retrieve(), unmodified: 800-char chunks, word-set overlap, \\w+ tokens."""
    sys.path.insert(0, str(ROOT))
    import baseline  # noqa: E402

    kb = baseline.load_kb()
    return lambda q: {c.split("\n", 1)[0].strip("[]").split("#")[0] for c in baseline.retrieve(q, kb, top_k=k)}


def run(engine_run: str = "engine_iter1_2") -> str:
    items = [
        it
        for it in apply_corrections(load_items(CONVERSATIONS), load_corrections())
        if it["kb_answerable"] is True and it["kb_doc_ids"]
    ]
    docs = _docs()
    fixed, sections = fixed_chunks(docs), section_chunks(docs)
    options = [
        ("baseline retrieve(): 800-char chunks, word overlap", lambda k: _baseline_top_k(k)),
        ("800-char chunks, BM25", lambda k: _top_k(fixed, bm25(fixed), k)),
        ("heading sections, TF-IDF", lambda k: _top_k(sections, tfidf(sections), k)),
        ("heading sections, BM25", lambda k: _top_k(sections, bm25(sections), k)),
        ("whole KB in the prompt (engine)", lambda k: lambda q: {d for d, _ in docs}),
    ]
    langs = sorted({it["lang_mode"] for it in items})
    lines = [
        "# Retrieval probe and cost break-even",
        "",
        "Generated by `python -m harness retrieval`; no provider calls. Recall = share of each answerable item's",
        f"required KB documents (English/Nepali pairs count as one) that reach the model. n = {len(items)} items.",
        "",
        "## Recall",
        "",
        "| option | recall@3 | recall@5 | " + " | ".join(f"@5 {l}" for l in langs) + " |",
        "|---|---|---|" + "---|" * len(langs),
    ]
    for name, make in options:
        r3, r5 = _recall(items, make(3)), _recall(items, make(5))
        lines.append(
            f"| {name} | {r3['all']:.3f} | {r5['all']:.3f} | " + " | ".join(f"{r5.get(l, 0):.2f}" for l in langs) + " |"
        )

    english_only = [
        (it["id"], d)
        for it in items
        if it["lang_mode"] == "ne_deva"
        for d in it["kb_doc_ids"]
        if d not in DOC_PAIRS and not d.endswith("-ne.md")
    ]
    deva = sum(1 for it in items if it["lang_mode"] == "ne_deva")
    lines += [
        "",
        "## Why lexical retrieval is capped",
        "",
        f"{len({i for i, _ in english_only})} of {deva} answerable Devanagari questions need a document that "
        "exists only in English",
        f"({', '.join(sorted({d for _, d in english_only}))}). No word-matching scorer can link 'सौना' to 'sauna';",
        "the fix is cross-lingual (multilingual embeddings, or bilingual keywords added at indexing time).",
        "Separately, the baseline's `\\w+` tokenizer splits Devanagari words at vowel signs ('सौना' -> 'स', 'न').",
    ]
    lines += ["", *_break_even(engine_run, sections)]
    return "\n".join(lines) + "\n"


def _break_even(engine_run: str, sections: list[Chunk]) -> list[str]:
    run_dir = RUNS / engine_run
    if not (run_dir / "metrics.json").exists():
        return ["## Cost break-even", "", f"(skipped: no scored run `{engine_run}`)"]
    m = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    model = m["meta"]["model"]
    price = json.loads((ROOT / "config" / "pricing.json").read_text(encoding="utf-8"))["models"].get(model)
    if not price:
        return ["## Cost break-even", "", f"(skipped: no price for {model} in config/pricing.json)"]

    from engine.config import TenantConfig
    from engine.kb import KnowledgeBase

    tenant = TenantConfig.load(ROOT / "business_profile.json", ROOT / "config" / "branch_aliases.json")
    kb = KnowledgeBase.load(ROOT / "kb")
    system_chars = len(build_system(tenant, kb.render()))
    kb_chars = len(kb.render())
    tok = m["cost"]["tokens"]
    n = m["cost"]["messages"]
    cached_per_msg = tok["cached_input"] / n
    tokens_per_char = cached_per_msg / system_chars  # measured on this KB's mix of English and Devanagari
    kb_tokens = kb_chars * tokens_per_char
    top5_chars = 5 * sum(len(c) for _, c in sections) / len(sections)
    retrieved_tokens = top5_chars * tokens_per_char
    ratio = price["input"] / price["cached_input"]
    saved = kb_tokens * price["cached_input"] / 1e6
    added = retrieved_tokens * price["input"] / 1e6
    return [
        "## Cost break-even (whole KB cached vs top-5 sections retrieved)",
        "",
        f"From run `{engine_run}` ({model}) and config/pricing.json. Token counts are measured; the char-to-token",
        "ratio comes from the same run, so the KB and section sizes are estimates on the same scale.",
        "",
        "| quantity | value |",
        "|---|---|",
        f"| KB in the prompt, tokens (cached) | {kb_tokens:,.0f} |",
        f"| top-5 retrieved sections, tokens (uncached: changes every message) | {retrieved_tokens:,.0f} |",
        f"| price ratio fresh / cached input | {ratio:.0f}x |",
        f"| saved per message by dropping the KB | ${saved:.7f} |",
        f"| added per message by uncached retrieved text | ${added:.7f} |",
        f"| net effect of retrieval per message | {'saves' if saved > added else 'costs'} ${abs(saved - added):.7f} |",
        f"| break-even KB size (= ratio x retrieved tokens) | {ratio * retrieved_tokens:,.0f} tokens "
        f"(~{ratio * retrieved_tokens / kb_tokens:.1f}x today's KB) |",
        "",
        _verdict(saved, added, kb_tokens, ratio * retrieved_tokens),
    ]


def _verdict(saved: float, added: float, kb_tokens: float, break_even: float) -> str:
    if saved <= added:
        return (
            "At this KB size the cached whole KB is cheaper *and* has recall 1.0, so retrieval is not used. "
            f"It starts to save money past ~{break_even:,.0f} tokens of KB."
        )
    pct = (saved - added) / saved * 100
    return (
        f"At this KB size retrieval would be roughly cost-neutral (KB is {kb_tokens / break_even:.1f}x the break-even "
        f"size; net saving {pct:.0f}% of the KB's cached cost) but would lose recall (see above), so the engine keeps "
        "the whole KB. Retrieval earns its place as the KB grows well past break-even or past the context budget, "
        "and then needs a cross-lingual retriever."
    )
