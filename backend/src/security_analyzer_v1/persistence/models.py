"""SQLAlchemy models with PostgreSQL-enforced ownership and retention bounds."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class UserRecord(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    email_display: Mapped[str] = mapped_column(String(320), nullable=False)
    email_normalized: Mapped[str] = mapped_column(
        String(320), nullable=False, unique=True
    )
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class SessionRecord(Base):
    __tablename__ = "sessions"
    __table_args__ = (
        CheckConstraint(
            "session_kind IN ('anonymous', 'authenticated')",
            name="ck_sessions_kind",
        ),
        CheckConstraint(
            "transport IN ('web', 'native')",
            name="ck_sessions_transport",
        ),
        CheckConstraint(
            "(session_kind = 'anonymous' AND user_id IS NULL) OR "
            "(session_kind = 'authenticated' AND user_id IS NOT NULL)",
            name="ck_sessions_user_matches_kind",
        ),
        CheckConstraint(
            "octet_length(credential_digest) = 32",
            name="ck_sessions_credential_digest_length",
        ),
        CheckConstraint(
            "(transport = 'web' AND csrf_digest IS NOT NULL) OR "
            "(transport = 'native' AND csrf_digest IS NULL)",
            name="ck_sessions_csrf_matches_transport",
        ),
        Index("ix_sessions_user_active", "user_id", "revoked_at", "expires_at"),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
    )
    session_kind: Mapped[str] = mapped_column(String(20), nullable=False)
    transport: Mapped[str] = mapped_column(String(10), nullable=False)
    credential_digest: Mapped[bytes] = mapped_column(
        LargeBinary(32), nullable=False, unique=True
    )
    csrf_digest: Mapped[bytes | None] = mapped_column(LargeBinary(32))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AnalysisRecord(Base):
    __tablename__ = "analyses"
    __table_args__ = (
        CheckConstraint(
            "num_nonnulls(anonymous_session_id, authenticated_session_id, "
            "saved_user_id) = 1",
            name="ck_analyses_exactly_one_owner",
        ),
        CheckConstraint(
            "(saved_user_id IS NULL AND expires_at IS NOT NULL AND saved_at IS NULL) "
            "OR (saved_user_id IS NOT NULL AND expires_at IS NULL "
            "AND saved_at IS NOT NULL)",
            name="ck_analyses_retention_matches_owner",
        ),
        Index("ix_analyses_anonymous_owner", "anonymous_session_id", "expires_at"),
        Index(
            "ix_analyses_authenticated_owner",
            "authenticated_session_id",
            "expires_at",
        ),
        Index("ix_analyses_saved_history", "saved_user_id", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(PostgreSQLUUID(as_uuid=True), primary_key=True)
    anonymous_session_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
    )
    authenticated_session_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
    )
    saved_user_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
    )
    input_type: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    risk_level: Mapped[str | None] = mapped_column(String(16))
    confidence_level: Mapped[str | None] = mapped_column(String(16))
    snapshot: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False)
    snapshot_version: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    saved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class KnowledgeCheckAttemptRecord(Base):
    __tablename__ = "knowledge_check_attempts"
    __table_args__ = (Index("ix_attempts_user_created", "user_id", "created_at"),)

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    analysis_id: Mapped[UUID | None] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("analyses.id", ondelete="SET NULL"),
    )
    check_id: Mapped[str] = mapped_column(String(128), nullable=False)
    concept: Mapped[str] = mapped_column(String(64), nullable=False)
    selected_answer_id: Mapped[str] = mapped_column(String(128), nullable=False)
    correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class TopicProgressRecord(Base):
    __tablename__ = "topic_progress"

    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    concept: Mapped[str] = mapped_column(String(64), primary_key=True)
    attempts: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    correct_attempts: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    last_attempt_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )


class LearningActivityProgressRecord(Base):
    __tablename__ = "learning_activity_progress"
    __table_args__ = (
        CheckConstraint(
            "status IN ('in_progress', 'completed')",
            name="ck_learning_activity_status",
        ),
        CheckConstraint(
            "earned_points >= 0 AND available_points >= 0 "
            "AND earned_points <= available_points",
            name="ck_learning_activity_points",
        ),
        CheckConstraint(
            "xp_awarded >= 0 AND xp_awarded <= 20",
            name="ck_learning_activity_xp",
        ),
        Index("ix_learning_activity_user_updated", "user_id", "updated_at"),
    )

    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    activity_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    content_version: Mapped[str] = mapped_column(String(32), primary_key=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    last_component_id: Mapped[str] = mapped_column(String(80), nullable=False)
    earned_points: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    available_points: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    xp_awarded: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class LearningConceptEvidenceRecord(Base):
    __tablename__ = "learning_concept_evidence"
    __table_args__ = (
        CheckConstraint(
            "earned_points >= 0 AND available_points > 0 "
            "AND earned_points <= available_points",
            name="ck_learning_evidence_points",
        ),
        Index("ix_learning_evidence_user_concept", "user_id", "concept_id"),
    )

    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    activity_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    content_version: Mapped[str] = mapped_column(String(32), primary_key=True)
    component_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    concept_id: Mapped[str] = mapped_column(String(80), primary_key=True)
    earned_points: Mapped[int] = mapped_column(BigInteger, nullable=False)
    available_points: Mapped[int] = mapped_column(BigInteger, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class AccountTokenRecord(Base):
    __tablename__ = "account_tokens"
    __table_args__ = (
        CheckConstraint(
            "purpose IN ('email_verification', 'password_reset')",
            name="ck_account_tokens_purpose",
        ),
        CheckConstraint(
            "octet_length(token_digest) = 32",
            name="ck_account_tokens_digest_length",
        ),
        Index("ix_account_tokens_expiry", "expires_at"),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    purpose: Mapped[str] = mapped_column(String(32), nullable=False)
    token_digest: Mapped[bytes] = mapped_column(
        LargeBinary(32), nullable=False, unique=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class TransferOperationRecord(Base):
    __tablename__ = "transfer_operations"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "operation",
            "idempotency_digest",
            name="uq_transfer_idempotency_scope",
        ),
        CheckConstraint(
            "octet_length(idempotency_digest) = 32 AND "
            "octet_length(payload_digest) = 32",
            name="ck_transfer_digest_lengths",
        ),
        Index("ix_transfer_operations_expiry", "expires_at"),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    operation: Mapped[str] = mapped_column(String(32), nullable=False)
    idempotency_digest: Mapped[bytes] = mapped_column(LargeBinary(32), nullable=False)
    payload_digest: Mapped[bytes] = mapped_column(LargeBinary(32), nullable=False)
    response_payload: Mapped[dict[str, object]] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )


class RateLimitWindowRecord(Base):
    __tablename__ = "rate_limit_windows"
    __table_args__ = (
        CheckConstraint(
            "octet_length(subject_digest) = 32",
            name="ck_rate_limit_subject_digest_length",
        ),
        Index("ix_rate_limit_expiry", "expires_at"),
    )

    purpose: Mapped[str] = mapped_column(String(64), primary_key=True)
    subject_digest: Mapped[bytes] = mapped_column(LargeBinary(32), primary_key=True)
    window_started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), primary_key=True
    )
    request_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )


class SecurityAuditEventRecord(Base):
    __tablename__ = "security_audit_events"
    __table_args__ = (
        CheckConstraint(
            "category IN ('login_success', 'login_failure', 'logout', "
            "'password_reset_completion', 'verification_completion', "
            "'transfer_completion', 'transfer_failure', 'account_deletion', "
            "'session_revocation', 'rate_limit_activation')",
            name="ck_security_audit_category",
        ),
        CheckConstraint(
            "subject_pseudonym IS NULL OR octet_length(subject_pseudonym) = 32",
            name="ck_security_audit_pseudonym_length",
        ),
        Index("ix_security_audit_expiry", "expires_at"),
    )

    id: Mapped[UUID] = mapped_column(
        PostgreSQLUUID(as_uuid=True), primary_key=True, default=uuid4
    )
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    outcome: Mapped[str] = mapped_column(String(32), nullable=False)
    subject_pseudonym: Mapped[bytes | None] = mapped_column(LargeBinary(32))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
