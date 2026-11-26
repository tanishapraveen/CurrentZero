"""Tests for bounded OCR TSV reliability reconstruction."""

import pytest

import security_analyzer_v1.analysis.screenshot.ocr_tsv as ocr_tsv
from security_analyzer_v1.analysis.screenshot.ocr_tsv import (
    OcrReliability,
    OcrTsvError,
    OcrTsvParser,
)

HEADER = (
    "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\t"
    "width\theight\tconf\ttext\n"
)


def _row(word: str, confidence: float, *, line: int = 1) -> str:
    return f"5\t1\t1\t1\t{line}\t1\t0\t0\t10\t10\t{confidence}\t{word}\n"


def test_parser_separates_high_moderate_and_unusable_words() -> None:
    payload = (
        HEADER
        + _row("Please", 96)
        + _row("send", 84)
        + _row("password", 64)
        + _row("now", 99, line=2)
    ).encode()
    document = OcrTsvParser().parse(payload)

    assert document.high_reliability_text == "Please [gap] [gap]\nnow"
    assert document.moderate_or_better_text == "Please send [gap]\nnow"
    assert [word.reliability for word in document.words] == [
        OcrReliability.HIGH,
        OcrReliability.MODERATE,
        OcrReliability.UNUSABLE,
        OcrReliability.HIGH,
    ]
    assert document.semantic_language_supported is True


@pytest.mark.parametrize(
    "payload",
    [
        b"not tsv",
        HEADER.encode() + b"5\tbroken\n",
        (HEADER + _row("word", float("nan"))).encode(),
        (HEADER + _row("word", 101)).encode(),
        HEADER.encode() + b"\xff",
    ],
)
def test_parser_rejects_malformed_or_non_finite_tsv(payload: bytes) -> None:
    with pytest.raises(OcrTsvError):
        OcrTsvParser().parse(payload)


def test_document_representation_never_contains_ocr_text() -> None:
    document = OcrTsvParser().parse((HEADER + _row("PrivateValue", 95)).encode())
    assert "PrivateValue" not in repr(document)


def test_unusable_word_cannot_join_reliable_words_into_a_new_phrase() -> None:
    payload = (
        HEADER + _row("send", 96) + _row("unreliable-secret", 20) + _row("password", 96)
    ).encode()

    document = OcrTsvParser().parse(payload)

    assert document.high_reliability_text == "send [gap] password"
    assert "send password" not in document.high_reliability_text


def test_parser_rejects_invalid_numeric_fields_without_echoing_content() -> None:
    invalid_level = (HEADER + _row("private", 90)).replace("5\t", "word\t", 1)
    invalid_position = HEADER + _row("private", 90).replace(
        "5\t1\t1\t1", "5\t1\tx\t1", 1
    )

    for payload in (invalid_level, invalid_position):
        with pytest.raises(OcrTsvError, match="numeric field is invalid") as raised:
            OcrTsvParser().parse(payload.encode())
        assert "private" not in str(raised.value)


def test_parser_skips_non_word_and_empty_rows() -> None:
    non_word = _row("ignored", 90).replace("5\t", "4\t", 1)
    empty_word = _row("   ", 90)
    document = OcrTsvParser().parse((HEADER + non_word + empty_word).encode())

    assert document.words == ()
    assert document.total_word_rows == 1
    assert document.semantic_language_supported is False


def test_parser_marks_truncation_at_each_governed_boundary(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    payload = (HEADER + _row("one", 90) + _row("two", 90, line=2)).encode()

    monkeypatch.setattr(ocr_tsv, "MAX_OCR_WORDS", 1)
    assert OcrTsvParser().parse(payload).truncated is True

    monkeypatch.setattr(ocr_tsv, "MAX_OCR_WORDS", 100)
    monkeypatch.setattr(ocr_tsv, "MAX_OCR_CHARACTERS", 3)
    assert OcrTsvParser().parse(payload).truncated is True

    monkeypatch.setattr(ocr_tsv, "MAX_OCR_CHARACTERS", 100)
    monkeypatch.setattr(ocr_tsv, "MAX_OCR_LINES_OR_BLOCKS", 1)
    document = OcrTsvParser().parse(payload)
    assert document.truncated is True
    assert document.retained_characters == 3
