"""Additive V2 save/history contracts including minimized screenshots."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, StringConstraints

from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.references import TrustedAnalysisSnapshot
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel, StrictModel


class V2AnalysisSummary(StrictModel):
    analysis_id: UUID
    input_type: Annotated[str, StringConstraints(pattern=r"^[a-z_]+$", max_length=16)]
    status: Annotated[str, StringConstraints(pattern=r"^[a-z_]+$", max_length=32)]
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    created_at: datetime
    saved_at: datetime | None


class V2SaveAnalysisResponse(StrictModel):
    schema_version: Literal["history-2.0.0"] = "history-2.0.0"
    analysis: V2AnalysisSummary


class V2HistoryResponse(StrictModel):
    schema_version: Literal["history-2.0.0"] = "history-2.0.0"
    analyses: list[V2AnalysisSummary] = Field(max_length=50)


class V2SavedAnalysisResponse(StrictModel):
    schema_version: Literal["history-2.0.0"] = "history-2.0.0"
    analysis: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot
    saved_at: datetime
