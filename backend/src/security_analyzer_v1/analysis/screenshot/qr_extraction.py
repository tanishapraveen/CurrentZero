"""Bounded QR extraction from the already validated screenshot image."""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module
from typing import Any

from PIL import Image

from security_analyzer_v1.analysis.qr.classifier import (
    ClassifiedQrContent,
    PassiveQrContentClassifier,
)
from security_analyzer_v1.analysis.screenshot.limits import (
    MAX_QR_PAYLOAD_CHARACTERS,
    MAX_QR_SYMBOLS,
)

zxingcpp: Any = import_module("zxingcpp")


class ScreenshotQrError(RuntimeError):
    """Safe QR-stage failure."""


@dataclass(frozen=True, slots=True, repr=False)
class ScreenshotQrPayload:
    classified: ClassifiedQrContent = field(repr=False)
    payload_length: int


@dataclass(frozen=True, slots=True)
class ScreenshotQrExtraction:
    payloads: tuple[ScreenshotQrPayload, ...] = field(repr=False)
    detected_count: int
    truncated: bool


class ScreenshotQrExtractor:
    def __init__(self) -> None:
        self._classifier = PassiveQrContentClassifier()

    def extract(self, image: Image.Image) -> ScreenshotQrExtraction:
        try:
            grayscale = image.convert("L")
            try:
                symbols = zxingcpp.read_barcodes(
                    grayscale,
                    formats=zxingcpp.BarcodeFormat.QRCode,
                    return_errors=False,
                )
            finally:
                grayscale.close()
        except (OSError, RuntimeError, ValueError) as error:
            raise ScreenshotQrError(
                "Screenshot QR extraction was unavailable."
            ) from error
        payloads: list[ScreenshotQrPayload] = []
        for symbol in symbols[:MAX_QR_SYMBOLS]:
            text = symbol.text
            if not text or len(text) > MAX_QR_PAYLOAD_CHARACTERS:
                continue
            payloads.append(
                ScreenshotQrPayload(
                    classified=self._classifier.classify(text),
                    payload_length=len(text),
                )
            )
        return ScreenshotQrExtraction(
            payloads=tuple(payloads),
            detected_count=len(symbols),
            truncated=len(symbols) > MAX_QR_SYMBOLS,
        )
