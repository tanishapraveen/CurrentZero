"""Thin private V2 route over deterministic result-experience composition."""

from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response
from pydantic import ValidationError

from security_analyzer_v1.accounts.api import AccountRuntime
from security_analyzer_v1.analysis.screenshot.snapshot import (
    ScreenshotReferenceStore,
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.api import (
    EducationApiError,
    apply_private_cache_headers,
)
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    AnalysisReferenceStore,
    TrustedAnalysisSnapshot,
)
from security_analyzer_v1.experience.governance import (
    ResultExperienceGroundingError,
    ResultExperienceMalformedError,
    ResultExperienceUnavailableError,
    ResultExperienceUnsupportedStateError,
)
from security_analyzer_v1.experience.schemas import ResultExperienceResponse
from security_analyzer_v1.experience.service import ResultExperienceService
from security_analyzer_v1.ownership.access import resolve_request_access
from security_analyzer_v1.ownership.service import OwnershipNotFound, OwnershipService
from security_analyzer_v1.schemas import ErrorResponse


def _get_service(request: Request) -> ResultExperienceService:
    return cast(ResultExperienceService, request.app.state.result_experience_service)


def _typed_error(*, code: str, message: str, status_code: int) -> EducationApiError:
    return EducationApiError(
        status_code=status_code,
        code=code,
        safe_message=message,
    )


def _get_experience_snapshot(
    analysis_id: UUID,
    request: Request,
    temporary_session: Annotated[
        str | None,
        Header(alias=TEMPORARY_SESSION_HEADER),
    ] = None,
) -> TrustedAnalysisSnapshot | TrustedScreenshotSnapshot:
    runtime = cast(AccountRuntime | None, request.app.state.account_runtime)
    ownership = cast(OwnershipService | None, request.app.state.ownership_service)
    if runtime is not None and ownership is not None:
        with runtime.database.session() as database_session:
            access = resolve_request_access(
                request,
                database_session,
                runtime,
                mutation=False,
            )
            try:
                return ownership.owned_screenshot_snapshot(
                    database_session,
                    owner=access.session,
                    analysis_id=analysis_id,
                )
            except OwnershipNotFound:
                try:
                    return ownership.owned_snapshot(
                        database_session,
                        owner=access.session,
                        analysis_id=analysis_id,
                    )
                except OwnershipNotFound:
                    raise _typed_error(
                        status_code=404,
                        code="analysis_not_available",
                        message="That analysis is not available to this session.",
                    ) from None
    screenshot_store = cast(
        ScreenshotReferenceStore,
        request.app.state.screenshot_reference_store,
    )
    screenshot = screenshot_store.get(temporary_session, analysis_id)
    if screenshot is not None:
        return screenshot
    store = cast(AnalysisReferenceStore, request.app.state.education_reference_store)
    snapshot = store.get(temporary_session, analysis_id)
    if snapshot is None:
        raise _typed_error(
            status_code=404,
            code="analysis_not_available",
            message="That analysis is not available to this session.",
        )
    return snapshot


def create_result_experience_router() -> APIRouter:
    router = APIRouter(prefix="/api/v2")

    @router.post(
        "/analyses/{analysis_id}/result-experience",
        response_model=ResultExperienceResponse,
        responses={
            404: {"model": ErrorResponse},
            409: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
        tags=["result-experience"],
    )
    def compose_result_experience(
        response: Response,
        snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot = Depends(  # noqa: B008
            _get_experience_snapshot
        ),
        service: ResultExperienceService = Depends(_get_service),  # noqa: B008
    ) -> ResultExperienceResponse:
        apply_private_cache_headers(response)
        try:
            return service.compose(snapshot)
        except ResultExperienceUnsupportedStateError:
            raise _typed_error(
                status_code=409,
                code="result_experience_unsupported_state",
                message=(
                    "This analysis state does not support an educational result "
                    "experience."
                ),
            ) from None
        except ResultExperienceGroundingError:
            raise _typed_error(
                status_code=503,
                code="result_experience_grounding_failed",
                message="The educational result could not be safely grounded.",
            ) from None
        except (ResultExperienceMalformedError, ValidationError):
            raise _typed_error(
                status_code=503,
                code="result_experience_malformed",
                message="The educational result is temporarily unavailable.",
            ) from None
        except ResultExperienceUnavailableError:
            raise _typed_error(
                status_code=503,
                code="result_experience_unavailable",
                message="The educational result is temporarily unavailable.",
            ) from None

    return router
