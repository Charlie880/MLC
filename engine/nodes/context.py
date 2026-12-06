"""Select the KB context for this message via the configured strategy."""

from __future__ import annotations

from ..graph import Deps, TurnContext


def context(ctx: TurnContext, deps: Deps) -> None:
    history = [(t.role, t.text) for t in ctx.state.history[-deps.settings.history_turns :]]
    ctx.context_doc_ids, ctx.context_text = deps.context.select(ctx.inbound.message, history)
