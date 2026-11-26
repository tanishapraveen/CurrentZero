"""Retention deletes expired temporary records but preserves saved history."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from security_analyzer_v1.persistence.models import (
    AccountTokenRecord,
    AnalysisRecord,
    RateLimitWindowRecord,
    SecurityAuditEventRecord,
    SessionRecord,
    TransferOperationRecord,
    UserRecord,
)
from security_analyzer_v1.persistence.repositories import RetentionRepository


def _snapshot(identifier: str) -> dict[str, object]:
    return {
        "snapshot_version": "trusted-analysis-snapshot-1.0.0",
        "analysis_id": identifier,
    }


@pytest.mark.postgres
def test_retention_removes_expired_temporary_data_and_preserves_saved_history(
    postgres_session: Session,
) -> None:
    now = datetime.now(UTC)
    user = UserRecord(
        email_display="retention@example.test",
        email_normalized="retention@example.test",
        password_hash="$argon2id$test-only-shape",
    )
    anonymous = SessionRecord(
        session_kind="anonymous",
        transport="native",
        credential_digest=uuid4().bytes + uuid4().bytes,
        csrf_digest=None,
        expires_at=now - timedelta(seconds=1),
    )
    postgres_session.add_all([user, anonymous])
    postgres_session.flush()
    expired_id = uuid4()
    saved_id = uuid4()
    postgres_session.add_all(
        [
            AnalysisRecord(
                id=expired_id,
                anonymous_session_id=anonymous.id,
                input_type="url",
                status="complete",
                snapshot=_snapshot(str(expired_id)),
                snapshot_version="trusted-analysis-snapshot-1.0.0",
                created_at=now - timedelta(days=2),
                updated_at=now - timedelta(days=2),
                expires_at=now - timedelta(seconds=1),
            ),
            AnalysisRecord(
                id=saved_id,
                saved_user_id=user.id,
                input_type="url",
                status="complete",
                snapshot=_snapshot(str(saved_id)),
                snapshot_version="trusted-analysis-snapshot-1.0.0",
                created_at=now - timedelta(days=2),
                updated_at=now - timedelta(days=2),
                expires_at=None,
                saved_at=now - timedelta(days=1),
            ),
        ]
    )
    postgres_session.flush()

    deleted = RetentionRepository(postgres_session).cleanup(now=now)
    postgres_session.flush()

    assert deleted["analyses"] == 1
    assert deleted["sessions"] == 1
    assert (
        postgres_session.scalar(
            select(AnalysisRecord).where(AnalysisRecord.id == expired_id)
        )
        is None
    )
    assert (
        postgres_session.scalar(
            select(AnalysisRecord).where(AnalysisRecord.id == saved_id)
        )
        is not None
    )


@pytest.mark.postgres
def test_retention_covers_every_expiring_table_and_is_idempotent(
    postgres_session: Session,
) -> None:
    now = datetime.now(UTC)
    expired = now - timedelta(seconds=1)
    future = now + timedelta(hours=1)
    user = UserRecord(
        email_display="retention-all@example.test",
        email_normalized="retention-all@example.test",
        password_hash="$argon2id$test-only-shape",
    )
    postgres_session.add(user)
    postgres_session.flush()
    postgres_session.add_all(
        [
            SessionRecord(
                session_kind="anonymous",
                transport="native",
                credential_digest=b"a" * 32,
                csrf_digest=None,
                expires_at=expired,
            ),
            SessionRecord(
                user_id=user.id,
                session_kind="authenticated",
                transport="native",
                credential_digest=b"b" * 32,
                csrf_digest=None,
                expires_at=future,
            ),
            AccountTokenRecord(
                user_id=user.id,
                purpose="password_reset",
                token_digest=b"c" * 32,
                expires_at=expired,
            ),
            AccountTokenRecord(
                user_id=user.id,
                purpose="email_verification",
                token_digest=b"d" * 32,
                expires_at=future,
            ),
            TransferOperationRecord(
                user_id=user.id,
                operation="anonymous_analysis_transfer",
                idempotency_digest=b"e" * 32,
                payload_digest=b"f" * 32,
                response_payload={"transferred_analysis_ids": []},
                expires_at=expired,
            ),
            TransferOperationRecord(
                user_id=user.id,
                operation="anonymous_analysis_transfer",
                idempotency_digest=b"g" * 32,
                payload_digest=b"h" * 32,
                response_payload={"transferred_analysis_ids": []},
                expires_at=future,
            ),
            RateLimitWindowRecord(
                purpose="retention-expired",
                subject_digest=b"i" * 32,
                window_started_at=now - timedelta(hours=2),
                request_count=1,
                expires_at=expired,
            ),
            RateLimitWindowRecord(
                purpose="retention-future",
                subject_digest=b"j" * 32,
                window_started_at=now,
                request_count=1,
                expires_at=future,
            ),
            SecurityAuditEventRecord(
                category="login_failure",
                outcome="generic_failure",
                subject_pseudonym=b"k" * 32,
                created_at=now - timedelta(hours=2),
                expires_at=expired,
            ),
            SecurityAuditEventRecord(
                category="login_success",
                outcome="success",
                subject_pseudonym=b"l" * 32,
                created_at=now,
                expires_at=future,
            ),
        ]
    )
    postgres_session.flush()

    first = RetentionRepository(postgres_session).cleanup(now=now)
    second = RetentionRepository(postgres_session).cleanup(now=now)
    postgres_session.flush()

    assert first == {
        "analyses": 0,
        "sessions": 1,
        "account_tokens": 1,
        "transfer_operations": 1,
        "rate_limit_windows": 1,
        "security_audit_events": 1,
    }
    assert second == {name: 0 for name in first}
    for model in (
        SessionRecord,
        AccountTokenRecord,
        TransferOperationRecord,
        RateLimitWindowRecord,
        SecurityAuditEventRecord,
    ):
        assert postgres_session.scalar(select(func.count()).select_from(model)) == 1
