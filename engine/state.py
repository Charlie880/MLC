"""Conversation state, lead merge rules, and a swappable store (in-memory here).

A real deployment would back StateStore with Redis or a database; the engine only sees the
interface. For the eval, every item starts from its own `history`, so in-memory is correct.
"""

from __future__ import annotations

from typing import Protocol

from pydantic import BaseModel, Field

from .schemas import LeadFields, Turn

# Higher wins when two validated values disagree. Deterministic extractors outrank the model.
_SOURCE_RANK = {"digits": 3, "words": 3, "alias": 3, "model": 1}


class ConversationState(BaseModel):
    conversation_id: str
    history: list[Turn] = Field(default_factory=list)
    lead: LeadFields = Field(default_factory=LeadFields)
    lead_sources: dict[str, str] = Field(default_factory=dict)  # field -> "turn:<n>:<source>"
    lead_changes: list[str] = Field(default_factory=list)  # audit trail of overwrites
    turn_count: int = 0

    def merge_lead(self, found: LeadFields, sources: dict[str, str]) -> None:
        """Merge values found in the current customer message.

        Rules:
        - only values that already passed validation reach here (callers' job);
        - values only ever come from customer turns, never from bot turns;
        - an empty field is filled;
        - a different value replaces an existing one only if its source ranks at least as high
          (a customer restating their number is a correction; a model-guessed name does not
          overwrite a name we already had); every overwrite is logged.
        """
        for key, value in found.model_dump().items():
            if not value:
                continue
            current = getattr(self.lead, key)
            new_src = sources.get(key, "model")
            tag = f"turn:{self.turn_count}:{new_src}"
            if current is None:
                setattr(self.lead, key, value)
                self.lead_sources[key] = tag
            elif current != value:
                old_src = self.lead_sources.get(key, "model").rsplit(":", 1)[-1]
                if _SOURCE_RANK.get(new_src, 0) >= _SOURCE_RANK.get(old_src, 0):
                    self.lead_changes.append(f"{key}: {current!r} -> {value!r} ({tag})")
                    setattr(self.lead, key, value)
                    self.lead_sources[key] = tag

    @property
    def missing_fields(self) -> list[str]:
        return [k for k, v in self.lead.model_dump().items() if not v]


class StateStore(Protocol):
    def get(self, conversation_id: str) -> ConversationState | None: ...
    def save(self, state: ConversationState) -> None: ...


class InMemoryStateStore:
    def __init__(self) -> None:
        self._data: dict[str, ConversationState] = {}

    def get(self, conversation_id: str) -> ConversationState | None:
        state = self._data.get(conversation_id)
        return state.model_copy(deep=True) if state else None

    def save(self, state: ConversationState) -> None:
        self._data[state.conversation_id] = state.model_copy(deep=True)
