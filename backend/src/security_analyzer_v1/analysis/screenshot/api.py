"""Raw-body V2 screenshot endpoint with pre-body controls."""

from __future__ import annotations

from typing import cast

from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from security_analyzer_v1.accounts.api import AccountRuntime
from security_analyzer_v1.analysis.screenshot.admission import (
    ScreenshotAdmissionController,
    ScreenshotAdmissionError,
)
from security_analyzer_v1.analysis.screenshot.schemas import (
    ScreenshotAnalysisResult,
    WasExpected,
)
from security_analyzer_v1.analysis.screenshot.service import ScreenshotAnalysisProvider
from security_analyzer_v1.analysis.screenshot.snapshot import (
    ScreenshotReferenceStore,
    minimize_screenshot_result,
)
from security_analyzer_v1.config import Settings
from security_analyzer_v1.education.references import TEMPORARY_SESSION_HEADER
from security_analyzer_v1.ownership.access import resolve_request_access
from security_analyzer_v1.ownership.service import OwnershipService
from security_analyzer_v1.schemas import ErrorBody, ErrorResponse


def create_screenshot_router() -> APIRouter:
    router = APIRouter(prefix="/api/v2", tags=["screenshot analysis"])

    @router.post(
        "/analyses/screenshot",
        response_model=ScreenshotAnalysisResult,
        responses={
            403: {"model": ErrorResponse},
            413: {"model": ErrorResponse},
            415: {"model": ErrorResponse},
            422: {"model": ErrorResponse},
            429: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
    )
    async def analyze_screenshot(
        request: Request,
        response: Response,
        was_expected: WasExpected | None = None,
    ) -> ScreenshotAnalysisResult | JSONResponse:
        settings = cast(Settings, request.app.state.settings)
        if not settings.enable_screenshot_analysis:
            return _error_response(
                request,
                status_code=503,
                code="screenshot_analysis_disabled",
                message="Screenshot analysis is not enabled in this build.",
            )

        owner_key = _resolve_owner_key(request)
        admission = cast(
            ScreenshotAdmissionController,
            request.app.state.screenshot_admission,
        )
        try:
            admission.check_rate(owner_key)
            async with admission.admit_capacity():
                content_type = request.headers.get("content-type", "").split(";", 1)[0]
                if content_type.casefold() not in {"image/png", "image/jpeg"}:
                    return _error_response(
                        request,
                        status_code=415,
                        code="unsupported_media_type",
                        message="Choose a PNG or JPEG image.",
                    )
                raw = await request.body()
                provider = cast(
                    ScreenshotAnalysisProvider,
                    request.app.state.screenshot_analysis_provider,
                )
                result = await provider.analyze(raw, content_type, was_expected)
        except ScreenshotAdmissionError as error:
            return _error_response(
                request,
                status_code=429,
                code=error.code,
                message=error.safe_message,
                retry_after=error.retry_after,
            )
        _retain_result(request, response, result)
        return result

    return router


def _resolve_owner_key(request: Request) -> str:
    public_identity = getattr(request.state, "public_admission_identity", None)
    if isinstance(public_identity, str):
        # Public guest requests are keyed by the trusted proxy peer, not by an
        # arbitrary temporary-session header or a shared first-visitor bucket.
        return f"public:{public_identity}"
    runtime = cast(AccountRuntime | None, request.app.state.account_runtime)
    if runtime is not None:
        with runtime.database.session() as database_session:
            access = resolve_request_access(
                request,
                database_session,
                runtime,
                mutation=True,
            )
            return f"session:{access.session.id}"
    temporary = request.headers.get(TEMPORARY_SESSION_HEADER)
    return f"temporary:{temporary}" if temporary else "temporary:local-anonymous"


def _retain_result(
    request: Request,
    response: Response,
    result: ScreenshotAnalysisResult,
) -> None:
    runtime = cast(AccountRuntime | None, request.app.state.account_runtime)
    ownership = cast(OwnershipService | None, request.app.state.ownership_service)
    if runtime is not None and ownership is not None:
        with runtime.database.session() as database_session:
            access = resolve_request_access(
                request,
                database_session,
                runtime,
                mutation=True,
            )
            ownership.retain_screenshot(
                database_session,
                owner=access.session,
                result=result,
            )
        return
    store = cast(
        ScreenshotReferenceStore,
        request.app.state.screenshot_reference_store,
    )
    session_identifier = store.resolve_session(
        request.headers.get(TEMPORARY_SESSION_HEADER)
    )
    store.put(session_identifier, minimize_screenshot_result(result))
    response.headers[TEMPORARY_SESSION_HEADER] = session_identifier


def _error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    retry_after: int | None = None,
) -> JSONResponse:
    headers = {"Retry-After": str(retry_after)} if retry_after is not None else None
    payload = ErrorResponse(
        error=ErrorBody(
            code=code,
            message=message,
            request_id=getattr(request.state, "request_id", "unavailable"),
        )
    )
    return JSONResponse(
        status_code=status_code,
        content=payload.model_dump(mode="json"),
        headers=headers,
    )
