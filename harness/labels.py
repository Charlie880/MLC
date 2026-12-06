"""Eval items, label corrections, and KB document families (English/Nepali pairs)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Pairs of documents covering the same policy in English and Nepali. Citing or retrieving
# either member of a pair counts as hitting the family.
DOC_PAIRS = {
    "03-opening-hours.md": "06-samaya-ne.md",
    "04-membership-pricing.md": "05-mulya-suchi-ne.md",
    "07-free-trial.md": "08-nishulka-parikshan-ne.md",
    "11-personal-training.md": "12-vyaktigat-prashikshan-ne.md",
    "13-payment-methods.md": "14-bhuktani-ne.md",
    "16-cancellation-refund.md": "17-rad-ra-firta-ne.md",
    "22-women-only-hours.md": "23-mahila-samaya-ne.md",
}
DOC_PAIRS.update({v: k for k, v in list(DOC_PAIRS.items())})


def family(doc_id: str) -> str:
    """Canonical id of a doc's family (the English member when there is a pair)."""
    pair = DOC_PAIRS.get(doc_id)
    return min(doc_id, pair) if pair else doc_id


def load_items(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def load_corrections(path: Path = HERE / "label_corrections.json") -> dict:
    return json.loads(path.read_text(encoding="utf-8"))["corrections"]


def apply_corrections(items: list[dict], corrections: dict) -> list[dict]:
    out = copy.deepcopy(items)
    by_id = {it["id"]: it for it in out}
    for item_id, fix in corrections.items():
        item = by_id[item_id]
        for dotted, value in fix["set"].items():
            target, *rest = dotted.split(".")
            if rest:
                item[target][rest[0]] = value
            else:
                item[target] = value
    return out
