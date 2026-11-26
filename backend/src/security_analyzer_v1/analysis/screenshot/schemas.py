"""Strongly typed Sprint 4A screenshot-analysis contracts."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import Field, StringConstraints, model_validator

from security_analyzer_v1.schemas import (
    AnalysisResult,
    ConfidenceAssessment,
    EducationalConcept,
    EvidenceImportance,
    QrContentType,
    RecommendedAction,
    RequestedAction,
    RiskAssessment,
    StrictModel,
    UnavailableCheck,
    Uncertainty,
    UserContextSummary,
)

SCREENSHOT_SCHEMA_VERSION = "screenshot-analysis-2.0.0"
SCREENSHOT_FEATURE_SCHEMA_VERSION = "screenshot-features-2.0.0"
SCREENSHOT_POLICY_VERSION = "composition-policy-2.2.0"
SCREENSHOT_MODEL_VERSION = "development-screenshot-decision-table-2.0.0"
TRUSTED_SCREENSHOT_SNAPSHOT_VERSION = "trusted-screenshot-snapshot-2.0.0"


class WasExpected(StrEnum):
    YES = "yes"
    NO = "no"
    UNSURE = "unsure"


class ScreenshotAnalysisStatus(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class ScreenshotEvidenceCategory(StrEnum):
    VISIBLE_TEXT = "visible_text"
    REQUESTED_ACTION = "requested_action"
    SOCIAL_ENGINEERING = "social_engineering"
    QR_CONTENT = "qr_content"
    URL_FINDING = "url_finding"


class ScreenshotEvidenceSource(StrEnum):
    SCREENSHOT_OCR = "screenshot_ocr"
    SCREENSHOT_QR = "screenshot_qr"
    URL_SUB_ANALYSIS = "url_sub_analysis"


class ScreenshotStageName(StrEnum):
    IMAGE_VALIDATION = "image_validation"
    QR_EXTRACTION = "qr_extraction"
    OCR = "ocr"
    VISIBLE_TEXT = "visible_text"
    URL_ANALYSIS = "url_analysis"
    AGGREGATION = "aggregation"


class ScreenshotStageStatus(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    UNAVAILABLE = "unavailable"
    NOT_APPLICABLE = "not_applicable"


class ScreenshotStageOutcome(StrictModel):
    stage: ScreenshotStageName
    status: ScreenshotStageStatus
    summary: Annotated[str, StringConstraints(min_length=1, max_length=280)]


class ScreenshotEvidence(StrictModel):
    evidence_id: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]+$")]
    category: ScreenshotEvidenceCategory
    title: Annotated[str, StringConstraints(min_length=1, max_length=200)]
    explanation: Annotated[str, StringConstraints(min_length=1, max_length=600)]
    observed_value: Annotated[str | None, StringConstraints(max_length=200)] = None
    importance: EvidenceImportance
    source: ScreenshotEvidenceSource
    reliability: Literal["low", "moderate", "high"]
    user_provided: Literal[False] = False
    educational_concept: EducationalConcept


class ScreenshotQrFinding(StrictModel):
    content_type: QrContentType
    payload_length: int = Field(ge=1, le=4_096)
    scheme_assumed: bool = False
    url_analysis_index: int | None = Field(default=None, ge=0, le=9)

    @model_validator(mode="after")
    def validate_url_index(self) -> Self:
        if (self.content_type is QrContentType.URL) != (
            self.url_analysis_index is not None
        ):
            raise ValueError("QR URL findings require exactly one URL analysis index")
        return self


class ScreenshotOcrSummary(StrictModel):
    usable_word_count: int = Field(ge=0, le=2_000)
    retained_characters: int = Field(ge=0, le=20_000)
    reliability: Literal["none", "moderate", "high"]
    semantic_language: Literal["english", "unsupported_or_uncertain"]
    truncated: bool


class ScreenshotAnalysisResult(StrictModel):
    schema_version: Literal["screenshot-analysis-2.0.0"] = "screenshot-analysis-2.0.0"
    analysis_id: UUID
    input_type: Literal["screenshot"] = "screenshot"
    status: ScreenshotAnalysisStatus
    stage: Literal["result"] = "result"
    preliminary: Literal[False] = False
    risk: RiskAssessment | None
    confidence: ConfidenceAssessment | None
    suspicious_evidence: list[ScreenshotEvidence]
    protective_evidence: list[ScreenshotEvidence]
    unavailable_checks: list[UnavailableCheck]
    uncertainty: Uncertainty
    recommended_action: RecommendedAction
    user_context_summary: UserContextSummary | None
    requested_actions: list[RequestedAction]
    stage_outcomes: list[ScreenshotStageOutcome] = Field(min_length=1, max_length=6)
    qr_findings: list[ScreenshotQrFinding] = Field(max_length=4)
    url_analyses: list[AnalysisResult] = Field(max_length=10)
    ocr: ScreenshotOcrSummary | None
    model_version: Literal["development-screenshot-decision-table-2.0.0"] = (
        "development-screenshot-decision-table-2.0.0"
    )
    feature_schema_version: Literal["screenshot-features-2.0.0"] = (
        "screenshot-features-2.0.0"
    )
    policy_version: Literal["composition-policy-2.2.0"] = "composition-policy-2.2.0"
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="after")
    def validate_result(self) -> Self:
        if self.status is ScreenshotAnalysisStatus.INSUFFICIENT_EVIDENCE:
            if self.risk is not None or self.confidence is not None:
                raise ValueError(
                    "insufficient evidence cannot include risk or confidence"
                )
        elif self.risk is None or self.confidence is None:
            raise ValueError("complete and partial screenshot results require scores")
        evidence_ids = [
            item.evidence_id
            for item in self.suspicious_evidence + self.protective_evidence
        ]
        if len(evidence_ids) != len(set(evidence_ids)):
            raise ValueError("screenshot evidence IDs must be unique")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at cannot precede created_at")
        return self
