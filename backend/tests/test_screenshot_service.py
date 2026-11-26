"""Frozen screenshot aggregation, confidence, and privacy tests."""

import asyncio
import io
from typing import cast

from PIL import Image

from security_analyzer_v1.analysis.screenshot.executor import (
    OcrExecutionResult,
    OcrExecutor,
)
from security_analyzer_v1.analysis.screenshot.qr_extraction import (
    ScreenshotQrExtraction,
    ScreenshotQrExtractor,
)
from security_analyzer_v1.analysis.screenshot.schemas import (
    ScreenshotAnalysisStatus,
)
from security_analyzer_v1.analysis.screenshot.service import ScreenshotAnalysisService
from security_analyzer_v1.analysis.screenshot.snapshot import minimize_screenshot_result
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel

HEADER = (
    "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\t"
    "width\theight\tconf\ttext\n"
)


class FakeExecutor:
    def __init__(self, words: list[tuple[str, float]]) -> None:
        self._words = words

    async def recognize(self, pgm_bytes: bytes) -> OcrExecutionResult:
        assert pgm_bytes.startswith(b"P5\n")
        rows = "".join(
            f"5\t1\t1\t1\t1\t{index}\t0\t0\t10\t10\t{confidence}\t{word}\n"
            for index, (word, confidence) in enumerate(self._words, start=1)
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


def _service(words: list[tuple[str, float]]) -> ScreenshotAnalysisService:
    return ScreenshotAnalysisService(
        url_provider=PassiveUrlAnalysisService(),
        ocr_executor=cast(OcrExecutor, FakeExecutor(words)),
        qr_extractor=cast(ScreenshotQrExtractor, NoQrExtractor()),
    )


def test_high_reliability_credential_request_can_produce_high_risk() -> None:
    result = asyncio.run(
        _service(
            [
                (word, 96)
                for word in [
                    "Please",
                    "act",
                    "now",
                    "and",
                    "send",
                    "your",
                    "password",
                ]
            ]
        ).analyze(_png(), "image/png", None)
    )

    assert result.status is ScreenshotAnalysisStatus.COMPLETE
    assert result.risk is not None and result.risk.level is RiskLevel.HIGH_RISK
    assert result.confidence is not None
    assert result.confidence.level is ConfidenceLevel.MODERATE
    assert {item.evidence_id for item in result.suspicious_evidence} >= {
        "screenshot_urgency",
        "screenshot_credential_request",
    }
    serialized = result.model_dump_json()
    assert "send your password" not in serialized.casefold()


def test_visible_lookalike_link_uses_general_url_rule_without_raw_ocr_return() -> None:
    url = "https://g00gle-account.example.com/private?token=synthetic_canary"
    result = asyncio.run(_service([(url, 96)]).analyze(_png(), "image/png", None))
    assert result.risk is not None and result.risk.level is RiskLevel.HIGH_RISK
    assert "screenshot_high_risk_url" in {
        clue.evidence_id for clue in result.suspicious_evidence
    }
    assert "synthetic_canary" not in result.model_dump_json()
    assert url not in result.model_dump_json()


def test_moderate_only_sensitive_pattern_is_capped_at_caution() -> None:
    result = asyncio.run(
        _service(
            [(word, 75) for word in ["Please", "send", "your", "password", "now"]]
        ).analyze(_png(), "image/png", None)
    )

    assert result.risk is not None and result.risk.level is RiskLevel.CAUTION
    assert (
        result.confidence is not None and result.confidence.level is ConfidenceLevel.LOW
    )


def test_readable_supported_text_without_warning_is_low_risk_not_safe() -> None:
    result = asyncio.run(
        _service(
            [
                (word, 95)
                for word in [
                    "Welcome",
                    "to",
                    "the",
                    "official",
                    "support",
                    "help",
                    "page",
                ]
            ]
        ).analyze(_png(), "image/png", None)
    )

    assert result.risk is not None and result.risk.level is RiskLevel.LOW_RISK
    assert result.protective_evidence[0].evidence_id == (
        "screenshot_no_text_warning_pattern"
    )
    assert "safe" not in result.protective_evidence[0].title.casefold()


def test_no_usable_evidence_returns_null_scores() -> None:
    result = asyncio.run(_service([]).analyze(_png(), "image/png", None))

    assert result.status is ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE
    assert result.risk is None
    assert result.confidence is None
    assert "not enough" in result.uncertainty.summary.casefold()


def test_trusted_snapshot_contains_only_minimized_allowlisted_findings() -> None:
    result = asyncio.run(
        _service(
            [(word, 96) for word in ["Please", "send", "your", "password"]]
        ).analyze(_png(), "image/png", None)
    )
    snapshot = minimize_screenshot_result(result)
    serialized = snapshot.model_dump_json()

    assert snapshot.snapshot_version == "trusted-screenshot-snapshot-2.0.0"
    assert len(serialized.encode()) < 262_144
    for forbidden in (
        "pgm_bytes",
        "ocr transcript",
        "geometry",
        "query",
        "fragment",
        "send your password",
    ):
        assert forbidden not in serialized.casefold()
