"""Password, email, opaque-token, and CSRF security primitives."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import unicodedata
from dataclasses import dataclass

import idna
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

TOKEN_BYTES = 32
TOKEN_LENGTH = 43
PASSWORD_MIN_CHARACTERS = 8
PASSWORD_MAX_CHARACTERS = 256
PASSWORD_MAX_UTF8_BYTES = 1_024


class EmailNormalizationError(ValueError):
    """The address cannot be represented by the documented comparison policy."""


class PasswordPolicyError(ValueError):
    """The exact supplied password is outside the approved bounds."""


@dataclass(frozen=True, slots=True)
class NormalizedEmail:
    display: str
    comparison: str


def normalize_email(value: str) -> NormalizedEmail:
    display = unicodedata.normalize("NFC", value.strip())
    if not display or len(display) > 320 or display.count("@") != 1:
        raise EmailNormalizationError("Enter a valid email address")
    local, domain = display.rsplit("@", maxsplit=1)
    if not local or len(local) > 64 or not domain or domain.endswith("."):
        raise EmailNormalizationError("Enter a valid email address")
    if (
        local.startswith(".")
        or local.endswith(".")
        or ".." in local
        or any(character.isspace() or ord(character) < 32 for character in display)
        or any(character in '"(),:;<>[\\]' for character in local)
    ):
        raise EmailNormalizationError("Enter a valid email address")
    try:
        ascii_domain = idna.encode(
            domain,
            uts46=True,
            std3_rules=True,
        ).decode("ascii")
    except idna.IDNAError as error:
        raise EmailNormalizationError("Enter a valid email address") from error
    comparison = (
        f"{unicodedata.normalize('NFC', local).casefold()}@{ascii_domain.lower()}"
    )
    if len(comparison) > 320:
        raise EmailNormalizationError("Enter a valid email address")
    return NormalizedEmail(display=display, comparison=comparison)


def validate_exact_password(value: str) -> str:
    if not PASSWORD_MIN_CHARACTERS <= len(value) <= PASSWORD_MAX_CHARACTERS:
        raise PasswordPolicyError(
            "Password must contain between 8 and 256 Unicode characters"
        )
    if len(value.encode("utf-8")) > PASSWORD_MAX_UTF8_BYTES:
        raise PasswordPolicyError("Password must use no more than 1,024 UTF-8 bytes")
    return value


class PasswordService:
    def __init__(self, hasher: PasswordHasher | None = None) -> None:
        self._hasher = hasher or PasswordHasher()
        self._dummy_hash = self._hasher.hash(secrets.token_urlsafe(32))

    def hash(self, password: str) -> str:
        return self._hasher.hash(validate_exact_password(password))

    def verify(self, password_hash: str | None, password: str) -> bool:
        validate_exact_password(password)
        candidate_hash = password_hash or self._dummy_hash
        try:
            matched = self._hasher.verify(candidate_hash, password)
        except (InvalidHashError, VerificationError, VerifyMismatchError):
            return False
        return bool(password_hash is not None and matched)

    def needs_rehash(self, password_hash: str) -> bool:
        return self._hasher.check_needs_rehash(password_hash)


class TokenSecurity:
    def __init__(self, secret: str) -> None:
        secret_bytes = secret.encode("utf-8")
        if len(secret_bytes) < 32:
            raise ValueError(
                "Authentication secret must contain at least 32 UTF-8 bytes"
            )
        self._secret = secret_bytes

    @staticmethod
    def new_token() -> str:
        token = secrets.token_urlsafe(TOKEN_BYTES)
        if len(token) != TOKEN_LENGTH:  # pragma: no cover
            raise RuntimeError("Secure token generator returned an unexpected shape")
        return token

    def digest(self, purpose: str, token: str) -> bytes:
        if len(token) != TOKEN_LENGTH:
            return b"\x00" * 32
        return hmac.new(
            self._secret,
            f"{purpose}:{token}".encode("ascii"),
            hashlib.sha256,
        ).digest()

    def matches(self, purpose: str, token: str, expected: bytes) -> bool:
        return hmac.compare_digest(self.digest(purpose, token), expected)

    def pseudonym(self, purpose: str, value: str) -> bytes:
        return hmac.new(
            self._secret,
            f"pseudonym:{purpose}:{value}".encode(),
            hashlib.sha256,
        ).digest()
