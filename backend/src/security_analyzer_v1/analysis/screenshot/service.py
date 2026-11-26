"""Orchestrate passive screenshot stages and frozen deterministic aggregation."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Literal, Protocol
from uuid import uuid4

from pydantic import ValidationError

from security_analyzer_v1.analysis.message.evidence import (
    VisibleTextInput,
    VisibleTextSignalEngine,
    VisibleTextSignals,
)
from security_analyzer_v1.analysis.message.url_extraction import MessageUrlExtractor
from security_analyzer_v1.analysis.screenshot.executor import (
    OcrExecutionError,
    OcrExecutor,
)
from security_analyzer_v1.analysis.screenshot.image_processing import (
    ScreenshotImageProcessor,
)
from security_analyzer_v1.analysis.screenshot.ocr_tsv import (
    OcrDocument,
    OcrReliability,
    OcrTsvError,
    OcrTsvParser,
)
from security_analyzer_v1.analysis.screenshot.qr_extraction import (
    ScreenshotQrError,
    ScreenshotQrExtraction,
    ScreenshotQrExtractor,
)
from security_analyzer_v1.analysis.screenshot.schemas import (
    ScreenshotAnalysisResult,
    ScreenshotAnalysisStatus,
    ScreenshotEvidence,
    ScreenshotEvidenceCategory,
    ScreenshotEvidenceSource,
    ScreenshotOcrSummary,
    ScreenshotQrFinding,
    ScreenshotStageName,
    ScreenshotStageOutcome,
    ScreenshotStageStatus,
    WasExpected,
)
from security_analyzer_v1.analysis.url.normalization import (
    PassiveUrlNormalizer,
    UrlNormalizationError,
)
from security_analyzer_v1.schemas import (
    AnalysisResult,
    ConfidenceAssessment,
    ConfidenceLevel,
    EducationalConcept,
    EvidenceImportance,
    QrContentType,
    RecommendedAction,
    RequestedAction,
    RiskAssessment,
    RiskLevel,
    UnavailableCheck,
    Uncertainty,
    UrlAnalysisRequest,
    UserContextSummary,
)
from security_analyzer_v1.services import UrlAnalysisProvider

_HIGH_RISK_REQUESTS = {
    "credential_request",
    "verification_code_request",
    "payment_request",
    "financial_account_request",
    "government_identifier_request",
    "disable_security_request",
}
_PERSONAL_INFORMATION_REQUESTS = {
    "address_request",
    "phone_request",
    "contact_information_request",
    "identity_information_request",
    "personal_information_request",
}
_PERSONAL_ESCALATION = {
    "urgency",
    "threat",
    "impersonation",
    "secrecy_or_bypass",
    "alternate_contact_request",
}
_DIRECT_CAUTION = {
    "threat",
    "secrecy_or_bypass",
    "impersonation",
    "download_request",
    "account_verification_request",
}


class ScreenshotAnalysisProvider(Protocol):
    async def analyze(
        self, raw: bytes, content_type: str | None, was_expected: WasExpected | None
    ) -> ScreenshotAnalysisResult: ...


@dataclass(frozen=True, slots=True, repr=False)
class _UrlCandidate:
    value: str = field(repr=False)
    qr_index: int | None


@dataclass(frozen=True, slots=True)
class _UrlOutcomes:
    results: tuple[AnalysisResult, ...]
    qr_result_indexes: dict[int, int]
    failed_count: int
    skipped_count: int


class ScreenshotAnalysisService:
    def __init__(
        self,
        *,
        url_provider: UrlAnalysisProvider,
        ocr_executor: OcrExecutor,
        image_processor: ScreenshotImageProcessor | None = None,
        qr_extractor: ScreenshotQrExtractor | None = None,
        tsv_parser: OcrTsvParser | None = None,
        text_engine: VisibleTextSignalEngine | None = None,
    ) -> None:
        self._url_provider = url_provider
        self._ocr_executor = ocr_executor
        self._image_processor = image_processor or ScreenshotImageProcessor()
        self._qr_extractor = qr_extractor or ScreenshotQrExtractor()
        self._tsv_parser = tsv_parser or OcrTsvParser()
        self._text_engine = text_engine or VisibleTextSignalEngine()
        self._url_extractor = MessageUrlExtractor(include_bare_domains=True)
        self._normalizer = PassiveUrlNormalizer()

    async def analyze(
        self, raw: bytes, content_type: str | None, was_expected: WasExpected | None
    ) -> ScreenshotAnalysisResult:
        created_at = datetime.now(UTC)
        stage_outcomes = [
            _stage(
                ScreenshotStageName.IMAGE_VALIDATION,
                ScreenshotStageStatus.COMPLETE,
                "The PNG or JPEG passed bounded passive image validation.",
            )
        ]
        unavailable = _baseline_unavailable_checks()
        qr_extraction: ScreenshotQrExtraction | None = None
        ocr_document: OcrDocument | None = None
        with self._image_processor.process(raw, content_type) as processed:
            try:
                qr_extraction = self._qr_extractor.extract(processed.qr_image)
            except ScreenshotQrError:
                stage_outcomes.append(
                    _stage(
                        ScreenshotStageName.QR_EXTRACTION,
                        ScreenshotStageStatus.UNAVAILABLE,
                        "QR extraction could not be completed; other passive "
                        "stages continued.",
                    )
                )
                unavailable.append(
                    _unavailable(
                        "screenshot_qr_extraction",
                        "Screenshot QR extraction",
                        "QR extraction could not be completed for this image.",
                    )
                )
            else:
                qr_status = (
                    ScreenshotStageStatus.PARTIAL
                    if qr_extraction.truncated
                    else ScreenshotStageStatus.COMPLETE
                )
                stage_outcomes.append(
                    _stage(
                        ScreenshotStageName.QR_EXTRACTION,
                        qr_status,
                        f"Detected {qr_extraction.detected_count} QR symbol(s) "
                        "within the four-symbol limit.",
                    )
                )
                if qr_extraction.truncated:
                    unavailable.append(
                        _unavailable(
                            "additional_qr_symbols",
                            "Additional QR symbols",
                            "Only the first four QR symbols were retained.",
                        )
                    )

            try:
                execution = await self._ocr_executor.recognize(processed.pgm_bytes)
                ocr_document = self._tsv_parser.parse(execution.tsv)
            except (OcrExecutionError, OcrTsvError):
                stage_outcomes.append(
                    _stage(
                        ScreenshotStageName.OCR,
                        ScreenshotStageStatus.UNAVAILABLE,
                        "Visible-text recognition could not be completed; QR "
                        "findings were preserved.",
                    )
                )
                unavailable.append(
                    _unavailable(
                        "screenshot_visible_text",
                        "Screenshot visible-text recognition",
                        "The isolated OCR stage could not produce a usable "
                        "bounded result.",
                    )
                )
            else:
                ocr_status = (
                    ScreenshotStageStatus.PARTIAL
                    if ocr_document.truncated
                    else ScreenshotStageStatus.COMPLETE
                )
                stage_outcomes.append(
                    _stage(
                        ScreenshotStageName.OCR,
                        ocr_status,
                        "Visible text was recognized using the governed English "
                        "OCR worker.",
                    )
                )
                if ocr_document.truncated:
                    unavailable.append(
                        _unavailable(
                            "additional_ocr_text",
                            "Additional recognized text",
                            "Recognized text beyond the approved retention limits "
                            "was discarded.",
                        )
                    )

        high_signals, accepted_signals = self._text_signals(ocr_document, unavailable)
        stage_outcomes.append(
            _stage(
                ScreenshotStageName.VISIBLE_TEXT,
                (
                    ScreenshotStageStatus.COMPLETE
                    if ocr_document is not None
                    and ocr_document.semantic_language_supported
                    else ScreenshotStageStatus.PARTIAL
                    if ocr_document is not None
                    else ScreenshotStageStatus.NOT_APPLICABLE
                ),
                (
                    "Approved English visible-text patterns were evaluated."
                    if ocr_document is not None
                    and ocr_document.semantic_language_supported
                    else "English semantic interpretation was not available."
                ),
            )
        )
        url_outcomes = self._analyze_urls(qr_extraction, ocr_document)
        if url_outcomes.failed_count or url_outcomes.skipped_count:
            unavailable.append(
                _unavailable(
                    "additional_or_failed_urls",
                    "Complete nested URL coverage",
                    "At least one detected URL failed analysis or exceeded the "
                    "ten-URL limit.",
                )
            )
        stage_outcomes.append(
            _stage(
                ScreenshotStageName.URL_ANALYSIS,
                (
                    ScreenshotStageStatus.PARTIAL
                    if url_outcomes.failed_count or url_outcomes.skipped_count
                    else ScreenshotStageStatus.COMPLETE
                ),
                f"Completed {len(url_outcomes.results)} passive nested URL "
                "analysis result(s).",
            )
        )

        suspicious, protective, actions = _build_text_evidence(
            high_signals, accepted_signals, ocr_document
        )
        _append_url_evidence(suspicious, protective, url_outcomes.results)
        risk = _classify(
            accepted_signals, high_signals, url_outcomes.results, ocr_document
        )
        partial = any(
            item.status
            in {ScreenshotStageStatus.PARTIAL, ScreenshotStageStatus.UNAVAILABLE}
            for item in stage_outcomes
        )
        confidence = _confidence(
            risk, high_signals, url_outcomes.results, ocr_document, partial
        )
        if risk is None:
            status = ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE
        elif partial:
            status = ScreenshotAnalysisStatus.PARTIAL
        else:
            status = ScreenshotAnalysisStatus.COMPLETE
        stage_outcomes.append(
            _stage(
                ScreenshotStageName.AGGREGATION,
                ScreenshotStageStatus.COMPLETE,
                "Deterministic precedence combined only accepted passive evidence.",
            )
        )
        now = datetime.now(UTC)
        return ScreenshotAnalysisResult(
            analysis_id=uuid4(),
            status=status,
            risk=RiskAssessment(level=risk) if risk is not None else None,
            confidence=confidence,
            suspicious_evidence=suspicious,
            protective_evidence=protective,
            unavailable_checks=unavailable,
            uncertainty=_uncertainty(status, partial),
            recommended_action=_recommended_action(risk),
            user_context_summary=_context_summary(was_expected),
            requested_actions=actions,
            stage_outcomes=stage_outcomes,
            qr_findings=_qr_findings(qr_extraction, url_outcomes.qr_result_indexes),
            url_analyses=list(url_outcomes.results),
            ocr=_ocr_summary(ocr_document),
            created_at=created_at,
            updated_at=now,
        )

    def _text_signals(
        self,
        document: OcrDocument | None,
        unavailable: list[UnavailableCheck],
    ) -> tuple[VisibleTextSignals, VisibleTextSignals]:
        empty = self._text_engine.analyze(VisibleTextInput(primary_text=""))
        if document is None:
            return empty, empty
        if not document.semantic_language_supported:
            unavailable.append(
                _unavailable(
                    "screenshot_semantic_language",
                    "English semantic text analysis",
                    "The recognized language was unsupported or uncertain, so "
                    "wording was not interpreted.",
                )
            )
            return empty, empty
        return (
            self._text_engine.analyze(
                VisibleTextInput(primary_text=document.high_reliability_text)
            ),
            self._text_engine.analyze(
                VisibleTextInput(primary_text=document.moderate_or_better_text)
            ),
        )

    def _analyze_urls(
        self,
        qr_extraction: ScreenshotQrExtraction | None,
        document: OcrDocument | None,
    ) -> _UrlOutcomes:
        candidates: list[_UrlCandidate] = []
        if qr_extraction is not None:
            for qr_index, payload in enumerate(qr_extraction.payloads):
                if payload.classified.content_type is QrContentType.URL:
                    candidates.append(
                        _UrlCandidate(value=payload.classified.text, qr_index=qr_index)
                    )
        if document is not None:
            extraction = self._url_extractor.extract(document.high_reliability_text)
            candidates.extend(
                _UrlCandidate(value=item.value, qr_index=None)
                for item in extraction.candidates
            )
        selected: list[tuple[_UrlCandidate, str]] = []
        seen: set[str] = set()
        qr_indexes_by_key: dict[str, list[int]] = {}
        for candidate in candidates:
            try:
                key = self._normalizer.normalize(candidate.value).normalized_url
            except UrlNormalizationError:
                key = f"invalid:{len(selected)}"
            if candidate.qr_index is not None:
                qr_indexes_by_key.setdefault(key, []).append(candidate.qr_index)
            if key in seen:
                continue
            seen.add(key)
            selected.append((candidate, key))
        skipped = max(len(selected) - 10, 0)
        results: list[AnalysisResult] = []
        qr_indexes: dict[int, int] = {}
        failed = 0
        for candidate, key in selected[:10]:
            try:
                result = self._url_provider.analyze(
                    UrlAnalysisRequest(url=candidate.value, user_context=None)
                )
            except (ValidationError, UrlNormalizationError, RuntimeError):
                failed += 1
                continue
            result_index = len(results)
            results.append(result)
            for qr_index in qr_indexes_by_key.get(key, ()):
                qr_indexes[qr_index] = result_index
        return _UrlOutcomes(
            results=tuple(results),
            qr_result_indexes=qr_indexes,
            failed_count=failed,
            skipped_count=skipped,
        )


def _build_text_evidence(
    high: VisibleTextSignals,
    accepted: VisibleTextSignals,
    document: OcrDocument | None,
) -> tuple[list[ScreenshotEvidence], list[ScreenshotEvidence], list[RequestedAction]]:
    suspicious: list[ScreenshotEvidence] = []
    protective: list[ScreenshotEvidence] = []
    actions: list[RequestedAction] = []
    high_ids = high.rule_ids
    for match in accepted.matches:
        rule = match.rule
        reliability: Literal["high", "moderate"] = (
            "high" if rule.rule_id in high_ids else "moderate"
        )
        evidence_id = f"screenshot_{rule.rule_id}"
        category = (
            ScreenshotEvidenceCategory.REQUESTED_ACTION
            if rule.action_type is not None
            else ScreenshotEvidenceCategory.SOCIAL_ENGINEERING
        )
        suspicious.append(
            ScreenshotEvidence(
                evidence_id=evidence_id,
                category=category,
                title=rule.title,
                explanation=(
                    f"{reliability.title()}-reliability visible text matched this "
                    "approved pattern. Wording alone does not prove who created or "
                    "sent the content."
                ),
                observed_value=(
                    f"{reliability.title()}-reliability OCR pattern observed."
                ),
                importance=rule.importance,
                source=ScreenshotEvidenceSource.SCREENSHOT_OCR,
                reliability=reliability,
                educational_concept=rule.concept,
            )
        )
        if rule.action_type is not None and rule.action_summary is not None:
            actions.append(
                RequestedAction(
                    action_id=f"screenshot_action_{rule.rule_id}",
                    action_type=rule.action_type,
                    summary=rule.action_summary.replace("message", "visible text"),
                    supporting_evidence_ids=[evidence_id],
                )
            )
    if (
        document is not None
        and document.semantic_language_supported
        and document.usable_word_count
        and not accepted.rule_ids
    ):
        protective.append(
            ScreenshotEvidence(
                evidence_id="screenshot_no_text_warning_pattern",
                category=ScreenshotEvidenceCategory.VISIBLE_TEXT,
                title="No approved visible-text warning pattern was detected",
                explanation=(
                    "Readable English text did not match the approved warning "
                    "patterns. This is weak reassurance and does not verify who "
                    "created the content."
                ),
                observed_value="0 accepted warning-pattern matches",
                importance=EvidenceImportance.INFORMATIONAL,
                source=ScreenshotEvidenceSource.SCREENSHOT_OCR,
                reliability="low",
                educational_concept=EducationalConcept.SAFE_VERIFICATION,
            )
        )
    return suspicious, protective, actions


def _append_url_evidence(
    suspicious: list[ScreenshotEvidence],
    protective: list[ScreenshotEvidence],
    results: tuple[AnalysisResult, ...],
) -> None:
    counts = {level: 0 for level in RiskLevel}
    for result in results:
        if result.risk is not None:
            counts[result.risk.level] += 1
    if counts[RiskLevel.HIGH_RISK]:
        suspicious.append(
            _url_evidence(
                "screenshot_high_risk_url",
                "A nested destination has a High Risk passive result",
                counts[RiskLevel.HIGH_RISK],
                EvidenceImportance.CRITICAL,
                "high",
            )
        )
    elif counts[RiskLevel.CAUTION]:
        suspicious.append(
            _url_evidence(
                "screenshot_caution_url",
                "A nested destination requires caution",
                counts[RiskLevel.CAUTION],
                EvidenceImportance.HIGH,
                "high",
            )
        )
    if counts[RiskLevel.LOW_RISK]:
        protective.append(
            _url_evidence(
                "screenshot_low_risk_url",
                "A nested destination produced a Low Risk passive result",
                counts[RiskLevel.LOW_RISK],
                EvidenceImportance.LOW,
                "moderate",
            )
        )


def _classify(
    accepted: VisibleTextSignals,
    high: VisibleTextSignals,
    urls: tuple[AnalysisResult, ...],
    document: OcrDocument | None,
) -> RiskLevel | None:
    url_levels = {item.risk.level for item in urls if item.risk is not None}
    if RiskLevel.HIGH_RISK in url_levels:
        return RiskLevel.HIGH_RISK
    if high.rule_ids & _HIGH_RISK_REQUESTS:
        return RiskLevel.HIGH_RISK
    personal = high.rule_ids & _PERSONAL_INFORMATION_REQUESTS
    escalated = (
        bool(high.rule_ids & _PERSONAL_ESCALATION) or RiskLevel.CAUTION in url_levels
    )
    if personal and escalated:
        return RiskLevel.HIGH_RISK
    if (
        RiskLevel.CAUTION in url_levels
        or accepted.rule_ids
        & (_HIGH_RISK_REQUESTS | _PERSONAL_INFORMATION_REQUESTS | _DIRECT_CAUTION)
        or len(accepted.manipulation_rule_ids) >= 2
    ):
        return RiskLevel.CAUTION
    if urls or (
        document is not None
        and document.semantic_language_supported
        and document.usable_word_count
    ):
        return RiskLevel.LOW_RISK
    return None


def _confidence(
    risk: RiskLevel | None,
    high: VisibleTextSignals,
    urls: tuple[AnalysisResult, ...],
    document: OcrDocument | None,
    partial: bool,
) -> ConfidenceAssessment | None:
    if risk is None:
        return None
    has_url = bool(urls)
    has_high_text = bool(high.rule_ids)
    level = (
        ConfidenceLevel.HIGH
        if has_url and not has_high_text
        else ConfidenceLevel.MODERATE
    )
    if not has_url and (not has_high_text or risk is RiskLevel.HIGH_RISK):
        level = ConfidenceLevel.MODERATE if has_high_text else ConfidenceLevel.LOW
    if document is not None and document.truncated:
        level = _reduce_confidence(level)
    if partial:
        level = _reduce_confidence(level)
    return ConfidenceAssessment(
        level=level,
        rationale=(
            f"{level.value.title()} confidence: the result uses only bounded passive "
            "QR, URL-structure, and reliability-filtered visible-text evidence. It "
            "does not verify sender or destination identity."
        ),
    )


def _reduce_confidence(level: ConfidenceLevel) -> ConfidenceLevel:
    if level is ConfidenceLevel.HIGH:
        return ConfidenceLevel.MODERATE
    return ConfidenceLevel.LOW


def _qr_findings(
    extraction: ScreenshotQrExtraction | None, indexes: dict[int, int]
) -> list[ScreenshotQrFinding]:
    if extraction is None:
        return []
    findings: list[ScreenshotQrFinding] = []
    for index, payload in enumerate(extraction.payloads):
        url_index = indexes.get(index)
        if payload.classified.content_type is QrContentType.URL and url_index is None:
            continue
        findings.append(
            ScreenshotQrFinding(
                content_type=payload.classified.content_type,
                payload_length=payload.payload_length,
                scheme_assumed=payload.classified.scheme_assumed,
                url_analysis_index=url_index,
            )
        )
    return findings


def _ocr_summary(document: OcrDocument | None) -> ScreenshotOcrSummary | None:
    if document is None:
        return None
    reliability: Literal["none", "moderate", "high"] = "none"
    if any(word.reliability is OcrReliability.HIGH for word in document.words):
        reliability = "high"
    elif document.usable_word_count:
        reliability = "moderate"
    return ScreenshotOcrSummary(
        usable_word_count=document.usable_word_count,
        retained_characters=document.retained_characters,
        reliability=reliability,
        semantic_language=(
            "english"
            if document.semantic_language_supported
            else "unsupported_or_uncertain"
        ),
        truncated=document.truncated,
    )


def _url_evidence(
    evidence_id: str,
    title: str,
    count: int,
    importance: EvidenceImportance,
    reliability: str,
) -> ScreenshotEvidence:
    return ScreenshotEvidence(
        evidence_id=evidence_id,
        category=ScreenshotEvidenceCategory.URL_FINDING,
        title=title,
        explanation=(
            "The existing passive URL analyzer evaluated structure only; it did not "
            "open or contact the destination."
        ),
        observed_value=f"{count} nested passive URL result(s)",
        importance=importance,
        source=ScreenshotEvidenceSource.URL_SUB_ANALYSIS,
        reliability=reliability,  # type: ignore[arg-type]
        educational_concept=EducationalConcept.SUSPICIOUS_DOMAINS,
    )


def _stage(
    name: ScreenshotStageName, status: ScreenshotStageStatus, summary: str
) -> ScreenshotStageOutcome:
    return ScreenshotStageOutcome(stage=name, status=status, summary=summary)


def _unavailable(check_id: str, title: str, reason: str) -> UnavailableCheck:
    return UnavailableCheck(check_id=check_id, title=title, reason=reason)


def _baseline_unavailable_checks() -> list[UnavailableCheck]:
    return [
        _unavailable(
            "sender_identity",
            "Sender identity verification",
            "A screenshot cannot prove who created or sent the content.",
        ),
        _unavailable(
            "active_destination_inspection",
            "Active destination inspection",
            "No destination was contacted; URL checks were passive only.",
        ),
    ]


def _context_summary(was_expected: WasExpected | None) -> UserContextSummary | None:
    if was_expected is None:
        return None
    summaries = {
        WasExpected.YES: "The user said this content was expected.",
        WasExpected.NO: "The user said this content was not expected.",
        WasExpected.UNSURE: "The user was unsure whether this content was expected.",
    }
    return UserContextSummary(summary=summaries[was_expected])


def _uncertainty(status: ScreenshotAnalysisStatus, partial: bool) -> Uncertainty:
    factors = [
        "The app did not verify who created or sent the screenshot content.",
        "The app did not open, contact, or guarantee the safety of any destination.",
    ]
    if partial:
        factors.append("At least one approved passive analysis stage was incomplete.")
    if status is ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE:
        summary = "There was not enough usable passive evidence to assign a risk level."
    else:
        summary = (
            "The result is limited to visible passive evidence in this screenshot."
        )
    return Uncertainty(summary=summary, factors=factors)


def _recommended_action(risk: RiskLevel | None) -> RecommendedAction:
    if risk is RiskLevel.HIGH_RISK:
        summary = (
            "Do not follow the screenshot's requested action until independently "
            "verified."
        )
    elif risk is RiskLevel.CAUTION:
        summary = "Pause and verify the request through a route you already trust."
    elif risk is RiskLevel.LOW_RISK:
        summary = (
            "No approved warning pattern was found, but continue with normal caution."
        )
    else:
        summary = (
            "Do not rely on this result; provide a clearer screenshot or verify "
            "independently."
        )
    return RecommendedAction(
        summary=summary,
        steps=[
            "Open the official app or type a known address yourself instead of "
            "using screenshot links.",
            "Contact the organization through a saved number or official channel "
            "if the request matters.",
        ],
    )
