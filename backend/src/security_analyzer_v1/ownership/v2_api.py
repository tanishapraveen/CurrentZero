"""Authenticated additive V2 save and history routes."""

from __future__ import annotations

from collections.abc import Iterator
from typing import cast
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.api import (
    PRIVATE_ACCOUNT_CACHE_CONTROL,
    AccountApiError,
    AccountRuntime,
)
from security_analyzer_v1.analysis.screenshot.snapshot import (
    TrustedScreenshotSnapshot,
)
from security_analyzer_v1.education.references import TrustedAnalysisSnapshot
from security_analyzer_v1.ownership.access import require_authenticated_access
from security_analyzer_v1.ownership.service import OwnershipNotFound, OwnershipService
from security_analyzer_v1.ownership.v2_schemas import (
    V2AnalysisSummary,
    V2HistoryResponse,
    V2SaveAnalysisResponse,
    V2SavedAnalysisResponse,
)
from security_analyzer_v1.persistence.models import AnalysisRecord
from security_analyzer_v1.persistence.repositories import AnalysisRepository
from security_analyzer_v1.schemas import ConfidenceLevel, RiskLevel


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


def _summary(record: AnalysisRecord) -> V2AnalysisSummary:
    return V2AnalysisSummary(
        analysis_id=record.id,
        input_type=record.input_type,
        status=record.status,
        risk=(RiskLevel(record.risk_level) if record.risk_level is not None else None),
        confidence=(
            ConfidenceLevel(record.confidence_level)
            if record.confidence_level is not None
            else None
        ),
        created_at=record.created_at,
        saved_at=record.saved_at,
    )


def create_v2_ownership_router() -> APIRouter:
    router = APIRouter(prefix="/api/v2", tags=["V2 history and save"])

    @router.post(
        "/analyses/{analysis_id}/save",
        response_model=V2SaveAnalysisResponse,
    )
    def save_analysis(
        analysis_id: UUID,
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        ownership: OwnershipService = Depends(_ownership),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> V2SaveAnalysisResponse:
        access = require_authenticated_access(
            request, database_session, runtime, mutation=True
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
        return V2SaveAnalysisResponse(analysis=_summary(record))

    @router.get("/history", response_model=V2HistoryResponse)
    def history(
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> V2HistoryResponse:
        access = require_authenticated_access(
            request, database_session, runtime, mutation=False
        )
        if access.session.user_id is None:  # pragma: no cover - dependency invariant
            raise _not_found()
        records = AnalysisRepository(database_session).saved_for_user(
            access.session.user_id
        )
        _private(response)
        return V2HistoryResponse(analyses=[_summary(item) for item in records])

    @router.get(
        "/history/{analysis_id}",
        response_model=V2SavedAnalysisResponse,
    )
    def history_detail(
        analysis_id: UUID,
        request: Request,
        response: Response,
        runtime: AccountRuntime = Depends(_runtime),  # noqa: B008
        database_session: Session = Depends(_database_session),  # noqa: B008
    ) -> V2SavedAnalysisResponse:
        access = require_authenticated_access(
            request, database_session, runtime, mutation=False
        )
        if access.session.user_id is None:  # pragma: no cover - dependency invariant
            raise _not_found()
        record = AnalysisRepository(database_session).saved_owned_by(
            analysis_id,
            access.session.user_id,
        )
        if record is None or record.saved_at is None:
            raise _not_found()
        if record.snapshot_version == "trusted-screenshot-snapshot-2.0.0":
            snapshot: TrustedAnalysisSnapshot | TrustedScreenshotSnapshot = (
                TrustedScreenshotSnapshot.model_validate(record.snapshot)
            )
        else:
            snapshot = TrustedAnalysisSnapshot.model_validate(record.snapshot)
        _private(response)
        return V2SavedAnalysisResponse(
            analysis=snapshot,
            saved_at=record.saved_at,
        )

    return router
