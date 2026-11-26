"""Source-side equivalence proof for a capture-like JPEG QR frame.

This does not replace the mandatory physical-device comparison: it proves only
that JPEG quality 80, the format emitted by mobile_scanner 7.4.0 on Android,
can traverse the unchanged authoritative QR pipeline equivalently to the safe
file fixture.
"""

import base64
from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image

from security_analyzer_v1.analysis.qr.service import QrAnalysisService
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import QrAnalysisRequest, QrImageMediaType

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
QR_FIXTURE = REPOSITORY_ROOT / "shared" / "fixtures" / "qr_url_example_com.png"


def _request(
    image_bytes: bytes,
    *,
    filename: str,
    media_type: QrImageMediaType,
) -> QrAnalysisRequest:
    return QrAnalysisRequest(
        filename=filename,
        declared_media_type=media_type,
        image_base64=base64.b64encode(image_bytes).decode("ascii"),
    )


def _without_request_identity(value: object) -> object:
    if isinstance(value, dict):
        return {
            key: _without_request_identity(item)
            for key, item in value.items()
            if key not in {"analysis_id", "created_at", "updated_at"}
        }
    if isinstance(value, list):
        return [_without_request_identity(item) for item in value]
    return value


def test_quality_80_jpeg_preserves_authoritative_qr_result() -> None:
    png_bytes = QR_FIXTURE.read_bytes()
    with Image.open(BytesIO(png_bytes)) as source:
        output = BytesIO()
        source.convert("RGB").save(output, format="JPEG", quality=80)
        capture_like_jpeg = output.getvalue()

    assert capture_like_jpeg.startswith(b"\xff\xd8\xff")
    assert len(capture_like_jpeg) <= 5 * 1024 * 1024

    service = QrAnalysisService(url_provider=PassiveUrlAnalysisService())
    file_result = service.analyze(
        _request(
            png_bytes,
            filename="safe-fixture.png",
            media_type=QrImageMediaType.PNG,
        )
    )
    capture_result = service.analyze(
        _request(
            capture_like_jpeg,
            filename="live-qr-capture.jpg",
            media_type=QrImageMediaType.JPEG,
        )
    )

    file_payload: dict[str, Any] = file_result.model_dump(mode="json")
    capture_payload: dict[str, Any] = capture_result.model_dump(mode="json")
    assert _without_request_identity(capture_payload) == _without_request_identity(
        file_payload
    )
