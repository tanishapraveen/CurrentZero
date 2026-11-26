"""Bounded Tesseract TSV parsing and reliability-only text reconstruction."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import StrEnum

from security_analyzer_v1.analysis.screenshot.limits import (
    MAX_OCR_CHARACTERS,
    MAX_OCR_LINES_OR_BLOCKS,
    MAX_OCR_TSV_BYTES,
    MAX_OCR_WORDS,
)


class OcrReliability(StrEnum):
    HIGH = "high"
    MODERATE = "moderate"
    UNUSABLE = "unusable"


class OcrTsvError(ValueError):
    """Safe parse failure that never includes OCR content."""


_UNUSABLE_GAP = "[gap]"


@dataclass(frozen=True, slots=True, repr=False)
class OcrWord:
    text: str = field(repr=False)
    confidence: float
    block: int
    paragraph: int
    line: int

    @property
    def reliability(self) -> OcrReliability:
        if self.confidence >= 85:
            return OcrReliability.HIGH
        if self.confidence >= 65:
            return OcrReliability.MODERATE
        return OcrReliability.UNUSABLE


@dataclass(frozen=True, slots=True, repr=False)
class OcrDocument:
    words: tuple[OcrWord, ...] = field(repr=False)
    high_reliability_text: str = field(repr=False)
    moderate_or_better_text: str = field(repr=False)
    retained_characters: int
    total_word_rows: int
    truncated: bool
    semantic_language_supported: bool

    @property
    def usable_word_count(self) -> int:
        return sum(
            word.reliability is not OcrReliability.UNUSABLE for word in self.words
        )


class OcrTsvParser:
    def parse(self, tsv: bytes) -> OcrDocument:
        if len(tsv) > MAX_OCR_TSV_BYTES:
            raise OcrTsvError("OCR TSV exceeds its boundary.")
        try:
            decoded = tsv.decode("utf-8", errors="strict")
        except UnicodeDecodeError as error:
            raise OcrTsvError("OCR TSV encoding is invalid.") from error
        rows = decoded.splitlines()
        if not rows or rows[0].split("\t")[:12] != [
            "level",
            "page_num",
            "block_num",
            "par_num",
            "line_num",
            "word_num",
            "left",
            "top",
            "width",
            "height",
            "conf",
            "text",
        ]:
            raise OcrTsvError("OCR TSV header is invalid.")

        words: list[OcrWord] = []
        retained_characters = 0
        total_word_rows = 0
        line_keys: set[tuple[int, int, int]] = set()
        truncated = False
        for raw_row in rows[1:]:
            columns = raw_row.split("\t", 11)
            if len(columns) != 12:
                raise OcrTsvError("OCR TSV row is invalid.")
            try:
                level = int(columns[0])
            except ValueError as error:
                raise OcrTsvError("OCR TSV numeric field is invalid.") from error
            if level != 5:
                continue
            total_word_rows += 1
            text = _normalize_word(columns[11])
            if not text:
                continue
            try:
                block, paragraph, line = map(int, columns[2:5])
                confidence = float(columns[10])
            except ValueError as error:
                raise OcrTsvError("OCR TSV numeric field is invalid.") from error
            if not math.isfinite(confidence) or confidence < -1 or confidence > 100:
                raise OcrTsvError("OCR TSV confidence is invalid.")
            line_key = (block, paragraph, line)
            if (
                len(words) >= MAX_OCR_WORDS
                or retained_characters + len(text) > MAX_OCR_CHARACTERS
                or (
                    line_key not in line_keys
                    and len(line_keys) >= MAX_OCR_LINES_OR_BLOCKS
                )
            ):
                truncated = True
                continue
            line_keys.add(line_key)
            retained_characters += len(text)
            words.append(
                OcrWord(
                    text=text,
                    confidence=confidence,
                    block=block,
                    paragraph=paragraph,
                    line=line,
                )
            )

        retained = tuple(words)
        high_text = _reconstruct(retained, minimum=OcrReliability.HIGH)
        moderate_text = _reconstruct(retained, minimum=OcrReliability.MODERATE)
        return OcrDocument(
            words=retained,
            high_reliability_text=high_text,
            moderate_or_better_text=moderate_text,
            retained_characters=retained_characters,
            total_word_rows=total_word_rows,
            truncated=truncated,
            semantic_language_supported=_appears_english(moderate_text),
        )


def _normalize_word(value: str) -> str:
    return " ".join(value.replace("\x00", " ").split())


def _reconstruct(words: tuple[OcrWord, ...], *, minimum: OcrReliability) -> str:
    accepted = {OcrReliability.HIGH}
    if minimum is OcrReliability.MODERATE:
        accepted.add(OcrReliability.MODERATE)
    lines: list[str] = []
    current_key: tuple[int, int, int] | None = None
    current_words: list[str] = []
    for word in words:
        key = (word.block, word.paragraph, word.line)
        if current_key is not None and key != current_key:
            if current_words:
                lines.append(" ".join(current_words))
            current_words = []
        current_key = key
        if word.reliability in accepted:
            current_words.append(word.text)
        else:
            # Preserve the location of an unreliable span. Removing it entirely
            # could join two trusted words into a phrase that OCR never supported.
            current_words.append(_UNUSABLE_GAP)
    if current_words:
        lines.append(" ".join(current_words))
    return "\n".join(" ".join(line.split()) for line in lines if line.strip())


_COMMON_ENGLISH = frozenset(
    {
        "a",
        "account",
        "and",
        "are",
        "at",
        "be",
        "click",
        "confirm",
        "for",
        "from",
        "help",
        "in",
        "is",
        "it",
        "link",
        "message",
        "now",
        "of",
        "on",
        "or",
        "password",
        "please",
        "send",
        "sign",
        "support",
        "the",
        "this",
        "to",
        "verify",
        "we",
        "with",
        "you",
        "your",
    }
)


def _appears_english(text: str) -> bool:
    tokens = [
        token.casefold()
        for token in text.split()
        if token.isascii() and token.isalpha()
    ]
    if len(tokens) < 3:
        return False
    return sum(token in _COMMON_ENGLISH for token in tokens) >= 2
