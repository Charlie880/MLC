"""Data shapes: what comes in, what the model must return, what the engine emits."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Role = Literal["customer", "bot"]
Script = Literal["latin", "devanagari", "mixed"]
LangMode = Literal["en", "ne_deva", "ne_latin", "mixed"]
Intent = Literal["question", "lead_only", "closing", "escalate", "abusive", "injection", "other"]
Answerable = Literal["yes", "no", "no_question"]
LeadKey = Literal["name", "phone", "preferred_branch"]


class Turn(BaseModel):
    role: Role
    text: str


class InboundMessage(BaseModel):
    conversation_id: str
    message: str
    history: list[Turn] = Field(default_factory=list)


class LeadFields(BaseModel):
    name: str | None = None
    phone: str | None = None
    preferred_branch: str | None = None


class LeadCandidate(BaseModel):
    """Every value an extractor found, accepted or not, so precision errors can be traced."""

    field: LeadKey
    value: str
    source: Literal["digits", "words", "alias", "model"]
    raw: str
    accepted: bool = True
    reason: str | None = None  # why it was rejected


class ModelReply(BaseModel):
    """The single structured output of the generate step."""

    model_config = ConfigDict(extra="ignore")

    reply: str
    intent: Intent = "question"
    answerable: Answerable
    name: str | None = None
    ask_for: LeadKey | None = None
    used_doc_ids: list[str] = Field(default_factory=list)


class StepUsage(BaseModel):
    """One provider call (or attempt), attributed to the step that made it."""

    step: str
    provider: str
    model: str
    calls: int = 1
    input_tokens: int = 0  # total prompt tokens, cached ones included
    cached_input_tokens: int = 0  # subset of input_tokens served from the prompt cache
    cache_write_tokens: int = 0  # subset of input_tokens written to the cache (Anthropic)
    output_tokens: int = 0  # includes reasoning tokens (billed as output)
    reasoning_tokens: int = 0  # subset of output_tokens
    latency_s: float = 0.0
    cost_usd: float | None = None  # None = price unknown, never silently 0
    ok: bool = True
    error: str | None = None


class ValidationIssue(BaseModel):
    check: str
    detail: str
    action: Literal["flagged", "dropped", "fallback"]


class EngineResult(BaseModel):
    conversation_id: str
    reply: str
    # What was found in THIS message (what the eval labels score) vs. the accumulated lead.
    lead_fields_turn: LeadFields
    lead_fields: LeadFields
    lead_candidates: list[LeadCandidate]
    script_in: Script
    lang_mode_pred: LangMode
    reply_script: Script
    intent: Intent | None
    answerable: Answerable | None
    ask_for: LeadKey | None
    used_doc_ids: list[str]
    context_strategy: str
    context_doc_ids: list[str]
    issues: list[ValidationIssue]
    used_fallback: bool
    steps: list[StepUsage]
    node_timings_s: dict[str, float]
    provider_calls: int
    latency_s: float
    cost_usd: float | None
