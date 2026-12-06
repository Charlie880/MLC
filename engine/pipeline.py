"""Engine: wires settings, tenant, KB, provider and the graph; handles one inbound message.

Iteration 1 graph (about 1 provider call per message):

    preprocess -> extract_leads -> context -> generate (1 LLM call) -> validate -> commit
    (everything except generate is code; context is the only node that changes per iteration)
"""

from __future__ import annotations

import time

from .config import Settings, TenantConfig
from .consistency import config_kb_conflicts
from .context import make_context
from .graph import Deps, Graph, Node, TurnContext
from .kb import KnowledgeBase
from .nodes import context, extract_leads, generate, preprocess, validate
from .providers import make_provider
from .schemas import EngineResult, InboundMessage, Turn
from .state import ConversationState, InMemoryStateStore, StateStore
from .text import script_of


def commit(ctx: TurnContext, deps: Deps) -> None:
    """Merge validated lead values into state and append the turn to history."""
    ctx.state.turn_count += 1
    ctx.state.merge_lead(ctx.lead_turn, ctx.lead_turn_sources)
    ctx.state.history.append(Turn(role="customer", text=ctx.inbound.message))
    ctx.state.history.append(Turn(role="bot", text=ctx.reply))


class Engine:
    def __init__(self, settings: Settings, store: StateStore | None = None) -> None:
        tenant = TenantConfig.load(settings.profile_path, settings.aliases_path)
        kb = KnowledgeBase.load(settings.kb_dir)
        self.deps = Deps(
            settings=settings,
            tenant=tenant,
            kb=kb,
            provider=make_provider(settings),
            context=make_context(settings.context, tenant, kb),
        )
        self.config_warnings = config_kb_conflicts(tenant, kb)
        for w in self.config_warnings:
            print(f"[config/KB conflict] {w}")
        self.store = store or InMemoryStateStore()
        self.graph = Graph(
            [
                Node("preprocess", preprocess),
                Node("extract_leads", extract_leads),
                Node("context", context),
                Node("generate", generate),
                Node("validate", validate, always=True),
                Node("commit", commit, always=True),
            ]
        )

    def handle(self, inbound: InboundMessage) -> EngineResult:
        t0 = time.perf_counter()
        state = self.store.get(inbound.conversation_id) or ConversationState(
            conversation_id=inbound.conversation_id, history=list(inbound.history)
        )
        ctx = self.graph.run(TurnContext(inbound=inbound, state=state), self.deps)
        self.store.save(ctx.state)

        mr = ctx.model_reply
        billed = [s for s in ctx.steps if s.ok]
        costs = [s.cost_usd for s in ctx.steps]
        return EngineResult(
            conversation_id=inbound.conversation_id,
            reply=ctx.reply,
            lead_fields_turn=ctx.lead_turn,
            lead_fields=ctx.state.lead,
            lead_candidates=ctx.candidates,
            script_in=ctx.script_in,
            lang_mode_pred=ctx.lang_mode,
            reply_script=script_of(ctx.reply),
            intent=mr.intent if mr else None,
            answerable=mr.answerable if mr else None,
            ask_for=mr.ask_for if mr else None,
            used_doc_ids=mr.used_doc_ids if mr else [],
            context_strategy=self.deps.context.name,
            context_doc_ids=ctx.context_doc_ids,
            issues=ctx.issues,
            used_fallback=ctx.used_fallback,
            steps=ctx.steps,
            node_timings_s=ctx.node_timings_s,
            provider_calls=len(billed),
            latency_s=round(time.perf_counter() - t0, 3),
            cost_usd=None if any(c is None for c in costs) else round(sum(costs), 6),  # type: ignore[arg-type]
        )
