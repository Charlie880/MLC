"""Knowledge-base loading and rendering for the prompt."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .text import numbers_in, script_of


@dataclass(frozen=True)
class KBDoc:
    doc_id: str  # file name, e.g. "04-membership-pricing.md"
    text: str

    @property
    def script(self) -> str:
        return script_of(self.text)


class KnowledgeBase:
    def __init__(self, docs: list[KBDoc]) -> None:
        self.docs = docs
        self.by_id = {d.doc_id: d for d in docs}
        self._numbers = {d.doc_id: numbers_in(d.text) for d in docs}

    @classmethod
    def load(cls, kb_dir: Path) -> KnowledgeBase:
        docs = [KBDoc(p.name, p.read_text(encoding="utf-8").strip()) for p in sorted(kb_dir.glob("*.md"))]
        if not docs:
            raise FileNotFoundError(f"no .md documents in {kb_dir}")
        return cls(docs)

    def render(self) -> str:
        """Whole KB as one stable block. Stable bytes = a stable prompt-cache prefix."""
        return "\n\n".join(f'<doc id="{d.doc_id}">\n{d.text}\n</doc>' for d in self.docs)

    def numbers(self, doc_ids: list[str] | None = None) -> set[float]:
        ids = doc_ids or list(self.by_id)
        out: set[float] = set()
        for i in ids:
            out |= self._numbers.get(i, set())
        return out
