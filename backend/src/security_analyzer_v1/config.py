"""Centralized, typed runtime configuration."""

import re
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppEnvironment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    RESEARCH_DEMONSTRATION = "research_demonstration"
    COMPETITION = "competition"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Authentication settings intentionally remain optional while the account
    system is disabled. Production validation becomes conditional on the
    account-system feature flag.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_environment: AppEnvironment = AppEnvironment.DEVELOPMENT
    debug: bool = False
    cors_allowed_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:7357",
            "http://127.0.0.1:7357",
        ]
    )

    enable_ai_investigator: bool = False
    enable_investigator_v2: bool = False
    enable_external_ai_provider: bool = False
    enable_active_inspection: bool = False
    enable_screenshot_analysis: bool = False
    enable_account_system: bool = False
    enable_empirical_predictor: bool = False
    enable_v2_learning_studio: bool = False
    use_development_predictor: bool = True
    screenshot_ocr_image_digest: str | None = None
    screenshot_ocr_docker_executable: Path | None = None
    screenshot_ocr_broker_executable: Path | None = None
    model_artifact_root: Path | None = None
    model_manifest_relative_path: str | None = None
    model_manifest_sha256: str | None = None
    empirical_artifact_root: Path | None = None
    empirical_manifest_relative_path: str | None = None
    empirical_manifest_sha256: str | None = None

    ai_provider_timeout_seconds: float = Field(default=5.0, ge=0.1, le=30.0)
    ai_provider_max_retries: int = Field(default=1, ge=0, le=1)
    external_ai_monthly_budget_usd: Decimal = Field(default=Decimal(0), ge=0)
    external_ai_input_per_million_usd: Decimal = Field(default=Decimal(2), ge=0)
    external_ai_output_per_million_usd: Decimal = Field(default=Decimal(12), ge=0)
    external_ai_safety_id_key: SecretStr | None = None

    education_reference_ttl_seconds: int = Field(default=1_800, ge=60, le=86_400)
    education_reference_capacity: int = Field(default=1_000, ge=1, le=10_000)
    education_reference_max_bytes: int = Field(
        default=262_144,
        ge=65_536,
        le=1_048_576,
    )

    auth_session_secret: SecretStr | None = None
    rate_limit_secret: SecretStr | None = None
    rate_limit_previous_secret: SecretStr | None = None
    database_url: SecretStr | None = None

    smtp_host: str = "127.0.0.1"
    smtp_port: int = Field(default=41025, ge=1, le=65_535)
    mail_from_address: str = "no-reply@security-analyzer.invalid"

    anonymous_session_ttl_seconds: int = Field(default=86_400, ge=900, le=604_800)
    authenticated_session_ttl_seconds: int = Field(
        default=2_592_000,
        ge=3_600,
        le=7_776_000,
    )
    temporary_analysis_ttl_seconds: int = Field(
        default=86_400,
        ge=900,
        le=604_800,
    )
    verification_token_ttl_seconds: int = Field(
        default=86_400,
        ge=900,
        le=604_800,
    )
    password_reset_token_ttl_seconds: int = Field(
        default=1_800,
        ge=300,
        le=86_400,
    )
    rate_limit_retention_seconds: int = Field(
        default=86_400,
        ge=3_600,
        le=604_800,
    )
    security_audit_retention_seconds: int = Field(
        default=7_776_000,
        ge=86_400,
        le=31_536_000,
    )
    transfer_idempotency_ttl_seconds: int = Field(
        default=86_400,
        ge=900,
        le=604_800,
    )

    @model_validator(mode="after")
    def validate_environment_safety(self) -> "Settings":
        if self.enable_external_ai_provider:
            raise ValueError(
                "ENABLE_EXTERNAL_AI_PROVIDER cannot be activated before the "
                "separate Sprint 5B provider-call approval"
            )
        if self.app_environment is AppEnvironment.RESEARCH_DEMONSTRATION:
            return self._validate_research_demonstration()
        if self.app_environment is AppEnvironment.COMPETITION:
            return self._validate_competition()
        if self.app_environment is not AppEnvironment.PRODUCTION:
            self._validate_screenshot_runtime()
            return self

        unsafe: list[str] = []
        if self.enable_empirical_predictor:
            unsafe.append("the empirical predictor is forbidden in production")
        if self.debug:
            unsafe.append("DEBUG must be false in production")
        if self.use_development_predictor:
            unsafe.append("the development predictor is forbidden in production")
        if self.enable_active_inspection:
            unsafe.append("active inspection is forbidden in V1 production")
        if self.enable_screenshot_analysis:
            unsafe.append("screenshot analysis is forbidden in V1 production")
        if self.enable_ai_investigator:
            unsafe.append(
                "external Investigator is forbidden without an approved provider "
                "configuration"
            )
        if self.enable_investigator_v2:
            unsafe.append(
                "Investigator V2 is forbidden before a separate production "
                "activation decision"
            )
        if any(origin.strip() == "*" for origin in self.cors_allowed_origins):
            unsafe.append("wildcard CORS is forbidden in production")
        if self.enable_account_system and not self._has_auth_secret():
            unsafe.append(
                "AUTH_SESSION_SECRET is required when the production account "
                "system is enabled"
            )
        if self.enable_account_system and not self._has_rate_limit_secret():
            unsafe.append(
                "RATE_LIMIT_SECRET is required when the production account "
                "system is enabled"
            )
        if not self._has_database_url():
            unsafe.append("DATABASE_URL is required in production")

        if unsafe:
            raise ValueError("Unsafe production configuration: " + "; ".join(unsafe))
        return self

    @property
    def secure_cookies(self) -> bool:
        return self.app_environment in {
            AppEnvironment.PRODUCTION,
            AppEnvironment.COMPETITION,
        }

    def _validate_competition(self) -> "Settings":
        """Public hosting of the reviewed deterministic build, not ML admission."""
        unsafe: list[str] = []
        if self.debug:
            unsafe.append("DEBUG must be false")
        if self.enable_active_inspection or self.enable_empirical_predictor:
            unsafe.append("active inspection and empirical prediction are forbidden")
        if self.enable_ai_investigator:
            unsafe.append("external Investigator is forbidden")
        if (
            self.rate_limit_secret is None
            or len(self.rate_limit_secret.get_secret_value()) < 32
        ):
            unsafe.append(
                "a purpose-specific RATE_LIMIT_SECRET of at least 32 characters "
                "is required"
            )
        if not self.use_development_predictor:
            unsafe.append(
                "only the reviewed deterministic development predictor is allowed"
            )
        if len(self.cors_allowed_origins) != 1:
            unsafe.append("one explicit HTTPS origin is required")
        for origin in self.cors_allowed_origins:
            parsed = urlsplit(origin)
            if (
                parsed.scheme != "https"
                or not parsed.hostname
                or "*" in origin
                or parsed.username is not None
                or parsed.password is not None
                or parsed.path
                or parsed.query
                or parsed.fragment
                or origin != origin.strip()
            ):
                unsafe.append("one explicit HTTPS origin is required")
        if self.enable_account_system:
            # Public email integration is a separate activation gate. Never expose
            # the development SMTP sink or silently ship broken reset workflows.
            unsafe.append(
                "competition accounts require a verified public email adapter"
            )
        if self.enable_screenshot_analysis and (
            self.screenshot_ocr_broker_executable
            != Path("/usr/local/libexec/currentzero-ocr-client")
        ):
            unsafe.append("the restricted competition OCR broker is required")
        self._validate_screenshot_runtime()
        if unsafe:
            raise ValueError("Unsafe competition configuration: " + "; ".join(unsafe))
        return self

    def _validate_screenshot_runtime(self) -> None:
        if not self.enable_screenshot_analysis:
            return
        if self.app_environment is AppEnvironment.TESTING:
            return
        if self.screenshot_ocr_image_digest is None or not re.fullmatch(
            r"sha256:[a-f0-9]{64}", self.screenshot_ocr_image_digest
        ):
            raise ValueError(
                "SCREENSHOT_OCR_IMAGE_DIGEST must be an exact sha256 digest when "
                "screenshot analysis is enabled"
            )
        if self.screenshot_ocr_docker_executable is None:
            raise ValueError(
                "SCREENSHOT_OCR_DOCKER_EXECUTABLE is required when screenshot "
                "analysis is enabled"
            )

    def _validate_research_demonstration(self) -> "Settings":
        unsafe: list[str] = []
        if self.debug:
            unsafe.append("DEBUG must be false in the research demonstration")
        if self.enable_active_inspection:
            unsafe.append(
                "active inspection is forbidden in the research demonstration"
            )
        if self.enable_screenshot_analysis:
            unsafe.append(
                "screenshot analysis is forbidden in the research demonstration"
            )
        if self.enable_ai_investigator:
            unsafe.append(
                "external Investigator is not configured for the research demonstration"
            )
        if any(
            not self._is_local_origin(origin) for origin in self.cors_allowed_origins
        ):
            unsafe.append(
                "research-demonstration CORS origins must be explicit localhost origins"
            )
        if self.enable_account_system:
            if not self._has_auth_secret():
                unsafe.append(
                    "AUTH_SESSION_SECRET is required when research accounts are enabled"
                )
            if not self._has_rate_limit_secret():
                unsafe.append(
                    "RATE_LIMIT_SECRET is required when research accounts are enabled"
                )
            if not self._has_database_url():
                unsafe.append(
                    "DATABASE_URL is required when research accounts are enabled"
                )
            elif not self._is_local_database():
                unsafe.append("the research-demonstration database must use localhost")
            if self.smtp_host.casefold() not in {"localhost", "127.0.0.1", "::1"}:
                unsafe.append("the research-demonstration SMTP host must use localhost")

        if unsafe:
            raise ValueError(
                "Unsafe research-demonstration configuration: " + "; ".join(unsafe)
            )
        return self

    @staticmethod
    def _is_local_origin(origin: str) -> bool:
        parsed = urlsplit(origin.strip())
        return (
            parsed.scheme in {"http", "https"}
            and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
            and parsed.username is None
            and parsed.password is None
            and not parsed.path.rstrip("/")
            and not parsed.query
            and not parsed.fragment
        )

    def _is_local_database(self) -> bool:
        if self.database_url is None:
            return False
        parsed = urlsplit(self.database_url.get_secret_value())
        return parsed.hostname in {"localhost", "127.0.0.1", "::1"}

    def _has_auth_secret(self) -> bool:
        return bool(
            self.auth_session_secret
            and self.auth_session_secret.get_secret_value().strip()
        )

    def _has_rate_limit_secret(self) -> bool:
        return bool(
            self.rate_limit_secret and self.rate_limit_secret.get_secret_value().strip()
        )

    def _has_database_url(self) -> bool:
        return bool(self.database_url and self.database_url.get_secret_value().strip())
