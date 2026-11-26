"""Explicit Web/native account transports and cookie/CSRF boundaries."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Annotated, cast

from fastapi import APIRouter, Depends, Header, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.audit import SecurityAuditService
from security_analyzer_v1.accounts.rate_limits import RateLimiter, RateLimitExceeded
from security_analyzer_v1.accounts.schemas import (
    AccountDeletionRequest,
    AnonymousNativeBootstrapResponse,
    AnonymousWebBootstrapResponse,
    CurrentUserResponse,
    EmailVerificationCompleteRequest,
    EmailVerificationRequest,
    GenericAccountResponse,
    LoginRequest,
    NativeLoginResponse,
    PasswordResetCompleteRequest,
    PasswordResetRequest,
    RegistrationRequest,
    WebLoginResponse,
)
from security_analyzer_v1.accounts.security import (
    EmailNormalizationError,
    PasswordPolicyError,
    normalize_email,
)
from security_analyzer_v1.accounts.service import (
    AccountService,
    ActionTokenInvalid,
    AuthenticationFailed,
)
from security_analyzer_v1.config import Settings
from security_analyzer_v1.persistence.database import Database
from security_analyzer_v1.persistence.models import SessionRecord, UserRecord
from security_analyzer_v1.persistence.repositories import UserRepository
from security_analyzer_v1.schemas import ErrorBody, ErrorResponse

WEB_SESSION_COOKIE = "qg_session"
WEB_ANONYMOUS_COOKIE = "qg_anonymous"
WEB_SESSION_COOKIE_PATH = "/api"
LEGACY_WEB_SESSION_COOKIE_PATH = "/api/v1"
CSRF_HEADER = "X-CSRF-Token"
AUTHORIZATION_HEADER = "Authorization"
PRIVATE_ACCOUNT_CACHE_CONTROL = "private, no-store, max-age=0"


@dataclass(frozen=True, slots=True)
class AccountRuntime:
    database: Database
    service: AccountService
    limiter: RateLimiter
    audit: SecurityAuditService
    settings: Settings


class AccountApiError(RuntimeError):
    def __init__(self, *, status_code: int, code: str, message: str) -> None:
        super().__init__(code)
        self.status_code = status_code
        self.code = code
        self.safe_message = message


def account_api_error_response(request: Request, exception: Exception) -> JSONResponse:
    error = cast(AccountApiError, exception)
    payload = ErrorResponse(
        error=ErrorBody(
            code=error.code,
            message=error.safe_message,
            request_id=getattr(request.state, "request_id", "unavailable"),
            details=[],
        )
    )
    response = JSONResponse(
        status_code=error.status_code,
        content=payload.model_dump(mode="json"),
    )
    response.headers["Cache-Control"] = PRIVATE_ACCOUNT_CACHE_CONTROL
    response.headers["Pragma"] = "no-cache"
    return response


def _get_runtime(request: Request) -> AccountRuntime:
    runtime = getattr(request.app.state, "account_runtime", None)
    if runtime is None:
        raise AccountApiError(
            status_code=404,
            code="account_system_disabled",
            message="Account features are not available in this environment.",
        )
    return cast(AccountRuntime, runtime)


def _get_session(
    runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
) -> Iterator[Session]:
    with runtime.database.session() as session:
        yield session


def _client_subject(request: Request) -> str:
    return request.client.host if request.client is not None else "unavailable"


def _limit(
    session: Session,
    runtime: AccountRuntime,
    *,
    purpose: str,
    subject: str,
) -> None:
    try:
        runtime.limiter.check(session, purpose=purpose, subject=subject)
    except RateLimitExceeded:
        runtime.audit.record(
            session,
            category="rate_limit_activation",
            outcome="limited",
        )
        session.commit()
        raise AccountApiError(
            status_code=429,
            code="try_again_later",
            message="Please wait a little before trying again.",
        ) from None


def _bearer_token(header: str | None) -> str | None:
    if header is None:
        return None
    scheme, separator, value = header.partition(" ")
    if not separator or scheme != "Bearer" or not value or " " in value:
        return None
    return value


def _resolve_web(
    request: Request,
    session: Session,
    runtime: AccountRuntime,
    *,
    kind: str,
) -> SessionRecord | None:
    cookie_name = (
        WEB_SESSION_COOKIE if kind == "authenticated" else WEB_ANONYMOUS_COOKIE
    )
    return runtime.service.resolve_session(
        session,
        credential=request.cookies.get(cookie_name),
        transport="web",
        required_kind=kind,
    )


def _require_web_authenticated(
    request: Request,
    session: Session,
    runtime: AccountRuntime,
    csrf_token: str | None,
) -> SessionRecord:
    record = _resolve_web(
        request,
        session,
        runtime,
        kind="authenticated",
    )
    if record is None:
        raise _authentication_required()
    if not runtime.service.validate_csrf(record, csrf_token):
        raise AccountApiError(
            status_code=403,
            code="csrf_validation_failed",
            message="Refresh the page and try that action again.",
        )
    return record


def _require_native_authenticated(
    authorization: str | None,
    session: Session,
    runtime: AccountRuntime,
) -> SessionRecord:
    record = runtime.service.resolve_session(
        session,
        credential=_bearer_token(authorization),
        transport="native",
        required_kind="authenticated",
    )
    if record is None:
        raise _authentication_required()
    return record


def _authentication_required() -> AccountApiError:
    return AccountApiError(
        status_code=401,
        code="authentication_required",
        message="Sign in again to continue.",
    )


def _user_for_session(session: Session, record: SessionRecord) -> UserRecord:
    if record.user_id is None:  # pragma: no cover - database constraint
        raise _authentication_required()
    user = UserRepository(session).by_id(record.user_id)
    if user is None:
        raise _authentication_required()
    return user


def _set_session_cookie(
    response: Response,
    *,
    name: str,
    credential: str,
    max_age: int,
    settings: Settings,
) -> None:
    response.delete_cookie(
        key=name,
        httponly=True,
        secure=settings.secure_cookies,
        samesite="lax",
        path=LEGACY_WEB_SESSION_COOKIE_PATH,
    )
    response.set_cookie(
        key=name,
        value=credential,
        max_age=max_age,
        httponly=True,
        secure=settings.secure_cookies,
        samesite="lax",
        path=WEB_SESSION_COOKIE_PATH,
    )


def _delete_web_cookies(response: Response, settings: Settings) -> None:
    secure = settings.secure_cookies
    for name in (WEB_SESSION_COOKIE, WEB_ANONYMOUS_COOKIE):
        for path in (WEB_SESSION_COOKIE_PATH, LEGACY_WEB_SESSION_COOKIE_PATH):
            response.delete_cookie(
                key=name,
                httponly=True,
                secure=secure,
                samesite="lax",
                path=path,
            )


def _delete_web_authenticated_cookie(response: Response, settings: Settings) -> None:
    for path in (WEB_SESSION_COOKIE_PATH, LEGACY_WEB_SESSION_COOKIE_PATH):
        response.delete_cookie(
            key=WEB_SESSION_COOKIE,
            httponly=True,
            secure=settings.secure_cookies,
            samesite="lax",
            path=path,
        )


def create_account_router() -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["accounts"])

    @router.post(
        "/anonymous/web",
        response_model=AnonymousWebBootstrapResponse,
        responses={429: {"model": ErrorResponse}},
    )
    def bootstrap_web_anonymous(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> AnonymousWebBootstrapResponse:
        _limit(
            session,
            runtime,
            purpose="anonymous_bootstrap",
            subject=_client_subject(request),
        )
        existing = _resolve_web(request, session, runtime, kind="anonymous")
        if existing is not None:
            runtime.service.logout(session, record=existing)
        grant = runtime.service.create_anonymous_session(session, transport="web")
        if grant.csrf_token is None:  # pragma: no cover - service invariant
            raise RuntimeError("Web sessions must include CSRF protection")
        _set_session_cookie(
            response,
            name=WEB_ANONYMOUS_COOKIE,
            credential=grant.credential,
            max_age=runtime.settings.anonymous_session_ttl_seconds,
            settings=runtime.settings,
        )
        response.headers["Cache-Control"] = PRIVATE_ACCOUNT_CACHE_CONTROL
        return AnonymousWebBootstrapResponse(
            csrf_token=grant.csrf_token,
            expires_at=grant.record.expires_at,
        )

    @router.post(
        "/anonymous/native",
        response_model=AnonymousNativeBootstrapResponse,
        responses={429: {"model": ErrorResponse}},
    )
    def bootstrap_native_anonymous(
        request: Request,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> AnonymousNativeBootstrapResponse:
        _limit(
            session,
            runtime,
            purpose="anonymous_bootstrap",
            subject=_client_subject(request),
        )
        grant = runtime.service.create_anonymous_session(session, transport="native")
        return AnonymousNativeBootstrapResponse(
            access_token=grant.credential,
            expires_at=grant.record.expires_at,
        )

    @router.post(
        "/anonymous/web/session",
        response_model=AnonymousWebBootstrapResponse,
    )
    def restore_web_anonymous(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> AnonymousWebBootstrapResponse:
        record = _resolve_web(request, session, runtime, kind="anonymous")
        if record is None:
            raise _authentication_required()
        csrf_token = runtime.service.refresh_csrf(record)
        response.headers["Cache-Control"] = PRIVATE_ACCOUNT_CACHE_CONTROL
        return AnonymousWebBootstrapResponse(
            csrf_token=csrf_token,
            expires_at=record.expires_at,
        )

    @router.post(
        "/auth/register",
        response_model=GenericAccountResponse,
        status_code=202,
        responses={422: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
    )
    def register(
        payload: RegistrationRequest,
        request: Request,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        _limit(
            session,
            runtime,
            purpose="registration",
            subject=_client_subject(request),
        )
        try:
            runtime.service.register(
                session,
                email=payload.email,
                password=payload.password,
            )
        except IntegrityError:
            session.rollback()
        except (EmailNormalizationError, PasswordPolicyError):
            raise AccountApiError(
                status_code=422,
                code="invalid_registration",
                message="Check the email and password requirements and try again.",
            ) from None
        return GenericAccountResponse(
            message=(
                "If an account can be created for this address, it is ready. "
                "Sign in using the same email and password."
            )
        )

    @router.post(
        "/auth/email-verification/request",
        response_model=GenericAccountResponse,
        status_code=202,
        responses={429: {"model": ErrorResponse}},
    )
    def request_email_verification(
        payload: EmailVerificationRequest,
        request: Request,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        _limit(
            session,
            runtime,
            purpose="verification_message",
            subject=_client_subject(request),
        )
        runtime.service.request_verification_message(session, email=payload.email)
        return GenericAccountResponse(
            message=(
                "If that address can receive a verification message, check its "
                "email for the next step."
            )
        )

    @router.post(
        "/auth/web/login",
        response_model=WebLoginResponse,
        responses={401: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
    )
    def login_web(
        payload: LoginRequest,
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> WebLoginResponse:
        _limit(session, runtime, purpose="login_ip", subject=_client_subject(request))
        try:
            normalized_subject = normalize_email(payload.email).comparison
        except EmailNormalizationError:
            normalized_subject = payload.email.casefold()
        _limit(
            session,
            runtime,
            purpose="login_account",
            subject=normalized_subject,
        )
        previous = tuple(
            item
            for item in (_resolve_web(request, session, runtime, kind="authenticated"),)
            if item is not None
        )
        try:
            grant, user = runtime.service.login(
                session,
                email=payload.email,
                password=payload.password,
                transport="web",
                sessions_to_revoke=previous,
            )
        except AuthenticationFailed:
            session.commit()
            raise AccountApiError(
                status_code=401,
                code="invalid_credentials",
                message="The email or password was not accepted.",
            ) from None
        if grant.csrf_token is None:  # pragma: no cover - service invariant
            raise RuntimeError("Web sessions must include CSRF protection")
        _set_session_cookie(
            response,
            name=WEB_SESSION_COOKIE,
            credential=grant.credential,
            max_age=runtime.settings.authenticated_session_ttl_seconds,
            settings=runtime.settings,
        )
        response.headers["Cache-Control"] = PRIVATE_ACCOUNT_CACHE_CONTROL
        return WebLoginResponse(
            user=runtime.service.user_summary(user),
            csrf_token=grant.csrf_token,
            expires_at=grant.record.expires_at,
        )

    @router.post(
        "/auth/native/login",
        response_model=NativeLoginResponse,
        responses={401: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
    )
    def login_native(
        payload: LoginRequest,
        request: Request,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> NativeLoginResponse:
        _limit(session, runtime, purpose="login_ip", subject=_client_subject(request))
        try:
            normalized_subject = normalize_email(payload.email).comparison
        except EmailNormalizationError:
            normalized_subject = payload.email.casefold()
        _limit(
            session,
            runtime,
            purpose="login_account",
            subject=normalized_subject,
        )
        try:
            grant, user = runtime.service.login(
                session,
                email=payload.email,
                password=payload.password,
                transport="native",
            )
        except AuthenticationFailed:
            session.commit()
            raise AccountApiError(
                status_code=401,
                code="invalid_credentials",
                message="The email or password was not accepted.",
            ) from None
        return NativeLoginResponse(
            user=runtime.service.user_summary(user),
            access_token=grant.credential,
            expires_at=grant.record.expires_at,
        )

    @router.get("/auth/web/me", response_model=CurrentUserResponse)
    def current_web_user(
        request: Request,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> CurrentUserResponse:
        record = _resolve_web(request, session, runtime, kind="authenticated")
        if record is None:
            raise _authentication_required()
        return CurrentUserResponse(
            user=runtime.service.user_summary(_user_for_session(session, record)),
            session_expires_at=record.expires_at,
        )

    @router.post("/auth/web/session", response_model=WebLoginResponse)
    def restore_web_authenticated_session(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> WebLoginResponse:
        record = _resolve_web(request, session, runtime, kind="authenticated")
        if record is None:
            raise _authentication_required()
        csrf_token = runtime.service.refresh_csrf(record)
        response.headers["Cache-Control"] = PRIVATE_ACCOUNT_CACHE_CONTROL
        return WebLoginResponse(
            user=runtime.service.user_summary(_user_for_session(session, record)),
            csrf_token=csrf_token,
            expires_at=record.expires_at,
        )

    @router.get("/auth/native/me", response_model=CurrentUserResponse)
    def current_native_user(
        authorization: Annotated[
            str | None,
            Header(alias=AUTHORIZATION_HEADER),
        ] = None,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> CurrentUserResponse:
        record = _require_native_authenticated(authorization, session, runtime)
        return CurrentUserResponse(
            user=runtime.service.user_summary(_user_for_session(session, record)),
            session_expires_at=record.expires_at,
        )

    @router.post("/auth/web/logout", response_model=GenericAccountResponse)
    def logout_web(
        request: Request,
        response: Response,
        csrf_token: Annotated[str | None, Header(alias=CSRF_HEADER)] = None,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        record = _require_web_authenticated(
            request,
            session,
            runtime,
            csrf_token,
        )
        runtime.service.logout(session, record=record)
        _delete_web_authenticated_cookie(response, runtime.settings)
        return GenericAccountResponse(message="You are signed out.")

    @router.post("/auth/native/logout", response_model=GenericAccountResponse)
    def logout_native(
        authorization: Annotated[
            str | None,
            Header(alias=AUTHORIZATION_HEADER),
        ] = None,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        record = _require_native_authenticated(authorization, session, runtime)
        runtime.service.logout(session, record=record)
        return GenericAccountResponse(message="You are signed out.")

    @router.post(
        "/auth/password-reset/request",
        response_model=GenericAccountResponse,
        status_code=202,
    )
    def request_password_reset(
        payload: PasswordResetRequest,
        request: Request,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        _limit(
            session,
            runtime,
            purpose="password_reset",
            subject=_client_subject(request),
        )
        runtime.service.request_password_reset(session, email=payload.email)
        return GenericAccountResponse(
            message=(
                "If that address can receive a reset, check its email for the "
                "next step."
            )
        )

    @router.post(
        "/auth/password-reset/complete",
        response_model=GenericAccountResponse,
    )
    def complete_password_reset(
        payload: PasswordResetCompleteRequest,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        try:
            runtime.service.complete_password_reset(
                session,
                raw_token=payload.token,
                new_password=payload.new_password,
            )
        except ActionTokenInvalid:
            raise AccountApiError(
                status_code=422,
                code="action_code_invalid",
                message="That one-time code is invalid or has expired.",
            ) from None
        return GenericAccountResponse(
            message="Your password was updated. Sign in with the new password."
        )

    @router.post(
        "/auth/email-verification/complete",
        response_model=GenericAccountResponse,
    )
    def complete_email_verification(
        payload: EmailVerificationCompleteRequest,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        try:
            runtime.service.complete_verification(session, raw_token=payload.token)
        except ActionTokenInvalid:
            raise AccountApiError(
                status_code=422,
                code="action_code_invalid",
                message="That one-time code is invalid or has expired.",
            ) from None
        return GenericAccountResponse(message="Your email is verified.")

    @router.post(
        "/auth/web/account-deletion",
        response_model=GenericAccountResponse,
        status_code=202,
    )
    def delete_web_account(
        payload: AccountDeletionRequest,
        request: Request,
        response: Response,
        csrf_token: Annotated[str | None, Header(alias=CSRF_HEADER)] = None,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        record = _require_web_authenticated(
            request,
            session,
            runtime,
            csrf_token,
        )
        try:
            runtime.service.delete_account(
                session,
                user=_user_for_session(session, record),
                password=payload.password,
            )
        except AuthenticationFailed:
            raise AccountApiError(
                status_code=401,
                code="invalid_credentials",
                message="The password was not accepted.",
            ) from None
        _delete_web_cookies(response, runtime.settings)
        return GenericAccountResponse(message="Your account data was deleted.")

    @router.post(
        "/auth/native/account-deletion",
        response_model=GenericAccountResponse,
        status_code=202,
    )
    def delete_native_account(
        payload: AccountDeletionRequest,
        authorization: Annotated[
            str | None,
            Header(alias=AUTHORIZATION_HEADER),
        ] = None,
        runtime: AccountRuntime = Depends(_get_runtime),  # noqa: B008
        session: Session = Depends(_get_session),  # noqa: B008
    ) -> GenericAccountResponse:
        record = _require_native_authenticated(authorization, session, runtime)
        try:
            runtime.service.delete_account(
                session,
                user=_user_for_session(session, record),
                password=payload.password,
            )
        except AuthenticationFailed:
            raise AccountApiError(
                status_code=401,
                code="invalid_credentials",
                message="The password was not accepted.",
            ) from None
        return GenericAccountResponse(message="Your account data was deleted.")

    return router
