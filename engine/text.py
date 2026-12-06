"""Deterministic text helpers: script detection, romanized-Nepali detection, digits, numbers."""

from __future__ import annotations

import contextlib
import re

from .schemas import LangMode, Script

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
LATIN = re.compile(r"[A-Za-z]")
_DEVA_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

# Frequent function words / verb endings in romanized Nepali that are rare in English.
_ROMAN_NE_MARKERS = {
    "cha",
    "chha",
    "chaina",
    "chhaina",
    "ho",
    "hoina",
    "ma",
    "mero",
    "meri",
    "hamro",
    "tapai",
    "tapaiko",
    "kati",
    "kaha",
    "kun",
    "ke",
    "ki",
    "ko",
    "ra",
    "pani",
    "bata",
    "sanga",
    "malai",
    "garna",
    "garne",
    "garnu",
    "garchu",
    "milcha",
    "milchha",
    "milne",
    "milnna",
    "parcha",
    "parchha",
    "huncha",
    "hunchha",
    "khulcha",
    "khulchha",
    "chahanchu",
    "naam",
    "baje",
    "samma",
    "dinus",
    "bhaneko",
    "liyeko",
    "chu",
    "ni",
    "aaitabar",
    "somabar",
    "sanibar",
    "mahina",
}


def to_ascii_digits(text: str) -> str:
    return text.translate(_DEVA_DIGITS)


def script_of(text: str) -> Script:
    deva = len(DEVANAGARI.findall(text))
    latin = len(LATIN.findall(text))
    if deva + latin == 0:
        return "latin"
    share = deva / (deva + latin)
    if share >= 0.8:
        return "devanagari"
    if share <= 0.2:
        return "latin"
    return "mixed"


def lang_mode_of(text: str) -> LangMode:
    script = script_of(text)
    if script == "devanagari":
        return "ne_deva"
    if script == "mixed":
        return "mixed"
    words = re.findall(r"[a-z]+", text.lower())
    hits = sum(1 for w in words if w in _ROMAN_NE_MARKERS)
    if hits >= 2 or (hits == 1 and len(words) <= 4):
        return "ne_latin"
    return "en"


def with_clock_variants(nums: set[float]) -> set[float]:
    """Add 12-hour <-> 24-hour variants: KB '16:00' grounds a reply's '4:00' (and vice versa)."""
    out = set(nums)
    for n in nums:
        if n == int(n) and 1 <= n <= 12:
            out.add(n + 12)
        if n == int(n) and 13 <= n <= 23:
            out.add(n - 12)
    return out


def grounded_numbers(text: str, allowed: set[float]) -> list[float]:
    """Numbers in text that are NOT in allowed (after clock variants). Empty list = all grounded."""
    allowed = with_clock_variants(allowed)
    return sorted(n for n in numbers_in(text) if n not in allowed)


_NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def numbers_in(text: str) -> set[float]:
    """Every number in the text, commas removed, Devanagari digits converted. '07:00' -> {7, 0}."""
    out: set[float] = set()
    for m in _NUMBER.findall(to_ascii_digits(text)):
        m = m.rstrip(",").replace(",", "")
        with contextlib.suppress(ValueError):  # a stray "." or "," is not a number
            out.add(float(m))
    return out
