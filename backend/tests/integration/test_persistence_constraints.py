"""PostgreSQL proves ownership combinations cannot bypass repositories."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from security_analyzer_v1.persistence.models import (
    AnalysisRecord,
    SessionRecord,
    UserRecord,
)


def _user() -> UserRecord:
    identifier = uuid4()
    return UserRecord(
        id=identifier,
        email_display=f"student-{identifier}@example.test",
        email_normalized=f"student-{identifier}@example.test",
        password_hash="$argon2id$test-only-shape",
    )


def _session(*, kind: str, user_id: UUID | None = None) -> SessionRecord:
    return SessionRecord(
        id=uuid4(),
        user_id=user_id,
        session_kind=kind,
        transport="native",
        credential_digest=uuid4().bytes + uuid4().bytes,
        csrf_digest=None,
        expires_at=datetime.now(UTC) + timedelta(hours=1),
    )


def _analysis(**owners: object) -> AnalysisRecord:
    now = datetime.now(UTC)
    return AnalysisRecord(
        id=uuid4(),
        input_type="url",
        status="complete",
        risk_level="caution",
        confidence_level="moderate",
        snapshot={"snapshot_version": "trusted-analysis-snapshot-1.0.0"},
        snapshot_version="trusted-analysis-snapshot-1.0.0",
        created_at=now,
        updated_at=now,
        expires_at=owners.pop("expires_at", now + timedelta(hours=1)),
        saved_at=owners.pop("saved_at", None),
        **owners,
    )


@pytest.mark.postgres
def test_exactly_one_analysis_owner_is_enforced(postgres_session: Session) -> None:
    with (
        pytest.raises(IntegrityError, match="ck_analyses_exactly_one_owner"),
        postgres_session.begin_nested(),
    ):
        postgres_session.add(_analysis())
        postgres_session.flush()


@pytest.mark.postgres
def test_multiple_analysis_owners_are_rejected(postgres_session: Session) -> None:
    user = _user()
    anonymous = _session(kind="anonymous")
    authenticated = _session(kind="authenticated", user_id=user.id)
    postgres_session.add(user)
    postgres_session.flush()
    postgres_session.add_all([anonymous, authenticated])
    postgres_session.flush()

    with (
        pytest.raises(IntegrityError, match="ck_analyses_exactly_one_owner"),
        postgres_session.begin_nested(),
    ):
        postgres_session.add(
            _analysis(
                anonymous_session_id=anonymous.id,
                authenticated_session_id=authenticated.id,
            )
        )
        postgres_session.flush()


@pytest.mark.postgres
def test_saved_ownership_requires_saved_retention_shape(
    postgres_session: Session,
) -> None:
    user = _user()
    postgres_session.add(user)
    postgres_session.flush()
    with (
        pytest.raises(IntegrityError, match="ck_analyses_retention_matches_owner"),
        postgres_session.begin_nested(),
    ):
        postgres_session.add(_analysis(saved_user_id=user.id))
        postgres_session.flush()


@pytest.mark.postgres
def test_valid_temporary_and_saved_owners_insert(postgres_session: Session) -> None:
    now = datetime.now(UTC)
    user = _user()
    authenticated = _session(kind="authenticated", user_id=user.id)
    postgres_session.add(user)
    postgres_session.flush()
    postgres_session.add(authenticated)
    postgres_session.flush()
    postgres_session.add_all(
        [
            _analysis(authenticated_session_id=authenticated.id),
            _analysis(
                saved_user_id=user.id,
                expires_at=None,
                saved_at=now,
            ),
        ]
    )

    postgres_session.flush()
