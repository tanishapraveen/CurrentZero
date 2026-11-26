"""Bounded in-memory QR decoder security and behavior tests."""

import base64
import builtins
import logging
from importlib import import_module
from io import BytesIO
from typing import Any

import pytest
from PIL import Image

from security_analyzer_v1.analysis.qr import decoder as decoder_module
from security_analyzer_v1.analysis.qr.decoder import (
    DecodedQrPayload,
    QrDecodeError,
    QrImageDecoder,
    QrImageLimits,
)
from security_analyzer_v1.schemas import (
    QrAnalysisRequest,
    QrImageMediaType,
)

zxingcpp: Any = import_module("zxingcpp")


def _image_bytes(
    *, text: str | None = None, image_format: str = "PNG", size: int = 132
) -> bytes:
    if text is None:
        image = Image.new("L", (size, size), color=255)
    else:
        barcode = zxingcpp.create_barcode(text, zxingcpp.BarcodeFormat.QRCode)
        image = Image.fromarray(barcode.to_image(scale=4))
    output = BytesIO()
    image.save(output, format=image_format, quality=95)
    image.close()
    return output.getvalue()


def _request(
    image_bytes: bytes,
    *,
    filename: str = "sample.png",
    media_type: QrImageMediaType = QrImageMediaType.PNG,
) -> QrAnalysisRequest:
    return QrAnalysisRequest(
        filename=filename,
        declared_media_type=media_type,
        image_base64=base64.b64encode(image_bytes).decode("ascii"),
    )


@pytest.mark.parametrize(
    ("image_format", "filename", "media_type"),
    [
        ("PNG", "sample.png", QrImageMediaType.PNG),
        ("JPEG", "sample.jpg", QrImageMediaType.JPEG),
    ],
)
def test_supported_image_types_decode_one_qr(
    image_format: str, filename: str, media_type: QrImageMediaType
) -> None:
    payload = QrImageDecoder().decode(
        _request(
            _image_bytes(text="https://example.com", image_format=image_format),
            filename=filename,
            media_type=media_type,
        )
    )

    assert payload.text == "https://example.com"
    assert "example.com" not in repr(payload)


def test_invalid_base64_is_rejected_without_echoing_input() -> None:
    request = QrAnalysisRequest(
        filename="sample.png",
        declared_media_type=QrImageMediaType.PNG,
        image_base64="!!!!",
    )

    with pytest.raises(QrDecodeError) as raised:
        QrImageDecoder().decode(request)

    assert raised.value.code == "invalid_image_encoding"
    assert "!!!!" not in str(raised.value)


def test_encoded_and_decoded_size_limits_are_independent() -> None:
    request = _request(b"123456789012")
    with pytest.raises(QrDecodeError) as encoded_error:
        QrImageDecoder(limits=QrImageLimits(encoded_length=8)).decode(request)
    assert encoded_error.value.code == "payload_too_large"
    assert encoded_error.value.status_code == 413

    with pytest.raises(QrDecodeError) as decoded_error:
        QrImageDecoder(limits=QrImageLimits(decoded_bytes=10)).decode(request)
    assert decoded_error.value.code == "payload_too_large"


@pytest.mark.parametrize(
    ("filename", "media_type", "image_format"),
    [
        ("sample.jpg", QrImageMediaType.PNG, "PNG"),
        ("sample.png", QrImageMediaType.PNG, "JPEG"),
    ],
)
def test_extension_type_and_signature_mismatches_are_rejected(
    filename: str, media_type: QrImageMediaType, image_format: str
) -> None:
    with pytest.raises(QrDecodeError) as raised:
        QrImageDecoder().decode(
            _request(
                _image_bytes(text="safe", image_format=image_format),
                filename=filename,
                media_type=media_type,
            )
        )

    assert raised.value.code == "image_type_mismatch"
    assert raised.value.status_code == 415


def test_unknown_signature_and_malformed_image_are_rejected() -> None:
    with pytest.raises(QrDecodeError) as unsupported:
        QrImageDecoder().decode(_request(b"not an image"))
    assert unsupported.value.code == "unsupported_image_type"

    malformed = b"\x89PNG\r\n\x1a\n" + b"broken"
    with pytest.raises(QrDecodeError) as invalid:
        QrImageDecoder().decode(_request(malformed))
    assert invalid.value.code == "malformed_image"


def test_excessive_dimensions_are_rejected_before_decode() -> None:
    image = _image_bytes(size=64)
    with pytest.raises(QrDecodeError) as raised:
        QrImageDecoder(limits=QrImageLimits(max_axis=32, max_pixels=1024)).decode(
            _request(image)
        )

    assert raised.value.code == "unsafe_image_dimensions"
    assert raised.value.status_code == 413


def test_image_without_qr_returns_typed_no_code_failure() -> None:
    with pytest.raises(QrDecodeError) as raised:
        QrImageDecoder().decode(_request(_image_bytes()))

    assert raised.value.code == "no_qr_code"


def test_multiple_qr_codes_return_count_only() -> None:
    left = Image.open(BytesIO(_image_bytes(text="first private payload")))
    right = Image.open(BytesIO(_image_bytes(text="second private payload")))
    canvas = Image.new(
        "L", (left.width + right.width + 80, max(left.height, right.height))
    )
    canvas.paste(left, (0, 0))
    canvas.paste(right, (left.width + 80, 0))
    output = BytesIO()
    canvas.save(output, format="PNG")
    left.close()
    right.close()
    canvas.close()

    with pytest.raises(QrDecodeError) as raised:
        QrImageDecoder().decode(_request(output.getvalue()))

    error = raised.value
    assert error.code == "multiple_qr_codes"
    assert error.detected_symbol_count == 2
    assert "private payload" not in str(error)
    assert "private payload" not in repr(error)


def test_decoded_text_limit_is_enforced_without_echo() -> None:
    secret = "private decoded content"
    decoder = QrImageDecoder(limits=QrImageLimits(decoded_text=5))

    with pytest.raises(QrDecodeError) as raised:
        decoder.decode(_request(_image_bytes(text=secret)))

    assert raised.value.code == "unsupported_qr_content"
    assert secret not in str(raised.value)


def test_owned_buffer_is_cleared_on_success_and_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    observed: list[bytes] = []
    real_clear = decoder_module._clear_buffer

    def record_and_clear(buffer: bytearray) -> None:
        real_clear(buffer)
        observed.append(bytes(buffer))

    monkeypatch.setattr(decoder_module, "_clear_buffer", record_and_clear)
    decoder = QrImageDecoder()
    decoder.decode(_request(_image_bytes(text="https://example.com")))
    with pytest.raises(QrDecodeError):
        decoder.decode(_request(b"not an image"))

    assert len(observed) == 2
    assert all(set(buffer) <= {0} for buffer in observed)


def test_decode_performs_no_file_write_and_logs_no_raw_content(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    secret = "https://example.com/private-fixture-value"
    request = _request(_image_bytes(text=secret))
    encoded = request.image_base64

    def reject_file_open(*args: object, **kwargs: object) -> object:
        raise AssertionError("QR decoding attempted filesystem access")

    monkeypatch.setattr(builtins, "open", reject_file_open)
    with caplog.at_level(logging.DEBUG):
        result = QrImageDecoder().decode(request)

    assert isinstance(result, DecodedQrPayload)
    assert secret not in caplog.text
    assert encoded not in caplog.text
