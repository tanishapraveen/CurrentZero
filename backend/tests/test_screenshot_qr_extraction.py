"""Screenshot QR extraction reuse and privacy tests."""

from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

from security_analyzer_v1.analysis.screenshot.qr_extraction import (
    ScreenshotQrExtractor,
)
from security_analyzer_v1.schemas import QrContentType


def test_screenshot_qr_extractor_reuses_classifier_without_exposing_payload() -> None:
    image = Image.new("RGB", (32, 32), "white")
    symbols = [SimpleNamespace(text="https://example.com/private?token=secret")]
    try:
        with patch(
            "security_analyzer_v1.analysis.screenshot.qr_extraction.zxingcpp.read_barcodes",
            return_value=symbols,
        ):
            extraction = ScreenshotQrExtractor().extract(image)
    finally:
        image.close()

    assert extraction.detected_count == 1
    assert extraction.payloads[0].classified.content_type is QrContentType.URL
    assert extraction.payloads[0].payload_length == len(symbols[0].text)
    assert "example" not in repr(extraction)
    assert "secret" not in repr(extraction)


def test_screenshot_qr_extractor_caps_symbols_at_four() -> None:
    image = Image.new("RGB", (32, 32), "white")
    symbols = [SimpleNamespace(text=f"plain value {index}") for index in range(6)]
    try:
        with patch(
            "security_analyzer_v1.analysis.screenshot.qr_extraction.zxingcpp.read_barcodes",
            return_value=symbols,
        ):
            extraction = ScreenshotQrExtractor().extract(image)
    finally:
        image.close()

    assert extraction.detected_count == 6
    assert len(extraction.payloads) == 4
    assert extraction.truncated is True
