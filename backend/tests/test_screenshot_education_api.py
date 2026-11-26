"""Screenshot education remains owned, minimized, and evidence-grounded."""

import io
from typing import cast
from uuid import uuid4

from fastapi import FastAPI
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


class SuspiciousTextExecutor:
    async def recognize(self, _pgm_bytes: bytes) -> OcrExecutionResult:
        words = ["Please", "act", "now", "and", "send", "your", "password"]
        rows = "".join(
            f"5\t1\t1\t1\t1\t{index}\t0\t0\t10\t10\t96\t{word}\n"
            for index, word in enumerate(words, start=1)
        )
        return OcrExecutionResult(
            tsv=(HEADER + rows).encode(),
            diagnostic_truncated=False,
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


def _app() -> FastAPI:
    return create_app(
        settings=Settings(
            app_environment=AppEnvironment.TESTING,
            enable_screenshot_analysis=True,
            cors_allowed_origins=["http://localhost:7357"],
        ),
        screenshot_provider=ScreenshotAnalysisService(
            url_provider=PassiveUrlAnalysisService(),
            ocr_executor=cast(OcrExecutor, SuspiciousTextExecutor()),
            qr_extractor=cast(ScreenshotQrExtractor, NoQrExtractor()),
        ),
    )


def test_screenshot_education_is_owned_grounded_and_transcript_free() -> None:
    with TestClient(_app()) as client:
        analysis = client.post(
            "/api/v2/analyses/screenshot",
            content=_png(),
            headers={"Content-Type": "image/png"},
        )
        analysis_id = analysis.json()["analysis_id"]
        session = analysis.headers["X-QuishGuard-Temporary-Session"]
        headers = {"X-QuishGuard-Temporary-Session": session}

        investigator = client.post(
            f"/api/v2/analyses/{analysis_id}/investigator",
            headers=headers,
        )
        check = client.get(
            f"/api/v2/analyses/{analysis_id}/knowledge-check",
            headers=headers,
        )
        today = client.get(
            f"/api/v2/analyses/{analysis_id}/today-you-learned",
            headers=headers,
        )
        wrong_owner = client.post(f"/api/v2/analyses/{analysis_id}/investigator")
        missing = client.post(
            f"/api/v2/analyses/{uuid4()}/investigator",
            headers=headers,
        )

    assert investigator.status_code == 200
    report = investigator.json()
    assert report["schema_version"] == "2.0.0"
    assert report["input_type"] == "screenshot"
    assert report["risk"] == "high_risk"
    trusted_ids = {
        item["evidence_id"] for item in analysis.json()["suspicious_evidence"]
    }
    cited_ids = {
        evidence_id
        for explanation in report["explanations"]
        for evidence_id in explanation["evidence_ids"]
    }
    assert cited_ids <= trusted_ids
    assert "send your password" not in investigator.text.casefold()
    assert "ignore previous instructions" not in investigator.text.casefold()
    assert check.status_code == 200
    assert check.json()["status"] == "available"
    assert set(check.json()["evidence_ids"]) <= trusted_ids
    assert today.status_code == 200
    assert today.json()["concepts"]
    assert wrong_owner.status_code == 404
    assert missing.status_code == 404


def test_screenshot_knowledge_answer_reconstructs_the_owned_check() -> None:
    with TestClient(_app()) as client:
        analysis = client.post(
            "/api/v2/analyses/screenshot",
            content=_png(),
            headers={"Content-Type": "image/png"},
        )
        analysis_id = analysis.json()["analysis_id"]
        headers = {
            "X-QuishGuard-Temporary-Session": analysis.headers[
                "X-QuishGuard-Temporary-Session"
            ]
        }
        check = client.get(
            f"/api/v2/analyses/{analysis_id}/knowledge-check",
            headers=headers,
        ).json()
        answer = client.post(
            f"/api/v2/analyses/{analysis_id}/knowledge-check/answer",
            headers=headers,
            json={
                "check_id": check["check_id"],
                "selected_answer_id": check["options"][0]["answer_id"],
            },
        )
        invalid = client.post(
            f"/api/v2/analyses/{analysis_id}/knowledge-check/answer",
            headers=headers,
            json={
                "check_id": check["check_id"],
                "selected_answer_id": "not_an_option",
            },
        )

    assert answer.status_code == 200
    assert answer.json()["analysis_id"] == analysis_id
    assert invalid.status_code == 422
    assert invalid.json()["error"]["code"] == "invalid_knowledge_check_answer"
