"""Thin public-catalog and private-progress Learning Studio routes."""

from __future__ import annotations

from collections.abc import Iterator
from typing import cast
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.api import AccountApiError, AccountRuntime
from security_analyzer_v1.education.api import (
    EducationApiError,
    apply_private_cache_headers,
    apply_public_learn_cache_headers,
)
from security_analyzer_v1.education.studio.catalog import LearningCatalogService
from security_analyzer_v1.education.studio.game_catalog import (
    LearningGameCatalogService,
)
from security_analyzer_v1.education.studio.game_schemas import (
    GameIdentifier,
    LearningGameCatalogResponse,
    LearningGameResponse,
)
from security_analyzer_v1.education.studio.schemas import (
    Identifier,
    LearningCatalogResponse,
    LearningContentResponse,
    LearningProgressEventRequest,
    LearningProgressEventResponse,
    LearningProgressResponse,
)
from security_analyzer_v1.education.studio.service import (
    LearningProgressError,
    LearningProgressService,
)
from security_analyzer_v1.ownership.access import require_authenticated_access
from security_analyzer_v1.schemas import ErrorResponse


def _catalog(request: Request) -> LearningCatalogService:
    settings = request.app.state.settings
    if not settings.enable_v2_learning_studio:
        raise EducationApiError(
            status_code=404,
            code="learning_studio_disabled",
            safe_message="Learning Studio is not available in this environment.",
        )
    return cast(LearningCatalogService, request.app.state.learning_catalog)


def _progress_service(request: Request) -> LearningProgressService:
    _catalog(request)
    return cast(LearningProgressService, request.app.state.learning_progress_service)


def _game_catalog(request: Request) -> LearningGameCatalogService:
    _catalog(request)
    return cast(LearningGameCatalogService, request.app.state.learning_game_catalog)


def _runtime(request: Request) -> AccountRuntime:
    runtime = getattr(request.app.state, "account_runtime", None)
    if runtime is None:
        raise AccountApiError(
            status_code=404,
            code="account_system_disabled",
            message="Account progress is not available in this environment.",
        )
    return cast(AccountRuntime, runtime)


def _database_session(
    runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
) -> Iterator[Session]:
    with runtime.database.session() as database_session:
        yield database_session


def _user_id(value: UUID | None) -> UUID:
    if value is None:  # pragma: no cover - authenticated access invariant
        raise AccountApiError(
            status_code=401,
            code="authentication_required",
            message="Sign in to continue.",
        )
    return value


def create_learning_studio_router() -> APIRouter:
    router = APIRouter(prefix="/api/v2/learning", tags=["learning-studio"])

    @router.get(
        "/catalog",
        response_model=LearningCatalogResponse,
        responses={404: {"model": ErrorResponse}},
    )
    def get_catalog(
        response: Response,
        catalog: LearningCatalogService = Depends(_catalog),  # noqa: B008
    ) -> LearningCatalogResponse:
        apply_public_learn_cache_headers(response)
        response.headers["ETag"] = f'"{catalog.snapshot.catalog_digest}"'
        return catalog.snapshot

    @router.get(
        "/content/{content_id}",
        response_model=LearningContentResponse,
        responses={404: {"model": ErrorResponse}},
    )
    def get_content(
        content_id: Identifier,
        response: Response,
        catalog: LearningCatalogService = Depends(_catalog),  # noqa: B008
    ) -> LearningContentResponse:
        result = catalog.lesson(content_id)
        if result is None:
            raise EducationApiError(
                status_code=404,
                code="learning_content_not_found",
                safe_message="That learning activity is not available.",
            )
        apply_public_learn_cache_headers(response)
        response.headers["ETag"] = f'"{catalog.snapshot.catalog_digest}"'
        return result

    @router.get(
        "/games/catalog",
        response_model=LearningGameCatalogResponse,
        responses={404: {"model": ErrorResponse}},
    )
    def get_game_catalog(
        response: Response,
        catalog: LearningGameCatalogService = Depends(_game_catalog),  # noqa: B008
    ) -> LearningGameCatalogResponse:
        apply_public_learn_cache_headers(response)
        response.headers["ETag"] = f'"{catalog.snapshot.catalog_digest}"'
        return catalog.snapshot

    @router.get(
        "/games/{game_id}",
        response_model=LearningGameResponse,
        responses={404: {"model": ErrorResponse}},
    )
    def get_game(
        game_id: GameIdentifier,
        response: Response,
        catalog: LearningGameCatalogService = Depends(_game_catalog),  # noqa: B008
    ) -> LearningGameResponse:
        result = catalog.game(game_id)
        if result is None:
            raise EducationApiError(
                status_code=404,
                code="learning_game_not_found",
                safe_message="That learning game is not available.",
            )
        apply_public_learn_cache_headers(response)
        response.headers["ETag"] = f'"{catalog.snapshot.catalog_digest}"'
        return result

    @router.get(
        "/progress",
        response_model=LearningProgressResponse,
        responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
    )
    def get_progress(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        service: LearningProgressService = Depends(_progress_service),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> LearningProgressResponse:
        access = require_authenticated_access(
            request, database_session, runtime, mutation=False
        )
        apply_private_cache_headers(response)
        return service.progress(
            database_session,
            user_id=_user_id(access.session.user_id),
        )

    @router.post(
        "/progress/events",
        response_model=LearningProgressEventResponse,
        responses={
            401: {"model": ErrorResponse},
            404: {"model": ErrorResponse},
            422: {"model": ErrorResponse},
        },
    )
    def record_progress(
        payload: LearningProgressEventRequest,
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        service: LearningProgressService = Depends(_progress_service),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> LearningProgressEventResponse:
        access = require_authenticated_access(
            request, database_session, runtime, mutation=True
        )
        apply_private_cache_headers(response)
        try:
            return service.record_event(
                database_session,
                user_id=_user_id(access.session.user_id),
                payload=payload,
            )
        except LearningProgressError:
            raise EducationApiError(
                status_code=422,
                code="invalid_learning_event",
                safe_message="That learning update could not be validated.",
            ) from None

    return router
