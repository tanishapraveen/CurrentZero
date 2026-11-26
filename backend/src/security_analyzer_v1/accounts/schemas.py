"""Strongly typed public account and session contracts."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, StringConstraints, field_validator

from security_analyzer_v1.schemas import StrictModel

ACCOUNT_SCHEMA_VERSION = "1.1.0"

EmailText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=3, max_length=320),
]
PasswordText = Annotated[
    str,
    StringConstraints(strip_whitespace=False, min_length=8, max_length=256),
]
OpaqueToken = Annotated[
    str,
    StringConstraints(
        strip_whitespace=False,
        min_length=43,
        max_length=43,
        pattern=r"^[A-Za-z0-9_-]{43}$",
    ),
]


class PasswordValidatedModel(StrictModel):
    @field_validator("password", "new_password", check_fields=False)
    @classmethod
    def validate_password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > 1_024:
            raise ValueError("Password must use no more than 1,024 UTF-8 bytes")
        return value


class RegistrationRequest(PasswordValidatedModel):
    email: EmailText
    password: PasswordText = Field(repr=False)


class LoginRequest(PasswordValidatedModel):
    email: EmailText
    password: PasswordText = Field(repr=False)


class PasswordResetRequest(StrictModel):
    email: EmailText


class EmailVerificationRequest(StrictModel):
    email: EmailText


class PasswordResetCompleteRequest(PasswordValidatedModel):
    token: OpaqueToken = Field(repr=False)
    new_password: PasswordText = Field(repr=False)


class EmailVerificationCompleteRequest(StrictModel):
    token: OpaqueToken = Field(repr=False)


class AccountDeletionRequest(PasswordValidatedModel):
    password: PasswordText = Field(repr=False)


class UserSummary(StrictModel):
    user_id: UUID
    email: str
    email_verified: bool
    created_at: datetime


class GenericAccountResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    message: str


class AnonymousWebBootstrapResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    csrf_token: OpaqueToken = Field(repr=False)
    expires_at: datetime


class AnonymousNativeBootstrapResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    access_token: OpaqueToken = Field(repr=False)
    token_type: Literal["Bearer"] = "Bearer"
    expires_at: datetime


class WebLoginResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    user: UserSummary
    csrf_token: OpaqueToken = Field(repr=False)
    expires_at: datetime


class NativeLoginResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    user: UserSummary
    access_token: OpaqueToken = Field(repr=False)
    token_type: Literal["Bearer"] = "Bearer"
    expires_at: datetime


class CurrentUserResponse(StrictModel):
    schema_version: Literal["1.1.0"] = "1.1.0"
    user: UserSummary
    session_expires_at: datetime
