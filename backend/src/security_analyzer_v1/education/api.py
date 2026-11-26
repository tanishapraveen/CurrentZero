"""Thin Sprint 4 education routes with ownership and cache boundaries."""

from __future__ import annotations

from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response
from fastapi.responses import JSONResponse

from security_analyzer_v1.accounts.api import AccountRuntime
from security_analyzer_v1.education.catalog import EducationCatalog
from security_analyzer_v1.education.investigator import (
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
from security_analyzer_v1.education.provider import InvestigatorCoordinator
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    AnalysisReferenceStore,
    TrustedAnalysisSnapshot,
)
from security_analyzer_v1.education.schemas import (
    InvestigatorResponse,
    KnowledgeCheck,
    KnowledgeCheckAnswerRequest,
    KnowledgeCheckAnswerResult,
    LearnTopicDetailResponse,
    LearnTopicListResponse,
    TodayYouLearnedResponse,
)
from security_analyzer_v1.ownership.access import resolve_request_access
from security_analyzer_v1.ownership.service import OwnershipNotFound, OwnershipService
from security_analyzer_v1.schemas import ErrorBody, ErrorResponse

PRIVATE_EDUCATION_CACHE_CONTROL = "private, no-store, max-age=0"
PUBLIC_LEARN_CACHE_CONTROL = "public, max-age=3600"
PUBLIC_LEARN_NOT_FOUND_CACHE_CONTROL = "public, max-age=60"

_PRIVATE_ROUTE_SUFFIXES = frozenset(
    {
        "investigator",
        "knowledge-check",
        "today-you-learned",
    }
)
_PRIVATE_API_PREFIXES = (
    "/api/v1/analyses",
    "/api/v1/anonymous",
    "/api/v1/auth",
    "/api/v1/history",
    "/api/v1/progress",
    "/api/v1/transfer",
    "/api/v2/analyses",
    "/api/v2/learning/progress",
)


class EducationApiError(RuntimeError):
    """Typed safe API error without submitted or stored content."""

    def __init__(
        self,
        *,
        status_code: int,
        code: str,
        safe_message: str,
        cache_control: str = PRIVATE_EDUCATION_CACHE_CONTROL,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(code)
        self.status_code = status_code
        self.code = code
        self.safe_message = safe_message
        self.cache_control = cache_control
        self.headers = headers or {}


def is_private_education_path(path: str) -> bool:
    parts = path.split("/")
    return (
        len(parts) >= 6
        and parts[1:4] == ["api", "v1", "analyses"]
        and parts[5] in _PRIVATE_ROUTE_SUFFIXES
    )


def is_private_api_path(path: str) -> bool:
    return any(
        path == prefix or path.startswith(f"{prefix}/")
        for prefix in _PRIVATE_API_PREFIXES
    )


def privacy_safe_log_path(path: str) -> str:
    """Redact UUID resource identifiers before structured logging."""

    parts = path.split("/")
    if parts[1:5] == ["api", "v2", "learning", "content"] and len(parts) > 5:
        parts[5] = "{content_id}"
    for index, part in enumerate(parts):
        if len(part) != 36:
            continue
        try:
            UUID(part)
        except ValueError:
            continue
        parts[index] = "{resource_id}"
    return "/".join(parts)


def apply_private_cache_headers(response: Response) -> None:
    response.headers["Cache-Control"] = PRIVATE_EDUCATION_CACHE_CONTROL
    response.headers["Pragma"] = "no-cache"
    response.headers["Vary"] = f"Cookie, Authorization, {TEMPORARY_SESSION_HEADER}"


def apply_public_learn_cache_headers(response: Response) -> None:
    response.headers["Cache-Control"] = PUBLIC_LEARN_CACHE_CONTROL


def education_api_error_response(
    request: Request,
    exception: Exception,
) -> JSONResponse:
    error = cast(EducationApiError, exception)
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
    response.headers["Cache-Control"] = error.cache_control
    if error.cache_control == PRIVATE_EDUCATION_CACHE_CONTROL:
        response.headers["Pragma"] = "no-cache"
        response.headers["Vary"] = f"Cookie, Authorization, {TEMPORARY_SESSION_HEADER}"
    response.headers.update(error.headers)
    return response


def _not_available() -> EducationApiError:
    return EducationApiError(
        status_code=404,
        code="analysis_not_available",
        safe_message=(
            "This analysis is no longer available in this temporary session."
        ),
    )


def _invalid_answer() -> EducationApiError:
    return EducationApiError(
        status_code=422,
        code="invalid_knowledge_check_answer",
        safe_message="Choose an answer from the current Knowledge Check.",
    )


def _education_unavailable() -> EducationApiError:
    return EducationApiError(
        status_code=503,
        code="education_temporarily_unavailable",
        safe_message="The educational report is temporarily unavailable.",
    )


def _get_store(request: Request) -> AnalysisReferenceStore:
    return cast(AnalysisReferenceStore, request.app.state.education_reference_store)


def _get_investigator(request: Request) -> InvestigatorCoordinator:
    return cast(InvestigatorCoordinator, request.app.state.investigator)


def _get_knowledge_service(request: Request) -> KnowledgeCheckService:
    return cast(KnowledgeCheckService, request.app.state.knowledge_check_service)


def _get_today_service(request: Request) -> TodayYouLearnedService:
    return cast(TodayYouLearnedService, request.app.state.today_you_learned_service)


def _get_catalog(request: Request) -> EducationCatalog:
    return cast(EducationCatalog, request.app.state.education_catalog)


def get_owned_snapshot(
    analysis_id: UUID,
    request: Request,
    temporary_session: Annotated[
        str | None,
        Header(alias=TEMPORARY_SESSION_HEADER),
    ] = None,
    store: AnalysisReferenceStore = Depends(_get_store),  # noqa: B008
) -> TrustedAnalysisSnapshot:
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
                return ownership.owned_snapshot(
                    database_session,
                    owner=access.session,
                    analysis_id=analysis_id,
                )
            except OwnershipNotFound:
                raise _not_available() from None
    snapshot = store.get(temporary_session, analysis_id)
    if snapshot is None:
        raise _not_available()
    return snapshot


def create_education_router() -> APIRouter:
    router = APIRouter(prefix="/api/v1")

    @router.post(
        "/analyses/{analysis_id}/investigator",
        response_model=InvestigatorResponse,
        responses={
            404: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
        tags=["education"],
    )
    async def investigate(
        response: Response,
        snapshot: TrustedAnalysisSnapshot = Depends(get_owned_snapshot),  # noqa: B008
        service: InvestigatorCoordinator = Depends(_get_investigator),  # noqa: B008
    ) -> InvestigatorResponse:
        apply_private_cache_headers(response)
        try:
            return await service.investigate(snapshot)
        except InvestigatorCatalogMismatchError:
            raise _education_unavailable() from None

    @router.get(
        "/analyses/{analysis_id}/knowledge-check",
        response_model=KnowledgeCheck,
        responses={
            404: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
        tags=["education"],
    )
    def get_knowledge_check(
        response: Response,
        snapshot: TrustedAnalysisSnapshot = Depends(get_owned_snapshot),  # noqa: B008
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
        tags=["education"],
    )
    def answer_knowledge_check(
        payload: KnowledgeCheckAnswerRequest,
        request: Request,
        response: Response,
        snapshot: TrustedAnalysisSnapshot = Depends(get_owned_snapshot),  # noqa: B008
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
                    ownership.owned_snapshot(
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
        responses={
            404: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
        tags=["education"],
    )
    def get_today_you_learned(
        response: Response,
        snapshot: TrustedAnalysisSnapshot = Depends(get_owned_snapshot),  # noqa: B008
        service: TodayYouLearnedService = Depends(_get_today_service),  # noqa: B008
    ) -> TodayYouLearnedResponse:
        apply_private_cache_headers(response)
        try:
            return service.build(snapshot)
        except (EducationalCatalogMismatchError, NoEducationalSummaryError):
            raise _education_unavailable() from None

    @router.get(
        "/learn/topics",
        response_model=LearnTopicListResponse,
        tags=["learn"],
    )
    def list_learn_topics(
        response: Response,
        catalog: EducationCatalog = Depends(_get_catalog),  # noqa: B008
    ) -> LearnTopicListResponse:
        apply_public_learn_cache_headers(response)
        return LearnTopicListResponse(
            topics=[topic.to_summary() for topic in catalog.topics]
        )

    @router.get(
        "/learn/topics/{topic_id}",
        response_model=LearnTopicDetailResponse,
        responses={404: {"model": ErrorResponse}},
        tags=["learn"],
    )
    def get_learn_topic(
        topic_id: str,
        response: Response,
        catalog: EducationCatalog = Depends(_get_catalog),  # noqa: B008
    ) -> LearnTopicDetailResponse:
        topic = catalog.topic(topic_id)
        if topic is None:
            raise EducationApiError(
                status_code=404,
                code="learn_topic_not_found",
                safe_message="That Learn topic is not available.",
                cache_control=PUBLIC_LEARN_NOT_FOUND_CACHE_CONTROL,
            )
        apply_public_learn_cache_headers(response)
        return LearnTopicDetailResponse(topic=topic.to_detail())

    return router
