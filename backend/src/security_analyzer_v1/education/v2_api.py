"""Private V2 education routes for minimized screenshot snapshots."""

from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response

from security_analyzer_v1.accounts.api import AccountRuntime
from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.api import (
    EducationApiError,
    apply_private_cache_headers,
)
from security_analyzer_v1.education.investigator import (
    DeterministicInvestigator,
    InvestigatorCatalogMismatchError,
)
from security_analyzer_v1.education.learning import (
    EducationalCatalogMismatchError,
    KnowledgeCheckAnswerError,
    KnowledgeCheckReferenceError,
    KnowledgeCheckService,
    NoEducationalSummaryError,
    TodayYouLearnedService,
)
from security_analyzer_v1.education.references import TEMPORARY_SESSION_HEADER
from security_analyzer_v1.education.schemas import (
    KnowledgeCheck,
    KnowledgeCheckAnswerRequest,
    KnowledgeCheckAnswerResult,
    TodayYouLearnedResponse,
)
from security_analyzer_v1.education.v2_schemas import (
    ScreenshotInvestigatorResponse,
)
from security_analyzer_v1.experience.api import _get_experience_snapshot
from security_analyzer_v1.ownership.access import resolve_request_access
from security_analyzer_v1.ownership.service import OwnershipNotFound, OwnershipService
from security_analyzer_v1.schemas import ErrorResponse


def _typed_error(*, code: str, message: str, status_code: int) -> EducationApiError:
    return EducationApiError(
        status_code=status_code,
        code=code,
        safe_message=message,
    )


def _not_available() -> EducationApiError:
    return _typed_error(
        status_code=404,
        code="analysis_not_available",
        message="That screenshot analysis is not available to this session.",
    )


def _education_unavailable() -> EducationApiError:
    return _typed_error(
        status_code=503,
        code="education_temporarily_unavailable",
        message="The educational report is temporarily unavailable.",
    )


def _invalid_answer() -> EducationApiError:
    return _typed_error(
        status_code=422,
        code="invalid_knowledge_check_answer",
        message="Choose an answer from the current Knowledge Check.",
    )


def _get_deterministic_investigator(request: Request) -> DeterministicInvestigator:
    return cast(
        DeterministicInvestigator,
        request.app.state.deterministic_investigator,
    )


def _get_knowledge_service(request: Request) -> KnowledgeCheckService:
    return cast(KnowledgeCheckService, request.app.state.knowledge_check_service)


def _get_today_service(request: Request) -> TodayYouLearnedService:
    return cast(TodayYouLearnedService, request.app.state.today_you_learned_service)


def get_owned_screenshot_snapshot(
    analysis_id: UUID,
    request: Request,
    temporary_session: Annotated[
        str | None,
        Header(alias=TEMPORARY_SESSION_HEADER),
    ] = None,
) -> TrustedScreenshotSnapshot:
    snapshot = _get_experience_snapshot(
        analysis_id,
        request,
        temporary_session,
    )
    if not isinstance(snapshot, TrustedScreenshotSnapshot):
        raise _not_available()
    return snapshot


def create_v2_education_router() -> APIRouter:
    router = APIRouter(prefix="/api/v2", tags=["V2 screenshot education"])

    @router.post(
        "/analyses/{analysis_id}/investigator",
        response_model=ScreenshotInvestigatorResponse,
        responses={404: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    )
    def investigate(
        response: Response,
        snapshot: TrustedScreenshotSnapshot = Depends(  # noqa: B008
            get_owned_screenshot_snapshot
        ),
        service: DeterministicInvestigator = Depends(  # noqa: B008
            _get_deterministic_investigator
        ),
    ) -> ScreenshotInvestigatorResponse:
        apply_private_cache_headers(response)
        try:
            result = service.investigate(snapshot)
        except InvestigatorCatalogMismatchError:
            raise _education_unavailable() from None
        if not isinstance(result, ScreenshotInvestigatorResponse):
            raise _education_unavailable()
        return result

    @router.get(
        "/analyses/{analysis_id}/knowledge-check",
        response_model=KnowledgeCheck,
        responses={404: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    )
    def get_knowledge_check(
        response: Response,
        snapshot: TrustedScreenshotSnapshot = Depends(  # noqa: B008
            get_owned_screenshot_snapshot
        ),
        service: KnowledgeCheckService = Depends(_get_knowledge_service),  # noqa: B008
    ) -> KnowledgeCheck:
        apply_private_cache_headers(response)
        try:
            return service.create(snapshot)
        except EducationalCatalogMismatchError:
            raise _education_unavailable() from None

    @router.post(
        "/analyses/{analysis_id}/knowledge-check/answer",
        response_model=KnowledgeCheckAnswerResult,
        responses={
            404: {"model": ErrorResponse},
            422: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
    )
    def answer_knowledge_check(
        payload: KnowledgeCheckAnswerRequest,
        request: Request,
        response: Response,
        snapshot: TrustedScreenshotSnapshot = Depends(  # noqa: B008
            get_owned_screenshot_snapshot
        ),
        service: KnowledgeCheckService = Depends(_get_knowledge_service),  # noqa: B008
    ) -> KnowledgeCheckAnswerResult:
        apply_private_cache_headers(response)
        try:
            result = service.answer(snapshot, payload)
        except (KnowledgeCheckReferenceError, KnowledgeCheckAnswerError):
            raise _invalid_answer() from None
        except EducationalCatalogMismatchError:
            raise _education_unavailable() from None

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
                try:
                    ownership.owned_screenshot_snapshot(
                        database_session,
                        owner=access.session,
                        analysis_id=snapshot.analysis_id,
                    )
                except OwnershipNotFound:
                    raise _not_available() from None
                ownership.record_attempt(
                    database_session,
                    owner=access.session,
                    analysis_id=snapshot.analysis_id,
                    check_id=result.check_id,
                    concept=result.concept_id,
                    selected_answer_id=result.selected_answer_id,
                    correct=result.correct,
                )
        return result

    @router.get(
        "/analyses/{analysis_id}/today-you-learned",
        response_model=TodayYouLearnedResponse,
        responses={404: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
    )
    def get_today_you_learned(
        response: Response,
        snapshot: TrustedScreenshotSnapshot = Depends(  # noqa: B008
            get_owned_screenshot_snapshot
        ),
        service: TodayYouLearnedService = Depends(_get_today_service),  # noqa: B008
    ) -> TodayYouLearnedResponse:
        apply_private_cache_headers(response)
        try:
            return service.build(snapshot)
        except (EducationalCatalogMismatchError, NoEducationalSummaryError):
            raise _education_unavailable() from None

    return router
