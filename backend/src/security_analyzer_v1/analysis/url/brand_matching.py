"""Offline, bounded brand lookalikes; no edit-distance or substring guessing."""

import re

from security_analyzer_v1.analysis.url.rules import BRAND_RULES, SUSPICIOUS_URL_TOKENS

BRAND_MATCHING_VERSION = "hostname-brand-lookalikes-1.0.0"
_SEPARATOR = re.compile(r"[\W_]+", re.UNICODE)
# Deliberately explicit visual substitutions, not a rule that treats all IDNs
# or all digit-bearing names as deceptive. The destination is NEVER rewritten.
_SIMILAR = {
    "0": "o",
    "1": "il",
    "3": "e",
    "4": "a",
    "5": "s",
    "7": "t",
    "8": "b",
    "9": "g",
    "i": "l",
    "l": "i",
    "\u0430": "a",
    "\u0435": "e",
    "\u043e": "o",
    "\u0440": "p",
    "\u0441": "c",
    "\u0445": "x",
    "\u0443": "y",
    "\u0456": "i",
    "\u0458": "j",
    "\u0455": "s",
    "\u04cf": "l",
    "\u03b1": "a",
    "\u03bf": "o",
    "\u03c1": "p",
    "\u03b9": "i",
}
_CONTEXT = SUSPICIOUS_URL_TOKENS | frozenset({"support", "help", "auth"})


def _same_spelling(candidate: str, brand: str) -> bool:
    return len(candidate) == len(brand) and all(
        actual == expected or expected in _SIMILAR.get(actual, "")
        for actual, expected in zip(candidate, brand, strict=True)
    )


def _context_words(text: str) -> tuple[str, ...] | None:
    if not text:
        return ()
    for word in sorted(_CONTEXT, key=lambda value: (-len(value), value)):
        if text.startswith(word):
            rest = _context_words(text[len(word) :])
            if rest is not None:
                return (word, *rest)
    return None


def match_hostname_brands(
    hostname_unicode: str,
    registered_domain: str | None,
) -> tuple[
    tuple[str, ...], tuple[str, ...], tuple[str, ...], tuple[str, ...], set[str]
]:
    """Match full tokens, or brands surrounded ONLY by known action words.

    Path/query/userinfo values never participate. Official-domain comparison
    uses the original ASCII registered domain, not a visual skeleton.
    """
    tokens = {token for token in _SEPARATOR.split(hostname_unicode.casefold()) if token}
    claimed, mismatched, aligned, lookalikes = [], [], [], []
    actions: set[str] = set()
    for rule in BRAND_RULES:
        matched = False
        altered = False
        for token in tokens:
            for brand in rule.hostname_tokens:
                for start in range(max(0, len(token) - len(brand) + 1)):
                    candidate = token[start : start + len(brand)]
                    if not _same_spelling(candidate, brand):
                        continue
                    before = _context_words(token[:start])
                    after = _context_words(token[start + len(brand) :])
                    if before is None or after is None:
                        continue
                    matched = True
                    altered |= candidate != brand
                    actions.update(set(before + after) & SUSPICIOUS_URL_TOKENS)
        if not matched:
            continue
        claimed.append(rule.display_name)
        if registered_domain in rule.official_registered_domains:
            aligned.append(rule.display_name)
        else:
            mismatched.append(rule.display_name)
            if altered:
                lookalikes.append(rule.display_name)
    return tuple(claimed), tuple(mismatched), tuple(aligned), tuple(lookalikes), actions
