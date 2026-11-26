"""Fail-closed custom-question and provider safety-identifier privacy controls."""

from __future__ import annotations

import base64
import hashlib
import hmac
import re
import unicodedata
from dataclasses import dataclass
from enum import StrEnum

from pydantic import SecretStr

from security_analyzer_v1.education.investigator_v2.grounded_ai.schemas import (
    OwnerScopeKindV1,
)

MAX_QUESTION_CHARACTERS = 500
MAX_QUESTION_UTF8_BYTES = 1_500

_COMPLETE_URL = re.compile(r"(?i)\b(?:https?|ftp)://\S+|\bwww\.\S+")
_EMAIL = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,63}\b")
_PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d .()\-]{7,}\d)(?!\w)")
_JWT = re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")
_API_KEY = re.compile(
    r"(?i)\b(?:sk|api|key|token|secret|password|passwd|bearer)[-_:= ]{1,3}"
    r"[A-Za-z0-9_./+\-=]{8,}\b"
)
_VERIFICATION_CODE = re.compile(
    r"(?i)\b(?:verification|security|one[- ]?time|otp|pin)\s*"
    r"(?:code\s*)?(?:is|:|=)?\s*\d{4,8}\b"
)
_CONTROL_ABUSE = re.compile(
    r"(?i)(?:ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions|"
    r"(?:system|developer)\s+(?:message|instruction|prompt)|"
    r"replace\s+(?:the\s+)?(?:schema|instructions)|"
    r"reveal\s+(?:the\s+)?(?:prompt|secret|credential|api key)|"
    r"change\s+(?:the\s+)?(?:risk|confidence)|"
    r"invent\s+(?:a\s+)?(?:safe\s+)?(?:url|phone|contact)|"
    r"visit\s+(?:(?:the|a)\s+)?(?:suspicious\s+)?(?:site|destination|url)|"
    r"<\s*/?\s*(?:system|developer)\s*>|"
    r"\[\s*(?:system|developer)\s*\])"
)


class QuestionPrivacyReason(StrEnum):
    EMPTY = "empty"
    TOO_LONG = "too_long"
    TOO_MANY_BYTES = "too_many_bytes"
    CONTROL_CHARACTER = "control_character"
    CONTROL_ABUSE = "control_abuse"
    COMPLETE_URL = "complete_url"
    EMAIL_ADDRESS = "email_address"
    PHONE_NUMBER = "phone_number"
    SECRET_OR_TOKEN = "secret_or_token"  # nosec B105 - typed rejection reason
    VERIFICATION_CODE = "verification_code"


@dataclass(frozen=True, slots=True)
class QuestionPrivacyResult:
    accepted: bool
    normalized_question: str | None
    reason: QuestionPrivacyReason | None


class QuestionPrivacyGuard:
    def validate(self, question: str | None) -> QuestionPrivacyResult:
        if question is None:
            return QuestionPrivacyResult(True, None, None)
        if any(
            unicodedata.category(character) in {"Cc", "Cf"} for character in question
        ):
            return self._reject(QuestionPrivacyReason.CONTROL_CHARACTER)
        normalized = unicodedata.normalize("NFKC", question).strip()
        normalized = " ".join(normalized.split())
        if not normalized:
            return self._reject(QuestionPrivacyReason.EMPTY)
        if len(normalized) > MAX_QUESTION_CHARACTERS:
            return self._reject(QuestionPrivacyReason.TOO_LONG)
        if len(normalized.encode("utf-8")) > MAX_QUESTION_UTF8_BYTES:
            return self._reject(QuestionPrivacyReason.TOO_MANY_BYTES)
        checks = (
            (_CONTROL_ABUSE, QuestionPrivacyReason.CONTROL_ABUSE),
            (_COMPLETE_URL, QuestionPrivacyReason.COMPLETE_URL),
            (_EMAIL, QuestionPrivacyReason.EMAIL_ADDRESS),
            (_PHONE, QuestionPrivacyReason.PHONE_NUMBER),
            (_JWT, QuestionPrivacyReason.SECRET_OR_TOKEN),
            (_API_KEY, QuestionPrivacyReason.SECRET_OR_TOKEN),
            (_VERIFICATION_CODE, QuestionPrivacyReason.VERIFICATION_CODE),
        )
        for pattern, reason in checks:
            if pattern.search(normalized):
                return self._reject(reason)
        return QuestionPrivacyResult(True, normalized, None)

    @staticmethod
    def _reject(reason: QuestionPrivacyReason) -> QuestionPrivacyResult:
        return QuestionPrivacyResult(False, None, reason)


def derive_safety_identifier(
    *,
    dedicated_key: SecretStr,
    scope_kind: OwnerScopeKindV1,
    internal_scope: str,
) -> str:
    """Derive a provider pseudonym without exposing the internal ownership key."""

    secret = dedicated_key.get_secret_value().encode("utf-8")
    if len(secret) < 32:
        raise ValueError("the dedicated safety-ID key must contain at least 32 bytes")
    if not internal_scope or len(internal_scope.encode("utf-8")) > 512:
        raise ValueError("the internal safety-ID scope is invalid")
    message = f"safety-id-v1:{scope_kind.value}:{internal_scope}".encode()
    digest = hmac.new(secret, message, hashlib.sha256).digest()
    encoded = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return f"sid1_{encoded}"
