"""Real PostgreSQL Web/native session, CSRF, enumeration, and mail contracts."""

from __future__ import annotations

import re
from datetime import UTC, datetime, tzinfo
from typing import Any, Protocol, cast

import pytest
from fastapi.testclient import TestClient

from security_analyzer_v1.accounts import rate_limits
from security_analyzer_v1.accounts.api import (
    CSRF_HEADER,
    WEB_ANONYMOUS_COOKIE,
    WEB_SESSION_COOKIE,
)
from security_analyzer_v1.accounts.mailer import AccountMail
from security_analyzer_v1.persistence.database import Database
from security_analyzer_v1.product_identity import PRODUCT_DISPLAY_NAME

PASSWORD = "correct horse battery staple"
NEW_PASSWORD = "a different correct horse password"
EMAIL = "student@example.test"
TOKEN_PATTERN = re.compile(r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{43}(?![A-Za-z0-9_-])")


@pytest.mark.parametrize(
    "token",
    ["-" + ("a" * 42), ("a" * 42) + "-"],
)
def test_mail_token_pattern_accepts_urlsafe_boundary_characters(token: str) -> None:
    assert TOKEN_PATTERN.search(f"Use this one-time code: {token}.") is not None


class MailRecorder(Protocol):
    messages: list[AccountMail]


AccountClient = tuple[TestClient, MailRecorder, Database]


def _register(client: TestClient, email: str = EMAIL) -> dict[str, Any]:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 202
    return cast(dict[str, Any], response.json())


def _web_login(client: TestClient, *, password: str = PASSWORD) -> dict[str, Any]:
    response = client.post(
        "/api/v1/auth/web/login",
        json={"email": EMAIL, "password": password},
    )
    assert response.status_code == 200
    return cast(dict[str, Any], response.json())


def _native_login(client: TestClient, *, password: str = PASSWORD) -> dict[str, Any]:
    response = client.post(
        "/api/v1/auth/native/login",
        headers={"Origin": "http://localhost:7357"},
        json={"email": EMAIL, "password": password},
    )
    assert response.status_code == 200
    return cast(dict[str, Any], response.json())


@pytest.mark.postgres
def test_web_and_native_anonymous_bootstrap_are_transport_separated(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    web = client.post("/api/v1/anonymous/web")

    assert web.status_code == 200
    assert "access_token" not in web.json()
    assert WEB_ANONYMOUS_COOKIE in client.cookies
    raw_cookie = client.cookies.get(WEB_ANONYMOUS_COOKIE)
    assert raw_cookie not in web.text
    assert "httponly" in web.headers["set-cookie"].lower()

    client.cookies.clear()
    native = client.post(
        "/api/v1/anonymous/native",
        headers={"Origin": "http://localhost:7357"},
    )
    assert native.status_code == 200
    assert len(native.json()["access_token"]) == 43
    assert "set-cookie" not in native.headers


@pytest.mark.postgres
def test_registration_is_generic_idna_aware_and_never_logs_in(
    account_client: AccountClient,
) -> None:
    client, mailer, _ = account_client
    first = client.post(
        "/api/v1/auth/register",
        json={"email": "Student@bücher.example", "password": PASSWORD},
    )
    second = client.post(
        "/api/v1/auth/register",
        json={"email": "student@xn--bcher-kva.example", "password": PASSWORD},
    )

    assert first.status_code == second.status_code == 202
    assert first.json() == second.json()
    assert "already" not in first.text.lower()
    assert "sign in" in first.json()["message"].lower()
    assert WEB_SESSION_COOKIE not in client.cookies
    assert mailer.messages == []


@pytest.mark.postgres
def test_new_unverified_account_can_sign_in_immediately_with_exact_password(
    account_client: AccountClient,
) -> None:
    client, mailer, _ = account_client
    exact_password = " pass123"
    registration = client.post(
        "/api/v1/auth/register",
        json={"email": EMAIL, "password": exact_password},
    )

    assert registration.status_code == 202
    assert mailer.messages == []
    assert (
        client.post(
            "/api/v1/auth/web/login",
            json={"email": EMAIL, "password": exact_password.strip()},
        ).status_code
        == 422
    )
    login = client.post(
        "/api/v1/auth/web/login",
        json={"email": EMAIL, "password": exact_password},
    )

    assert login.status_code == 200
    assert login.json()["user"]["email_verified"] is False


@pytest.mark.postgres
def test_verification_message_request_is_generic_and_only_mails_eligible_user(
    account_client: AccountClient,
) -> None:
    client, mailer, _ = account_client
    _register(client)

    known = client.post(
        "/api/v1/auth/email-verification/request",
        json={"email": EMAIL},
    )
    unknown = client.post(
        "/api/v1/auth/email-verification/request",
        json={"email": "unknown@example.test"},
    )

    assert known.status_code == unknown.status_code == 202
    assert known.json() == unknown.json()
    assert "receive" in known.json()["message"]
    assert len(mailer.messages) == 1


@pytest.mark.postgres
def test_web_login_returns_cookie_not_bearer_and_rotates_anonymous_csrf(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    bootstrap = client.post("/api/v1/anonymous/web").json()
    old_csrf = bootstrap["csrf_token"]
    prelogin_mutation = client.post(
        "/api/v1/auth/web/logout",
        headers={CSRF_HEADER: old_csrf},
    )
    assert prelogin_mutation.status_code == 401
    _register(client)

    login = client.post(
        "/api/v1/auth/web/login",
        json={"email": EMAIL, "password": PASSWORD},
    )
    body = login.json()

    assert login.status_code == 200
    assert "access_token" not in body
    assert WEB_SESSION_COOKIE in client.cookies
    # The HttpOnly anonymous cookie remains available only so the user can
    # explicitly preview and transfer selected pre-login analyses.
    assert WEB_ANONYMOUS_COOKIE in client.cookies
    assert client.cookies.get(WEB_ANONYMOUS_COOKIE) not in login.text
    assert "httponly" in login.headers["set-cookie"].lower()
    assert (
        client.post(
            "/api/v1/auth/web/logout",
            headers={CSRF_HEADER: old_csrf},
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/auth/web/logout",
            headers={CSRF_HEADER: body["csrf_token"]},
        ).status_code
        == 200
    )
    assert client.get("/api/v1/auth/web/me").status_code == 401
    assert client.post("/api/v1/anonymous/web/session").status_code == 200


@pytest.mark.postgres
def test_cross_session_and_revoked_csrf_tokens_fail(
    account_client: AccountClient,
) -> None:
    first, _, _ = account_client
    _register(first)
    first_login = _web_login(first)
    first_cookie = first.cookies.get(WEB_SESSION_COOKIE)

    with TestClient(first.app) as second:
        second_login = _web_login(second)
        assert (
            second.post(
                "/api/v1/auth/web/logout",
                headers={CSRF_HEADER: first_login["csrf_token"]},
            ).status_code
            == 403
        )
        assert (
            second.post(
                "/api/v1/auth/web/logout",
                headers={CSRF_HEADER: second_login["csrf_token"]},
            ).status_code
            == 200
        )

    assert (
        first.post(
            "/api/v1/auth/web/logout",
            headers={CSRF_HEADER: first_login["csrf_token"]},
        ).status_code
        == 200
    )
    first.cookies.set(WEB_SESSION_COOKIE, first_cookie)
    assert (
        first.post(
            "/api/v1/auth/web/logout",
            headers={CSRF_HEADER: first_login["csrf_token"]},
        ).status_code
        == 401
    )


@pytest.mark.postgres
def test_web_session_restore_rotates_csrf_without_exposing_cookie(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    anonymous = client.post("/api/v1/anonymous/web").json()
    restored_anonymous = client.post("/api/v1/anonymous/web/session")
    assert restored_anonymous.status_code == 200
    assert restored_anonymous.json()["csrf_token"] != anonymous["csrf_token"]
    assert client.cookies.get(WEB_ANONYMOUS_COOKIE) not in restored_anonymous.text

    _register(client)
    login = _web_login(client)
    restored_authenticated = client.post("/api/v1/auth/web/session")
    assert restored_authenticated.status_code == 200
    refreshed = restored_authenticated.json()["csrf_token"]
    assert refreshed != login["csrf_token"]
    assert (
        client.post(
            "/api/v1/auth/web/logout",
            headers={CSRF_HEADER: login["csrf_token"]},
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/auth/web/logout",
            headers={CSRF_HEADER: refreshed},
        ).status_code
        == 200
    )


@pytest.mark.postgres
def test_native_auth_uses_explicit_bearer_and_ignores_web_cookie(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    _register(client)
    web = _web_login(client)
    native = _native_login(client)
    native_token = native["access_token"]

    assert "access_token" in native
    current = client.get(
        "/api/v1/auth/native/me",
        headers={"Authorization": f"Bearer {native_token}"},
    )
    assert current.status_code == 200
    assert current.headers["cache-control"] == "private, no-store, max-age=0"
    assert current.headers["pragma"] == "no-cache"
    assert client.get("/api/v1/auth/native/me").status_code == 401
    assert (
        client.get(
            "/api/v1/auth/native/me",
            headers={"Authorization": "Bearer " + "Z" * 43},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/native/logout",
            headers={"Authorization": f"Bearer {native_token}"},
        ).status_code
        == 200
    )
    assert (
        client.get(
            "/api/v1/auth/native/me",
            headers={"Authorization": f"Bearer {native_token}"},
        ).status_code
        == 401
    )
    assert "csrf_token" in web


@pytest.mark.postgres
def test_private_account_responses_are_not_cacheable_and_cors_is_explicit(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    anonymous = client.post(
        "/api/v1/anonymous/native",
        headers={"Origin": "http://localhost:7357"},
    )
    assert anonymous.headers["cache-control"] == "private, no-store, max-age=0"
    assert anonymous.headers["access-control-allow-origin"] == ("http://localhost:7357")
    assert anonymous.headers["access-control-allow-credentials"] == "true"

    rejected = client.options(
        "/api/v1/auth/native/me",
        headers={
            "Origin": "https://unapproved.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" not in rejected.headers


@pytest.mark.postgres
def test_login_and_reset_requests_do_not_enumerate_accounts(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    _register(client)
    known_login = client.post(
        "/api/v1/auth/native/login",
        json={"email": EMAIL, "password": NEW_PASSWORD},
    )
    unknown_login = client.post(
        "/api/v1/auth/native/login",
        json={"email": "unknown@example.test", "password": NEW_PASSWORD},
    )
    known_reset = client.post(
        "/api/v1/auth/password-reset/request",
        json={"email": EMAIL},
    )
    unknown_reset = client.post(
        "/api/v1/auth/password-reset/request",
        json={"email": "unknown@example.test"},
    )

    assert known_login.status_code == unknown_login.status_code == 401
    known_error = known_login.json()["error"]
    unknown_error = unknown_login.json()["error"]
    assert known_error["code"] == unknown_error["code"]
    assert known_error["message"] == unknown_error["message"]
    assert known_error["details"] == unknown_error["details"]
    assert known_reset.status_code == unknown_reset.status_code == 202
    assert known_reset.json() == unknown_reset.json()


@pytest.mark.postgres
def test_password_reset_for_unverified_account_revokes_sessions(
    account_client: AccountClient,
) -> None:
    client, mailer, _ = account_client
    _register(client)
    native = _native_login(client)
    assert native["user"]["email_verified"] is False
    token = native["access_token"]
    client.post(
        "/api/v1/auth/password-reset/request",
        json={"email": EMAIL},
    )
    assert PRODUCT_DISPLAY_NAME in mailer.messages[-1].subject
    assert PRODUCT_DISPLAY_NAME in mailer.messages[-1].body
    assert "QuishGuard" not in mailer.messages[-1].subject
    assert "QuishGuard" not in mailer.messages[-1].body
    reset_match = TOKEN_PATTERN.search(mailer.messages[-1].body)
    assert reset_match is not None
    reset_code = reset_match.group()

    complete = client.post(
        "/api/v1/auth/password-reset/complete",
        json={"token": reset_code, "new_password": NEW_PASSWORD},
    )
    assert complete.status_code == 200
    assert (
        client.get(
            "/api/v1/auth/native/me",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/native/login",
            json={"email": EMAIL, "password": PASSWORD},
        ).status_code
        == 401
    )
    assert (
        _native_login(client, password=NEW_PASSWORD)["user"]["email_verified"] is False
    )


@pytest.mark.postgres
def test_dormant_email_verification_token_is_one_time(
    account_client: AccountClient,
) -> None:
    client, mailer, _ = account_client
    _register(client)
    request = client.post(
        "/api/v1/auth/email-verification/request",
        json={"email": EMAIL},
    )
    assert request.status_code == 202
    verification_match = TOKEN_PATTERN.search(mailer.messages[-1].body)
    assert verification_match is not None
    verification_code = verification_match.group()

    assert (
        client.post(
            "/api/v1/auth/email-verification/complete",
            json={"token": verification_code},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/auth/email-verification/complete",
            json={"token": verification_code},
        ).status_code
        == 422
    )


@pytest.mark.postgres
def test_rate_limit_response_is_calm_and_hides_thresholds(
    account_client: AccountClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FrozenWindowDatetime(datetime):
        @classmethod
        def now(cls, timezone: tzinfo | None = None) -> datetime:
            return cls(2026, 8, 15, 12, 2, tzinfo=timezone or UTC)

    monkeypatch.setattr(rate_limits, "datetime", FrozenWindowDatetime)
    client, _, _ = account_client
    responses = [client.post("/api/v1/anonymous/native") for _ in range(31)]

    limited = responses[-1]
    assert limited.status_code == 429
    limited_error = limited.json()["error"]
    assert limited_error["code"] == "try_again_later"
    assert "30" not in limited_error["message"]
    assert limited.headers.get("retry-after") is None


@pytest.mark.postgres
def test_web_account_deletion_requires_password_and_removes_session(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    client.post("/api/v1/anonymous/web")
    _register(client)
    login = _web_login(client)
    wrong = client.post(
        "/api/v1/auth/web/account-deletion",
        headers={CSRF_HEADER: login["csrf_token"]},
        json={"password": NEW_PASSWORD},
    )
    assert wrong.status_code == 401
    deleted = client.post(
        "/api/v1/auth/web/account-deletion",
        headers={CSRF_HEADER: login["csrf_token"]},
        json={"password": PASSWORD},
    )
    assert deleted.status_code == 202
    assert WEB_SESSION_COOKIE not in client.cookies
    assert WEB_ANONYMOUS_COOKIE not in client.cookies
    assert client.get("/api/v1/history").status_code == 401


@pytest.mark.postgres
def test_native_account_deletion_uses_only_native_bearer(
    account_client: AccountClient,
) -> None:
    client, _, _ = account_client
    _register(client)
    token = _native_login(client)["access_token"]
    assert (
        client.post(
            "/api/v1/auth/native/account-deletion",
            json={"password": PASSWORD},
        ).status_code
        == 401
    )
    deleted = client.post(
        "/api/v1/auth/native/account-deletion",
        headers={"Authorization": f"Bearer {token}"},
        json={"password": PASSWORD},
    )
    assert deleted.status_code == 202
