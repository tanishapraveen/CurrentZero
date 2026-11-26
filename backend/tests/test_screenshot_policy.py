"""Frozen screenshot precedence, partial-stage, and deduplication regressions."""

import asyncio
import io
from typing import cast

import pytest
from PIL import Image

from security_analyzer_v1.analysis.message.evidence import (
    VisibleTextInput,
    VisibleTextSignalEngine,
    VisibleTextSignals,
)
from security_analyzer_v1.analysis.qr.classifier import PassiveQrContentClassifier
from security_analyzer_v1.analysis.screenshot.executor import (
    OcrExecutionError,
    OcrExecutionResult,
    OcrExecutor,
)
from security_analyzer_v1.analysis.screenshot.ocr_tsv import (
    OcrDocument,
    OcrReliability,
    OcrTsvParser,
    OcrWord,
)
from security_analyzer_v1.analysis.screenshot.qr_extraction import (
    ScreenshotQrError,
    ScreenshotQrExtraction,
    ScreenshotQrExtractor,
    ScreenshotQrPayload,
)
from security_analyzer_v1.analysis.screenshot.schemas import (
    ScreenshotAnalysisStatus,
    WasExpected,
)
from security_analyzer_v1.analysis.screenshot.service import (
    ScreenshotAnalysisService,
    _classify,
    _confidence,
    _context_summary,
    _ocr_summary,
    _recommended_action,
    _uncertainty,
)
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.schemas import (
    AnalysisResult,
    ConfidenceLevel,
    RiskLevel,
    UrlAnalysisRequest,
)
from security_analyzer_v1.services import UrlAnalysisProvider


class _StaticExecutor:
    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail

    async def recognize(self, _pgm_bytes: bytes) -> OcrExecutionResult:
        if self.fail:
            raise OcrExecutionError("safe failure")
        return OcrExecutionResult(tsv=b"ignored", diagnostic_truncated=False)


class _StaticParser:
    def __init__(self, document: OcrDocument) -> None:
        self.document = document

    def parse(self, _tsv: bytes) -> OcrDocument:
        return self.document


class _StaticQr:
    def __init__(
        self,
        extraction: ScreenshotQrExtraction | None = None,
        *,
        fail: bool = False,
    ) -> None:
        self.extraction = extraction or ScreenshotQrExtraction((), 0, False)
        self.fail = fail

    def extract(self, _image: Image.Image) -> ScreenshotQrExtraction:
        if self.fail:
            raise ScreenshotQrError("safe failure")
        return self.extraction


class _FailOneUrlProvider:
    def __init__(self) -> None:
        self.service = PassiveUrlAnalysisService()

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        if "fail.example" in request.url:
            raise RuntimeError("synthetic failure")
        return self.service.analyze(request)


def _png() -> bytes:
    image = Image.new("RGB", (64, 32), "white")
    output = io.BytesIO()
    image.save(output, format="PNG")
    image.close()
    return output.getvalue()


def _document(
    text: str,
    *,
    confidence: float = 96,
    supported: bool = True,
    truncated: bool = False,
) -> OcrDocument:
    words = tuple(OcrWord(word, confidence, 1, 1, 1) for word in text.split())
    return OcrDocument(
        words=words,
        high_reliability_text=text if confidence >= 85 else "",
        moderate_or_better_text=text if confidence >= 65 else "",
        retained_characters=sum(len(word.text) for word in words),
        total_word_rows=len(words),
        truncated=truncated,
        semantic_language_supported=supported,
    )


def _signals(text: str) -> VisibleTextSignals:
    return VisibleTextSignalEngine().analyze(VisibleTextInput(primary_text=text))


def _url(value: str) -> AnalysisResult:
    return PassiveUrlAnalysisService().analyze(UrlAnalysisRequest(url=value))


def _confidence_level(
    risk: RiskLevel,
    high: VisibleTextSignals,
    urls: tuple[AnalysisResult, ...],
    document: OcrDocument | None,
    partial: bool,
) -> ConfidenceLevel:
    result = _confidence(risk, high, urls, document, partial)
    assert result is not None
    return result.level


def _qr(*values: str, truncated: bool = False) -> ScreenshotQrExtraction:
    classifier = PassiveQrContentClassifier()
    payloads = tuple(
        ScreenshotQrPayload(classifier.classify(value), len(value)) for value in values
    )
    return ScreenshotQrExtraction(payloads, len(values) + int(truncated), truncated)


def _service(
    *,
    document: OcrDocument,
    qr: _StaticQr,
    executor: _StaticExecutor | None = None,
    url_provider: UrlAnalysisProvider | None = None,
) -> ScreenshotAnalysisService:
    return ScreenshotAnalysisService(
        url_provider=url_provider or PassiveUrlAnalysisService(),
        ocr_executor=cast(OcrExecutor, executor or _StaticExecutor()),
        qr_extractor=cast(ScreenshotQrExtractor, qr),
        tsv_parser=cast(OcrTsvParser, _StaticParser(document)),
    )


def test_frozen_precedence_covers_sensitive_personal_and_manipulation_paths() -> None:
    empty = _signals("")
    readable = _document("ordinary readable support words")
    high_url = (_url("https://192.0.2.10/login?verify=account"),)
    caution_url = (
        _url("http://secure-account-verify.example.com/login?password=reset"),
    )

    assert _classify(empty, empty, high_url, None) is RiskLevel.HIGH_RISK
    assert (
        _classify(
            _signals("send your password"),
            _signals("send your password"),
            (),
            readable,
        )
        is RiskLevel.HIGH_RISK
    )
    personal_pressure = _signals("act now and send your address")
    assert _classify(personal_pressure, personal_pressure, (), readable) is (
        RiskLevel.HIGH_RISK
    )
    assert _classify(empty, empty, caution_url, None) is RiskLevel.CAUTION
    personal = _signals("send your address")
    assert _classify(personal, personal, (), readable) is RiskLevel.CAUTION
    manipulation = _signals("act now or your account will be suspended")
    assert _classify(manipulation, empty, (), readable) is RiskLevel.CAUTION
    assert _classify(empty, empty, (), readable) is RiskLevel.LOW_RISK
    assert _classify(empty, empty, (), None) is None


def test_confidence_reduces_for_ocr_high_risk_truncation_and_partial_stages() -> None:
    empty = _signals("")
    high = _signals("send your password")
    low_url = (_url("https://example.com/help"),)
    readable = _document("ordinary readable support words")
    truncated = _document("ordinary readable support words", truncated=True)

    assert _confidence(None, empty, (), None, False) is None
    assert _confidence_level(RiskLevel.LOW_RISK, empty, low_url, None, False) is (
        ConfidenceLevel.HIGH
    )
    assert _confidence_level(RiskLevel.HIGH_RISK, high, (), readable, False) is (
        ConfidenceLevel.MODERATE
    )
    assert _confidence_level(RiskLevel.LOW_RISK, empty, (), readable, False) is (
        ConfidenceLevel.LOW
    )
    assert _confidence_level(
        RiskLevel.LOW_RISK,
        empty,
        low_url,
        truncated,
        False,
    ) is (ConfidenceLevel.MODERATE)
    assert _confidence_level(RiskLevel.CAUTION, high, (), readable, True) is (
        ConfidenceLevel.LOW
    )


def test_partial_ocr_failure_preserves_qr_url_result() -> None:
    service = _service(
        document=_document("unused"),
        qr=_StaticQr(_qr("https://example.com/help")),
        executor=_StaticExecutor(fail=True),
    )

    result = asyncio.run(service.analyze(_png(), "image/png", WasExpected.NO))

    assert result.status is ScreenshotAnalysisStatus.PARTIAL
    assert result.risk is not None
    assert result.url_analyses
    assert result.ocr is None
    assert result.user_context_summary is not None
    assert any(
        item.check_id == "screenshot_visible_text" for item in result.unavailable_checks
    )


def test_partial_qr_failure_preserves_high_reliability_text_result() -> None:
    service = _service(
        document=_document("Please act now and send your password"),
        qr=_StaticQr(fail=True),
    )

    result = asyncio.run(service.analyze(_png(), "image/png", WasExpected.YES))

    assert result.status is ScreenshotAnalysisStatus.PARTIAL
    assert result.risk is not None and result.risk.level is RiskLevel.HIGH_RISK
    assert any(
        item.check_id == "screenshot_qr_extraction"
        for item in result.unavailable_checks
    )


def test_unsupported_language_keeps_independent_qr_domain_evidence() -> None:
    service = _service(
        document=_document("contenido no compatible", supported=False),
        qr=_StaticQr(_qr("https://example.com/help", truncated=True)),
    )

    result = asyncio.run(service.analyze(_png(), "image/png", WasExpected.UNSURE))

    assert result.status is ScreenshotAnalysisStatus.PARTIAL
    assert result.url_analyses
    assert not result.suspicious_evidence
    unavailable_ids = {item.check_id for item in result.unavailable_checks}
    assert "screenshot_semantic_language" in unavailable_ids
    assert "additional_qr_symbols" in unavailable_ids


@pytest.mark.parametrize(
    ("domain", "expected_risk"),
    [
        ("example.com", RiskLevel.LOW_RISK),
        ("bit.ly", RiskLevel.CAUTION),
        ("paypal-login.example.com", RiskLevel.HIGH_RISK),
    ],
)
def test_unsupported_language_preserves_reliable_bare_domain_subanalysis(
    domain: str, expected_risk: RiskLevel
) -> None:
    service = _service(
        document=_document(
            f"contenu non compatible consultez {domain}", supported=False
        ),
        qr=_StaticQr(),
    )

    result = asyncio.run(service.analyze(_png(), "image/png", WasExpected.UNSURE))

    assert result.status is ScreenshotAnalysisStatus.PARTIAL
    assert result.risk is not None and result.risk.level is expected_risk
    assert len(result.url_analyses) == 1
    assert "screenshot_semantic_language" in {
        item.check_id for item in result.unavailable_checks
    }


def test_unsupported_language_without_independent_evidence_is_insufficient() -> None:
    service = _service(
        document=_document("contenu non compatible", supported=False),
        qr=_StaticQr(),
    )

    result = asyncio.run(service.analyze(_png(), "image/png", WasExpected.UNSURE))

    assert result.status is ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE
    assert result.risk is None
    assert result.confidence is None
    assert "screenshot_semantic_language" in {
        item.check_id for item in result.unavailable_checks
    }


def test_duplicate_qr_urls_share_one_analysis_without_losing_a_qr_finding() -> None:
    extraction = _qr("https://example.com/help", "https://example.com/help")
    service = _service(
        document=_document("ordinary readable support words"),
        qr=_StaticQr(extraction),
    )

    result = asyncio.run(service.analyze(_png(), "image/png", None))

    assert len(result.url_analyses) == 1
    assert len(result.qr_findings) == 2
    assert {item.url_analysis_index for item in result.qr_findings} == {0}


def test_failed_and_excess_urls_create_partial_coverage_without_raw_values() -> None:
    visible_urls = " ".join(
        [f"https://safe{index}.example.com/help" for index in range(10)]
    )
    extraction = _qr(
        "https://fail.example/help",
        "https://qr1.example.com/help",
        "https://qr2.example.com/help",
        "https://qr3.example.com/help",
    )
    service = _service(
        document=_document(visible_urls),
        qr=_StaticQr(extraction),
        url_provider=cast(UrlAnalysisProvider, _FailOneUrlProvider()),
    )

    result = asyncio.run(service.analyze(_png(), "image/png", None))

    assert result.status is ScreenshotAnalysisStatus.PARTIAL
    assert len(result.url_analyses) == 9
    assert any(
        item.check_id == "additional_or_failed_urls"
        for item in result.unavailable_checks
    )
    assert "fail.example" not in result.model_dump_json()


def test_policy_helpers_keep_null_scores_and_safe_actions_distinct() -> None:
    none_summary = _ocr_summary(None)
    moderate_summary = _ocr_summary(_document("three usable words", confidence=70))
    assert none_summary is None
    assert moderate_summary is not None and moderate_summary.reliability == "moderate"
    unusable = _document("three unusable words", confidence=20)
    assert _ocr_summary(unusable).reliability == "none"  # type: ignore[union-attr]
    assert OcrReliability.UNUSABLE in {word.reliability for word in unusable.words}

    for risk in (*RiskLevel, None):
        action = _recommended_action(risk)
        assert action.steps
        assert "safe" not in action.summary.casefold()
    assert _context_summary(None) is None
    assert "not expected" in _context_summary(WasExpected.NO).summary  # type: ignore[union-attr]
    partial = _uncertainty(ScreenshotAnalysisStatus.PARTIAL, True)
    insufficient = _uncertainty(
        ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE,
        False,
    )
    assert len(partial.factors) == 3
    assert "not enough" in insufficient.summary.casefold()
