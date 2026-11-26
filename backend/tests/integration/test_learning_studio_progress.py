"""PostgreSQL ownership and minimization tests for Learning Studio progress."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from security_analyzer_v1.accounts.api import CSRF_HEADER
from security_analyzer_v1.persistence.models import (
    LearningActivityProgressRecord,
    LearningConceptEvidenceRecord,
)

AccountClient = tuple[TestClient, Any, Any]
EMAIL = "learning-studio@example.test"
PASSWORD = "learning studio password exactly entered"


def _register_and_login(client: TestClient) -> str:
    assert (
        client.post(
            "/api/v1/auth/register",
            json={"email": EMAIL, "password": PASSWORD},
        ).status_code
        == 202
    )
    login = client.post(
        "/api/v1/auth/web/login",
        json={"email": EMAIL, "password": PASSWORD},
    )
    assert login.status_code == 200
    return str(login.json()["csrf_token"])


def _event(
    *, event_kind: str, component_id: str, selected_answer_id: str | None = None
) -> dict[str, object]:
    payload: dict[str, object] = {
        "schema_version": "2.0.0",
        "event_id": str(uuid4()),
        "event_kind": event_kind,
        "catalog_version": "learning-studio-catalog-2.0.0",
        "activity_id": "phishing_basics",
        "content_version": "1.1.0",
        "component_id": component_id,
    }
    if selected_answer_id is not None:
        payload["selected_answer_id"] = selected_answer_id
    return payload


def _game_event(
    *,
    event_kind: str,
    component_id: str,
    selected_answer_ids: list[str] | None = None,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "schema_version": "2.0.0",
        "event_id": str(uuid4()),
        "event_kind": event_kind,
        "catalog_version": "learning-games-catalog-1.1.0",
        "activity_id": "phish_or_legit",
        "content_version": "1.1.0",
        "component_id": component_id,
    }
    if selected_answer_ids is not None:
        payload["selected_answer_ids"] = selected_answer_ids
    return payload


@pytest.mark.postgres
def test_owned_progress_requires_csrf_derives_scores_and_prevents_xp_farming(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    csrf = _register_and_login(client)
    event_path = "/api/v2/learning/progress/events"

    assert client.get("/api/v2/learning/progress").status_code == 200
    no_csrf = client.post(
        event_path,
        json=_event(
            event_kind="lesson_interaction_answered",
            component_id="phishing_basics_check",
            selected_answer_id="service",
        ),
    )
    assert no_csrf.status_code == 403

    wrong = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json=_event(
            event_kind="lesson_interaction_answered",
            component_id="phishing_basics_check",
            selected_answer_id="button",
        ),
    )
    assert wrong.status_code == 200
    assert wrong.json()["correct"] is False
    assert wrong.json()["activity"]["earned_points"] == 0

    correct = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json=_event(
            event_kind="lesson_interaction_answered",
            component_id="phishing_basics_check",
            selected_answer_id="service",
        ),
    )
    assert correct.status_code == 200
    assert correct.json()["correct"] is True
    assert correct.json()["activity"]["earned_points"] == 2

    completion_payload = _event(
        event_kind="lesson_completed",
        component_id="phishing_basics_summary",
    )
    first = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json=completion_payload,
    )
    replay = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json={**completion_payload, "event_id": str(uuid4())},
    )
    assert first.status_code == replay.status_code == 200
    assert first.json()["activity"]["xp_awarded"] == 20
    assert replay.json()["activity"]["xp_awarded"] == 20

    progress = client.get("/api/v2/learning/progress")
    assert progress.status_code == 200
    assert progress.headers["cache-control"] == "private, no-store, max-age=0"
    assert progress.json()["total_xp"] == 20
    assert progress.json()["activities"][0]["status"] == "completed"
    assert progress.json()["recommendation"]["lesson_id"] == (
        "social_engineering_basics"
    )


@pytest.mark.postgres
def test_invalid_learning_events_are_safe_and_opening_does_not_create_progress(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    csrf = _register_and_login(client)

    catalog = client.get("/api/v2/learning/content/phishing_basics")
    assert catalog.status_code == 200
    assert client.get("/api/v2/learning/progress").json()["activities"] == []

    for payload in (
        _event(
            event_kind="lesson_interaction_answered",
            component_id="phishing_basics_check",
        ),
        _event(
            event_kind="lesson_interaction_answered",
            component_id="phishing_basics_intro",
            selected_answer_id="request",
        ),
        _event(
            event_kind="lesson_completed",
            component_id="phishing_basics_intro",
        ),
        {
            **_event(
                event_kind="lesson_completed",
                component_id="phishing_basics_summary",
            ),
            "content_version": "2.0.0",
        },
    ):
        response = client.post(
            "/api/v2/learning/progress/events",
            headers={CSRF_HEADER: csrf},
            json=payload,
        )
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "invalid_learning_event"
        assert "phishing" not in response.json()["error"]["message"].casefold()

    assert client.get("/api/v2/learning/progress").json()["activities"] == []


@pytest.mark.postgres
def test_learning_progress_is_user_isolated_and_account_deletion_cascades(
    account_client: AccountClient,
) -> None:
    client, _, database = account_client
    csrf = _register_and_login(client)
    assert (
        client.post(
            "/api/v2/learning/progress/events",
            headers={CSRF_HEADER: csrf},
            json=_event(
                event_kind="lesson_interaction_answered",
                component_id="phishing_basics_check",
                selected_answer_id="request",
            ),
        ).status_code
        == 200
    )

    with TestClient(client.app) as other:
        assert (
            other.post(
                "/api/v1/auth/register",
                json={
                    "email": "learning-studio-other@example.test",
                    "password": PASSWORD,
                },
            ).status_code
            == 202
        )
        login = other.post(
            "/api/v1/auth/web/login",
            json={
                "email": "learning-studio-other@example.test",
                "password": PASSWORD,
            },
        )
        assert login.status_code == 200
        assert other.get("/api/v2/learning/progress").json()["activities"] == []

    deleted = client.post(
        "/api/v1/auth/web/account-deletion",
        headers={CSRF_HEADER: csrf},
        json={"password": PASSWORD},
    )
    assert deleted.status_code == 202
    with database.session() as session:
        assert (
            session.scalar(
                select(func.count()).select_from(LearningActivityProgressRecord)
            )
            == 0
        )
        assert (
            session.scalar(
                select(func.count()).select_from(LearningConceptEvidenceRecord)
            )
            == 0
        )


@pytest.mark.postgres
def test_game_progress_is_server_scored_owned_and_replay_bounded(
    account_client: AccountClient,
) -> None:
    client, _, database = account_client
    csrf = _register_and_login(client)
    event_path = "/api/v2/learning/progress/events"

    correct_payload = _game_event(
        event_kind="game_challenge_answered",
        component_id="pol_delivery_fee",
        selected_answer_ids=["phish"],
    )
    first = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json=correct_payload,
    )
    replay = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json={**correct_payload, "event_id": str(uuid4())},
    )
    invented = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json=_game_event(
            event_kind="game_challenge_answered",
            component_id="pol_delivery_fee",
            selected_answer_ids=["invented_answer"],
        ),
    )

    assert first.status_code == replay.status_code == 200
    assert first.json()["correct"] is True
    assert first.json()["activity"]["xp_awarded"] == 2
    assert replay.json()["activity"]["xp_awarded"] == 2
    assert invented.status_code == 422
    assert invented.json()["error"]["code"] == "invalid_learning_event"

    completed = client.post(
        event_path,
        headers={CSRF_HEADER: csrf},
        json=_game_event(
            event_kind="game_completed",
            component_id="session_complete",
            selected_answer_ids=[],
        ),
    )
    assert completed.status_code == 200
    assert completed.json()["activity"]["status"] == "completed"
    assert completed.json()["activity"]["xp_awarded"] == 7
    assert client.get("/api/v2/learning/progress").json()["total_xp"] == 7

    with TestClient(client.app) as other:
        assert (
            other.post(
                "/api/v1/auth/register",
                json={
                    "email": "game-progress-other@example.test",
                    "password": PASSWORD,
                },
            ).status_code
            == 202
        )
        login = other.post(
            "/api/v1/auth/web/login",
            json={
                "email": "game-progress-other@example.test",
                "password": PASSWORD,
            },
        )
        assert login.status_code == 200
        assert other.get("/api/v2/learning/progress").json()["activities"] == []

    deleted = client.post(
        "/api/v1/auth/web/account-deletion",
        headers={CSRF_HEADER: csrf},
        json={"password": PASSWORD},
    )
    assert deleted.status_code == 202
    with database.session() as session:
        assert (
            session.scalar(
                select(func.count()).select_from(LearningActivityProgressRecord)
            )
            == 0
        )
        assert (
            session.scalar(
                select(func.count()).select_from(LearningConceptEvidenceRecord)
            )
            == 0
        )
