"""Thin authenticated routes for save, transfer, history, and progress."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response
from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.api import (
    PRIVATE_ACCOUNT_CACHE_CONTROL,
    AccountApiError,
    AccountRuntime,
)
from security_analyzer_v1.education.references import TrustedAnalysisSnapshot
from security_analyzer_v1.ownership.access import (
    NATIVE_ANONYMOUS_HEADER,
    require_authenticated_access,
    resolve_transfer_anonymous_session,
)
from security_analyzer_v1.ownership.schemas import (
    HistoryResponse,
    IdempotencyKey,
    ProgressResponse,
    SaveAnalysisResponse,
    SavedAnalysisResponse,
    TransferPreviewResponse,
    TransferRequest,
    TransferResponse,
)
from security_analyzer_v1.ownership.service import (
    OwnershipNotFound,
    OwnershipService,
    TransferPayloadMismatch,
    summarize,
)
from security_analyzer_v1.persistence.repositories import AnalysisRepository


def _runtime(request: Request) -> AccountRuntime:
    runtime = getattr(request.app.state, "account_runtime", None)
    if runtime is None:
        raise AccountApiError(
            status_code=404,
            code="account_system_disabled",
            message="Account features are not available in this environment.",
        )
    return cast(AccountRuntime, runtime)


def _ownership(request: Request) -> OwnershipService:
    service = getattr(request.app.state, "ownership_service", None)
    if service is None:
        raise AccountApiError(
            status_code=404,
            code="account_system_disabled",
            message="Account features are not available in this environment.",
        )
    return cast(OwnershipService, service)


def _database_session(
    runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
) -> Iterator[Session]:
    with runtime.database.session() as database_session:
        yield database_session


def _private(response: Response) -> None:
    response.headers["Cache-Control"] = PRIVATE_ACCOUNT_CACHE_CONTROL
    response.headers["Pragma"] = "no-cache"


def _not_found() -> AccountApiError:
    return AccountApiError(
        status_code=404,
        code="analysis_not_available",
        message="That analysis is not available to this session.",
    )


def _user_id(access_user_id: UUID | None) -> UUID:
    if access_user_id is None:  # pragma: no cover - authenticated dependency invariant
        raise AccountApiError(
            status_code=401,
            code="authentication_required",
            message="Sign in to continue.",
        )
    return access_user_id


def create_ownership_router() -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["history and progress"])

    @router.post(
        "/analyses/{analysis_id}/save",
        response_model=SaveAnalysisResponse,
    )
    def save_analysis(
        analysis_id: UUID,
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        ownership: OwnershipService = Depends(_ownership),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> SaveAnalysisResponse:
        access = require_authenticated_access(
            request,
            database_session,
            runtime,
            mutation=True,
        )
        try:
            record = ownership.save(
                database_session,
                owner=access.session,
                analysis_id=analysis_id,
            )
        except OwnershipNotFound:
            raise _not_found() from None
        _private(response)
        return SaveAnalysisResponse(analysis=summarize(record))

    @router.get("/history", response_model=HistoryResponse)
    def history(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> HistoryResponse:
        access = require_authenticated_access(
            request,
            database_session,
            runtime,
            mutation=False,
        )
        records = AnalysisRepository(database_session).saved_for_user(
            _user_id(access.session.user_id)
        )
        _private(response)
        return HistoryResponse(analyses=[summarize(item) for item in records])

    @router.get("/history/{analysis_id}", response_model=SavedAnalysisResponse)
    def history_detail(
        analysis_id: UUID,
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> SavedAnalysisResponse:
        access = require_authenticated_access(
            request,
            database_session,
            runtime,
            mutation=False,
        )
        record = AnalysisRepository(database_session).saved_owned_by(
            analysis_id,
            _user_id(access.session.user_id),
        )
        if record is None or record.saved_at is None:
            raise _not_found()
        _private(response)
        return SavedAnalysisResponse(
            analysis=TrustedAnalysisSnapshot.model_validate(record.snapshot),
            saved_at=record.saved_at,
        )

    @router.get("/transfer/preview", response_model=TransferPreviewResponse)
    def transfer_preview(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        ownership: OwnershipService = Depends(_ownership),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> TransferPreviewResponse:
        authenticated = require_authenticated_access(
            request,
            database_session,
            runtime,
            mutation=False,
        )
        anonymous = resolve_transfer_anonymous_session(
            request,
            database_session,
            runtime,
            authenticated,
        )
        candidates = ownership.transfer_preview(
            database_session,
            anonymous_owner=anonymous,
        )
        _private(response)
        return TransferPreviewResponse(
            candidates=[summarize(item) for item in candidates],
            selected_analysis_ids=[],
        )

    @router.post("/transfer", response_model=TransferResponse)
    def transfer(
        payload: TransferRequest,
        request: Request,
        response: Response,
        idempotency_key: Annotated[
            IdempotencyKey,
            Header(alias="Idempotency-Key"),
        ],
        _native_anonymous: Annotated[
            str | None,
            Header(alias=NATIVE_ANONYMOUS_HEADER),
        ] = None,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        ownership: OwnershipService = Depends(_ownership),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> TransferResponse:
        authenticated = require_authenticated_access(
            request,
            database_session,
            runtime,
            mutation=True,
        )
        anonymous = resolve_transfer_anonymous_session(
            request,
            database_session,
            runtime,
            authenticated,
        )
        try:
            result = ownership.transfer(
                database_session,
                authenticated_owner=authenticated.session,
                anonymous_owner=anonymous,
                analysis_ids=payload.analysis_ids,
                idempotency_key=idempotency_key,
            )
        except TransferPayloadMismatch:
            raise AccountApiError(
                status_code=409,
                code="idempotency_payload_mismatch",
                message="Use a new transfer key for a different selection.",
            ) from None
        except OwnershipNotFound:
            raise _not_found() from None
        _private(response)
        return result

    @router.get("/progress", response_model=ProgressResponse)
    def progress(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        ownership: OwnershipService = Depends(_ownership),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> ProgressResponse:
        access = require_authenticated_access(
            request,
            database_session,
            runtime,
            mutation=False,
        )
        _private(response)
        return ownership.progress(
            database_session,
            user_id=_user_id(access.session.user_id),
        )

    return router
