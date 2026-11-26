"""Opt-in verification against the ignored private reconstructed B1 artifact."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from security_analyzer_v1.analysis.url.dark_empirical import (
    DarkEmpiricalDiagnostic,
    DarkEmpiricalUrlAnalysisService,
)
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.modeling.empirical_artifacts import (
    LocalEmpiricalArtifactRegistry,
)
from security_analyzer_v1.modeling.empirical_inference import (
    ResearchEmpiricalInferenceService,
)
from security_analyzer_v1.schemas import AnalysisResult, UrlAnalysisRequest

PRIVATE_ROOT = os.environ.get("B1_PRIVATE_ARTIFACT_ROOT")
PRIVATE_DIGEST = os.environ.get("B1_PRIVATE_MANIFEST_SHA256")
pytestmark = pytest.mark.skipif(
    not PRIVATE_ROOT or not PRIVATE_DIGEST,
    reason="private B1 artifact verification is explicitly opt-in",
)


class _StaticResultProvider:
    def __init__(self, result: AnalysisResult) -> None:
        self._result = result

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        del request
        return self._result


class _RecordingSink:
    def __init__(self) -> None:
        self.items: list[DarkEmpiricalDiagnostic] = []

    def record(self, diagnostic: DarkEmpiricalDiagnostic) -> None:
        self.items.append(diagnostic)


def _load_private_service() -> ResearchEmpiricalInferenceService:
    assert PRIVATE_ROOT is not None
    assert PRIVATE_DIGEST is not None
    package = LocalEmpiricalArtifactRegistry(
        artifact_root=Path(PRIVATE_ROOT)
    ).load_research(
        manifest_relative_path=(
            "x2b-b1-domain-preserving-source-class-balanced/manifest.json"
        ),
        expected_manifest_sha256=PRIVATE_DIGEST,
    )
    return ResearchEmpiricalInferenceService(package)


def test_real_b1_runtime_is_available_and_dark_public_result_is_identical() -> None:
    empirical = _load_private_service()
    fixtures = (
        "https://example.com/help",
        "https://xn--bcher-kva.example/help",
        "https://example.com/help?token=synthetic-value",
    )

    for raw_url in fixtures:
        request = UrlAnalysisRequest(url=raw_url)
        expected = PassiveUrlAnalysisService().analyze(request)
        sink = _RecordingSink()
        actual = DarkEmpiricalUrlAnalysisService(
            base=_StaticResultProvider(expected),
            empirical=empirical,
            sink=sink,
        ).analyze(request)

        assert actual is expected
        assert actual.model_dump(mode="json") == expected.model_dump(mode="json")
        assert len(sink.items) == 1
        assert sink.items[0].available is True
        serialized = actual.model_dump_json().casefold()
        assert "empirical" not in serialized
        assert "role-b" not in serialized


def test_real_b1_configuration_is_rejected_before_production_loading() -> None:
    assert PRIVATE_ROOT is not None
    assert PRIVATE_DIGEST is not None

    with pytest.raises(
        ValidationError,
        match="empirical predictor is forbidden in production",
    ):
        Settings(
            app_environment=AppEnvironment.PRODUCTION,
            enable_empirical_predictor=True,
            use_development_predictor=False,
            database_url="postgresql+psycopg://local:local@127.0.0.1/local",
            empirical_artifact_root=Path(PRIVATE_ROOT),
            empirical_manifest_relative_path=(
                "x2b-b1-domain-preserving-source-class-balanced/manifest.json"
            ),
            empirical_manifest_sha256=PRIVATE_DIGEST,
        )
