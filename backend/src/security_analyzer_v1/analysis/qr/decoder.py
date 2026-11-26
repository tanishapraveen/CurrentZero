"""Validate and decode one QR symbol without filesystem persistence."""

import base64
import binascii
import warnings
from dataclasses import dataclass
from importlib import import_module
from io import BytesIO
from typing import Any, Final

from PIL import Image, UnidentifiedImageError

from security_analyzer_v1.schemas import (
    MAX_QR_BASE64_LENGTH,
    MAX_QR_IMAGE_BYTES,
    QrAnalysisRequest,
    QrImageMediaType,
)

MAX_IMAGE_AXIS: Final = 4096
MAX_IMAGE_PIXELS: Final = 16_000_000
MAX_DECODED_TEXT_LENGTH: Final = 4096
PNG_SIGNATURE: Final = b"\x89PNG\r\n\x1a\n"
JPEG_SIGNATURE: Final = b"\xff\xd8\xff"
ZERO_BLOCK: Final = b"\x00" * 65_536
zxingcpp: Any = import_module("zxingcpp")


@dataclass(frozen=True)
class QrImageLimits:
    """Security limits, injectable at smaller values for deterministic tests."""

    encoded_length: int = MAX_QR_BASE64_LENGTH
    decoded_bytes: int = MAX_QR_IMAGE_BYTES
    max_axis: int = MAX_IMAGE_AXIS
    max_pixels: int = MAX_IMAGE_PIXELS
    decoded_text: int = MAX_DECODED_TEXT_LENGTH


@dataclass(frozen=True, repr=False)
class DecodedQrPayload:
    """Request-lifetime decoded payload whose representation never echoes text."""

    text: str

    def __repr__(self) -> str:
        return f"DecodedQrPayload(length={len(self.text)})"


class QrDecodeError(ValueError):
    """A safe typed failure with no submitted bytes or decoded content."""

    def __init__(
        self,
        *,
        code: str,
        message: str,
        status_code: int = 422,
        detected_symbol_count: int | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.safe_message = message
        self.status_code = status_code
        self.detected_symbol_count = detected_symbol_count


class QrImageDecoder:
    """Authoritative Pillow + ZXing-C++ QR-only decoder."""

    def __init__(self, *, limits: QrImageLimits | None = None) -> None:
        self._limits = limits or QrImageLimits()

    def decode(self, request: QrAnalysisRequest) -> DecodedQrPayload:
        if len(request.image_base64) > self._limits.encoded_length:
            raise QrDecodeError(
                code="payload_too_large",
                message="The encoded QR image exceeds the allowed size.",
                status_code=413,
            )

        raw_buffer = bytearray()
        try:
            try:
                decoded = base64.b64decode(request.image_base64, validate=True)
            except (binascii.Error, ValueError) as error:
                raise QrDecodeError(
                    code="invalid_image_encoding",
                    message="The QR image encoding is invalid.",
                ) from error
            raw_buffer.extend(decoded)
            del decoded

            if len(raw_buffer) > self._limits.decoded_bytes:
                raise QrDecodeError(
                    code="payload_too_large",
                    message="The decoded QR image exceeds the allowed size.",
                    status_code=413,
                )

            self._validate_type(request, raw_buffer)
            return self._load_and_decode(raw_buffer)
        finally:
            _clear_buffer(raw_buffer)

    def _validate_type(self, request: QrAnalysisRequest, raw_buffer: bytearray) -> None:
        signature_type = _media_type_from_signature(raw_buffer)
        if signature_type is None:
            raise QrDecodeError(
                code="unsupported_image_type",
                message="Only valid PNG and JPEG QR images are supported.",
                status_code=415,
            )

        extension_type = _media_type_from_filename(request.filename)
        if request.declared_media_type is not extension_type:
            raise QrDecodeError(
                code="image_type_mismatch",
                message="The filename and declared image type do not match.",
                status_code=415,
            )
        if request.declared_media_type is not signature_type:
            raise QrDecodeError(
                code="image_type_mismatch",
                message="The declared image type and file signature do not match.",
                status_code=415,
            )

    def _load_and_decode(self, raw_buffer: bytearray) -> DecodedQrPayload:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with (
                    BytesIO(raw_buffer) as verification_stream,
                    Image.open(verification_stream) as candidate,
                ):
                    self._validate_image_metadata(candidate)
                    candidate.verify()

                with (
                    BytesIO(raw_buffer) as image_stream,
                    Image.open(image_stream) as image,
                ):
                    self._validate_image_metadata(image)
                    image.load()
                    with image.convert("L") as grayscale:
                        symbols = zxingcpp.read_barcodes(
                            grayscale,
                            formats=zxingcpp.BarcodeFormat.QRCode,
                            return_errors=False,
                        )
        except QrDecodeError:
            raise
        except (
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
            UnidentifiedImageError,
            OSError,
            SyntaxError,
            ValueError,
        ) as error:
            raise QrDecodeError(
                code="malformed_image",
                message="The image is malformed or could not be read safely.",
            ) from error

        if not symbols:
            raise QrDecodeError(
                code="no_qr_code",
                message="No decodable QR code was found in the image.",
            )
        if len(symbols) > 1:
            raise QrDecodeError(
                code="multiple_qr_codes",
                message="The image contains multiple QR codes; select one code only.",
                detected_symbol_count=len(symbols),
            )

        text = symbols[0].text
        if not text or len(text) > self._limits.decoded_text:
            raise QrDecodeError(
                code="unsupported_qr_content",
                message="The QR code content is empty or exceeds the supported limit.",
            )
        return DecodedQrPayload(text=text)

    def _validate_image_metadata(self, image: Image.Image) -> None:
        if image.format not in {"PNG", "JPEG"}:
            raise QrDecodeError(
                code="unsupported_image_type",
                message="Only PNG and JPEG QR images are supported.",
                status_code=415,
            )
        width, height = image.size
        if (
            width <= 0
            or height <= 0
            or width > self._limits.max_axis
            or height > self._limits.max_axis
            or width * height > self._limits.max_pixels
        ):
            raise QrDecodeError(
                code="unsafe_image_dimensions",
                message="The image dimensions exceed the safe processing limit.",
                status_code=413,
            )
        if getattr(image, "n_frames", 1) != 1:
            raise QrDecodeError(
                code="unsupported_image_type",
                message="Animated or multi-frame images are not supported.",
                status_code=415,
            )


def _media_type_from_signature(raw_buffer: bytearray) -> QrImageMediaType | None:
    if raw_buffer.startswith(PNG_SIGNATURE):
        return QrImageMediaType.PNG
    if raw_buffer.startswith(JPEG_SIGNATURE):
        return QrImageMediaType.JPEG
    return None


def _media_type_from_filename(filename: str) -> QrImageMediaType:
    extension = filename.rsplit(".", maxsplit=1)[-1].lower()
    return QrImageMediaType.PNG if extension == "png" else QrImageMediaType.JPEG


def _clear_buffer(raw_buffer: bytearray) -> None:
    """Best-effort overwrite; allocator/native copies cannot be guaranteed."""
    for start in range(0, len(raw_buffer), len(ZERO_BLOCK)):
        end = min(start + len(ZERO_BLOCK), len(raw_buffer))
        raw_buffer[start:end] = ZERO_BLOCK[: end - start]
