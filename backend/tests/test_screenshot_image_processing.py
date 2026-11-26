"""Hardened image-processing tests for screenshot analysis."""

import io

import pytest
from PIL import Image

from security_analyzer_v1.analysis.screenshot.image_processing import (
    ScreenshotImageError,
    ScreenshotImageProcessor,
    _downscale_for_ocr,
    _validate_dimensions,
)
from security_analyzer_v1.analysis.screenshot.limits import MAX_OCR_PIXELS


def _image_bytes(
    image_format: str = "PNG",
    *,
    size: tuple[int, int] = (32, 16),
    mode: str = "RGB",
) -> bytes:
    image = Image.new(mode, size, (0, 0, 0, 0) if mode == "RGBA" else "white")
    output = io.BytesIO()
    image.save(output, format=image_format)
    image.close()
    return output.getvalue()


@pytest.mark.parametrize(
    ("image_format", "content_type"),
    [("PNG", "image/png"), ("JPEG", "image/jpeg")],
)
def test_processor_accepts_exact_supported_types_and_builds_canonical_pgm(
    image_format: str, content_type: str
) -> None:
    with ScreenshotImageProcessor().process(
        _image_bytes(image_format), content_type
    ) as processed:
        assert processed.source_format == image_format
        assert processed.pgm_bytes.startswith(b"P5\n32 16\n255\n")
        assert len(processed.pgm_bytes.split(b"\n", 3)[3]) == 32 * 16
        assert processed.metadata_removed is True


def test_processor_normalizes_transparency_to_white() -> None:
    with ScreenshotImageProcessor().process(
        _image_bytes(mode="RGBA"), "image/png"
    ) as processed:
        assert processed.qr_image.getpixel((0, 0)) == (255, 255, 255)


@pytest.mark.parametrize(
    ("payload", "content_type", "code"),
    [
        (b"not an image", "image/png", "invalid_image_signature"),
        (_image_bytes("PNG"), "image/jpeg", "invalid_image_signature"),
        (_image_bytes("PNG"), "application/octet-stream", "unsupported_media_type"),
        (_image_bytes("PNG")[:32], "image/png", "invalid_image"),
    ],
)
def test_processor_rejects_invalid_inputs(
    payload: bytes, content_type: str, code: str
) -> None:
    with pytest.raises(ScreenshotImageError) as raised:
        ScreenshotImageProcessor().process(payload, content_type)
    assert raised.value.code == code


def test_processor_rejects_oversized_decoded_dimensions_before_copy() -> None:
    image = Image.new("1", (8193, 1))
    output = io.BytesIO()
    image.save(output, format="PNG")
    image.close()

    with pytest.raises(ScreenshotImageError) as raised:
        ScreenshotImageProcessor().process(output.getvalue(), "image/png")
    assert raised.value.code == "image_dimensions_exceeded"


def test_processor_downscales_without_upscaling_or_exceeding_working_bound() -> None:
    with ScreenshotImageProcessor().process(
        _image_bytes(size=(3000, 2000)), "image/png"
    ) as processed:
        assert processed.source_width == 3000
        assert processed.source_height == 2000
        assert processed.ocr_width * processed.ocr_height <= MAX_OCR_PIXELS
        assert processed.ocr_width < processed.source_width


def test_processed_screenshot_repr_does_not_embed_image_bytes() -> None:
    with ScreenshotImageProcessor().process(_image_bytes(), "image/png") as processed:
        assert "P5" not in repr(processed)


def test_dimension_validator_rejects_zero_and_total_pixel_overflow() -> None:
    with pytest.raises(ScreenshotImageError) as zero:
        _validate_dimensions(0, 100)
    assert zero.value.code == "invalid_image_dimensions"

    with pytest.raises(ScreenshotImageError) as pixels:
        _validate_dimensions(5000, 5000)
    assert pixels.value.code == "image_dimensions_exceeded"


def test_tall_image_downscale_uses_the_vertical_adjustment_branch() -> None:
    image = Image.new("L", (1000, 5000), "white")
    resized = _downscale_for_ocr(image)
    try:
        assert resized.width * resized.height <= MAX_OCR_PIXELS
        assert resized.height > resized.width
    finally:
        resized.close()
        image.close()


def test_multiframe_png_is_rejected_before_normalization() -> None:
    first = Image.new("RGB", (8, 8), "white")
    second = Image.new("RGB", (8, 8), "black")
    output = io.BytesIO()
    first.save(output, format="PNG", save_all=True, append_images=[second])
    first.close()
    second.close()

    with pytest.raises(ScreenshotImageError) as raised:
        ScreenshotImageProcessor().process(output.getvalue(), "image/png")
    assert raised.value.code == "unsupported_image_frames"
