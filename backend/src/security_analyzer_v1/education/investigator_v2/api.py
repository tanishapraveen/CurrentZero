"""Private additive API for deterministic Investigator 2.0."""

from __future__ import annotations

import hashlib
from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Request, Response

from security_analyzer_v1.accounts.api import AccountRuntime
from security_analyzer_v1.accounts.rate_limits import RateLimitExceeded
from security_analyzer_v1.analysis.screenshot.snapshot import TrustedScreenshotSnapshot
from security_analyzer_v1.education.api import (
    EducationApiError,
    apply_private_cache_headers,
)
from security_analyzer_v1.education.investigator_v2.context import EducationSnapshot
from security_analyzer_v1.education.investigator_v2.limits import (
    InvestigatorAdmissionController,
    InvestigatorLimitError,
)
from security_analyzer_v1.education.investigator_v2.schemas import (
    MAX_INVESTIGATOR_RESPONSE_BYTES,
    InvestigatorAnswerResponseV2,
    InvestigatorIntentV2,
    InvestigatorRespondRequestV2,
    InvestigatorSessionResponseV2,
)
from security_analyzer_v1.education.investigator_v2.service import (
    InvestigatorV2Service,
    InvestigatorV2UnavailableError,
)
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    TrustedAnalysisSnapshot,
)
from security_analyzer_v1.experience.api import _get_experience_snapshot
from security_analyzer_v1.ownership.access import resolve_request_access
from security_analyzer_v1.schemas import ErrorResponse


def _error(
    *,
    status_code: int,
    code: str,
    message: str,
    retry_after: int | None = None,
) -> EducationApiError:
    return EducationApiError(
        status_code=status_code,
        code=code,
        safe_message=message,
        headers=(
            {"Retry-After": str(retry_after)} if retry_after is not None else None
        ),
    )


def _require_enabled(request: Request) -> None:
    if not request.app.state.settings.enable_investigator_v2:
        raise _error(
            status_code=403,
            code="investigator_v2_disabled",
            message="Interactive Investigator is not enabled in this build.",
        )


def _get_service(request: Request) -> InvestigatorV2Service:
    return cast(InvestigatorV2Service, request.app.state.investigator_v2_service)


def _get_admission(request: Request) -> InvestigatorAdmissionController:
    return cast(
        InvestigatorAdmissionController,
        request.app.state.investigator_v2_admission,
    )


def _owned_snapshot(
    analysis_id: UUID,
    request: Request,
    temporary_session: Annotated[
        str | None,
        Header(alias=TEMPORARY_SESSION_HEADER),
    ] = None,
) -> TrustedAnalysisSnapshot | TrustedScreenshotSnapshot:
    return _get_experience_snapshot(analysis_id, request, temporary_session)


def _owner_key(
    request: Request,
    temporary_session: str | None,
    *,
    mutation: bool,
) -> str:
    runtime = cast(AccountRuntime | None, request.app.state.account_runtime)
    if runtime is not None:
        with runtime.database.session() as database_session:
            access = resolve_request_access(
                request,
                database_session,
                runtime,
                mutation=mutation,
            )
            raw = access.session.id.bytes
    else:
        raw = (temporary_session or "unavailable").encode("ascii", errors="ignore")
    return hashlib.sha256(b"investigator-owner:" + raw).hexdigest()


def _check_rate(
    request: Request,
    admission: InvestigatorAdmissionController,
    *,
    owner_key: str,
    analysis_id: UUID,
    custom: bool,
) -> None:
    analysis_key = hashlib.sha256(
        f"{owner_key}:{analysis_id}".encode("ascii")
    ).hexdigest()
    runtime = cast(AccountRuntime | None, request.app.state.account_runtime)
    if runtime is None:
        admission.check_rate(
            owner_key=owner_key,
            analysis_key=analysis_key,
            custom=custom,
        )
        return
    purposes = (
        ("investigator_analysis_minute", analysis_key),
        ("investigator_analysis_window", analysis_key),
        ("investigator_owner_window", owner_key),
    )
    with runtime.database.session() as database_session:
        try:
            for purpose, subject in purposes:
                runtime.limiter.check(
                    database_session,
                    purpose=purpose,
                    subject=subject,
                )
            if custom:
                runtime.limiter.check(
                    database_session,
                    purpose="investigator_custom_daily",
                    subject=analysis_key,
                )
        except RateLimitExceeded as error:
            database_session.commit()
            raise InvestigatorLimitError(
                code="investigator_rate_limited",
                retry_after=error.retry_after_seconds,
            ) from None
        database_session.commit()


def _validate_size(
    value: InvestigatorSessionResponseV2 | InvestigatorAnswerResponseV2,
) -> None:
    if len(value.model_dump_json().encode("utf-8")) > MAX_INVESTIGATOR_RESPONSE_BYTES:
        raise InvestigatorV2UnavailableError("Investigator response exceeded its bound")


def _translate_limit(error: InvestigatorLimitError) -> EducationApiError:
    if error.code == "investigator_request_active":
        return _error(
            status_code=409,
            code=error.code,
            message="Another Investigator response is still being prepared.",
            retry_after=error.retry_after,
        )
    return _error(
        status_code=429,
        code=error.code,
        message="Interactive Investigator is temporarily rate-limited.",
        retry_after=error.retry_after,
    )


def _unavailable() -> EducationApiError:
    return _error(
        status_code=503,
        code="investigator_unavailable",
        message=(
            "Interactive Investigator is temporarily unavailable. The detector "
            "result is still available."
        ),
    )


def create_investigator_v2_router() -> APIRouter:
    router = APIRouter(prefix="/api/v2", tags=["Investigator 2.0"])

    @router.get(
        "/analyses/{analysis_id}/investigator/session",
        response_model=InvestigatorSessionResponseV2,
        responses={
            403: {"model": ErrorResponse},
            404: {"model": ErrorResponse},
            409: {"model": ErrorResponse},
            429: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
    )
    async def get_session(
        analysis_id: UUID,
        request: Request,
        response: Response,
        _enabled: None = Depends(_require_enabled),
        snapshot: EducationSnapshot = Depends(_owned_snapshot),  # noqa: B008
        service: InvestigatorV2Service = Depends(_get_service),  # noqa: B008
        admission: InvestigatorAdmissionController = Depends(  # noqa: B008
            _get_admission
        ),
        temporary_session: Annotated[
            str | None,
            Header(alias=TEMPORARY_SESSION_HEADER),
        ] = None,
    ) -> InvestigatorSessionResponseV2:
        apply_private_cache_headers(response)
        owner = _owner_key(request, temporary_session, mutation=False)
        try:
            _check_rate(
                request,
                admission,
                owner_key=owner,
                analysis_id=analysis_id,
                custom=False,
            )
            async with admission.one_active(f"{owner}:{analysis_id}"):
                result = service.session(snapshot)
                _validate_size(result)
                return result
        except InvestigatorLimitError as error:
            raise _translate_limit(error) from None
        except InvestigatorV2UnavailableError:
            raise _unavailable() from None

    @router.post(
        "/analyses/{analysis_id}/investigator/respond",
        response_model=InvestigatorAnswerResponseV2,
        responses={
            403: {"model": ErrorResponse},
            404: {"model": ErrorResponse},
            409: {"model": ErrorResponse},
            429: {"model": ErrorResponse},
            503: {"model": ErrorResponse},
        },
    )
    async def respond(
        analysis_id: UUID,
        payload: InvestigatorRespondRequestV2,
        request: Request,
        response: Response,
        _enabled: None = Depends(_require_enabled),
        snapshot: EducationSnapshot = Depends(_owned_snapshot),  # noqa: B008
        service: InvestigatorV2Service = Depends(_get_service),  # noqa: B008
        admission: InvestigatorAdmissionController = Depends(  # noqa: B008
            _get_admission
        ),
        temporary_session: Annotated[
            str | None,
            Header(alias=TEMPORARY_SESSION_HEADER),
        ] = None,
    ) -> InvestigatorAnswerResponseV2:
        apply_private_cache_headers(response)
        owner = _owner_key(request, temporary_session, mutation=True)
        try:
            _check_rate(
                request,
                admission,
                owner_key=owner,
                analysis_id=analysis_id,
                custom=(
                    payload.question_intent
                    is InvestigatorIntentV2.CUSTOM_ANALYSIS_QUESTION
                ),
            )
            async with admission.one_active(f"{owner}:{analysis_id}"):
                result = service.respond(snapshot, payload)
                _validate_size(result)
                return result
        except InvestigatorLimitError as error:
            raise _translate_limit(error) from None
        except InvestigatorV2UnavailableError:
            raise _unavailable() from None

    return router
