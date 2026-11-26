"""Thin transaction-scoped repositories for account and ownership data."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import CursorResult
from sqlalchemy.orm import Session

from security_analyzer_v1.analysis.screenshot.snapshot import TrustedScreenshotSnapshot
from security_analyzer_v1.education.references import TrustedAnalysisSnapshot
from security_analyzer_v1.persistence.models import (
    AccountTokenRecord,
    AnalysisRecord,
    KnowledgeCheckAttemptRecord,
    LearningActivityProgressRecord,
    LearningConceptEvidenceRecord,
    RateLimitWindowRecord,
    SecurityAuditEventRecord,
    SessionRecord,
    TopicProgressRecord,
    TransferOperationRecord,
    UserRecord,
)


class UserRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, user: UserRecord) -> None:
        self._session.add(user)

    def by_id(self, user_id: UUID) -> UserRecord | None:
        return self._session.get(UserRecord, user_id)

    def by_normalized_email(self, email: str) -> UserRecord | None:
        return self._session.scalar(
            select(UserRecord).where(UserRecord.email_normalized == email)
        )

    def delete_by_id(self, user_id: UUID) -> bool:
        result = cast(
            CursorResult[Any],
            self._session.execute(
                delete(UserRecord)
                .where(UserRecord.id == user_id)
                .execution_options(synchronize_session=False)
            ),
        )
        return result.rowcount == 1


class SessionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, record: SessionRecord) -> None:
        self._session.add(record)

    def active_by_digest(
        self,
        digest: bytes,
        *,
        transport: str,
        now: datetime | None = None,
    ) -> SessionRecord | None:
        current = now or datetime.now(UTC)
        return self._session.scalar(
            select(SessionRecord).where(
                SessionRecord.credential_digest == digest,
                SessionRecord.transport == transport,
                SessionRecord.revoked_at.is_(None),
                SessionRecord.expires_at > current,
            )
        )

    def revoke(self, record: SessionRecord, *, now: datetime | None = None) -> None:
        record.revoked_at = now or datetime.now(UTC)

    def revoke_user_sessions(
        self,
        user_id: UUID,
        *,
        now: datetime | None = None,
    ) -> int:
        current = now or datetime.now(UTC)
        result = cast(
            CursorResult[Any],
            self._session.execute(
                update(SessionRecord)
                .where(
                    SessionRecord.user_id == user_id,
                    SessionRecord.revoked_at.is_(None),
                )
                .values(revoked_at=current)
            ),
        )
        return result.rowcount


class AnalysisRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_temporary(
        self,
        snapshot: TrustedAnalysisSnapshot,
        *,
        owner: SessionRecord,
        expires_at: datetime,
        created_at: datetime,
        updated_at: datetime,
    ) -> AnalysisRecord:
        record = AnalysisRecord(
            id=snapshot.analysis_id,
            anonymous_session_id=(
                owner.id if owner.session_kind == "anonymous" else None
            ),
            authenticated_session_id=(
                owner.id if owner.session_kind == "authenticated" else None
            ),
            saved_user_id=None,
            input_type=snapshot.input_type.value,
            status=snapshot.status.value,
            risk_level=snapshot.risk.value if snapshot.risk is not None else None,
            confidence_level=(
                snapshot.confidence.value if snapshot.confidence is not None else None
            ),
            snapshot=snapshot.model_dump(mode="json"),
            snapshot_version=snapshot.snapshot_version,
            created_at=created_at,
            updated_at=updated_at,
            expires_at=expires_at,
            saved_at=None,
        )
        self._session.add(record)
        return record

    def add_temporary_screenshot(
        self,
        snapshot: TrustedScreenshotSnapshot,
        *,
        owner: SessionRecord,
        expires_at: datetime,
        created_at: datetime,
        updated_at: datetime,
    ) -> AnalysisRecord:
        record = AnalysisRecord(
            id=snapshot.analysis_id,
            anonymous_session_id=(
                owner.id if owner.session_kind == "anonymous" else None
            ),
            authenticated_session_id=(
                owner.id if owner.session_kind == "authenticated" else None
            ),
            saved_user_id=None,
            input_type="screenshot",
            status=snapshot.status.value,
            risk_level=snapshot.risk.value if snapshot.risk is not None else None,
            confidence_level=(
                snapshot.confidence.value if snapshot.confidence is not None else None
            ),
            snapshot=snapshot.model_dump(mode="json"),
            snapshot_version=snapshot.snapshot_version,
            created_at=created_at,
            updated_at=updated_at,
            expires_at=expires_at,
            saved_at=None,
        )
        self._session.add(record)
        return record

    def temporary_owned_by(
        self,
        analysis_id: UUID,
        owner: SessionRecord,
        *,
        now: datetime | None = None,
    ) -> AnalysisRecord | None:
        current = now or datetime.now(UTC)
        owner_column = (
            AnalysisRecord.anonymous_session_id
            if owner.session_kind == "anonymous"
            else AnalysisRecord.authenticated_session_id
        )
        return self._session.scalar(
            select(AnalysisRecord).where(
                AnalysisRecord.id == analysis_id,
                owner_column == owner.id,
                AnalysisRecord.expires_at > current,
            )
        )

    def available_to_session(
        self,
        analysis_id: UUID,
        owner: SessionRecord,
        *,
        now: datetime | None = None,
    ) -> AnalysisRecord | None:
        temporary = self.temporary_owned_by(analysis_id, owner, now=now)
        if temporary is not None:
            return temporary
        if owner.user_id is None:
            return None
        return self.saved_owned_by(analysis_id, owner.user_id)

    def temporary_for_anonymous_session(
        self,
        anonymous_session_id: UUID,
        *,
        now: datetime | None = None,
        limit: int = 100,
    ) -> list[AnalysisRecord]:
        current = now or datetime.now(UTC)
        return list(
            self._session.scalars(
                select(AnalysisRecord)
                .where(
                    AnalysisRecord.anonymous_session_id == anonymous_session_id,
                    AnalysisRecord.expires_at > current,
                )
                .order_by(AnalysisRecord.created_at.desc())
                .limit(limit)
            )
        )

    def save_from_authenticated_session(
        self,
        analysis_id: UUID,
        *,
        owner_session_id: UUID,
        user_id: UUID,
        now: datetime | None = None,
    ) -> bool:
        saved_at = now or datetime.now(UTC)
        result = cast(
            CursorResult[Any],
            self._session.execute(
                update(AnalysisRecord)
                .where(
                    AnalysisRecord.id == analysis_id,
                    AnalysisRecord.authenticated_session_id == owner_session_id,
                    AnalysisRecord.saved_user_id.is_(None),
                    AnalysisRecord.expires_at > saved_at,
                )
                .values(
                    authenticated_session_id=None,
                    saved_user_id=user_id,
                    expires_at=None,
                    saved_at=saved_at,
                    updated_at=saved_at,
                )
            ),
        )
        return result.rowcount == 1

    def transfer_from_anonymous_session(
        self,
        analysis_ids: list[UUID],
        *,
        anonymous_session_id: UUID,
        user_id: UUID,
        now: datetime | None = None,
        allowed_input_types: frozenset[str] | None = None,
    ) -> list[UUID]:
        if not analysis_ids:
            return []
        saved_at = now or datetime.now(UTC)
        conditions = [
            AnalysisRecord.id.in_(analysis_ids),
            AnalysisRecord.anonymous_session_id == anonymous_session_id,
            AnalysisRecord.expires_at > saved_at,
        ]
        if allowed_input_types is not None:
            conditions.append(AnalysisRecord.input_type.in_(allowed_input_types))
        rows = self._session.scalars(
            select(AnalysisRecord).where(*conditions).with_for_update()
        ).all()
        for record in rows:
            record.anonymous_session_id = None
            record.saved_user_id = user_id
            record.expires_at = None
            record.saved_at = saved_at
            record.updated_at = saved_at
        return [record.id for record in rows]

    def saved_for_user(self, user_id: UUID, *, limit: int = 50) -> list[AnalysisRecord]:
        return list(
            self._session.scalars(
                select(AnalysisRecord)
                .where(AnalysisRecord.saved_user_id == user_id)
                .order_by(AnalysisRecord.created_at.desc())
                .limit(limit)
            )
        )

    def saved_owned_by(self, analysis_id: UUID, user_id: UUID) -> AnalysisRecord | None:
        return self._session.scalar(
            select(AnalysisRecord).where(
                AnalysisRecord.id == analysis_id,
                AnalysisRecord.saved_user_id == user_id,
            )
        )


class ProgressRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add_attempt(self, record: KnowledgeCheckAttemptRecord) -> None:
        self._session.add(record)
        increment = 1 if record.correct else 0
        statement = insert(TopicProgressRecord).values(
            user_id=record.user_id,
            concept=record.concept,
            attempts=1,
            correct_attempts=increment,
            last_attempt_at=record.created_at,
        )
        self._session.execute(
            statement.on_conflict_do_update(
                index_elements=["user_id", "concept"],
                set_={
                    "attempts": TopicProgressRecord.attempts + 1,
                    "correct_attempts": (
                        TopicProgressRecord.correct_attempts + increment
                    ),
                    "last_attempt_at": record.created_at,
                },
            )
        )

    def attempts_for_user(
        self, user_id: UUID, *, limit: int = 100
    ) -> list[KnowledgeCheckAttemptRecord]:
        return list(
            self._session.scalars(
                select(KnowledgeCheckAttemptRecord)
                .where(KnowledgeCheckAttemptRecord.user_id == user_id)
                .order_by(KnowledgeCheckAttemptRecord.created_at.desc())
                .limit(limit)
            )
        )

    def topics_for_user(self, user_id: UUID) -> list[TopicProgressRecord]:
        return list(
            self._session.scalars(
                select(TopicProgressRecord)
                .where(TopicProgressRecord.user_id == user_id)
                .order_by(TopicProgressRecord.concept)
            )
        )


class LearningProgressRepository:
    """Serialized, best-result-only learning progress without attempt telemetry."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def serialize_activity(
        self, *, user_id: UUID, activity_id: str, content_version: str
    ) -> None:
        material = user_id.bytes + activity_id.encode() + content_version.encode()
        lock_key = int.from_bytes(
            hashlib.sha256(material).digest()[:8],
            byteorder="big",
            signed=True,
        )
        self._session.execute(select(func.pg_advisory_xact_lock(lock_key)))

    def activity(
        self, *, user_id: UUID, activity_id: str, content_version: str
    ) -> LearningActivityProgressRecord | None:
        return self._session.scalar(
            select(LearningActivityProgressRecord)
            .where(
                LearningActivityProgressRecord.user_id == user_id,
                LearningActivityProgressRecord.activity_id == activity_id,
                LearningActivityProgressRecord.content_version == content_version,
            )
            .with_for_update()
        )

    def evidence(
        self,
        *,
        user_id: UUID,
        activity_id: str,
        content_version: str,
        component_id: str,
        concept_id: str,
    ) -> LearningConceptEvidenceRecord | None:
        return self._session.scalar(
            select(LearningConceptEvidenceRecord)
            .where(
                LearningConceptEvidenceRecord.user_id == user_id,
                LearningConceptEvidenceRecord.activity_id == activity_id,
                LearningConceptEvidenceRecord.content_version == content_version,
                LearningConceptEvidenceRecord.component_id == component_id,
                LearningConceptEvidenceRecord.concept_id == concept_id,
            )
            .with_for_update()
        )

    def evidence_for_activity(
        self, *, user_id: UUID, activity_id: str, content_version: str
    ) -> list[LearningConceptEvidenceRecord]:
        return list(
            self._session.scalars(
                select(LearningConceptEvidenceRecord).where(
                    LearningConceptEvidenceRecord.user_id == user_id,
                    LearningConceptEvidenceRecord.activity_id == activity_id,
                    LearningConceptEvidenceRecord.content_version == content_version,
                )
            )
        )

    def activities_for_user(
        self, user_id: UUID
    ) -> list[LearningActivityProgressRecord]:
        return list(
            self._session.scalars(
                select(LearningActivityProgressRecord)
                .where(LearningActivityProgressRecord.user_id == user_id)
                .order_by(LearningActivityProgressRecord.updated_at.desc())
            )
        )

    def evidence_for_user(self, user_id: UUID) -> list[LearningConceptEvidenceRecord]:
        return list(
            self._session.scalars(
                select(LearningConceptEvidenceRecord).where(
                    LearningConceptEvidenceRecord.user_id == user_id
                )
            )
        )


class TransferOperationRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def active(
        self,
        *,
        user_id: UUID,
        operation: str,
        idempotency_digest: bytes,
        now: datetime | None = None,
    ) -> TransferOperationRecord | None:
        current = now or datetime.now(UTC)
        return self._session.scalar(
            select(TransferOperationRecord)
            .where(
                TransferOperationRecord.user_id == user_id,
                TransferOperationRecord.operation == operation,
                TransferOperationRecord.idempotency_digest == idempotency_digest,
                TransferOperationRecord.expires_at > current,
            )
            .with_for_update()
        )

    def serialize_scope(
        self,
        *,
        user_id: UUID,
        operation: str,
        idempotency_digest: bytes,
    ) -> None:
        """Serialize a new idempotency scope before checking or inserting it."""

        material = user_id.bytes + operation.encode("ascii") + idempotency_digest
        lock_key = int.from_bytes(
            hashlib.sha256(material).digest()[:8],
            byteorder="big",
            signed=True,
        )
        self._session.execute(select(func.pg_advisory_xact_lock(lock_key)))

    def scoped(
        self,
        *,
        user_id: UUID,
        operation: str,
        idempotency_digest: bytes,
    ) -> TransferOperationRecord | None:
        return self._session.scalar(
            select(TransferOperationRecord)
            .where(
                TransferOperationRecord.user_id == user_id,
                TransferOperationRecord.operation == operation,
                TransferOperationRecord.idempotency_digest == idempotency_digest,
            )
            .with_for_update()
        )

    def remove(self, record: TransferOperationRecord) -> None:
        self._session.delete(record)
        self._session.flush()

    def add(self, record: TransferOperationRecord) -> None:
        self._session.add(record)


class AccountTokenRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, record: AccountTokenRecord) -> None:
        self._session.add(record)

    def consume_active(
        self,
        digest: bytes,
        *,
        purpose: str,
        now: datetime | None = None,
    ) -> AccountTokenRecord | None:
        current = now or datetime.now(UTC)
        record = self._session.scalar(
            select(AccountTokenRecord)
            .where(
                AccountTokenRecord.token_digest == digest,
                AccountTokenRecord.purpose == purpose,
                AccountTokenRecord.consumed_at.is_(None),
                AccountTokenRecord.expires_at > current,
            )
            .with_for_update()
        )
        if record is not None:
            record.consumed_at = current
        return record

    def invalidate_for_user(
        self,
        user_id: UUID,
        *,
        purpose: str,
        now: datetime | None = None,
    ) -> int:
        current = now or datetime.now(UTC)
        result = cast(
            CursorResult[Any],
            self._session.execute(
                update(AccountTokenRecord)
                .where(
                    AccountTokenRecord.user_id == user_id,
                    AccountTokenRecord.purpose == purpose,
                    AccountTokenRecord.consumed_at.is_(None),
                )
                .values(consumed_at=current)
            ),
        )
        return result.rowcount


class RetentionRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def cleanup(self, *, now: datetime | None = None) -> dict[str, int]:
        current = now or datetime.now(UTC)
        tables = {
            "analyses": (AnalysisRecord, AnalysisRecord.expires_at),
            "sessions": (SessionRecord, SessionRecord.expires_at),
            "account_tokens": (AccountTokenRecord, AccountTokenRecord.expires_at),
            "transfer_operations": (
                TransferOperationRecord,
                TransferOperationRecord.expires_at,
            ),
            "rate_limit_windows": (
                RateLimitWindowRecord,
                RateLimitWindowRecord.expires_at,
            ),
            "security_audit_events": (
                SecurityAuditEventRecord,
                SecurityAuditEventRecord.expires_at,
            ),
        }
        deleted: dict[str, int] = {}
        for name, (model, expiry_column) in tables.items():
            result = cast(
                CursorResult[Any],
                self._session.execute(delete(model).where(expiry_column <= current)),
            )
            deleted[name] = result.rowcount
        return deleted
