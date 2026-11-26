"""Focused contract tests for the isolated OCR spike harness."""

from io import BytesIO

import pytest
from PIL import Image
from spikes.sprint_4a_ocr.ocr_spike import (
    character_accuracy,
    sanitized_worker_environment,
    validate_image_bytes,
)


def test_character_accuracy_is_case_and_whitespace_insensitive() -> None:
    assert character_accuracy("Example   Notice", "example notice") == 1.0
    assert character_accuracy("example.com", "example.org") < 1.0


def test_worker_environment_is_allowlisted() -> None:
    environment = sanitized_worker_environment(
        {
            "SYSTEMROOT": r"C:\Windows",
            "PATH": r"C:\Windows\System32",
            "DATABASE_URL": "must-not-cross-boundary",
            "AUTH_SESSION_SECRET": "must-not-cross-boundary",
            "UNRELATED_SETTING": "must-not-cross-boundary",
        }
    )

    assert environment["SYSTEMROOT"] == r"C:\Windows"
    assert "DATABASE_URL" not in environment
    assert "AUTH_SESSION_SECRET" not in environment
    assert "UNRELATED_SETTING" not in environment


def test_spike_image_validation_accepts_static_png() -> None:
    image = Image.new("RGB", (320, 200), "white")
    buffer = BytesIO()
    image.save(buffer, "PNG")

    assert validate_image_bytes(buffer.getvalue()) == (320, 200, "PNG")


def test_spike_image_validation_rejects_excessive_pixels() -> None:
    image = Image.new("1", (4_500, 4_500), 1)
    buffer = BytesIO()
    image.save(buffer, "PNG")

    with pytest.raises(ValueError, match="dimensions"):
        validate_image_bytes(buffer.getvalue())
