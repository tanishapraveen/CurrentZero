"""Public equivalence and privacy tests for dark empirical observation."""

from __future__ import annotations

from dataclasses import fields
from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from security_analyzer_v1.analysis.url.dark_empirical import (
    DarkEmpiricalDiagnostic,
    DarkEmpiricalUrlAnalysisService,
)
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.education.references import (
    TEMPORARY_SESSION_HEADER,
    AnalysisReferenceStore,
)
from security_analyzer_v1.main import create_app
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalLimitationId,
    EmpiricalProvenanceStatus,
    EmpiricalResearchSignal,
)
from security_analyzer_v1.schemas import AnalysisResult, UrlAnalysisRequest
from tests.empirical_artifact_support import (
    SYNTHETIC_ARTIFACT_ID,
    write_synthetic_empirical_package,
)


class StaticProvider:
    def __init__(self, result: AnalysisResult) -> None:
        self.result = result

    def analyze(self, request: UrlAnalysisRequest) -> AnalysisResult:
        del request
        return self.result


class StaticEmpirical:
    def __init__(self, signal: EmpiricalResearchSignal) -> None:
        self.signal = signal

    def infer(self, raw_url: str) -> EmpiricalResearchSignal:
        del raw_url
        return self.signal


class RecordingSink:
    def __init__(self) -> None:
        self.items: list[DarkEmpiricalDiagnostic] = []

    def record(self, diagnostic: DarkEmpiricalDiagnostic) -> None:
        self.items.append(diagnostic)


def _result(request: UrlAnalysisRequest) -> AnalysisResult:
    return PassiveUrlAnalysisService().analyze(request)


def _available(*, positive: bool) -> EmpiricalResearchSignal:
    score = 0.9 if positive else 0.1
    return EmpiricalResearchSignal(
        available=True,
        artifact_id="synthetic",
        artifact_version="synthetic-1",
        preprocessing_version="url-text-normalized-1.0.0",
        feature_representation_version="url-character-hashing-1.0.0",
        calibration_version="synthetic-calibration",
        linear_decision_score=1.0 if positive else -1.0,
        uncalibrated_probability=score,
        calibrated_probability=score,
        operating_threshold=0.5,
        threshold_triggered=positive,
        inference_status=EmpiricalInferenceStatus.AVAILABLE,
        inference_duration_ms=2.0,
        limitation_ids=(EmpiricalLimitationId.SYNTHETIC_ARTIFACT,),
        provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
    )


@pytest.mark.parametrize(
    "signal",
    [
        _available(positive=True),
        _available(positive=False),
        EmpiricalResearchSignal.unavailable(EmpiricalInferenceStatus.ARTIFACT_MISSING),
    ],
)
def test_dark_observation_returns_exact_same_public_result_object(
    signal: EmpiricalResearchSignal,
) -> None:
    request = UrlAnalysisRequest(url="https://example.com/help")
    expected = _result(request)
    sink = RecordingSink()
    service = DarkEmpiricalUrlAnalysisService(
        base=StaticProvider(expected),
        empirical=StaticEmpirical(signal),
        sink=sink,
    )

    actual = service.analyze(request)

    assert actual is expected
    assert actual.model_dump(mode="json") == expected.model_dump(mode="json")
    assert len(sink.items) == 1
    assert sink.items[0].inference_status is signal.inference_status
    serialized = actual.model_dump_json()
    assert "empirical" not in serialized.casefold()
    assert "role-b" not in serialized.casefold()


def test_diagnostic_contract_excludes_input_score_evidence_and_identity() -> None:
    names = {item.name for item in fields(DarkEmpiricalDiagnostic)}

    assert names.isdisjoint(
        {
            "url",
            "normalized_url",
            "score",
            "linear_decision_score",
            "uncalibrated_probability",
            "calibrated_probability",
            "artifact_id",
            "evidence",
            "user_id",
        }
    )


def test_empirical_and_sink_failures_cannot_change_public_analysis() -> None:
    request = UrlAnalysisRequest(url="https://example.com/help")
    expected = _result(request)

    class FailingEmpirical:
        def infer(self, raw_url: str) -> EmpiricalResearchSignal:
            raise RuntimeError(raw_url)

    class FailingSink:
        def record(self, diagnostic: DarkEmpiricalDiagnostic) -> None:
            raise RuntimeError(str(diagnostic))

    actual = DarkEmpiricalUrlAnalysisService(
        base=StaticProvider(expected),
        empirical=FailingEmpirical(),
        sink=FailingSink(),
    ).analyze(request)

    assert actual is expected


def test_failed_analysis_without_scores_skips_diagnostic() -> None:
    request = UrlAnalysisRequest(url="https://example.com/help")
    failed = _result(request).model_copy(update={"risk": None, "confidence": None})
    sink = RecordingSink()

    actual = DarkEmpiricalUrlAnalysisService(
        base=StaticProvider(failed),
        empirical=StaticEmpirical(_available(positive=True)),
        sink=sink,
    ).analyze(request)

    assert actual is failed
    assert sink.items == []


def test_empirical_signal_never_enters_public_contract_snapshot_or_education(
    tmp_path: Path,
) -> None:
    _, digest = write_synthetic_empirical_package(tmp_path)
    store = AnalysisReferenceStore(
        ttl_seconds=60, capacity=10, max_snapshot_bytes=65536
    )
    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        enable_empirical_predictor=True,
        empirical_artifact_root=tmp_path,
        empirical_manifest_relative_path="synthetic-empirical/manifest.json",
        empirical_manifest_sha256=digest,
    )

    with TestClient(create_app(settings=settings, reference_store=store)) as client:
        analysis = client.post(
            "/api/v1/analyses/url",
            json={"url": "https://example.com/help"},
        )
        assert analysis.status_code == 200
        session = analysis.headers[TEMPORARY_SESSION_HEADER]
        analysis_id = analysis.json()["analysis_id"]
        headers = {TEMPORARY_SESSION_HEADER: session}
        investigator = client.post(
            f"/api/v1/analyses/{analysis_id}/investigator", headers=headers
        )
        check = client.get(
            f"/api/v1/analyses/{analysis_id}/knowledge-check", headers=headers
        )
        openapi = client.get("/openapi.json")

    snapshot = store.get(session, UUID(analysis_id))
    combined = " ".join(
        (
            analysis.text,
            investigator.text,
            check.text,
            openapi.text,
            snapshot.model_dump_json(),
        )
    ).casefold()
    assert investigator.status_code == 200
    assert check.status_code == 200
    assert SYNTHETIC_ARTIFACT_ID not in combined
    assert "empiricalresearchsignal" not in combined
    assert "role-b-research-policy" not in combined
    assert "calibrated_probability" not in combined
    assert "uncalibrated_probability" not in combined
    assert "linear_decision_score" not in combined
