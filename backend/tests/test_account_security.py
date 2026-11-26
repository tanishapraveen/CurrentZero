"""Exact-input password, email normalization, and token primitive tests."""

import unicodedata

import pytest
from starlette.responses import Response

from security_analyzer_v1.accounts.api import _set_session_cookie
from security_analyzer_v1.accounts.schemas import (
    LoginRequest,
    NativeLoginResponse,
    RegistrationRequest,
)
from security_analyzer_v1.accounts.security import (
    EmailNormalizationError,
    PasswordPolicyError,
    PasswordService,
    TokenSecurity,
    normalize_email,
    validate_exact_password,
)
from security_analyzer_v1.config import AppEnvironment, Settings


def test_password_policy_accepts_eight_characters_without_composition_rules() -> None:
    assert validate_exact_password("12345678") == "12345678"


@pytest.mark.parametrize(
    "password",
    [
        "1234567",
        "x" * 257,
    ],
)
def test_password_policy_enforces_character_and_utf8_bounds(password: str) -> None:
    with pytest.raises(PasswordPolicyError):
        validate_exact_password(password)


def test_registration_schema_accepts_eight_and_rejects_seven_characters() -> None:
    accepted = RegistrationRequest(
        email="student@example.test",
        password="12345678",
    )

    assert accepted.password == "12345678"
    with pytest.raises(ValueError):
        RegistrationRequest(
            email="student@example.test",
            password="1234567",
        )


def test_password_policy_accepts_exact_utf8_boundary() -> None:
    password = "🙂" * 256

    assert len(password.encode("utf-8")) == 1_024
    assert validate_exact_password(password) == password


def test_password_hashing_preserves_exact_unicode_input() -> None:
    passwords = PasswordService()
    composed = "café password value"
    decomposed = unicodedata.normalize("NFD", composed)
    password_hash = passwords.hash(composed)

    assert passwords.verify(password_hash, composed)
    assert not passwords.verify(password_hash, decomposed)
    assert not passwords.verify(None, composed)
    assert password_hash.startswith("$argon2id$")


def test_email_comparison_handles_case_unicode_and_idna() -> None:
    first = normalize_email(" Student@bücher.example ")
    second = normalize_email("student@xn--bcher-kva.example")

    assert first.display == "Student@bücher.example"
    assert first.comparison == second.comparison


def test_email_local_part_uses_documented_nfc_casefold_comparison() -> None:
    composed = normalize_email("Étudiant@example.test")
    decomposed = normalize_email("éTUDIANT@example.test")

    assert composed.comparison == decomposed.comparison
    assert composed.display != decomposed.display


@pytest.mark.parametrize(
    "email",
    ["missing-at.example", ".start@example.test", "a..b@example.test", "a@bad_domain"],
)
def test_invalid_email_shapes_fail_without_account_lookup(email: str) -> None:
    with pytest.raises(EmailNormalizationError):
        normalize_email(email)


def test_tokens_are_purpose_separated_and_constant_shape() -> None:
    security = TokenSecurity("a" * 32)
    token = security.new_token()
    session_digest = security.digest("session", token)

    assert len(token) == 43
    assert len(session_digest) == 32
    assert security.matches("session", token, session_digest)
    assert not security.matches("csrf", token, session_digest)
    assert security.digest("session", "malformed") == b"\x00" * 32


def test_sensitive_schema_fields_are_excluded_from_repr() -> None:
    request = LoginRequest(
        email="student@example.test",
        password="correct horse battery staple",
    )
    response = NativeLoginResponse.model_validate(
        {
            "user": {
                "user_id": "00000000-0000-4000-8000-000000000001",
                "email": "student@example.test",
                "email_verified": False,
                "created_at": "2026-07-28T00:00:00Z",
            },
            "access_token": "A" * 43,
            "expires_at": "2026-07-29T00:00:00Z",
        }
    )

    assert request.password not in repr(request)
    assert response.access_token not in repr(response)


def test_production_session_cookie_has_required_security_attributes() -> None:
    settings = Settings.model_validate(
        {
            "app_environment": AppEnvironment.PRODUCTION,
            "cors_allowed_origins": ["https://app.invalid"],
            "use_development_predictor": False,
            "database_url": "postgresql+psycopg://test@localhost/test",
        }
    )
    response = Response()

    _set_session_cookie(
        response,
        name="qg_session",
        credential="A" * 43,
        max_age=3_600,
        settings=settings,
    )

    cookies = [
        value.decode("latin-1").casefold()
        for name, value in response.raw_headers
        if name == b"set-cookie"
    ]
    cookie = next(item for item in cookies if "; path=/api;" in item)
    legacy_deletion = next(item for item in cookies if "; path=/api/v1;" in item)
    assert "httponly" in cookie
    assert "secure" in cookie
    assert "samesite=lax" in cookie
    assert "path=/api" in cookie
    assert "max-age=3600" in cookie
    assert "max-age=0" in legacy_deletion
