"""Raw screenshot API contract, feature-gate, and pre-body controls."""

import io
from typing import cast

from fastapi.testclient import TestClient
from PIL import Image

from security_analyzer_v1.analysis.screenshot.executor import (
    OcrExecutionResult,
    OcrExecutor,
)
from security_analyzer_v1.analysis.screenshot.qr_extraction import (
    ScreenshotQrExtraction,
    ScreenshotQrExtractor,
)
from security_analyzer_v1.analysis.screenshot.service import ScreenshotAnalysisService
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.main import create_app

HEADER = (
    "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\t"
    "width\theight\tconf\ttext\n"
)


class FakeExecutor:
    calls = 0

    async def recognize(self, _pgm_bytes: bytes) -> OcrExecutionResult:
        self.calls += 1
        words = ["Welcome", "to", "the", "official", "support", "help", "page"]
        rows = "".join(
            f"5\t1\t1\t1\t1\t{index}\t0\t0\t10\t10\t95\t{word}\n"
            for index, word in enumerate(words, start=1)
        )
        return OcrExecutionResult(
            tsv=(HEADER + rows).encode(), diagnostic_truncated=False
        )


class NoQrExtractor:
    def extract(self, _image: Image.Image) -> ScreenshotQrExtraction:
        return ScreenshotQrExtraction(payloads=(), detected_count=0, truncated=False)


def _png() -> bytes:
    image = Image.new("RGB", (64, 32), "white")
    output = io.BytesIO()
    image.save(output, format="PNG")
    image.close()
    return output.getvalue()


def _settings(*, enabled: bool) -> Settings:
    return Settings(
        app_environment=AppEnvironment.TESTING,
        enable_screenshot_analysis=enabled,
        cors_allowed_origins=["http://localhost:7357"],
    )


def _provider(executor: FakeExecutor) -> ScreenshotAnalysisService:
    return ScreenshotAnalysisService(
        url_provider=PassiveUrlAnalysisService(),
        ocr_executor=cast(OcrExecutor, executor),
        qr_extractor=cast(ScreenshotQrExtractor, NoQrExtractor()),
    )


def test_disabled_route_rejects_without_reading_or_running_ocr() -> None:
    executor = FakeExecutor()
    app = create_app(
        settings=_settings(enabled=False),
        screenshot_provider=_provider(executor),
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v2/analyses/screenshot",
            content=b"not read as an image",
            headers={"Content-Type": "image/png"},
        )

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "screenshot_analysis_disabled"
    assert executor.calls == 0


def test_raw_png_success_and_optional_context_contract() -> None:
    executor = FakeExecutor()
    app = create_app(
        settings=_settings(enabled=True),
        screenshot_provider=_provider(executor),
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/v2/analyses/screenshot?was_expected=unsure",
            content=_png(),
            headers={"Content-Type": "image/png"},
        )
        temporary_session = response.headers["X-QuishGuard-Temporary-Session"]
        experience = client.post(
            f"/api/v2/analyses/{response.json()['analysis_id']}/result-experience",
            headers={"X-QuishGuard-Temporary-Session": temporary_session},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["schema_version"] == "screenshot-analysis-2.0.0"
    assert payload["input_type"] == "screenshot"
    assert payload["risk"]["level"] == "low_risk"
    assert payload["user_context_summary"]["user_provided"] is True
    assert executor.calls == 1
    assert experience.status_code == 200
    assert experience.json()["schema_version"] == "result-experience-2.2.0"
    assert experience.json()["input_type"] == "screenshot"


def test_media_type_and_body_cap_fail_before_ocr() -> None:
    executor = FakeExecutor()
    app = create_app(
        settings=_settings(enabled=True),
        screenshot_provider=_provider(executor),
    )
    with TestClient(app) as client:
        unsupported = client.post(
            "/api/v2/analyses/screenshot",
            content=_png(),
            headers={"Content-Type": "application/octet-stream"},
        )
        oversized = client.post(
            "/api/v2/analyses/screenshot",
            content=b"x" * (8 * 1024 * 1024 + 1),
            headers={"Content-Type": "image/png"},
        )

    assert unsupported.status_code == 415
    assert oversized.status_code == 413
    assert executor.calls == 0


def test_rate_limit_uses_burst_two_and_safe_retry_after() -> None:
    executor = FakeExecutor()
    app = create_app(
        settings=_settings(enabled=True),
        screenshot_provider=_provider(executor),
    )
    with TestClient(app) as client:
        responses = [
            client.post(
                "/api/v2/analyses/screenshot",
                content=_png(),
                headers={"Content-Type": "image/png"},
            )
            for _ in range(3)
        ]

    assert [item.status_code for item in responses] == [200, 200, 429]
    assert responses[2].json()["error"]["code"] == ("screenshot_rate_limit_reached")
    assert int(responses[2].headers["Retry-After"]) >= 1
    assert executor.calls == 2
