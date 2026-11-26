"""Narrow immutable projection from trusted analysis snapshots."""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import ConfigDict, Field, StringConstraints, model_validator

from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotEvidence,
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    TrustedEvidence,
    TrustedRequestedAction,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    EvidenceImportance,
    QrContentType,
    RecommendedAction,
    RequestedActionType,
    RiskLevel,
    StrictModel,
)

INVESTIGATOR_CONTEXT_SCHEMA_VERSION = "investigator-context-2.0.0"

ContextIdentifier = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9_]+$", max_length=64)
]
ContextText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2_000)
]


class FrozenContextModel(StrictModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class InvestigatorInputTypeV2(StrEnum):
    URL = "url"
    QR = "qr"
    EMAIL = "email"
    SMS = "sms"
    SCREENSHOT = "screenshot"


class InvestigatorAnalysisStatusV2(StrEnum):
    CREATED = "created"
    QUEUED = "queued"
    PROCESSING = "processing"
    PARTIAL = "partial"
    COMPLETE = "complete"
    FAILED = "failed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class EvidenceDispositionV2(StrEnum):
    SUSPICIOUS = "suspicious"
    PROTECTIVE = "protective"
    INFORMATIONAL = "informational"


class EvidenceBasisV2(StrEnum):
    DETECTOR_EVIDENCE = "detector_evidence"
    OBSERVED = "observed"
    INFERRED = "inferred"
    USER_PROVIDED = "user_provided"


class WasExpectedV2(StrEnum):
    YES = "yes"
    NO = "no"
    UNSURE = "unsure"


class InvestigatorEvidenceV2(FrozenContextModel):
    evidence_id: ContextIdentifier
    category: ContextIdentifier
    title: ContextText
    safe_summary: ContextText
    importance: EvidenceImportance
    reliability: ConfidenceLevel
    basis: EvidenceBasisV2
    source: ContextIdentifier
    disposition: EvidenceDispositionV2
    educational_concept: EducationalConcept
    user_provided: bool


class InvestigatorRequestedActionV2(FrozenContextModel):
    action_id: ContextIdentifier
    action_type: RequestedActionType
    safe_summary: ContextText
    supporting_evidence_ids: tuple[ContextIdentifier, ...]


class InvestigatorUnavailableCheckV2(FrozenContextModel):
    check_id: ContextIdentifier
    title: ContextText
    safe_reason: ContextText


class InvestigatorUncertaintyV2(FrozenContextModel):
    summary: ContextText
    factors: tuple[ContextText, ...] = Field(min_length=1, max_length=20)


class InvestigatorRecommendedActionV2(FrozenContextModel):
    action_id: Literal["detector_recommended_action"] = "detector_recommended_action"
    summary: ContextText
    steps: tuple[ContextText, ...] = Field(min_length=1, max_length=20)


class InvestigatorAnalyzerVersionsV2(FrozenContextModel):
    model_version: ContextText | None
    feature_schema_version: ContextText | None
    decoder_version: ContextText | None
    policy_version: ContextText


class InvestigatorContextFlagsV2(FrozenContextModel):
    has_url: bool
    has_qr: bool
    has_social_engineering: bool
    has_technical_evidence: bool
    ocr_limited: bool


class InvestigatorUserContextV2(FrozenContextModel):
    provided: bool
    was_expected: WasExpectedV2 | None = None


class InvestigatorContextV2(FrozenContextModel):
    context_schema_version: Literal["investigator-context-2.0.0"] = (
        "investigator-context-2.0.0"
    )
    snapshot_version: ContextText
    input_type: InvestigatorInputTypeV2
    analysis_status: InvestigatorAnalysisStatusV2
    preliminary: bool
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    evidence: tuple[InvestigatorEvidenceV2, ...]
    requested_actions: tuple[InvestigatorRequestedActionV2, ...]
    unavailable_checks: tuple[InvestigatorUnavailableCheckV2, ...]
    uncertainty: InvestigatorUncertaintyV2
    recommended_action: InvestigatorRecommendedActionV2
    analyzer_versions: InvestigatorAnalyzerVersionsV2
    flags: InvestigatorContextFlagsV2
    user_context: InvestigatorUserContextV2

    @model_validator(mode="after")
    def validate_references(self) -> Self:
        evidence_ids = [item.evidence_id for item in self.evidence]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise ValueError("Investigator context evidence IDs must be unique")
        allowed = set(evidence_ids)
        if any(
            not set(action.supporting_evidence_ids).issubset(allowed)
            for action in self.requested_actions
        ):
            raise ValueError("Investigator actions must cite context evidence")
        scored = self.analysis_status in {
            InvestigatorAnalysisStatusV2.COMPLETE,
            InvestigatorAnalysisStatusV2.PARTIAL,
        }
        if scored != (self.risk is not None and self.confidence is not None):
            raise ValueError("Investigator scores must match a scored analysis state")
        return self


EducationSnapshot = TrustedAnalysisSnapshot | TrustedScreenshotSnapshot
SnapshotEvidence = TrustedEvidence | TrustedScreenshotEvidence


def build_investigator_context(snapshot: EducationSnapshot) -> InvestigatorContextV2:
    """Copy only already-minimized, allowlisted fields into the V2 context."""

    evidence = tuple(
        _adapt_evidence(item, disposition)
        for disposition, items in (
            (EvidenceDispositionV2.SUSPICIOUS, snapshot.suspicious_evidence),
            (EvidenceDispositionV2.PROTECTIVE, snapshot.protective_evidence),
            (EvidenceDispositionV2.INFORMATIONAL, snapshot.informational_evidence),
        )
        for item in items
    )
    categories = {item.category for item in evidence}
    sources = {item.source for item in evidence}
    input_type = InvestigatorInputTypeV2(snapshot.input_type)
    qr_is_url = False
    has_qr = input_type is InvestigatorInputTypeV2.QR
    if isinstance(snapshot, TrustedAnalysisSnapshot):
        qr_is_url = snapshot.qr_content_type is QrContentType.URL
    else:
        has_qr = bool(snapshot.qr_summaries)
        qr_is_url = any(
            item.content_type is QrContentType.URL for item in snapshot.qr_summaries
        )
    ocr_limited = isinstance(snapshot, TrustedScreenshotSnapshot) and (
        any("ocr" in item.check_id for item in snapshot.unavailable_checks)
        or any(
            item.source == "screenshot_ocr"
            and item.reliability is not ConfidenceLevel.HIGH
            for item in evidence
        )
    )
    return InvestigatorContextV2(
        snapshot_version=snapshot.snapshot_version,
        input_type=input_type,
        analysis_status=InvestigatorAnalysisStatusV2(snapshot.status),
        preliminary=snapshot.preliminary,
        risk=snapshot.risk,
        confidence=snapshot.confidence,
        evidence=evidence,
        requested_actions=tuple(
            _adapt_action(item) for item in snapshot.requested_actions
        ),
        unavailable_checks=tuple(
            InvestigatorUnavailableCheckV2(
                check_id=item.check_id,
                title=item.title,
                safe_reason=item.reason,
            )
            for item in snapshot.unavailable_checks
        ),
        uncertainty=InvestigatorUncertaintyV2(
            summary=snapshot.uncertainty.summary,
            factors=tuple(snapshot.uncertainty.factors),
        ),
        recommended_action=_adapt_recommended_action(snapshot.recommended_action),
        analyzer_versions=InvestigatorAnalyzerVersionsV2(
            model_version=snapshot.model_version,
            feature_schema_version=snapshot.feature_schema_version,
            decoder_version=snapshot.decoder_version,
            policy_version=snapshot.policy_version,
        ),
        flags=InvestigatorContextFlagsV2(
            has_url=(
                input_type is InvestigatorInputTypeV2.URL
                or qr_is_url
                or bool({"url_structure", "domain", "url_finding"} & categories)
            ),
            has_qr=has_qr,
            has_social_engineering=bool(
                {"social_engineering", "message_content", "requested_action"}
                & categories
            ),
            has_technical_evidence=(
                bool({"url_structure", "domain", "url_finding"} & categories)
                or bool(
                    {
                        "qr_analysis",
                        "screenshot_ocr",
                        "screenshot_qr",
                        "url_sub_analysis",
                    }
                    & sources
                )
            ),
            ocr_limited=ocr_limited,
        ),
        user_context=InvestigatorUserContextV2(
            provided=snapshot.user_context_provided,
            was_expected=None,
        ),
    )


def _adapt_evidence(
    item: SnapshotEvidence,
    disposition: EvidenceDispositionV2,
) -> InvestigatorEvidenceV2:
    source = item.source.value
    return InvestigatorEvidenceV2(
        evidence_id=item.evidence_id,
        category=item.category.value,
        title=item.title,
        safe_summary=item.explanation,
        importance=item.importance,
        reliability=item.reliability,
        basis=(
            EvidenceBasisV2.USER_PROVIDED
            if item.user_provided
            else EvidenceBasisV2.DETECTOR_EVIDENCE
        ),
        source=source,
        disposition=disposition,
        educational_concept=item.educational_concept,
        user_provided=item.user_provided,
    )


def _adapt_action(item: TrustedRequestedAction) -> InvestigatorRequestedActionV2:
    return InvestigatorRequestedActionV2(
        action_id=item.action_id,
        action_type=item.action_type,
        safe_summary=item.summary,
        supporting_evidence_ids=item.supporting_evidence_ids,
    )


def _adapt_recommended_action(
    item: RecommendedAction,
) -> InvestigatorRecommendedActionV2:
    return InvestigatorRecommendedActionV2(
        summary=item.summary,
        steps=tuple(item.steps),
    )
