"""Transactional ownership workflows over minimized analysis snapshots."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.audit import SecurityAuditService
from security_analyzer_v1.accounts.security import TokenSecurity
from security_analyzer_v1.analysis.screenshot.schemas import ScreenshotAnalysisResult
from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotSnapshot,
    minimize_screenshot_result,
)
from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    minimize_analysis_result,
)
from security_analyzer_v1.ownership.schemas import (
    AnalysisSummary,
    KnowledgeAttemptSummary,
    ProgressResponse,
    TopicProgressSummary,
    TransferResponse,
)
from security_analyzer_v1.persistence.models import (
    AnalysisRecord,
    KnowledgeCheckAttemptRecord,
    SessionRecord,
    TransferOperationRecord,
)
from security_analyzer_v1.persistence.repositories import (
    AnalysisRepository,
    ProgressRepository,
    TransferOperationRepository,
)
from security_analyzer_v1.schemas import (
    AnalysisResult,
    AnalysisStatus,
    ConfidenceLevel,
    InputType,
    MessageAnalysisResult,
    QrAnalysisResponse,
    RiskLevel,
)

_V1_TRANSFER_INPUT_TYPES = frozenset(item.value for item in InputType)


class OwnershipNotFound(RuntimeError):
    pass


class TransferPayloadMismatch(RuntimeError):
    pass


class OwnershipService:
    def __init__(
        self,
        *,
        security: TokenSecurity,
        audit: SecurityAuditService,
        temporary_ttl_seconds: int,
        idempotency_ttl_seconds: int,
    ) -> None:
        self._security = security
        self._audit = audit
        self._temporary_ttl_seconds = temporary_ttl_seconds
        self._idempotency_ttl_seconds = idempotency_ttl_seconds

    def retain(
        self,
        database_session: Session,
        *,
        owner: SessionRecord,
        result: AnalysisResult | QrAnalysisResponse | MessageAnalysisResult,
        now: datetime | None = None,
    ) -> AnalysisRecord:
        current = now or datetime.now(UTC)
        return AnalysisRepository(database_session).add_temporary(
            minimize_analysis_result(result),
            owner=owner,
            expires_at=current + timedelta(seconds=self._temporary_ttl_seconds),
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    def owned_snapshot(
        self,
        database_session: Session,
        *,
        owner: SessionRecord,
        analysis_id: UUID,
    ) -> TrustedAnalysisSnapshot:
        record = AnalysisRepository(database_session).available_to_session(
            analysis_id,
            owner,
        )
        if record is None:
            raise OwnershipNotFound
        return TrustedAnalysisSnapshot.model_validate(record.snapshot)

    def retain_screenshot(
        self,
        database_session: Session,
        *,
        owner: SessionRecord,
        result: ScreenshotAnalysisResult,
        now: datetime | None = None,
    ) -> AnalysisRecord:
        current = now or datetime.now(UTC)
        return AnalysisRepository(database_session).add_temporary_screenshot(
            minimize_screenshot_result(result),
            owner=owner,
            expires_at=current + timedelta(seconds=self._temporary_ttl_seconds),
            created_at=result.created_at,
            updated_at=result.updated_at,
        )

    def owned_screenshot_snapshot(
        self,
        database_session: Session,
        *,
        owner: SessionRecord,
        analysis_id: UUID,
    ) -> TrustedScreenshotSnapshot:
        record = AnalysisRepository(database_session).available_to_session(
            analysis_id,
            owner,
        )
        if record is None or record.snapshot_version != (
            "trusted-screenshot-snapshot-2.0.0"
        ):
            raise OwnershipNotFound
        return TrustedScreenshotSnapshot.model_validate(record.snapshot)

    def save(
        self,
        database_session: Session,
        *,
        owner: SessionRecord,
        analysis_id: UUID,
        now: datetime | None = None,
    ) -> AnalysisRecord:
        if owner.user_id is None:
            raise OwnershipNotFound
        repository = AnalysisRepository(database_session)
        if not repository.save_from_authenticated_session(
            analysis_id,
            owner_session_id=owner.id,
            user_id=owner.user_id,
            now=now,
        ):
            raise OwnershipNotFound
        record = repository.saved_owned_by(analysis_id, owner.user_id)
        if record is None:  # pragma: no cover - same transaction invariant
            raise OwnershipNotFound
        return record

    def transfer_preview(
        self,
        database_session: Session,
        *,
        anonymous_owner: SessionRecord,
    ) -> list[AnalysisRecord]:
        records = AnalysisRepository(database_session).temporary_for_anonymous_session(
            anonymous_owner.id
        )
        return [
            record
            for record in records
            if record.input_type in _V1_TRANSFER_INPUT_TYPES
        ]

    def transfer(
        self,
        database_session: Session,
        *,
        authenticated_owner: SessionRecord,
        anonymous_owner: SessionRecord,
        analysis_ids: list[UUID],
        idempotency_key: str,
        now: datetime | None = None,
    ) -> TransferResponse:
        current = now or datetime.now(UTC)
        if authenticated_owner.user_id is None:
            raise OwnershipNotFound
        user_id = authenticated_owner.user_id
        idempotency_digest = self._security.pseudonym(
            "transfer_idempotency",
            idempotency_key,
        )
        normalized_ids = sorted(str(item) for item in analysis_ids)
        payload_digest = hashlib.sha256(
            json.dumps(normalized_ids, separators=(",", ":")).encode("ascii")
        ).digest()
        operations = TransferOperationRepository(database_session)
        operation = "anonymous_analysis_transfer"
        operations.serialize_scope(
            user_id=user_id,
            operation=operation,
            idempotency_digest=idempotency_digest,
        )
        prior = operations.scoped(
            user_id=user_id,
            operation=operation,
            idempotency_digest=idempotency_digest,
        )
        if prior is not None:
            if prior.expires_at > current:
                if prior.payload_digest != payload_digest:
                    raise TransferPayloadMismatch
                return TransferResponse.model_validate(prior.response_payload)
            operations.remove(prior)

        transferred = AnalysisRepository(
            database_session
        ).transfer_from_anonymous_session(
            analysis_ids,
            anonymous_session_id=anonymous_owner.id,
            user_id=user_id,
            now=current,
            allowed_input_types=_V1_TRANSFER_INPUT_TYPES,
        )
        if set(transferred) != set(analysis_ids):
            self._audit.record(
                database_session,
                category="transfer_failure",
                outcome="ownership_failure",
                subject=str(user_id),
                now=current,
            )
            raise OwnershipNotFound
        response = TransferResponse(transferred_analysis_ids=transferred)
        operations.add(
            TransferOperationRecord(
                user_id=user_id,
                operation=operation,
                idempotency_digest=idempotency_digest,
                payload_digest=payload_digest,
                response_payload=response.model_dump(mode="json"),
                expires_at=current + timedelta(seconds=self._idempotency_ttl_seconds),
            )
        )
        self._audit.record(
            database_session,
            category="transfer_completion",
            outcome="success",
            subject=str(user_id),
            now=current,
        )
        return response

    @staticmethod
    def record_attempt(
        database_session: Session,
        *,
        owner: SessionRecord,
        analysis_id: UUID,
        check_id: str,
        concept: str,
        selected_answer_id: str,
        correct: bool,
        now: datetime | None = None,
    ) -> None:
        if owner.user_id is None:
            return
        ProgressRepository(database_session).add_attempt(
            KnowledgeCheckAttemptRecord(
                user_id=owner.user_id,
                analysis_id=analysis_id,
                check_id=check_id,
                concept=concept,
                selected_answer_id=selected_answer_id,
                correct=correct,
                created_at=now or datetime.now(UTC),
            )
        )

    @staticmethod
    def progress(database_session: Session, *, user_id: UUID) -> ProgressResponse:
        repository = ProgressRepository(database_session)
        topics = repository.topics_for_user(user_id)
        attempts = repository.attempts_for_user(user_id)
        return ProgressResponse(
            total_attempts=sum(item.attempts for item in topics),
            correct_attempts=sum(item.correct_attempts for item in topics),
            topics_started=len(topics),
            topics=[
                TopicProgressSummary(
                    concept_id=item.concept,
                    attempts=item.attempts,
                    correct_attempts=item.correct_attempts,
                    last_attempt_at=item.last_attempt_at,
                )
                for item in topics
            ],
            recent_attempts=[
                KnowledgeAttemptSummary(
                    attempt_id=item.id,
                    analysis_id=item.analysis_id,
                    check_id=item.check_id,
                    concept_id=item.concept,
                    selected_answer_id=item.selected_answer_id,
                    correct=item.correct,
                    created_at=item.created_at,
                )
                for item in attempts
            ],
        )


def summarize(record: AnalysisRecord) -> AnalysisSummary:
    return AnalysisSummary(
        analysis_id=record.id,
        input_type=InputType(record.input_type),
        status=AnalysisStatus(record.status),
        risk=RiskLevel(record.risk_level) if record.risk_level is not None else None,
        confidence=(
            ConfidenceLevel(record.confidence_level)
            if record.confidence_level is not None
            else None
        ),
        created_at=record.created_at,
        saved_at=record.saved_at,
    )
