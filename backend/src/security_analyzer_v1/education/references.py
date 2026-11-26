"""Bounded, session-owned storage for minimized trusted analysis snapshots."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import ConfigDict, StringConstraints, model_validator

from security_analyzer_v1.schemas import (
    AnalysisResult,
    AnalysisStatus,
    ConfidenceLevel,
    EducationalConcept,
    Evidence,
    EvidenceCategory,
    EvidenceImportance,
    EvidenceSource,
    InputType,
    MessageAnalysisResult,
    QrAnalysisResponse,
    QrContentType,
    RecommendedAction,
    RequestedActionType,
    RiskLevel,
    StrictModel,
    UnavailableCheck,
    Uncertainty,
)

TEMPORARY_SESSION_HEADER = "X-QuishGuard-Temporary-Session"
SESSION_IDENTIFIER_BYTES = 32
SESSION_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z0-9_-]{43}$")
TRUSTED_SNAPSHOT_VERSION = "trusted-analysis-snapshot-1.0.0"

SafeIdentifier = Annotated[
    str, StringConstraints(pattern=r"^[a-z0-9_]+$", max_length=64)
]
SafeText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2_000)
]


class FrozenStrictModel(StrictModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class TrustedEvidence(FrozenStrictModel):
    evidence_id: SafeIdentifier
    category: EvidenceCategory
    title: SafeText
    explanation: SafeText
    importance: EvidenceImportance
    source: EvidenceSource
    reliability: ConfidenceLevel
    user_provided: bool
    educational_concept: EducationalConcept


class TrustedRequestedAction(FrozenStrictModel):
    action_id: SafeIdentifier
    action_type: RequestedActionType
    summary: SafeText
    supporting_evidence_ids: tuple[SafeIdentifier, ...]


class TrustedAnalysisSnapshot(FrozenStrictModel):
    snapshot_version: Literal["trusted-analysis-snapshot-1.0.0"] = (
        "trusted-analysis-snapshot-1.0.0"
    )
    analysis_id: UUID
    input_type: InputType
    status: AnalysisStatus
    preliminary: bool
    risk: RiskLevel | None
    confidence: ConfidenceLevel | None
    suspicious_evidence: tuple[TrustedEvidence, ...]
    protective_evidence: tuple[TrustedEvidence, ...]
    informational_evidence: tuple[TrustedEvidence, ...] = ()
    unavailable_checks: tuple[UnavailableCheck, ...]
    uncertainty: Uncertainty
    recommended_action: RecommendedAction
    user_context_provided: bool
    requested_actions: tuple[TrustedRequestedAction, ...] = ()
    qr_content_type: QrContentType | None = None
    qr_scheme_assumed: bool = False
    model_version: SafeText | None = None
    feature_schema_version: SafeText | None = None
    decoder_version: SafeText | None = None
    policy_version: SafeText

    @model_validator(mode="after")
    def validate_snapshot(self) -> Self:
        if self.qr_scheme_assumed and self.qr_content_type is not QrContentType.URL:
            raise ValueError("assumed QR schemes require URL content")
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


def _minimize_evidence(
    result: AnalysisResult,
) -> tuple[tuple[TrustedEvidence, ...], tuple[TrustedEvidence, ...]]:
    def minimize(items: list[Evidence]) -> tuple[TrustedEvidence, ...]:
        return tuple(
            TrustedEvidence(
                evidence_id=item.evidence_id,
                category=item.category,
                title=item.title,
                explanation=item.explanation,
                importance=item.importance,
                source=item.source,
                reliability=item.reliability,
                user_provided=item.user_provided,
                educational_concept=item.educational_concept,
            )
            for item in items
        )

    return minimize(result.suspicious_evidence), minimize(result.protective_evidence)


def minimize_analysis_result(
    result: AnalysisResult | QrAnalysisResponse | MessageAnalysisResult,
) -> TrustedAnalysisSnapshot:
    """Copy only allowlisted, non-raw fields into an immutable snapshot."""

    if isinstance(result, QrAnalysisResponse):
        base = result.url_analysis
        suspicious, protective = (
            _minimize_evidence(base) if base is not None else ((), ())
        )
        return TrustedAnalysisSnapshot(
            analysis_id=result.analysis_id,
            input_type=InputType.QR,
            status=result.status,
            preliminary=result.preliminary,
            risk=base.risk.level
            if base is not None and base.risk is not None
            else None,
            confidence=(
                base.confidence.level
                if base is not None and base.confidence is not None
                else None
            ),
            suspicious_evidence=suspicious,
            protective_evidence=protective,
            informational_evidence=(
                TrustedEvidence(
                    evidence_id="qr_content_classified",
                    category=EvidenceCategory.QR_CONTENT,
                    title="QR content was classified",
                    explanation=(
                        "One QR code was decoded and its content type was "
                        "classified without returning the private payload."
                    ),
                    importance=EvidenceImportance.INFORMATIONAL,
                    source=EvidenceSource.QR_ANALYSIS,
                    reliability=ConfidenceLevel.HIGH,
                    user_provided=False,
                    educational_concept=EducationalConcept.QR_CODE_RISKS,
                ),
            ),
            unavailable_checks=tuple(result.unavailable_checks),
            uncertainty=result.uncertainty,
            recommended_action=result.recommended_action,
            user_context_provided=result.user_context_summary is not None,
            qr_content_type=result.content.content_type,
            qr_scheme_assumed=result.content.scheme_assumed,
            model_version=base.model_version if base is not None else None,
            feature_schema_version=(
                base.feature_schema_version if base is not None else None
            ),
            decoder_version=result.decoder_version,
            policy_version=result.policy_version,
        )

    suspicious, protective = _minimize_evidence(result)
    requested_actions: tuple[TrustedRequestedAction, ...] = ()
    if isinstance(result, MessageAnalysisResult):
        requested_actions = tuple(
            TrustedRequestedAction(
                action_id=action.action_id,
                action_type=action.action_type,
                summary=action.summary,
                supporting_evidence_ids=tuple(action.supporting_evidence_ids),
            )
            for action in result.requested_actions
        )
    return TrustedAnalysisSnapshot(
        analysis_id=result.analysis_id,
        input_type=result.input_type,
        status=result.status,
        preliminary=result.preliminary,
        risk=result.risk.level if result.risk is not None else None,
        confidence=(result.confidence.level if result.confidence is not None else None),
        suspicious_evidence=suspicious,
        protective_evidence=protective,
        unavailable_checks=tuple(result.unavailable_checks),
        uncertainty=result.uncertainty,
        recommended_action=result.recommended_action,
        user_context_provided=result.user_context_summary is not None,
        requested_actions=requested_actions,
        model_version=result.model_version,
        feature_schema_version=result.feature_schema_version,
        policy_version=result.policy_version,
    )


class ReferenceStoreError(RuntimeError):
    """Base class for safe reference-store failures."""


class InvalidTemporarySessionError(ReferenceStoreError):
    """The supplied temporary session identifier is not server-shaped."""


class OversizedAnalysisSnapshotError(ReferenceStoreError):
    """The minimized snapshot exceeds the configured storage boundary."""


class DuplicateAnalysisReferenceError(ReferenceStoreError):
    """An active analysis reference cannot be replaced or reassigned."""


@dataclass(frozen=True, slots=True)
class _StoredReference:
    owner_digest: bytes
    serialized_snapshot: bytes
    expires_at: float


class AnalysisReferenceStore:
    """A deterministic FIFO store with fixed expiry and digest-bound ownership."""

    def __init__(
        self,
        *,
        ttl_seconds: int = 1_800,
        capacity: int = 1_000,
        max_snapshot_bytes: int = 262_144,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if ttl_seconds <= 0 or capacity <= 0 or max_snapshot_bytes <= 0:
            raise ValueError("reference-store limits must be positive")
        self._ttl_seconds = ttl_seconds
        self._capacity = capacity
        self._max_snapshot_bytes = max_snapshot_bytes
        self._clock = clock
        self._entries: OrderedDict[UUID, _StoredReference] = OrderedDict()
        self._lock = threading.RLock()

    @staticmethod
    def new_session_identifier() -> str:
        identifier = secrets.token_urlsafe(SESSION_IDENTIFIER_BYTES)
        if not SESSION_IDENTIFIER_PATTERN.fullmatch(identifier):  # pragma: no cover
            raise RuntimeError("secure token generator returned an unexpected shape")
        return identifier

    @staticmethod
    def is_valid_session_identifier(identifier: str | None) -> bool:
        return bool(identifier and SESSION_IDENTIFIER_PATTERN.fullmatch(identifier))

    @staticmethod
    def _owner_digest(identifier: str) -> bytes:
        return hashlib.sha256(identifier.encode("ascii")).digest()

    def resolve_session(self, candidate: str | None) -> str:
        """Reuse only a currently recognized token; otherwise issue a new one."""

        with self._lock:
            self._cleanup_locked(self._clock())
            if candidate is not None and SESSION_IDENTIFIER_PATTERN.fullmatch(
                candidate
            ):
                candidate_digest = self._owner_digest(candidate)
                if any(
                    hmac.compare_digest(entry.owner_digest, candidate_digest)
                    for entry in self._entries.values()
                ):
                    return candidate
            return self.new_session_identifier()

    def put(self, session_identifier: str, snapshot: TrustedAnalysisSnapshot) -> None:
        if not SESSION_IDENTIFIER_PATTERN.fullmatch(session_identifier):
            raise InvalidTemporarySessionError("invalid temporary session")
        serialized = snapshot.model_dump_json().encode("utf-8")
        if len(serialized) > self._max_snapshot_bytes:
            raise OversizedAnalysisSnapshotError("minimized snapshot is too large")

        with self._lock:
            now = self._clock()
            self._cleanup_locked(now)
            if snapshot.analysis_id in self._entries:
                raise DuplicateAnalysisReferenceError(
                    "active analysis reference already exists"
                )
            while len(self._entries) >= self._capacity:
                self._entries.popitem(last=False)
            self._entries[snapshot.analysis_id] = _StoredReference(
                owner_digest=self._owner_digest(session_identifier),
                serialized_snapshot=serialized,
                expires_at=now + self._ttl_seconds,
            )

    def get(
        self, session_identifier: str | None, analysis_id: UUID
    ) -> TrustedAnalysisSnapshot | None:
        if session_identifier is None or not SESSION_IDENTIFIER_PATTERN.fullmatch(
            session_identifier
        ):
            return None
        with self._lock:
            self._cleanup_locked(self._clock())
            entry = self._entries.get(analysis_id)
            if entry is None or not hmac.compare_digest(
                entry.owner_digest, self._owner_digest(session_identifier)
            ):
                return None
            return TrustedAnalysisSnapshot.model_validate_json(
                entry.serialized_snapshot
            )

    def cleanup(self) -> int:
        with self._lock:
            return self._cleanup_locked(self._clock())

    def _cleanup_locked(self, now: float) -> int:
        expired = [
            analysis_id
            for analysis_id, entry in self._entries.items()
            if entry.expires_at <= now
        ]
        for analysis_id in expired:
            del self._entries[analysis_id]
        return len(expired)

    def __len__(self) -> int:
        with self._lock:
            self._cleanup_locked(self._clock())
            return len(self._entries)
