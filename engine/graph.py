"""A small linear graph: ordered nodes over a shared per-turn context, timed per node.

Deliberately not a framework. A node may finish the turn early (ctx.done = True, e.g. a
zero-call template reply); nodes marked always=True (validation, commit) still run.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field

from .config import Settings, TenantConfig
from .context import ContextStrategy
from .kb import KnowledgeBase
from .providers import Provider
from .schemas import (
    InboundMessage,
    LangMode,
    LeadCandidate,
    LeadFields,
    ModelReply,
    Script,
    StepUsage,
    ValidationIssue,
)
from .state import ConversationState


@dataclass
class Deps:
    """Long-lived dependencies, built once per engine."""

    settings: Settings
    tenant: TenantConfig
    kb: KnowledgeBase
    provider: Provider
    context: ContextStrategy  # owns the system prompt; the swappable part per iteration


@dataclass
class TurnContext:
    """Working state for one inbound message."""

    inbound: InboundMessage
    state: ConversationState
    script_in: Script = "latin"
    lang_mode: LangMode = "en"
    candidates: list[LeadCandidate] = field(default_factory=list)
    lead_turn: LeadFields = field(default_factory=LeadFields)
    lead_turn_sources: dict[str, str] = field(default_factory=dict)
    context_doc_ids: list[str] = field(default_factory=list)
    context_text: str = ""
    model_reply: ModelReply | None = None
    reply: str = ""
    used_fallback: bool = False
    issues: list[ValidationIssue] = field(default_factory=list)
    steps: list[StepUsage] = field(default_factory=list)
    node_timings_s: dict[str, float] = field(default_factory=dict)
    done: bool = False


NodeFn = Callable[[TurnContext, Deps], None]


@dataclass
class Node:
    name: str
    fn: NodeFn
    always: bool = False


class Graph:
    def __init__(self, nodes: list[Node]) -> None:
        self.nodes = nodes

    def run(self, ctx: TurnContext, deps: Deps) -> TurnContext:
        for node in self.nodes:
            if ctx.done and not node.always:
                continue
            t0 = time.perf_counter()
            node.fn(ctx, deps)
            ctx.node_timings_s[node.name] = round(time.perf_counter() - t0, 4)
        return ctx
