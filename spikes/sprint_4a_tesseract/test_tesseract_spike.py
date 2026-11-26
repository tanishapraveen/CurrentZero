from __future__ import annotations

from pathlib import Path

import pytest

from spikes.sprint_4a_tesseract.tesseract_spike import (
    MAX_TEXT_CHARACTERS,
    OutputLimitExceeded,
    fixed_ocr_command,
    parse_tsv,
    sanitized_environment,
)


def test_sanitized_environment_excludes_application_secrets() -> None:
    environment = sanitized_environment(
        {
            "SYSTEMROOT": r"C:\Windows",
            "WINDIR": r"C:\Windows",
            "DATABASE_URL": "not-forwarded",
            "AUTH_SECRET": "not-forwarded",
            "SMTP_PASSWORD": "not-forwarded",
            "LLM_API_KEY": "not-forwarded",
            "UNRELATED": "not-forwarded",
        },
        Path(r"C:\controlled\tesseract.exe"),
        Path(r"C:\controlled\tessdata"),
    )

    assert set(environment) == {"PATH", "SYSTEMROOT", "TESSDATA_PREFIX", "WINDIR"}
    assert "not-forwarded" not in environment.values()


def test_fixed_command_uses_stdin_stdout_and_pinned_data() -> None:
    command = fixed_ocr_command(
        Path(r"C:\controlled\tesseract.exe"),
        Path(r"C:\controlled\tessdata"),
    )

    assert command[1:3] == ("stdin", "stdout")
    assert command[3:5] == ("--tessdata-dir", r"C:\controlled\tessdata")
    assert command[-1] == "tsv"
    assert not any(value.startswith("http") for value in command)


def test_fixed_command_rejects_unapproved_segmentation_mode() -> None:
    with pytest.raises(ValueError, match="governed"):
        fixed_ocr_command(
            Path("tesseract"), Path("tessdata"), page_segmentation_mode=11
        )


def test_parse_tsv_returns_bounded_structured_words() -> None:
    tsv = (
        b"level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
        b"5\t1\t1\t1\t1\t1\t10\t20\t30\t40\t96.5\tExample\n"
        b"5\t1\t1\t1\t1\t2\t45\t20\t50\t40\t92.0\tdomain\n"
    )

    words = parse_tsv(tsv)

    assert words == [
        {
            "text": "Example",
            "left": 10,
            "top": 20,
            "width": 30,
            "height": 40,
            "confidence": 96.5,
            "block": 1,
            "paragraph": 1,
            "line": 1,
        },
        {
            "text": "domain",
            "left": 45,
            "top": 20,
            "width": 50,
            "height": 40,
            "confidence": 92.0,
            "block": 1,
            "paragraph": 1,
            "line": 1,
        },
    ]


def test_parse_tsv_rejects_character_overflow() -> None:
    header = "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
    row = (
        "5\t1\t1\t1\t1\t1\t10\t20\t30\t40\t96.5\t"
        + "x" * (MAX_TEXT_CHARACTERS + 1)
        + "\n"
    )

    with pytest.raises(OutputLimitExceeded, match="retention"):
        parse_tsv((header + row).encode())
