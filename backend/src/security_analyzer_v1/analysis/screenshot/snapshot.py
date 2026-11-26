"""Allowlisted request-independent screenshot snapshot and temporary store."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import ConfigDict, Field, StringConstraints, model_validator

from security_analyzer_v1.analysis.screenshot.limits import (
    MAX_TRUSTED_SNAPSHOT_BYTES,
)
from security_analyzer_v1.analysis.screenshot.schemas import (
    ScreenshotAnalysisResult,
    ScreenshotAnalysisStatus,
    ScreenshotEvidence,
    ScreenshotEvidenceCategory,
    ScreenshotEvidenceSource,
)
from security_analyzer_v1.education.references import (
    SESSION_IDENTIFIER_BYTES,
    SESSION_IDENTIFIER_PATTERN,
    TrustedRequestedAction,
)
from security_analyzer_v1.schemas import (
    ConfidenceLevel,
    EducationalConcept,
    EvidenceImportance,
    QrContentType,
    RecommendedAction,
    RiskLevel,
    StrictModel,
    UnavailableCheck,
    Uncertainty,
)

SafeIdentifier = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9_]+$", max_length=64)
]
SafeText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2_000)
]


class FrozenScreenshotModel(StrictModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class TrustedScreenshotEvidence(FrozenScreenshotModel):
    evidence_id: SafeIdentifier
    category: ScreenshotEvidenceCategory
    title: SafeText
    explanation: SafeText
    importance: EvidenceImportance
    source: ScreenshotEvidenceSource
    reliability: ConfidenceLevel
    user_provided: Literal[False] = False
    educational_concept: EducationalConcept


class TrustedScreenshotQrSummary(FrozenScreenshotModel):
    content_type: QrContentType
    scheme_assumed: bool


class TrustedScreenshotSnapshot(FrozenScreenshotModel):
    snapshot_version: Literal["trusted-screenshot-snapshot-2.0.0"] = (
        "trusted-screenshot-snapshot-2.0.0"
    )
    analysis_id: UUID
    input_type: Literal["screenshot"] = "screenshot"
    status: ScreenshotAnalysisStatus
    preliminary: Literal[False] = False
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    suspicious_evidence: tuple[TrustedScreenshotEvidence, ...]
    protective_evidence: tuple[TrustedScreenshotEvidence, ...]
    informational_evidence: tuple[TrustedScreenshotEvidence, ...] = ()
    unavailable_checks: tuple[UnavailableCheck, ...]
    uncertainty: Uncertainty
    recommended_action: RecommendedAction
    user_context_provided: bool
    requested_actions: tuple[TrustedRequestedAction, ...] = ()
    qr_summaries: tuple[TrustedScreenshotQrSummary, ...] = Field(max_length=4)
    model_version: SafeText
    feature_schema_version: SafeText
    decoder_version: SafeText | None = "tesseract-5.5.3-pgm1"
    policy_version: SafeText

    @model_validator(mode="after")
    def validate_snapshot(self) -> Self:
        evidence_ids = {
            item.evidence_id
            for item in (
                self.suspicious_evidence
                + self.protective_evidence
                + self.informational_evidence
            )
        }
        if any(
            not set(action.supporting_evidence_ids).issubset(evidence_ids)
            for action in self.requested_actions
        ):
            raise ValueError("requested actions must cite minimized evidence")
        return self


def minimize_screenshot_result(
    result: ScreenshotAnalysisResult,
) -> TrustedScreenshotSnapshot:
    """Discard OCR text, pixels, geometry, URL values, and QR payloads."""

    def minimize(
        items: list[ScreenshotEvidence],
    ) -> tuple[TrustedScreenshotEvidence, ...]:
        return tuple(
            TrustedScreenshotEvidence(
                evidence_id=item.evidence_id,
                category=item.category,
                title=item.title,
                explanation=item.explanation,
                importance=item.importance,
                source=item.source,
                reliability=ConfidenceLevel(item.reliability),
                educational_concept=item.educational_concept,
            )
            for item in items
        )

    snapshot = TrustedScreenshotSnapshot(
        analysis_id=result.analysis_id,
        status=result.status,
        risk=result.risk.level if result.risk is not None else None,
        confidence=(result.confidence.level if result.confidence is not None else None),
        suspicious_evidence=minimize(result.suspicious_evidence),
        protective_evidence=minimize(result.protective_evidence),
        unavailable_checks=tuple(result.unavailable_checks),
        uncertainty=result.uncertainty,
        recommended_action=result.recommended_action,
        user_context_provided=result.user_context_summary is not None,
        requested_actions=tuple(
            TrustedRequestedAction(
                action_id=action.action_id,
                action_type=action.action_type,
                summary=action.summary,
                supporting_evidence_ids=tuple(action.supporting_evidence_ids),
            )
            for action in result.requested_actions
        ),
        qr_summaries=tuple(
            TrustedScreenshotQrSummary(
                content_type=item.content_type,
                scheme_assumed=item.scheme_assumed,
            )
            for item in result.qr_findings
        ),
        model_version=result.model_version,
        feature_schema_version=result.feature_schema_version,
        policy_version=result.policy_version,
    )
    if len(snapshot.model_dump_json().encode("utf-8")) > MAX_TRUSTED_SNAPSHOT_BYTES:
        raise ValueError("The trusted screenshot snapshot exceeds its boundary.")
    return snapshot


@dataclass(frozen=True, slots=True)
class _StoredScreenshot:
    owner_digest: bytes
    serialized: bytes
    expires_at: float


class ScreenshotReferenceStore:
    def __init__(
        self,
        *,
        ttl_seconds: int = 1_800,
        capacity: int = 1_000,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._ttl = ttl_seconds
        self._capacity = capacity
        self._clock = clock
        self._entries: OrderedDict[UUID, _StoredScreenshot] = OrderedDict()
        self._lock = threading.RLock()

    def resolve_session(self, candidate: str | None) -> str:
        if candidate and SESSION_IDENTIFIER_PATTERN.fullmatch(candidate):
            return candidate
        return secrets.token_urlsafe(SESSION_IDENTIFIER_BYTES)

    def put(self, owner: str, snapshot: TrustedScreenshotSnapshot) -> None:
        if not SESSION_IDENTIFIER_PATTERN.fullmatch(owner):
            raise ValueError("invalid temporary session")
        serialized = snapshot.model_dump_json().encode("utf-8")
        if len(serialized) > MAX_TRUSTED_SNAPSHOT_BYTES:
            raise ValueError("snapshot exceeds its boundary")
        with self._lock:
            now = self._clock()
            self._cleanup(now)
            if snapshot.analysis_id in self._entries:
                raise ValueError("analysis reference already exists")
            while len(self._entries) >= self._capacity:
                self._entries.popitem(last=False)
            self._entries[snapshot.analysis_id] = _StoredScreenshot(
                owner_digest=hashlib.sha256(owner.encode("ascii")).digest(),
                serialized=serialized,
                expires_at=now + self._ttl,
            )

    def get(
        self, owner: str | None, analysis_id: UUID
    ) -> TrustedScreenshotSnapshot | None:
        if owner is None or not SESSION_IDENTIFIER_PATTERN.fullmatch(owner):
            return None
        with self._lock:
            self._cleanup(self._clock())
            entry = self._entries.get(analysis_id)
            digest = hashlib.sha256(owner.encode("ascii")).digest()
            if entry is None or not hmac.compare_digest(entry.owner_digest, digest):
                return None
            return TrustedScreenshotSnapshot.model_validate_json(entry.serialized)

    def _cleanup(self, now: float) -> None:
        for analysis_id in [
            key for key, value in self._entries.items() if value.expires_at <= now
        ]:
            del self._entries[analysis_id]
