"""Production fail-fast and feature-flag configuration tests."""

import pytest
from pydantic import ValidationError

from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.provider import (
    MinimizedProviderInput,
    ProviderConfigurationError,
)
from security_analyzer_v1.main import create_app
from security_analyzer_v1.modeling.factory import ModelConfigurationError


def safe_production_values() -> dict[str, object]:
    return {
        "app_environment": AppEnvironment.PRODUCTION,
        "debug": False,
        "cors_allowed_origins": ["https://app.invalid"],
        "enable_active_inspection": False,
        "enable_screenshot_analysis": False,
        "enable_account_system": False,
        "use_development_predictor": False,
        "database_url": "postgresql+psycopg://test-only@localhost/test",
    }


def safe_research_values() -> dict[str, object]:
    return {
        "app_environment": AppEnvironment.RESEARCH_DEMONSTRATION,
        "debug": False,
        "cors_allowed_origins": [
            "http://localhost:7357",
            "http://127.0.0.1:7357",
        ],
        "enable_ai_investigator": False,
        "enable_active_inspection": False,
        "enable_screenshot_analysis": False,
        "enable_account_system": False,
        "use_development_predictor": True,
    }


def test_investigator_v2_is_independent_and_disabled_by_default() -> None:
    settings = Settings()

    assert settings.enable_investigator_v2 is False
    assert settings.enable_ai_investigator is False
    assert settings.enable_external_ai_provider is False
    assert settings.external_ai_monthly_budget_usd == 0


@pytest.mark.parametrize(
    "environment",
    [
        AppEnvironment.DEVELOPMENT,
        AppEnvironment.TESTING,
        AppEnvironment.RESEARCH_DEMONSTRATION,
        AppEnvironment.PRODUCTION,
    ],
)
def test_external_ai_provider_cannot_activate_before_call_approval(
    environment: AppEnvironment,
) -> None:
    values: dict[str, object] = {
        "app_environment": environment,
        "enable_external_ai_provider": True,
    }
    if environment is AppEnvironment.PRODUCTION:
        values |= safe_production_values()
        values["enable_external_ai_provider"] = True
    elif environment is AppEnvironment.RESEARCH_DEMONSTRATION:
        values |= safe_research_values()
        values["enable_external_ai_provider"] = True

    with pytest.raises(ValidationError, match="provider-call approval"):
        Settings.model_validate(values)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("external_ai_monthly_budget_usd", -1),
        ("external_ai_input_per_million_usd", -1),
        ("external_ai_output_per_million_usd", -1),
    ],
)
def test_external_ai_cost_configuration_rejects_negative_values(
    field: str,
    value: int,
) -> None:
    with pytest.raises(ValidationError, match=field):
        Settings.model_validate({field: value})


def test_production_rejects_investigator_v2_before_activation() -> None:
    with pytest.raises(ValidationError, match="Investigator V2"):
        Settings.model_validate(
            safe_production_values() | {"enable_investigator_v2": True}
        )


def test_pre_auth_production_settings_do_not_require_auth_secret() -> None:
    settings = Settings.model_validate(safe_production_values())

    assert settings.auth_session_secret is None
    assert settings.enable_account_system is False


def test_production_requires_auth_secret_only_when_accounts_enabled() -> None:
    values = safe_production_values() | {"enable_account_system": True}

    with pytest.raises(ValidationError, match="AUTH_SESSION_SECRET"):
        Settings.model_validate(values)


def test_production_accounts_accept_explicit_secret() -> None:
    values = safe_production_values() | {
        "enable_account_system": True,
        "auth_session_secret": "test-only-explicit-secret",
        "rate_limit_secret": "test-only-rate-limit-secret",
    }

    settings = Settings.model_validate(values)

    assert settings.auth_session_secret is not None


def test_production_always_requires_database_configuration() -> None:
    values = safe_production_values() | {"database_url": None}

    with pytest.raises(ValidationError, match="DATABASE_URL"):
        Settings.model_validate(values)


def test_production_accounts_require_purpose_separated_rate_limit_secret() -> None:
    values = safe_production_values() | {
        "enable_account_system": True,
        "auth_session_secret": "test-only-explicit-secret",
    }

    with pytest.raises(ValidationError, match="RATE_LIMIT_SECRET"):
        Settings.model_validate(values)


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"debug": True}, "DEBUG"),
        ({"use_development_predictor": True}, "development predictor"),
        ({"enable_active_inspection": True}, "active inspection"),
        ({"enable_screenshot_analysis": True}, "screenshot analysis"),
        ({"enable_ai_investigator": True}, "external Investigator"),
        ({"enable_empirical_predictor": True}, "empirical predictor"),
        ({"cors_allowed_origins": ["*"]}, "wildcard CORS"),
    ],
)
def test_production_rejects_unsafe_configuration(
    override: dict[str, object], message: str
) -> None:
    with pytest.raises(ValidationError, match=message):
        Settings.model_validate(safe_production_values() | override)


def test_production_requires_artifact_configuration() -> None:
    settings = Settings.model_validate(safe_production_values())

    with pytest.raises(ModelConfigurationError, match="approved artifact"):
        create_app(settings=settings)


def test_production_rejects_empirical_flag_before_artifact_access(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden_access(*args: object, **kwargs: object) -> None:
        raise AssertionError("artifact access must not occur")

    monkeypatch.setattr("pathlib.Path.open", forbidden_access)
    values = safe_production_values() | {
        "enable_empirical_predictor": True,
        "empirical_artifact_root": "C:/must-not-open",
        "empirical_manifest_relative_path": "artifact/manifest.json",
        "empirical_manifest_sha256": "0" * 64,
    }

    with pytest.raises(ValidationError, match="empirical predictor"):
        Settings.model_validate(values)


def test_production_configuration_errors_redact_secret_values() -> None:
    private_marker = "production-private-marker-should-not-be-rendered"
    values = safe_production_values() | {
        "debug": True,
        "auth_session_secret": private_marker,
        "rate_limit_secret": private_marker,
        "database_url": (
            "postgresql+psycopg://private-user:private-password@localhost/demo"
        ),
    }

    with pytest.raises(ValidationError) as captured:
        Settings.model_validate(values)

    message = str(captured.value)
    assert private_marker not in message
    assert "private-password" not in message
    assert "DEBUG" in message


def test_production_rejects_arbitrary_provider_injection() -> None:
    class InjectedProvider:
        def analyze(self, request):  # type: ignore[no-untyped-def]
            raise AssertionError("must not run")

    settings = Settings.model_validate(safe_production_values())

    with pytest.raises(RuntimeError, match="provider injection is forbidden"):
        create_app(settings=settings, provider=InjectedProvider())


@pytest.mark.parametrize(
    ("override", "field"),
    [
        ({"ai_provider_timeout_seconds": 0.0}, "ai_provider_timeout_seconds"),
        ({"ai_provider_timeout_seconds": 31.0}, "ai_provider_timeout_seconds"),
        ({"ai_provider_max_retries": -1}, "ai_provider_max_retries"),
        ({"ai_provider_max_retries": 2}, "ai_provider_max_retries"),
    ],
)
def test_provider_timeout_and_retry_settings_are_bounded(
    override: dict[str, object],
    field: str,
) -> None:
    with pytest.raises(ValidationError, match=field):
        Settings.model_validate(override)


def test_external_investigator_flag_requires_explicit_provider() -> None:
    settings = Settings(enable_ai_investigator=True)

    with pytest.raises(ProviderConfigurationError, match="approved provider"):
        create_app(settings=settings)


def test_external_investigator_accepts_explicit_provider_boundary() -> None:
    class TestProvider:
        async def generate(self, payload: MinimizedProviderInput) -> object:
            return {}

    application = create_app(
        settings=Settings(enable_ai_investigator=True),
        external_investigator_provider=TestProvider(),
    )

    assert application.state.investigator is not None


def test_research_demonstration_accepts_visible_development_predictor() -> None:
    settings = Settings.model_validate(safe_research_values())
    application = create_app(settings=settings)

    assert settings.use_development_predictor is True
    assert application.state.settings.app_environment is (
        AppEnvironment.RESEARCH_DEMONSTRATION
    )


def test_empirical_predictor_defaults_off_and_is_allowed_only_for_dark_research() -> (
    None
):
    assert Settings().enable_empirical_predictor is False
    settings = Settings.model_validate(
        safe_research_values() | {"enable_empirical_predictor": True}
    )
    application = create_app(settings=settings)

    assert settings.enable_empirical_predictor is True
    assert application.state.settings.enable_empirical_predictor is True


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"debug": True}, "DEBUG"),
        ({"enable_active_inspection": True}, "active inspection"),
        ({"enable_screenshot_analysis": True}, "screenshot analysis"),
        ({"enable_ai_investigator": True}, "external Investigator"),
        ({"cors_allowed_origins": ["*"]}, "localhost origins"),
        ({"cors_allowed_origins": ["https://demo.example"]}, "localhost origins"),
    ],
)
def test_research_demonstration_rejects_unsafe_features(
    override: dict[str, object],
    message: str,
) -> None:
    with pytest.raises(ValidationError, match=message):
        Settings.model_validate(safe_research_values() | override)


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"auth_session_secret": None}, "AUTH_SESSION_SECRET"),
        ({"rate_limit_secret": None}, "RATE_LIMIT_SECRET"),
        ({"database_url": None}, "DATABASE_URL"),
        (
            {"database_url": "postgresql+psycopg://test@db.example/demo"},
            "database must use localhost",
        ),
        ({"smtp_host": "smtp.example"}, "SMTP host must use localhost"),
    ],
)
def test_research_accounts_require_local_explicit_services(
    override: dict[str, object],
    message: str,
) -> None:
    values = safe_research_values() | {
        "enable_account_system": True,
        "auth_session_secret": "research-test-auth-secret-000000000000",
        "rate_limit_secret": "research-test-rate-secret-00000000000",
        "database_url": "postgresql+psycopg://test@127.0.0.1/demo",
        "smtp_host": "127.0.0.1",
    }
    with pytest.raises(ValidationError, match=message):
        Settings.model_validate(values | override)


def test_research_accounts_accept_explicit_local_services() -> None:
    settings = Settings.model_validate(
        safe_research_values()
        | {
            "enable_account_system": True,
            "auth_session_secret": "research-test-auth-secret-000000000000",
            "rate_limit_secret": "research-test-rate-secret-00000000000",
            "database_url": "postgresql+psycopg://test@localhost/demo",
            "smtp_host": "localhost",
        }
    )

    assert settings.enable_account_system is True
