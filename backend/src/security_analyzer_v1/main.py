"""FastAPI application factory and passive URL endpoint."""

import logging
from collections.abc import Awaitable, Callable
from time import perf_counter
from typing import Annotated, Any, cast
from uuid import uuid4

from fastapi import APIRouter, Depends, FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from security_analyzer_v1 import API_DISPLAY_VERSION
from security_analyzer_v1.accounts.api import (
    AUTHORIZATION_HEADER,
    CSRF_HEADER,
    AccountApiError,
    AccountRuntime,
    account_api_error_response,
    create_account_router,
)
from security_analyzer_v1.accounts.audit import SecurityAuditService
from security_analyzer_v1.accounts.mailer import MailProvider, SmtpMailProvider
from security_analyzer_v1.accounts.rate_limits import RateLimiter
from security_analyzer_v1.accounts.security import PasswordService, TokenSecurity
from security_analyzer_v1.accounts.service import AccountService
from security_analyzer_v1.analysis.message.service import MessageAnalysisService
from security_analyzer_v1.analysis.qr.decoder import QrDecodeError
from security_analyzer_v1.analysis.qr.service import QrAnalysisService
from security_analyzer_v1.analysis.screenshot.admission import (
    ScreenshotAdmissionController,
)
from security_analyzer_v1.analysis.screenshot.api import create_screenshot_router
from security_analyzer_v1.analysis.screenshot.executor import LocalOcrBrokerClient
from security_analyzer_v1.analysis.screenshot.image_processing import (
    ScreenshotImageError,
)
from security_analyzer_v1.analysis.screenshot.service import (
    ScreenshotAnalysisProvider,
    ScreenshotAnalysisService,
)
from security_analyzer_v1.analysis.screenshot.snapshot import ScreenshotReferenceStore
from security_analyzer_v1.analysis.url.normalization import UrlNormalizationError
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.api import (
    EducationApiError,
    apply_private_cache_headers,
    create_education_router,
    education_api_error_response,
    is_private_api_path,
    is_private_education_path,
    privacy_safe_log_path,
)
from security_analyzer_v1.education.catalog import load_catalog
from security_analyzer_v1.education.investigator import DeterministicInvestigator
from security_analyzer_v1.education.investigator_v2.api import (
    create_investigator_v2_router,
)
from security_analyzer_v1.education.investigator_v2.engine import (
    DeterministicInvestigatorEngineV2,
)
from security_analyzer_v1.education.investigator_v2.limits import (
    InvestigatorAdmissionController,
)
from security_analyzer_v1.education.investigator_v2.service import (
    InvestigatorV2Service,
)
from security_analyzer_v1.education.learning import (
    KnowledgeCheckService,
    TodayYouLearnedService,
)
from security_analyzer_v1.education.provider import (
    ExternalInvestigatorProvider,
    InvestigatorCoordinator,
)
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    AnalysisReferenceStore,
    minimize_analysis_result,
)
from security_analyzer_v1.education.studio.api import create_learning_studio_router
from security_analyzer_v1.education.studio.catalog import load_learning_catalog
from security_analyzer_v1.education.studio.game_catalog import (
    load_learning_game_catalog,
)
from security_analyzer_v1.education.studio.service import LearningProgressService
from security_analyzer_v1.education.v2_api import create_v2_education_router
from security_analyzer_v1.experience.api import create_result_experience_router
from security_analyzer_v1.experience.service import ResultExperienceService
from security_analyzer_v1.logging_config import configure_logging
from security_analyzer_v1.modeling.factory import build_configured_url_provider
from security_analyzer_v1.ownership.access import (
    NATIVE_ANONYMOUS_HEADER,
    resolve_request_access,
)
from security_analyzer_v1.ownership.api import create_ownership_router
from security_analyzer_v1.ownership.service import OwnershipService
from security_analyzer_v1.ownership.v2_api import create_v2_ownership_router
from security_analyzer_v1.persistence.database import Database
from security_analyzer_v1.public_limits import PublicApiRateLimitMiddleware
from security_analyzer_v1.request_limits import AnalysisRequestBodyLimitMiddleware
from security_analyzer_v1.schemas import (
    AnalysisResult,
    ErrorBody,
    ErrorDetail,
    ErrorResponse,
    MessageAnalysisRequest,
    MessageAnalysisResult,
    QrAnalysisRequest,
    QrAnalysisResponse,
    UrlAnalysisRequest,
)
from security_analyzer_v1.services import (
    MessageAnalysisProvider,
    QrAnalysisProvider,
    UrlAnalysisProvider,
)

LOGGER = logging.getLogger("security_analyzer_v1")


class PrivacySafeRequestMiddleware(BaseHTTPMiddleware):
    """Attach request IDs and log no body, query, headers, or submitted URL."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        request_id = uuid4().hex
        request.state.request_id = request_id
        started = perf_counter()
        status_code = 500
        try:
            response = await call_next(request)
            status_code = response.status_code
            response.headers["X-Request-ID"] = request_id
            if is_private_api_path(request.url.path):
                apply_private_cache_headers(response)
            return response
        finally:
            LOGGER.info(
                "request_completed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": privacy_safe_log_path(request.url.path),
                    "status_code": status_code,
                    "duration_ms": round((perf_counter() - started) * 1000, 2),
                },
            )


def _validation_error_response(request: Request, exception: Exception) -> JSONResponse:
    validation_error = cast(RequestValidationError, exception)
    if request.url.path == "/api/v1/analyses/qr" and any(
        error.get("type") == "string_too_long"
        and tuple(error.get("loc", ())) == ("body", "image_base64")
        for error in validation_error.errors()
    ):
        payload = ErrorResponse(
            error=ErrorBody(
                code="payload_too_large",
                message="The encoded QR image exceeds the allowed size.",
                request_id=getattr(request.state, "request_id", "unavailable"),
                details=[
                    ErrorDetail(
                        field="image_base64",
                        message="Choose a PNG or JPEG image no larger than 5 MiB.",
                        error_type="payload_too_large",
                    )
                ],
            )
        )
        response = JSONResponse(
            status_code=413,
            content=payload.model_dump(mode="json"),
        )
        if is_private_education_path(request.url.path):
            apply_private_cache_headers(response)
        return response

    details: list[ErrorDetail] = []
    for error in validation_error.errors():
        location = [str(part) for part in error.get("loc", ()) if part != "body"]
        details.append(
            ErrorDetail(
                field=".".join(location) or "request",
                message=str(error.get("msg", "Invalid value")),
                error_type=str(error.get("type", "validation_error")),
            )
        )

    payload = ErrorResponse(
        error=ErrorBody(
            code="validation_error",
            message="Check the submitted fields and try again.",
            request_id=getattr(request.state, "request_id", "unavailable"),
            details=details,
        )
    )
    response = JSONResponse(
        status_code=422,
        content=payload.model_dump(mode="json"),
    )
    if is_private_education_path(request.url.path):
        apply_private_cache_headers(response)
    return response


def _normalization_error_response(
    request: Request, exception: Exception
) -> JSONResponse:
    normalization_error = cast(UrlNormalizationError, exception)
    payload = ErrorResponse(
        error=ErrorBody(
            code="validation_error",
            message="Check the submitted fields and try again.",
            request_id=getattr(request.state, "request_id", "unavailable"),
            details=[
                ErrorDetail(
                    field="url",
                    message=str(normalization_error),
                    error_type="url_normalization_error",
                )
            ],
        )
    )
    return JSONResponse(status_code=422, content=payload.model_dump(mode="json"))


def _qr_decode_error_response(request: Request, exception: Exception) -> JSONResponse:
    decode_error = cast(QrDecodeError, exception)
    details: list[ErrorDetail] = []
    if decode_error.detected_symbol_count is not None:
        details.append(
            ErrorDetail(
                field="image_base64",
                message=(
                    f"Detected {decode_error.detected_symbol_count} QR symbols; "
                    "exactly one is supported."
                ),
                error_type="multiple_qr_codes",
            )
        )
    payload = ErrorResponse(
        error=ErrorBody(
            code=decode_error.code,
            message=decode_error.safe_message,
            request_id=getattr(request.state, "request_id", "unavailable"),
            details=details,
        )
    )
    return JSONResponse(
        status_code=decode_error.status_code,
        content=payload.model_dump(mode="json"),
    )


def _screenshot_image_error_response(
    request: Request, exception: Exception
) -> JSONResponse:
    image_error = cast(ScreenshotImageError, exception)
    payload = ErrorResponse(
        error=ErrorBody(
            code=image_error.code,
            message=image_error.safe_message,
            request_id=getattr(request.state, "request_id", "unavailable"),
        )
    )
    return JSONResponse(
        status_code=image_error.status_code,
        content=payload.model_dump(mode="json"),
    )


def create_app(
    *,
    settings: Settings | None = None,
    provider: UrlAnalysisProvider | None = None,
    qr_provider: QrAnalysisProvider | None = None,
    message_provider: MessageAnalysisProvider | None = None,
    screenshot_provider: ScreenshotAnalysisProvider | None = None,
    reference_store: AnalysisReferenceStore | None = None,
    education_catalog_data: object | None = None,
    learning_catalog_data: object | None = None,
    learning_game_catalog_data: object | None = None,
    external_investigator_provider: ExternalInvestigatorProvider | None = None,
    database: Database | None = None,
    mail_provider: MailProvider | None = None,
) -> FastAPI:
    active_settings = settings or Settings()
    if provider is None:
        active_provider: UrlAnalysisProvider = build_configured_url_provider(
            active_settings
        )
    else:
        if active_settings.app_environment in {
            AppEnvironment.PRODUCTION,
            AppEnvironment.COMPETITION,
        }:
            raise RuntimeError(
                "Production URL provider injection is forbidden; use the verified "
                "local artifact registry"
            )
        active_provider = provider
    configure_logging()

    active_qr_provider = qr_provider or QrAnalysisService(url_provider=active_provider)
    active_message_provider = message_provider or MessageAnalysisService(
        url_provider=active_provider
    )
    active_screenshot_provider = screenshot_provider
    if (
        active_screenshot_provider is None
        and active_settings.enable_screenshot_analysis
    ):
        active_screenshot_provider = ScreenshotAnalysisService(
            url_provider=active_provider,
            ocr_executor=LocalOcrBrokerClient(
                broker_executable=active_settings.screenshot_ocr_broker_executable
            ),
        )
    active_reference_store = (
        reference_store
        if reference_store is not None
        else AnalysisReferenceStore(
            ttl_seconds=active_settings.education_reference_ttl_seconds,
            capacity=active_settings.education_reference_capacity,
            max_snapshot_bytes=active_settings.education_reference_max_bytes,
        )
    )
    active_education_catalog = (
        load_catalog()
        if education_catalog_data is None
        else load_catalog(education_catalog_data)
    )
    active_learning_catalog = load_learning_catalog(learning_catalog_data)
    active_learning_game_catalog = load_learning_game_catalog(
        learning_game_catalog_data
    )
    active_deterministic_investigator = DeterministicInvestigator(
        catalog=active_education_catalog
    )
    active_investigator = InvestigatorCoordinator(
        deterministic=active_deterministic_investigator,
        external_enabled=active_settings.enable_ai_investigator,
        provider=external_investigator_provider,
        timeout_seconds=active_settings.ai_provider_timeout_seconds,
        max_retries=active_settings.ai_provider_max_retries,
    )
    active_investigator_v2_engine = DeterministicInvestigatorEngineV2(
        catalog=active_education_catalog
    )
    active_investigator_v2_service = InvestigatorV2Service(
        engine=active_investigator_v2_engine,
        static_investigator=active_deterministic_investigator,
    )

    account_runtime: AccountRuntime | None = None
    ownership_service: OwnershipService | None = None
    if active_settings.enable_account_system:
        if active_settings.database_url is None:
            raise RuntimeError("DATABASE_URL is required when accounts are enabled")
        if active_settings.auth_session_secret is None:
            raise RuntimeError(
                "AUTH_SESSION_SECRET is required when accounts are enabled"
            )
        if active_settings.rate_limit_secret is None:
            raise RuntimeError(
                "RATE_LIMIT_SECRET is required when accounts are enabled"
            )
        active_database = database or Database(
            active_settings.database_url.get_secret_value()
        )
        token_security = TokenSecurity(
            active_settings.auth_session_secret.get_secret_value()
        )
        active_audit = SecurityAuditService(
            security=token_security,
            retention_seconds=active_settings.security_audit_retention_seconds,
        )
        active_mailer = mail_provider or SmtpMailProvider(
            host=active_settings.smtp_host,
            port=active_settings.smtp_port,
            sender=active_settings.mail_from_address,
        )
        account_runtime = AccountRuntime(
            database=active_database,
            service=AccountService(
                passwords=PasswordService(),
                tokens=token_security,
                mailer=active_mailer,
                audit=active_audit,
                anonymous_ttl_seconds=(active_settings.anonymous_session_ttl_seconds),
                authenticated_ttl_seconds=(
                    active_settings.authenticated_session_ttl_seconds
                ),
                verification_ttl_seconds=(
                    active_settings.verification_token_ttl_seconds
                ),
                reset_ttl_seconds=active_settings.password_reset_token_ttl_seconds,
            ),
            limiter=RateLimiter(
                current_secret=(active_settings.rate_limit_secret.get_secret_value()),
                previous_secret=(
                    active_settings.rate_limit_previous_secret.get_secret_value()
                    if active_settings.rate_limit_previous_secret is not None
                    else None
                ),
                retention_seconds=active_settings.rate_limit_retention_seconds,
            ),
            audit=active_audit,
            settings=active_settings,
        )
        ownership_service = OwnershipService(
            security=token_security,
            audit=active_audit,
            temporary_ttl_seconds=active_settings.temporary_analysis_ttl_seconds,
            idempotency_ttl_seconds=(active_settings.transfer_idempotency_ttl_seconds),
        )

    app = FastAPI(
        title="CurrentZero API",
        version=API_DISPLAY_VERSION,
        debug=active_settings.debug,
    )
    app.state.settings = active_settings
    app.state.url_analysis_provider = active_provider
    app.state.qr_analysis_provider = active_qr_provider
    app.state.message_analysis_provider = active_message_provider
    app.state.screenshot_analysis_provider = active_screenshot_provider
    app.state.screenshot_admission = ScreenshotAdmissionController()
    app.state.screenshot_reference_store = ScreenshotReferenceStore(
        ttl_seconds=active_settings.education_reference_ttl_seconds,
        capacity=active_settings.education_reference_capacity,
    )
    app.state.education_reference_store = active_reference_store
    app.state.education_catalog = active_education_catalog
    app.state.learning_catalog = active_learning_catalog
    app.state.learning_game_catalog = active_learning_game_catalog
    app.state.learning_progress_service = LearningProgressService(
        active_learning_catalog,
        active_learning_game_catalog,
    )
    app.state.investigator = active_investigator
    app.state.deterministic_investigator = active_deterministic_investigator
    app.state.investigator_v2_service = active_investigator_v2_service
    app.state.investigator_v2_admission = InvestigatorAdmissionController()
    app.state.result_experience_service = ResultExperienceService(
        catalog=active_education_catalog,
        investigator=active_deterministic_investigator,
    )
    app.state.knowledge_check_service = KnowledgeCheckService(
        catalog=active_education_catalog
    )
    app.state.today_you_learned_service = TodayYouLearnedService(
        catalog=active_education_catalog
    )
    app.state.account_runtime = account_runtime
    app.state.ownership_service = ownership_service
    app.add_middleware(PrivacySafeRequestMiddleware)
    app.add_middleware(AnalysisRequestBodyLimitMiddleware)
    if active_settings.app_environment is AppEnvironment.COMPETITION:
        assert active_settings.rate_limit_secret is not None
        app.add_middleware(
            PublicApiRateLimitMiddleware,
            secret=active_settings.rate_limit_secret.get_secret_value(),
        )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_allowed_origins,
        allow_credentials=active_settings.enable_account_system,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=[
            "Content-Type",
            TEMPORARY_SESSION_HEADER,
            AUTHORIZATION_HEADER,
            CSRF_HEADER,
            NATIVE_ANONYMOUS_HEADER,
            "Idempotency-Key",
        ],
        expose_headers=[TEMPORARY_SESSION_HEADER, "Retry-After"],
    )
    app.add_exception_handler(RequestValidationError, _validation_error_response)
    app.add_exception_handler(UrlNormalizationError, _normalization_error_response)
    app.add_exception_handler(QrDecodeError, _qr_decode_error_response)
    app.add_exception_handler(
        ScreenshotImageError,
        _screenshot_image_error_response,
    )
    app.add_exception_handler(EducationApiError, education_api_error_response)
    app.add_exception_handler(AccountApiError, account_api_error_response)

    router = APIRouter(prefix="/api/v1")

    def get_provider(request: Request) -> UrlAnalysisProvider:
        return request.app.state.url_analysis_provider  # type: ignore[no-any-return]

    def get_qr_provider(request: Request) -> QrAnalysisProvider:
        return request.app.state.qr_analysis_provider  # type: ignore[no-any-return]

    def get_message_provider(request: Request) -> MessageAnalysisProvider:
        return request.app.state.message_analysis_provider  # type: ignore[no-any-return]

    def get_reference_store(request: Request) -> AnalysisReferenceStore:
        return request.app.state.education_reference_store  # type: ignore[no-any-return]

    def retain_for_education(
        result: AnalysisResult | QrAnalysisResponse | MessageAnalysisResult,
        request: Request,
        response: Response,
        candidate_session: str | None,
        store: AnalysisReferenceStore,
    ) -> None:
        if account_runtime is not None and ownership_service is not None:
            with account_runtime.database.session() as database_session:
                access = resolve_request_access(
                    request,
                    database_session,
                    account_runtime,
                    mutation=True,
                )
                ownership_service.retain(
                    database_session,
                    owner=access.session,
                    result=result,
                )
            return
        session_identifier = store.resolve_session(candidate_session)
        store.put(session_identifier, minimize_analysis_result(result))
        response.headers[TEMPORARY_SESSION_HEADER] = session_identifier

    @router.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @router.post(
        "/analyses/url",
        response_model=AnalysisResult,
        responses={422: {"model": ErrorResponse}},
        tags=["analyses"],
    )
    def analyze_url(
        payload: UrlAnalysisRequest,
        request: Request,
        response: Response,
        temporary_session: Annotated[
            str | None, Header(alias=TEMPORARY_SESSION_HEADER)
        ] = None,
        analysis_provider: UrlAnalysisProvider = Depends(get_provider),  # noqa: B008
        store: AnalysisReferenceStore = Depends(get_reference_store),  # noqa: B008
    ) -> AnalysisResult:
        result = analysis_provider.analyze(payload)
        retain_for_education(result, request, response, temporary_session, store)
        return result

    @router.post(
        "/analyses/qr",
        response_model=QrAnalysisResponse,
        responses={
            413: {"model": ErrorResponse},
            415: {"model": ErrorResponse},
            422: {"model": ErrorResponse},
        },
        tags=["analyses"],
    )
    def analyze_qr(
        payload: QrAnalysisRequest,
        request: Request,
        response: Response,
        temporary_session: Annotated[
            str | None, Header(alias=TEMPORARY_SESSION_HEADER)
        ] = None,
        analysis_provider: QrAnalysisProvider = Depends(get_qr_provider),  # noqa: B008
        store: AnalysisReferenceStore = Depends(get_reference_store),  # noqa: B008
    ) -> QrAnalysisResponse:
        result = analysis_provider.analyze(payload)
        retain_for_education(result, request, response, temporary_session, store)
        return result

    @router.post(
        "/analyses/message",
        response_model=MessageAnalysisResult,
        responses={
            413: {"model": ErrorResponse},
            422: {"model": ErrorResponse},
        },
        tags=["analyses"],
    )
    def analyze_message(
        payload: MessageAnalysisRequest,
        request: Request,
        response: Response,
        temporary_session: Annotated[
            str | None, Header(alias=TEMPORARY_SESSION_HEADER)
        ] = None,
        analysis_provider: MessageAnalysisProvider = Depends(  # noqa: B008
            get_message_provider
        ),
        store: AnalysisReferenceStore = Depends(get_reference_store),  # noqa: B008
    ) -> MessageAnalysisResult:
        result = analysis_provider.analyze(payload)
        retain_for_education(result, request, response, temporary_session, store)
        return result

    app.include_router(router)
    app.include_router(create_education_router())
    app.include_router(create_result_experience_router())
    app.include_router(create_v2_education_router())
    app.include_router(create_investigator_v2_router())
    app.include_router(create_screenshot_router())
    app.include_router(create_account_router())
    app.include_router(create_ownership_router())
    app.include_router(create_v2_ownership_router())
    app.include_router(create_learning_studio_router())
    return app


app = create_app()


def export_openapi(app_instance: FastAPI) -> dict[str, Any]:
    """Return the schema used by the committed snapshot drift test."""
    return app_instance.openapi()
