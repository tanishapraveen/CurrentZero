"""Explicit credential resolution for shared analysis and education routes."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request
from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.api import (
    AUTHORIZATION_HEADER,
    CSRF_HEADER,
    WEB_ANONYMOUS_COOKIE,
    WEB_SESSION_COOKIE,
    AccountApiError,
    AccountRuntime,
)
from security_analyzer_v1.persistence.models import SessionRecord

NATIVE_ANONYMOUS_HEADER = "X-Anonymous-Authorization"


@dataclass(frozen=True, slots=True)
class RequestAccess:
    session: SessionRecord
    transport: str


def _bearer(value: str | None) -> str | None:
    if value is None:
        return None
    scheme, separator, credential = value.partition(" ")
    if not separator or scheme != "Bearer" or not credential or " " in credential:
        return None
    return credential


def _authentication_required() -> AccountApiError:
    return AccountApiError(
        status_code=401,
        code="session_required",
        message="Start or refresh your session and try again.",
    )


def resolve_request_access(
    request: Request,
    database_session: Session,
    runtime: AccountRuntime,
    *,
    mutation: bool,
) -> RequestAccess:
    """Resolve native only from Authorization; otherwise resolve Web cookies."""

    authorization = request.headers.get(AUTHORIZATION_HEADER)
    if authorization is not None:
        record = runtime.service.resolve_session(
            database_session,
            credential=_bearer(authorization),
            transport="native",
        )
        if record is None:
            raise _authentication_required()
        return RequestAccess(session=record, transport="native")

    record = runtime.service.resolve_session(
        database_session,
        credential=request.cookies.get(WEB_SESSION_COOKIE),
        transport="web",
        required_kind="authenticated",
    )
    if record is None:
        record = runtime.service.resolve_session(
            database_session,
            credential=request.cookies.get(WEB_ANONYMOUS_COOKIE),
            transport="web",
            required_kind="anonymous",
        )
    if record is None:
        raise _authentication_required()
    if mutation and not runtime.service.validate_csrf(
        record,
        request.headers.get(CSRF_HEADER),
    ):
        raise AccountApiError(
            status_code=403,
            code="csrf_validation_failed",
            message="Refresh the page and try that action again.",
        )
    return RequestAccess(session=record, transport="web")


def require_authenticated_access(
    request: Request,
    database_session: Session,
    runtime: AccountRuntime,
    *,
    mutation: bool,
) -> RequestAccess:
    access = resolve_request_access(
        request,
        database_session,
        runtime,
        mutation=mutation,
    )
    if access.session.session_kind != "authenticated":
        raise AccountApiError(
            status_code=401,
            code="authentication_required",
            message="Sign in to continue.",
        )
    return access


def resolve_transfer_anonymous_session(
    request: Request,
    database_session: Session,
    runtime: AccountRuntime,
    authenticated_access: RequestAccess,
) -> SessionRecord:
    if authenticated_access.transport == "native":
        credential = _bearer(request.headers.get(NATIVE_ANONYMOUS_HEADER))
        transport = "native"
    else:
        credential = request.cookies.get(WEB_ANONYMOUS_COOKIE)
        transport = "web"
    record = runtime.service.resolve_session(
        database_session,
        credential=credential,
        transport=transport,
        required_kind="anonymous",
    )
    if record is None:
        raise AccountApiError(
            status_code=404,
            code="anonymous_activity_not_available",
            message="No transferable anonymous activity is available in this session.",
        )
    return record
