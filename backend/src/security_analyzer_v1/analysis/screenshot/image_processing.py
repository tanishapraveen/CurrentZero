"""Hardened screenshot validation, normalization, and canonical PGM encoding."""

from __future__ import annotations

import io
import math
import warnings
from dataclasses import dataclass, field

from PIL import Image, ImageOps, UnidentifiedImageError

from security_analyzer_v1.analysis.screenshot.limits import (
    MAX_DECODED_PIXELS,
    MAX_ENCODED_BYTES,
    MAX_IMAGE_AXIS,
    MAX_OCR_PIXELS,
)

_CONTENT_FORMATS = {"image/png": "PNG", "image/jpeg": "JPEG"}
_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
_JPEG_MAGIC = b"\xff\xd8\xff"


class ScreenshotImageError(ValueError):
    def __init__(self, *, status_code: int, code: str, safe_message: str) -> None:
        super().__init__(safe_message)
        self.status_code = status_code
        self.code = code
        self.safe_message = safe_message


@dataclass(slots=True)
class ProcessedScreenshot:
    qr_image: Image.Image = field(repr=False)
    pgm_bytes: bytes = field(repr=False)
    source_format: str
    source_width: int
    source_height: int
    ocr_width: int
    ocr_height: int
    metadata_removed: bool = True

    def close(self) -> None:
        self.qr_image.close()

    def __enter__(self) -> ProcessedScreenshot:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()


class ScreenshotImageProcessor:
    def process(self, raw: bytes, content_type: str | None) -> ProcessedScreenshot:
        if len(raw) > MAX_ENCODED_BYTES:
            raise _image_error(
                413, "payload_too_large", "Choose an image no larger than 8 MiB."
            )
        expected_format = _CONTENT_FORMATS.get((content_type or "").casefold())
        if expected_format is None:
            raise _image_error(
                415, "unsupported_media_type", "Choose a PNG or JPEG image."
            )
        if not _has_magic(raw, expected_format):
            raise _image_error(
                415,
                "invalid_image_signature",
                "The file does not match its image type.",
            )

        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(raw)) as verifier:
                    verifier.verify()
                with Image.open(io.BytesIO(raw)) as decoded:
                    if decoded.format != expected_format:
                        raise _image_error(
                            415,
                            "image_type_mismatch",
                            "The decoded image does not match its media type.",
                        )
                    if int(getattr(decoded, "n_frames", 1)) != 1:
                        raise _image_error(
                            422,
                            "unsupported_image_frames",
                            "Animated or multi-frame images are not supported.",
                        )
                    width, height = decoded.size
                    _validate_dimensions(width, height)
                    decoded.seek(0)
                    oriented = ImageOps.exif_transpose(decoded)
                    try:
                        normalized = _normalize_transparency(oriented)
                    finally:
                        if oriented is not decoded:
                            oriented.close()
        except ScreenshotImageError:
            raise
        except (Image.DecompressionBombError, Image.DecompressionBombWarning):
            raise _image_error(
                422, "image_dimensions_exceeded", "The decoded image is too large."
            ) from None
        except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
            raise _image_error(
                422,
                "invalid_image",
                "The image could not be decoded. Choose a valid PNG or JPEG.",
            ) from None

        source_width, source_height = normalized.size
        grayscale = normalized.convert("L")
        try:
            ocr_image = _downscale_for_ocr(grayscale)
            try:
                ocr_width, ocr_height = ocr_image.size
                pgm = (
                    f"P5\n{ocr_width} {ocr_height}\n255\n".encode("ascii")
                    + ocr_image.tobytes()
                )
            finally:
                if ocr_image is not grayscale:
                    ocr_image.close()
        finally:
            grayscale.close()
        return ProcessedScreenshot(
            qr_image=normalized,
            pgm_bytes=pgm,
            source_format=expected_format,
            source_width=source_width,
            source_height=source_height,
            ocr_width=ocr_width,
            ocr_height=ocr_height,
        )


def _has_magic(raw: bytes, expected_format: str) -> bool:
    if expected_format == "PNG":
        return raw.startswith(_PNG_MAGIC)
    return raw.startswith(_JPEG_MAGIC)


def _validate_dimensions(width: int, height: int) -> None:
    if width < 1 or height < 1:
        raise _image_error(
            422, "invalid_image_dimensions", "The image dimensions are invalid."
        )
    if (
        width > MAX_IMAGE_AXIS
        or height > MAX_IMAGE_AXIS
        or width * height > MAX_DECODED_PIXELS
    ):
        raise _image_error(
            422, "image_dimensions_exceeded", "The decoded image is too large."
        )


def _normalize_transparency(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    try:
        background = Image.new("RGBA", rgba.size, "white")
        background.alpha_composite(rgba)
        normalized = background.convert("RGB")
        background.close()
        return normalized
    finally:
        rgba.close()


def _downscale_for_ocr(image: Image.Image) -> Image.Image:
    width, height = image.size
    if width * height <= MAX_OCR_PIXELS:
        return image
    ratio = math.sqrt(MAX_OCR_PIXELS / (width * height))
    target_width = max(1, int(width * ratio))
    target_height = max(1, int(height * ratio))
    while target_width * target_height > MAX_OCR_PIXELS:
        if target_width >= target_height:
            target_width -= 1
        else:
            target_height -= 1
    return image.resize((target_width, target_height), Image.Resampling.LANCZOS)


def _image_error(status_code: int, code: str, message: str) -> ScreenshotImageError:
    return ScreenshotImageError(
        status_code=status_code, code=code, safe_message=message
    )
