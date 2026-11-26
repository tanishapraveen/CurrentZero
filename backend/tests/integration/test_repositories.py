"""Repository authorization, promotion, progress, and cleanup behavior."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from security_analyzer_v1.education.references import (
    TrustedAnalysisSnapshot,
    minimize_analysis_result,
)
from security_analyzer_v1.persistence.models import (
    KnowledgeCheckAttemptRecord,
    SessionRecord,
    UserRecord,
)
from security_analyzer_v1.persistence.repositories import (
    AnalysisRepository,
    ProgressRepository,
    RetentionRepository,
    SessionRepository,
)
from security_analyzer_v1.schemas import UrlAnalysisRequest
from security_analyzer_v1.services import DevelopmentFixtureProvider


def _user() -> UserRecord:
    identifier = uuid4()
    return UserRecord(
        id=identifier,
        email_display=f"learner-{identifier}@example.test",
        email_normalized=f"learner-{identifier}@example.test",
        password_hash="$argon2id$test-only-shape",
    )


def _session(kind: str, *, user_id: UUID | None = None) -> SessionRecord:
    return SessionRecord(
        id=uuid4(),
        user_id=user_id,
        session_kind=kind,
        transport="native",
        credential_digest=uuid4().bytes + uuid4().bytes,
        csrf_digest=None,
        expires_at=datetime.now(UTC) + timedelta(hours=1),
    )


def _snapshot(analysis_id: UUID) -> TrustedAnalysisSnapshot:
    provider = DevelopmentFixtureProvider(id_factory=lambda: analysis_id)
    return minimize_analysis_result(
        provider.analyze(UrlAnalysisRequest(url="https://example.com"))
    )


@pytest.mark.postgres
def test_unsaved_analysis_isolated_between_same_user_sessions(
    postgres_session: Session,
) -> None:
    now = datetime.now(UTC)
    user = _user()
    first = _session("authenticated", user_id=user.id)
    second = _session("authenticated", user_id=user.id)
    postgres_session.add(user)
    postgres_session.flush()
    postgres_session.add_all([first, second])
    postgres_session.flush()

    analysis_id = uuid4()
    analyses = AnalysisRepository(postgres_session)
    analyses.add_temporary(
        _snapshot(analysis_id),
        owner=first,
        expires_at=now + timedelta(hours=1),
        created_at=now,
        updated_at=now,
    )
    postgres_session.flush()

    assert analyses.temporary_owned_by(analysis_id, first, now=now) is not None
    assert analyses.temporary_owned_by(analysis_id, second, now=now) is None
    assert not analyses.save_from_authenticated_session(
        analysis_id,
        owner_session_id=second.id,
        user_id=user.id,
        now=now,
    )
    assert analyses.save_from_authenticated_session(
        analysis_id,
        owner_session_id=first.id,
        user_id=user.id,
        now=now,
    )
    assert analyses.saved_owned_by(analysis_id, user.id) is not None


@pytest.mark.postgres
def test_transfer_moves_only_selected_owned_anonymous_analyses(
    postgres_session: Session,
) -> None:
    now = datetime.now(UTC)
    user = _user()
    owner = _session("anonymous")
    other = _session("anonymous")
    postgres_session.add_all([user, owner, other])
    postgres_session.flush()
    analyses = AnalysisRepository(postgres_session)
    selected_id = uuid4()
    other_id = uuid4()
    for analysis_id, session in ((selected_id, owner), (other_id, other)):
        analyses.add_temporary(
            _snapshot(analysis_id),
            owner=session,
            expires_at=now + timedelta(hours=1),
            created_at=now,
            updated_at=now,
        )
    postgres_session.flush()

    transferred = analyses.transfer_from_anonymous_session(
        [selected_id, other_id],
        anonymous_session_id=owner.id,
        user_id=user.id,
        now=now,
    )

    assert transferred == [selected_id]
    assert analyses.saved_owned_by(selected_id, user.id) is not None
    assert analyses.saved_owned_by(other_id, user.id) is None


@pytest.mark.postgres
def test_progress_upsert_and_session_revocation(postgres_session: Session) -> None:
    now = datetime.now(UTC)
    user = _user()
    first = _session("authenticated", user_id=user.id)
    second = _session("authenticated", user_id=user.id)
    postgres_session.add(user)
    postgres_session.flush()
    postgres_session.add_all([first, second])
    postgres_session.flush()

    progress = ProgressRepository(postgres_session)
    progress.add_attempt(
        KnowledgeCheckAttemptRecord(
            user_id=user.id,
            analysis_id=None,
            check_id="check_one",
            concept="url_structure",
            selected_answer_id="answer_one",
            correct=True,
            created_at=now,
        )
    )
    progress.add_attempt(
        KnowledgeCheckAttemptRecord(
            user_id=user.id,
            analysis_id=None,
            check_id="check_two",
            concept="url_structure",
            selected_answer_id="answer_two",
            correct=False,
            created_at=now + timedelta(seconds=1),
        )
    )
    assert (
        SessionRepository(postgres_session).revoke_user_sessions(user.id, now=now) == 2
    )
    postgres_session.flush()

    topic = progress.topics_for_user(user.id)[0]
    assert topic.attempts == 2
    assert topic.correct_attempts == 1
    assert len(progress.attempts_for_user(user.id)) == 2


@pytest.mark.postgres
def test_retention_removes_expired_temporary_records(postgres_session: Session) -> None:
    now = datetime.now(UTC)
    owner = _session("anonymous")
    owner.expires_at = now - timedelta(seconds=1)
    postgres_session.add(owner)
    postgres_session.flush()
    analyses = AnalysisRepository(postgres_session)
    analyses.add_temporary(
        _snapshot(uuid4()),
        owner=owner,
        expires_at=now - timedelta(seconds=1),
        created_at=now - timedelta(hours=1),
        updated_at=now - timedelta(hours=1),
    )
    postgres_session.flush()

    deleted = RetentionRepository(postgres_session).cleanup(now=now)

    assert deleted["analyses"] == 1
    assert deleted["sessions"] == 1
