"""Deterministic guardrails on the model's output. No model call.

validation_mode=flag  : record issues only (use this to measure how often each check fires);
validation_mode=enforce: also replace an ungrounded reply with the fallback template.
"""

from __future__ import annotations

import re
from itertools import combinations

from ..graph import Deps, TurnContext
from ..prompts import fallback_reply
from ..schemas import LeadCandidate, ValidationIssue
from ..text import grounded_numbers, numbers_in

_NOT_A_NAME = {"sir", "madam", "maam", "dai", "didi", "bhai", "bro", "hello", "hi", "namaste"}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().casefold()


def _check_name(ctx: TurnContext, deps: Deps) -> None:
    mr = ctx.model_reply
    if not mr or not mr.name:
        return
    name = mr.name.strip()
    reason = None
    if _norm(name) not in _norm(ctx.inbound.message):
        reason = "not present in the customer's message"
    elif _norm(name) in _NOT_A_NAME or any(ch.isdigit() for ch in name) or len(name) > 40:
        reason = "not a plausible name"
    elif _norm(name) in _norm(deps.tenant.business_name):
        reason = "business name"
    cand = LeadCandidate(field="name", value=name, source="model", raw=name, accepted=reason is None, reason=reason)
    ctx.candidates.append(cand)
    if cand.accepted:
        ctx.lead_turn.name = name
        ctx.lead_turn_sources["name"] = "model"
    else:
        ctx.issues.append(ValidationIssue(check="name", detail=f"{name!r}: {reason}", action="dropped"))


def _check_citations(ctx: TurnContext, deps: Deps) -> list[str]:
    mr = ctx.model_reply
    if not mr:
        return []
    valid = [d for d in mr.used_doc_ids if d in deps.kb.by_id]
    unknown = [d for d in mr.used_doc_ids if d not in deps.kb.by_id]
    if unknown:
        ctx.issues.append(ValidationIssue(check="citations", detail=f"unknown doc ids {unknown}", action="dropped"))
        mr.used_doc_ids = valid
    return valid


def _check_numbers(ctx: TurnContext, deps: Deps, cited: list[str]) -> bool:
    """Every number in the reply must come from the cited docs (all docs if none cited), the
    customer's message, or a sum of two cited numbers (e.g. 8,500 + 500 surcharge = 9,000)."""
    reply_nums = numbers_in(ctx.reply)
    if not reply_nums:
        return True
    doc_nums = deps.kb.numbers(cited or None)
    allowed = doc_nums | numbers_in(ctx.inbound.message) | {a + b for a, b in combinations(doc_nums, 2)}
    # The escalation contact is always allowed in a reply.
    allowed |= numbers_in(deps.tenant.escalation.email)
    # Reading back the customer's own captured details is not a claim about the business.
    for value in (ctx.lead_turn.phone, ctx.state.lead.phone):
        if value:
            allowed |= numbers_in(value)
    ungrounded = grounded_numbers(ctx.reply, allowed)
    if ungrounded:
        scope = "cited docs" if cited else "whole KB (nothing cited)"
        ctx.issues.append(ValidationIssue(check="numbers", detail=f"not in {scope}: {ungrounded}", action="flagged"))
        return False
    return True


def validate(ctx: TurnContext, deps: Deps) -> None:
    if ctx.used_fallback:
        return
    _check_name(ctx, deps)
    cited = _check_citations(ctx, deps)
    grounded = _check_numbers(ctx, deps, cited)

    mr = ctx.model_reply
    if mr and mr.ask_for and (getattr(ctx.state.lead, mr.ask_for) or getattr(ctx.lead_turn, mr.ask_for)):
        ctx.issues.append(
            ValidationIssue(check="ask_for", detail=f"asked for {mr.ask_for}, already captured", action="flagged")
        )

    if not grounded and deps.settings.validation_mode == "enforce":
        ctx.issues[-1].action = "fallback"
        ctx.reply = fallback_reply(deps.tenant, ctx.lang_mode)
        ctx.used_fallback = True
