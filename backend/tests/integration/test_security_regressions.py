"""Release-gate authorization, expiry, and deletion concurrency regressions."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from typing import Any, cast
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from security_analyzer_v1.accounts.security import TokenSecurity
from security_analyzer_v1.accounts.service import AccountService
from security_analyzer_v1.ownership.access import NATIVE_ANONYMOUS_HEADER
from security_analyzer_v1.persistence.database import Database
from security_analyzer_v1.persistence.models import (
    AccountTokenRecord,
    AnalysisRecord,
    KnowledgeCheckAttemptRecord,
    SecurityAuditEventRecord,
    SessionRecord,
    TopicProgressRecord,
    TransferOperationRecord,
    UserRecord,
)

AccountClient = tuple[TestClient, Any, Database]
PASSWORD = "correct horse battery staple"
AUTH_SECRET = "account-test-secret-000000000000000000000000"


def _register(client: TestClient, email: str) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 202


def _login(client: TestClient, email: str) -> str:
    response = client.post(
        "/api/v1/auth/native/login",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 200
    return str(response.json()["access_token"])


def _analyze(client: TestClient, headers: dict[str, str]) -> str:
    response = client.post(
        "/api/v1/analyses/url",
        headers=headers,
        json={"url": "https://example.test/security-training"},
    )
    assert response.status_code == 200
    return str(response.json()["analysis_id"])


@pytest.mark.postgres
def test_saved_analysis_and_progress_never_leak_across_users(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    first_email = "first-owner@example.test"
    second_email = "second-owner@example.test"
    _register(client, first_email)
    first_token = _login(client, first_email)
    first_headers = {"Authorization": f"Bearer {first_token}"}
    analysis_id = _analyze(client, first_headers)
    assert (
        client.post(
            f"/api/v1/analyses/{analysis_id}/save",
            headers=first_headers,
        ).status_code
        == 200
    )
    check = client.get(
        f"/api/v1/analyses/{analysis_id}/knowledge-check",
        headers=first_headers,
    ).json()
    assert (
        client.post(
            f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
            headers=first_headers,
            json={
                "check_id": check["check_id"],
                "selected_answer_id": check["options"][0]["answer_id"],
            },
        ).status_code
        == 200
    )

    _register(client, second_email)
    second_token = _login(client, second_email)
    second_headers = {"Authorization": f"Bearer {second_token}"}

    assert (
        client.get("/api/v1/history", headers=second_headers).json()["analyses"] == []
    )
    assert (
        client.get(
            f"/api/v1/history/{analysis_id}",
            headers=second_headers,
        ).status_code
        == 404
    )
    for suffix, method in (
        ("save", "post"),
        ("investigator", "post"),
        ("knowledge-check", "get"),
        ("today-you-learned", "get"),
    ):
        response = getattr(client, method)(
            f"/api/v1/analyses/{analysis_id}/{suffix}",
            headers=second_headers,
        )
        assert response.status_code == 404
        assert analysis_id not in response.text
    second_progress = client.get("/api/v1/progress", headers=second_headers).json()
    assert second_progress["total_attempts"] == 0
    assert second_progress["topics"] == []
    assert client.get("/api/v1/history", headers=first_headers).json()["analyses"]
    assert (
        client.get("/api/v1/progress", headers=first_headers).json()["total_attempts"]
        == 1
    )


@pytest.mark.postgres
def test_expired_native_session_cannot_authenticate_or_analyze(
    account_client: AccountClient,
) -> None:
    client, _, database = account_client
    email = "expired-session@example.test"
    _register(client, email)
    token = _login(client, email)
    digest = TokenSecurity(AUTH_SECRET).digest("session", token)
    with database.session() as session:
        record = session.scalar(
            select(SessionRecord).where(SessionRecord.credential_digest == digest)
        )
        assert record is not None
        record.expires_at = datetime.now(UTC) - timedelta(seconds=1)

    headers = {"Authorization": f"Bearer {token}"}
    current = client.get("/api/v1/auth/native/me", headers=headers)
    analysis = client.post(
        "/api/v1/analyses/url",
        headers=headers,
        json={"url": "https://example.test"},
    )

    assert current.status_code == analysis.status_code == 401
    assert current.json()["error"]["code"] == "authentication_required"
    assert analysis.json()["error"]["code"] == "session_required"
    assert token not in current.text + analysis.text


@pytest.mark.postgres
def test_account_deletion_removes_owned_rows_tokens_sessions_and_orphans(
    account_client: AccountClient,
) -> None:
    client, _, database = account_client
    email = "deletion-cascade@example.test"
    anonymous = str(client.post("/api/v1/anonymous/native").json()["access_token"])
    analysis_id = _analyze(
        client,
        {"Authorization": f"Bearer {anonymous}"},
    )
    _register(client, email)
    token = _login(client, email)
    headers = {
        "Authorization": f"Bearer {token}",
        NATIVE_ANONYMOUS_HEADER: f"Bearer {anonymous}",
        "Idempotency-Key": "deletion_transfer_key_000000000001",
    }
    assert (
        client.post(
            "/api/v1/transfer",
            headers=headers,
            json={"analysis_ids": [analysis_id]},
        ).status_code
        == 200
    )
    check = client.get(
        f"/api/v1/analyses/{analysis_id}/knowledge-check",
        headers=headers,
    ).json()
    assert (
        client.post(
            f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
            headers=headers,
            json={
                "check_id": check["check_id"],
                "selected_answer_id": check["options"][0]["answer_id"],
            },
        ).status_code
        == 200
    )
    client.post("/api/v1/auth/password-reset/request", json={"email": email})
    user_id = client.get(
        "/api/v1/auth/native/me",
        headers={"Authorization": f"Bearer {token}"},
    ).json()["user"]["user_id"]
    user_uuid = UUID(user_id)

    deleted = client.post(
        "/api/v1/auth/native/account-deletion",
        headers={"Authorization": f"Bearer {token}"},
        json={"password": PASSWORD},
    )
    assert deleted.status_code == 202
    assert token not in deleted.text
    assert (
        client.get(
            "/api/v1/auth/native/me",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code
        == 401
    )

    with database.session() as session:
        predicates = (
            (UserRecord, UserRecord.id == user_uuid),
            (SessionRecord, SessionRecord.user_id == user_uuid),
            (AnalysisRecord, AnalysisRecord.saved_user_id == user_uuid),
            (
                KnowledgeCheckAttemptRecord,
                KnowledgeCheckAttemptRecord.user_id == user_uuid,
            ),
            (TopicProgressRecord, TopicProgressRecord.user_id == user_uuid),
            (AccountTokenRecord, AccountTokenRecord.user_id == user_uuid),
            (
                TransferOperationRecord,
                TransferOperationRecord.user_id == user_uuid,
            ),
        )
        for model, predicate in predicates:
            assert (
                session.scalar(select(func.count()).select_from(model).where(predicate))
                == 0
            )
        deletion_audit = session.scalar(
            select(SecurityAuditEventRecord).where(
                SecurityAuditEventRecord.category == "account_deletion"
            )
        )
        assert deletion_audit is not None
        assert deletion_audit.subject_pseudonym is not None
        assert len(deletion_audit.subject_pseudonym) == 32
        assert user_id.encode("ascii") not in deletion_audit.subject_pseudonym


@pytest.mark.postgres
def test_concurrent_account_deletion_is_safe_and_leaves_no_account(
    account_client: AccountClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, _, database = account_client
    email = "concurrent-deletion@example.test"
    _register(client, email)
    token = _login(client, email)
    headers = {"Authorization": f"Bearer {token}"}
    arrivals = Barrier(2, timeout=10)
    original = AccountService.delete_account

    def synchronized_delete(
        service: AccountService,
        session: Any,
        *,
        user: UserRecord,
        password: str,
        now: datetime | None = None,
    ) -> None:
        arrivals.wait()
        original(service, session, user=user, password=password, now=now)

    monkeypatch.setattr(AccountService, "delete_account", synchronized_delete)

    def delete_once(local_client: TestClient) -> tuple[int, dict[str, object]]:
        response = local_client.post(
            "/api/v1/auth/native/account-deletion",
            headers=headers,
            json={"password": PASSWORD},
        )
        return response.status_code, cast(dict[str, object], response.json())

    with (
        TestClient(client.app) as first,
        TestClient(client.app) as second,
        ThreadPoolExecutor(max_workers=2) as executor,
    ):
        futures = [executor.submit(delete_once, item) for item in (first, second)]
        results = [future.result(timeout=20) for future in futures]

    assert all(status in {202, 401} for status, _ in results)
    assert any(status == 202 for status, _ in results)
    assert all(status < 500 for status, _ in results)
    assert all(token not in str(body) for _, body in results)
    with database.session() as session:
        assert session.scalar(select(func.count()).select_from(UserRecord)) == 0
        assert session.scalar(select(func.count()).select_from(SessionRecord)) == 0
