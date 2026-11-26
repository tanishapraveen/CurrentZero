"""Production startup remains blocked for every Sprint 6 Path B artifact."""

import json
from pathlib import Path

import pytest
from artifact_support import rewrite_manifest, write_test_artifact

from security_analyzer_v1.analysis.url.dark_empirical import (
    DarkEmpiricalUrlAnalysisService,
)
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.modeling.artifacts import ProductionArtifactError
from security_analyzer_v1.modeling.factory import (
    ModelConfigurationError,
    build_configured_url_provider,
)
from security_analyzer_v1.schemas import UrlAnalysisRequest
from tests.empirical_artifact_support import write_synthetic_empirical_package


def _production_settings(root: Path, digest: str) -> Settings:
    return Settings.model_validate(
        {
            "app_environment": AppEnvironment.PRODUCTION,
            "debug": False,
            "cors_allowed_origins": ["https://app.invalid"],
            "enable_active_inspection": False,
            "enable_screenshot_analysis": False,
            "enable_account_system": False,
            "use_development_predictor": False,
            "database_url": "postgresql+psycopg://test-only@localhost/test",
            "model_artifact_root": root,
            "model_manifest_relative_path": "artifact/manifest.json",
            "model_manifest_sha256": digest,
        }
    )


def test_research_artifact_cannot_start_production(tmp_path: Path) -> None:
    _, digest = write_test_artifact(tmp_path)

    with pytest.raises(ProductionArtifactError, match="not approved"):
        build_configured_url_provider(_production_settings(tmp_path, digest))


def test_relabelled_artifact_still_cannot_start_production(tmp_path: Path) -> None:
    manifest_path, _ = write_test_artifact(tmp_path)
    value = json.loads(manifest_path.read_text(encoding="ascii"))
    value["approval_state"] = "approved_for_production"
    provenance = value["provenance"]
    assert isinstance(provenance, dict)
    provenance["synthetic"] = False
    _, digest = rewrite_manifest(tmp_path / "artifact", value)

    with pytest.raises(ProductionArtifactError, match="no reviewed human-approval"):
        build_configured_url_provider(_production_settings(tmp_path, digest))


def test_development_predictor_remains_available_only_when_enabled() -> None:
    provider = build_configured_url_provider(Settings(use_development_predictor=True))

    assert provider is not None
    with pytest.raises(ModelConfigurationError, match="production artifact gate"):
        build_configured_url_provider(
            Settings(
                app_environment=AppEnvironment.TESTING,
                use_development_predictor=False,
            )
        )


def test_production_runtime_lock_excludes_training_toolchain() -> None:
    repository_root = Path(__file__).resolve().parents[2]
    backend_lock = (repository_root / "backend" / "requirements.lock").read_text(
        encoding="utf-8"
    )
    lowered = backend_lock.casefold()

    assert "scikit-learn" not in lowered
    assert "numpy==" not in lowered
    assert "scipy==" not in lowered
    assert "joblib==" not in lowered
    assert "narwhals==" not in lowered
    assert "threadpoolctl==" not in lowered


def test_valid_synthetic_artifact_builds_only_a_dark_wrapper(tmp_path: Path) -> None:
    _, digest = write_synthetic_empirical_package(tmp_path)
    provider = build_configured_url_provider(
        Settings(
            app_environment=AppEnvironment.TESTING,
            enable_empirical_predictor=True,
            empirical_artifact_root=tmp_path,
            empirical_manifest_relative_path="synthetic-empirical/manifest.json",
            empirical_manifest_sha256=digest,
        )
    )

    assert isinstance(provider, DarkEmpiricalUrlAnalysisService)


def test_missing_or_invalid_empirical_artifact_preserves_development_startup(
    tmp_path: Path,
) -> None:
    for settings in (
        Settings(
            app_environment=AppEnvironment.TESTING,
            enable_empirical_predictor=True,
        ),
        Settings(
            app_environment=AppEnvironment.TESTING,
            enable_empirical_predictor=True,
            empirical_artifact_root=tmp_path,
            empirical_manifest_relative_path="missing/manifest.json",
            empirical_manifest_sha256="0" * 64,
        ),
    ):
        provider = build_configured_url_provider(settings)
        result = provider.analyze(UrlAnalysisRequest(url="https://example.com/help"))
        assert result.risk is not None
