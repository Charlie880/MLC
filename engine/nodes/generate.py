"""The one model call: reply + intent + answerability + name + citations, as JSON."""

from __future__ import annotations

import json

from pydantic import ValidationError

from ..graph import Deps, TurnContext
from ..prompts import build_user, fallback_reply
from ..schemas import ModelReply, ValidationIssue


def _parse(text: str) -> ModelReply:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON object in output")
    return ModelReply.model_validate(json.loads(text[start : end + 1]))


def generate(ctx: TurnContext, deps: Deps) -> None:
    s = deps.settings
    history = ctx.state.history[-s.history_turns :] if s.history_turns else []
    # Show the model what this message already gave us, so it does not ask for it again.
    lead_view = ctx.state.lead.model_dump()
    for k, v in ctx.lead_turn.model_dump().items():
        if v:
            lead_view[k] = v
    missing = [k for k, v in lead_view.items() if not v]
    invalid = [
        c.raw for c in ctx.candidates if c.field == "phone" and not c.accepted and c.reason != "business's own number"
    ]
    user = build_user(
        ctx.lang_mode,
        lead_view,
        missing,
        [(t.role, t.text) for t in history],
        ctx.inbound.message,
        ctx.context_text,
        invalid,
    )

    last_error = ""
    for attempt in range(1, s.max_attempts + 1):
        text, usage = deps.provider.complete_json(
            "generate" if attempt == 1 else f"generate_retry{attempt - 1}", deps.context.system_prompt, user
        )
        ctx.steps.append(usage)
        if not usage.ok:
            last_error = usage.error or "call failed"
            continue
        try:
            ctx.model_reply = _parse(text)
            ctx.reply = ctx.model_reply.reply.strip()
            return
        except (ValueError, ValidationError) as exc:
            last_error = f"unparseable output: {str(exc)[:200]}"

    ctx.issues.append(ValidationIssue(check="generate", detail=last_error, action="fallback"))
    ctx.reply = fallback_reply(deps.tenant, ctx.lang_mode)
    ctx.used_fallback = True
