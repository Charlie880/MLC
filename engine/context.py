"""Context strategies: what part of the KB the model sees. The only piece that changes per iteration.

iteration 1 (FullKBContext): the whole KB lives in the system prompt, byte-identical on every
call, so the provider's prompt cache serves it. Nothing is retrieved per message.
Later iterations add a strategy that leaves the KB out of the system prompt and puts the
retrieved sections in the user message instead.
"""

from __future__ import annotations

from typing import Protocol

from .config import TenantConfig
from .kb import KnowledgeBase
from .prompts import build_system


class ContextStrategy(Protocol):
    name: str
    system_prompt: str

    def select(self, message: str, history: list[tuple[str, str]]) -> tuple[list[str], str]:
        """Return (doc ids the model sees for this message, extra context text for the user prompt)."""
        ...


class FullKBContext:
    name = "full_kb"

    def __init__(self, tenant: TenantConfig, kb: KnowledgeBase) -> None:
        self._ids = list(kb.by_id)
        self.system_prompt = build_system(tenant, kb.render())

    def select(self, message: str, history: list[tuple[str, str]]) -> tuple[list[str], str]:
        return self._ids, ""


STRATEGIES = {"full_kb": FullKBContext}


def make_context(name: str, tenant: TenantConfig, kb: KnowledgeBase) -> ContextStrategy:
    if name not in STRATEGIES:
        raise SystemExit(f"unknown ENGINE_CONTEXT={name!r}; choose from {sorted(STRATEGIES)}")
    return STRATEGIES[name](tenant, kb)
