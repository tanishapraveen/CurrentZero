"""Versioned contracts for saved history, transfer, and learning progress."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, StringConstraints, field_validator

from security_analyzer_v1.education.references import TrustedAnalysisSnapshot
from security_analyzer_v1.schemas import (
    AnalysisStatus,
    ConfidenceLevel,
    InputType,
    RiskLevel,
    StrictModel,
)

OWNERSHIP_SCHEMA_VERSION = "1.0.0"
IdempotencyKey = Annotated[
    str,
    StringConstraints(
        strip_whitespace=False,
        min_length=32,
        max_length=128,
        pattern=r"^[A-Za-z0-9_-]+$",
    ),
]


class AnalysisSummary(StrictModel):
    analysis_id: UUID
    input_type: InputType
    status: AnalysisStatus
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    created_at: datetime
    saved_at: datetime | None


class SaveAnalysisResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    analysis: AnalysisSummary


class HistoryResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    analyses: list[AnalysisSummary] = Field(max_length=50)


class SavedAnalysisResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    analysis: TrustedAnalysisSnapshot
    saved_at: datetime


class TransferPreviewResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    candidates: list[AnalysisSummary] = Field(max_length=100)
    selected_analysis_ids: list[UUID] = Field(default_factory=list, max_length=0)


class TransferRequest(StrictModel):
    analysis_ids: list[UUID] = Field(min_length=1, max_length=100)

    @field_validator("analysis_ids")
    @classmethod
    def reject_duplicates(cls, value: list[UUID]) -> list[UUID]:
        if len(value) != len(set(value)):
            raise ValueError("analysis IDs must be unique")
        return value


class TransferResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    transferred_analysis_ids: list[UUID] = Field(max_length=100)


class KnowledgeAttemptSummary(StrictModel):
    attempt_id: UUID
    analysis_id: UUID | None
    check_id: str
    concept_id: str
    selected_answer_id: str
    correct: bool
    created_at: datetime


class TopicProgressSummary(StrictModel):
    concept_id: str
    attempts: int
    correct_attempts: int
    last_attempt_at: datetime


class ProgressResponse(StrictModel):
    schema_version: Literal["1.0.0"] = "1.0.0"
    total_attempts: int
    correct_attempts: int
    topics_started: int
    topics: list[TopicProgressSummary]
    recent_attempts: list[KnowledgeAttemptSummary] = Field(max_length=100)


class IdempotencyHeader(StrictModel):
    value: IdempotencyKey
