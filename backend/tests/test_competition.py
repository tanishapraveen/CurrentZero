"""Public guest hosting is an explicit gate, not a relaxation of V1 production."""

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError
from starlette.requests import Request
from starlette.responses import Response

from security_analyzer_v1.accounts.api import _delete_web_cookies, _set_session_cookie
from security_analyzer_v1.analysis.screenshot.admission import (
    ScreenshotAdmissionController,
    ScreenshotAdmissionError,
)
from security_analyzer_v1.analysis.screenshot.api import _resolve_owner_key
from security_analyzer_v1.analysis.screenshot.executor import LocalOcrBrokerClient
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.main import create_app
from security_analyzer_v1.public_limits import PublicApiRateLimitMiddleware


def guest_values() -> dict[str, object]:
    return {
        "app_environment": "competition",
        "cors_allowed_origins": ["https://currentzero.example"],
        "rate_limit_secret": "synthetic-guest-rate-limit-key-00000000",
        "enable_investigator_v2": True,
        "enable_v2_learning_studio": True,
    }


@pytest.mark.parametrize(
    "override",
    [
        {"debug": True},
        {"enable_empirical_predictor": True},
        {"enable_active_inspection": True},
        {"enable_ai_investigator": True},
        {"enable_external_ai_provider": True},
        {"use_development_predictor": False},
        {"enable_account_system": True},
        {"rate_limit_secret": None},
        {"rate_limit_secret": "short"},
        {"cors_allowed_origins": []},
        {"cors_allowed_origins": ["https://one.example", "https://two.example"]},
        {"cors_allowed_origins": ["http://plain.example"]},
        {"cors_allowed_origins": ["https://*.example"]},
        {"cors_allowed_origins": ["https://user:password@host.example"]},
        {"cors_allowed_origins": ["https://host.example/path"]},
        {"cors_allowed_origins": ["https://host.example?q=1"]},
        {"cors_allowed_origins": ["https://host.example#fragment"]},
        {"cors_allowed_origins": [" https://host.example"]},
        {"cors_allowed_origins": ["https://"]},
    ],
)
def test_public_guest_rejects_unsafe_settings(override: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        Settings.model_validate(guest_values() | override)


def test_guest_starts_without_database_and_keeps_deterministic_result() -> None:
    settings = Settings.model_validate(guest_values())
    public = TestClient(create_app(settings=settings))
    local = TestClient(create_app(settings=Settings()))
    body = {"url": "https://paypal-login.example.com/verify"}
    public_response = public.post("/api/v1/analyses/url", json=body)
    local_response = local.post("/api/v1/analyses/url", json=body)
    assert public_response.status_code == local_response.status_code == 200
    # Analysis IDs, timestamps and ephemeral education references can differ.
    ignored = {"analysis_id", "created_at", "updated_at"}
    expected = local_response.json()
    actual = public_response.json()
    assert {key: value for key, value in actual.items() if key not in ignored} == {
        key: value for key, value in expected.items() if key not in ignored
    }
    assert public.get("/api/v1/account").status_code == 404
    assert settings.secure_cookies is True
    assert settings.database_url is None


def test_public_provider_injection_is_forbidden() -> None:
    with pytest.raises(RuntimeError, match="provider injection is forbidden"):
        create_app(settings=Settings.model_validate(guest_values()), provider=object())


def test_public_screenshot_requires_fixed_privilege_separated_broker() -> None:
    values = guest_values() | {
        "enable_screenshot_analysis": True,
        "screenshot_ocr_image_digest": "sha256:" + "1" * 64,
        "screenshot_ocr_docker_executable": "/usr/bin/docker",
    }
    with pytest.raises(ValidationError, match="restricted competition OCR broker"):
        Settings.model_validate(values)
    settings = Settings.model_validate(
        values
        | {
            "screenshot_ocr_broker_executable": (
                "/usr/local/libexec/currentzero-ocr-client"
            )
        }
    )
    app = create_app(settings=settings)
    assert app.state.screenshot_analysis_provider is not None


def test_cookie_security_for_public_and_legacy_environments() -> None:
    settings = Settings.model_validate(guest_values())
    response = Response()
    _set_session_cookie(
        response,
        name="test-session",
        credential="synthetic-token",
        max_age=60,
        settings=settings,
    )
    _delete_web_cookies(response, settings)
    for header in response.headers.getlist("set-cookie"):
        assert "Secure" in header and "HttpOnly" in header and "SameSite=lax" in header
    assert Settings(app_environment=AppEnvironment.TESTING).secure_cookies is False


def test_restricted_client_passes_no_commands_or_arguments() -> None:
    process = AsyncMock()
    process.communicate.return_value = (b"level\ttext\n", b"")
    process.returncode = 0
    create = AsyncMock(return_value=process)
    with patch("asyncio.create_subprocess_exec", create):
        result = asyncio.run(
            LocalOcrBrokerClient(
                broker_executable=Path("/usr/local/libexec/currentzero-ocr-client")
            ).recognize(b"P5\n1 1\n255\n\xff")
        )
    assert create.call_args.args == (
        str(Path("/usr/local/libexec/currentzero-ocr-client")),
    )
    assert result.tsv == b"level\ttext\n"


def test_guest_limits_expire_without_storing_addresses_or_evicting_active_users() -> (
    None
):
    now = [0.0]
    limiter = PublicApiRateLimitMiddleware(
        FastAPI(), secret="test-only", limit=2, capacity=1, clock=lambda: now[0]
    )
    assert limiter._admit("192.0.2.1") is True
    assert limiter._admit("192.0.2.1") is True
    assert limiter._admit("192.0.2.1") is False
    assert limiter._admit("192.0.2.2") is False
    assert all(isinstance(key, bytes) and len(key) == 32 for key in limiter._windows)
    assert "192.0.2" not in repr(limiter._windows)
    now[0] = 60.0
    assert limiter._admit("192.0.2.2") is True


def test_guest_limit_responds_safely_and_ignores_spoofed_forwarding_header() -> None:
    app = FastAPI()
    app.add_middleware(PublicApiRateLimitMiddleware, secret="test-only", limit=1)

    @app.get("/api/check")
    def check() -> dict[str, bool]:
        return {"ok": True}

    client = TestClient(app)
    assert client.get("/api/check").status_code == 200
    blocked = client.get("/api/check", headers={"X-Forwarded-For": "192.0.2.99"})
    assert blocked.status_code == 429
    assert blocked.headers["retry-after"] == "60"
    assert blocked.headers["cache-control"] == "no-store"
    assert blocked.json()["error"]["code"] == "rate_limited"
    assert client.get("/not-an-api-route").status_code == 404


def test_public_screenshot_identity_is_private_and_not_header_controlled() -> None:
    app = FastAPI()
    app.add_middleware(PublicApiRateLimitMiddleware, secret="test-only")

    @app.get("/api/identity")
    def identity(request: Request) -> dict[str, str]:
        return {"identity": _resolve_owner_key(request)}

    first = TestClient(app, client=("192.0.2.1", 1234))
    second = TestClient(app, client=("192.0.2.2", 1234))
    original = first.get("/api/identity").json()["identity"]
    changed = first.get(
        "/api/identity",
        headers={
            "X-QuishGuard-Temporary-Session": "changed-by-caller",
            "X-Forwarded-For": "192.0.2.2",
        },
    ).json()["identity"]
    assert original == changed
    assert original != second.get("/api/identity").json()["identity"]
    assert original.startswith("public:") and "192.0.2" not in original


def test_screenshot_rate_storage_is_bounded_and_idle_entries_expire() -> None:
    controller = ScreenshotAdmissionController(rate_capacity=1)
    controller.check_rate("first", now=0)
    with pytest.raises(ScreenshotAdmissionError, match="busy"):
        controller.check_rate("second", now=1)
    assert len(controller._buckets) == 1
    controller.check_rate("second", now=60)
    assert set(controller._buckets) == {"second"}
