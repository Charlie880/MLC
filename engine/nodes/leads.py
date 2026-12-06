"""Deterministic lead extraction: phone and preferred_branch. No model call.

Only the current customer message is read, never bot turns, so numbers the bot quoted earlier
(the business's own) cannot leak in. Every candidate is kept with accept/reject and a reason.
"""

from __future__ import annotations

import re

from ..config import TenantConfig
from ..graph import Deps, TurnContext
from ..schemas import LeadCandidate
from ..text import DEVANAGARI, to_ascii_digits

# A digit, then 6-15 more digits each preceded by up to 6 non-word, non-newline chars
# (spaces, dashes, dots, brackets, emoji, keycap marks).
_DIGIT_RUN = re.compile(r"(?<!\d)\+?\d(?:[^\w\n]{0,6}\d){6,15}(?!\d)")

_DIGIT_WORDS = {
    # romanized Nepali
    "sunya": 0,
    "shunya": 0,
    "sunna": 0,
    "ek": 1,
    "dui": 2,
    "do": 2,
    "tin": 3,
    "teen": 3,
    "char": 4,
    "chaar": 4,
    "panch": 5,
    "paanch": 5,
    "cha": 6,
    "chha": 6,
    "chah": 6,
    "sat": 7,
    "saat": 7,
    "aath": 8,
    "ath": 8,
    "nau": 9,
    "nou": 9,
    # English
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    # Devanagari
    "शून्य": 0,
    "सुन्ना": 0,
    "एक": 1,
    "दुई": 2,
    "तीन": 3,
    "तिन": 3,
    "चार": 4,
    "पाँच": 5,
    "पांच": 5,
    "छ": 6,
    "सात": 7,
    "आठ": 8,
    "नौ": 9,
}
_TOKEN_SPLIT = re.compile(r"[\s,;:!?।|/]+")

_MOBILE = re.compile(r"9[78]\d{8}")
_LANDLINE = re.compile(r"01\d{7}")


def normalize_phone(digits: str) -> str | None:
    """Return a valid Nepali number (10-digit mobile or 9-digit 01 landline), else None."""
    if digits.startswith("977") and len(digits) in (12, 13):
        digits = digits[3:]
    if _MOBILE.fullmatch(digits) or _LANDLINE.fullmatch(digits):
        return digits
    return None


def _from_word_runs(text: str) -> list[tuple[str, str]]:
    """Phone numbers spelled out as digit words. Returns (digits, raw) pairs."""
    tokens = [t.strip(".-()\"'").lower() for t in _TOKEN_SPLIT.split(text)]
    runs, run, raw = [], [], []
    for tok in tokens + [""]:
        if tok in _DIGIT_WORDS:
            run.append(str(_DIGIT_WORDS[tok]))
            raw.append(tok)
        else:
            if len(run) >= 7:
                runs.append(("".join(run), " ".join(raw)))
            run, raw = [], []
    out = []
    for digits, raw_text in runs:
        # A run can carry extra words ("... sat ho" / trailing "chha" meaning "is"); take the
        # first window that validates.
        found = None
        for size in (10, 9):
            for i in range(0, len(digits) - size + 1):
                if normalize_phone(digits[i : i + size]):
                    found = digits[i : i + size]
                    break
            if found:
                break
        out.append((found or digits, raw_text))
    return out


def extract_phones(message: str, tenant: TenantConfig) -> list[LeadCandidate]:
    business = tenant.business_numbers_normalized
    cands: list[LeadCandidate] = []
    seen: set[str] = set()

    raw_hits = [
        (re.sub(r"\D", "", m.group()), m.group(), "digits") for m in _DIGIT_RUN.finditer(to_ascii_digits(message))
    ]
    raw_hits += [(d, r, "words") for d, r in _from_word_runs(message)]

    for digits, raw, source in raw_hits:
        if digits in seen:
            continue
        seen.add(digits)
        phone = normalize_phone(digits)
        if phone is None:
            cands.append(
                LeadCandidate(
                    field="phone",
                    value=digits,
                    source=source,
                    raw=raw,
                    accepted=False,
                    reason="not a valid Nepali mobile (97/98 + 8) or 01 landline",
                )
            )
        elif phone in business:
            cands.append(
                LeadCandidate(
                    field="phone", value=phone, source=source, raw=raw, accepted=False, reason="business's own number"
                )
            )
        else:
            cands.append(LeadCandidate(field="phone", value=phone, source=source, raw=raw))
    return cands


def extract_branches(message: str, tenant: TenantConfig) -> list[LeadCandidate]:
    lower = message.lower()
    hits: dict[str, str] = {}
    for branch, aliases in tenant.branch_aliases.items():
        for alias in [branch.lower(), *aliases]:
            if DEVANAGARI.search(alias):
                hit = alias in message
            else:
                hit = re.search(rf"(?<![a-z]){re.escape(alias.lower())}", lower) is not None
            if hit:
                hits.setdefault(branch, alias)
                break
    cands = [LeadCandidate(field="preferred_branch", value=b, source="alias", raw=a) for b, a in hits.items()]
    if len(cands) > 1:  # several branches named: no single preference, keep none (precision first)
        for c in cands:
            c.accepted, c.reason = False, "several branches named in one message"
    return cands


def extract_leads(ctx: TurnContext, deps: Deps) -> None:
    msg = ctx.inbound.message
    ctx.candidates = extract_phones(msg, deps.tenant) + extract_branches(msg, deps.tenant)
    for field in ("phone", "preferred_branch"):
        accepted = [c for c in ctx.candidates if c.field == field and c.accepted]
        if accepted:
            setattr(ctx.lead_turn, field, accepted[0].value)
            ctx.lead_turn_sources[field] = accepted[0].source
            for extra in accepted[1:]:
                extra.accepted, extra.reason = False, "a different value was found first in the message"
