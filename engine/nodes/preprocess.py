"""Script and language-mode detection. Deterministic: no model call."""

from __future__ import annotations

from ..graph import Deps, TurnContext
from ..text import lang_mode_of, script_of


def preprocess(ctx: TurnContext, deps: Deps) -> None:
    msg = ctx.inbound.message
    ctx.script_in = script_of(msg)
    ctx.lang_mode = lang_mode_of(msg)
