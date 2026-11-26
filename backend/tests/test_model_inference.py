"""Dependency-light deterministic inference and explanation-boundary tests."""

import copy
import math
import socket
from pathlib import Path
from unittest.mock import patch

import pytest
from artifact_support import write_test_artifact

from security_analyzer_v1.analysis.url.calibration import DevelopmentOrdinalCalibrator
from security_analyzer_v1.analysis.url.features import LexicalUrlFeatureExtractor
from security_analyzer_v1.analysis.url.normalization import PassiveUrlNormalizer
from security_analyzer_v1.analysis.url.predictor import (
    DevelopmentRulePredictor,
    PredictorProviderMode,
    RawUrlPrediction,
)
from security_analyzer_v1.analysis.url.service import PassiveUrlAnalysisService
from security_analyzer_v1.analysis.url.vector import LexicalUrlFeatureVectorBuilder
from security_analyzer_v1.modeling.artifacts import LocalArtifactRegistry
from security_analyzer_v1.modeling.inference import (
    ArtifactSigmoidRiskCalibrator,
    ModelInferenceError,
    TransparentLogisticPredictor,
)
from security_analyzer_v1.schemas import RiskLevel, UrlAnalysisRequest


def _runtime(tmp_path: Path):  # type: ignore[no-untyped-def]
    _, digest = write_test_artifact(tmp_path)
    package = LocalArtifactRegistry(artifact_root=tmp_path).load_research(
        manifest_relative_path="artifact/manifest.json",
        expected_manifest_sha256=digest,
    )
    vector = LexicalUrlFeatureVectorBuilder().build(
        LexicalUrlFeatureExtractor().extract(
            PassiveUrlNormalizer().normalize(
                "https://user@paypal-login.example.com/verify/account"
            )
        )
    )
    return package, vector


def test_runtime_prediction_is_deterministic_offline_and_typed(tmp_path: Path) -> None:
    package, vector = _runtime(tmp_path)
    predictor = TransparentLogisticPredictor(package)
    with (
        patch.object(socket, "create_connection", side_effect=AssertionError),
        patch.object(socket, "getaddrinfo", side_effect=AssertionError),
    ):
        first = predictor.predict(vector)
        second = predictor.predict(vector)

    assert first == second
    assert first.provider_mode is PredictorProviderMode.RESEARCH
    assert first.raw_likelihood is not None
    assert 0 <= first.raw_likelihood <= 1
    assert first.band is None
    assert first.placeholder is False
    assert predictor.placeholder is False


def test_runtime_calibration_maps_likelihood_to_approved_risk_bands(
    tmp_path: Path,
) -> None:
    package, vector = _runtime(tmp_path)
    calibrator = ArtifactSigmoidRiskCalibrator(package)

    def prediction(value: float) -> RawUrlPrediction:
        return RawUrlPrediction(
            band=None,
            raw_likelihood=value,
            triggered_rules=(),
            predictor_version=package.model.model_version,
            placeholder=False,
            provider_mode=PredictorProviderMode.RESEARCH,
        )

    assert calibrator.calibrate(prediction(0.1)).level is RiskLevel.LOW_RISK
    assert calibrator.calibrate(prediction(0.5)).level is RiskLevel.CAUTION
    assert calibrator.calibrate(prediction(0.9)).level is RiskLevel.HIGH_RISK
    with pytest.raises(ModelInferenceError, match="requires a likelihood"):
        calibrator.calibrate(DevelopmentRulePredictor().predict(vector))


def test_research_result_keeps_deterministic_evidence_authoritative(
    tmp_path: Path,
) -> None:
    package, _ = _runtime(tmp_path)
    service = PassiveUrlAnalysisService(
        predictor=TransparentLogisticPredictor(package),
        calibrator=ArtifactSigmoidRiskCalibrator(package),
    )

    result = service.analyze(
        UrlAnalysisRequest(url="https://user@paypal-login.example.com/verify/account")
    )

    assert result.model_version == package.model.model_version
    assert any(
        "research-only artifact" in factor for factor in result.uncertainty.factors
    )
    assert all(
        "contribution" not in item.explanation for item in result.suspicious_evidence
    )
    assert {item.evidence_id for item in result.suspicious_evidence} >= {
        "url_userinfo_deception",
        "brand_domain_mismatch",
    }


def test_contributions_are_bounded_diagnostics_not_result_evidence(
    tmp_path: Path,
) -> None:
    package, vector = _runtime(tmp_path)
    predictor = TransparentLogisticPredictor(package)

    contributions = predictor.diagnostic_contributions(vector, limit=3)

    assert len(contributions) == 3
    assert all(item.feature_name in vector.names for item in contributions)
    with pytest.raises(ModelInferenceError, match="outside the safe range"):
        predictor.diagnostic_contributions(vector, limit=0)
    with pytest.raises(ModelInferenceError, match="outside the safe range"):
        predictor.diagnostic_contributions(vector, limit=11)


def test_inference_duration_limit_fails_typed(tmp_path: Path) -> None:
    package, vector = _runtime(tmp_path)
    predictor = TransparentLogisticPredictor(package)
    with (
        patch(
            "security_analyzer_v1.modeling.inference.time.perf_counter",
            side_effect=[0.0, 1.0],
        ),
        pytest.raises(ModelInferenceError, match="duration limit"),
    ):
        predictor.predict(vector)


def test_inference_rejects_contract_drift_and_nonfinite_math(tmp_path: Path) -> None:
    package, vector = _runtime(tmp_path)
    predictor = TransparentLogisticPredictor(package)

    wrong_order = copy.copy(vector)
    object.__setattr__(wrong_order, "names", tuple(reversed(vector.names)))
    with pytest.raises(ModelInferenceError, match="feature order"):
        predictor.predict(wrong_order)

    wrong_schema = copy.copy(vector)
    object.__setattr__(wrong_schema, "schema_version", "future-schema")
    with pytest.raises(ModelInferenceError, match="feature schema"):
        predictor.predict(wrong_schema)

    coefficients = (math.inf, *package.model.coefficients[1:])
    invalid_model = package.model.model_copy(update={"coefficients": coefficients})
    invalid_package = package.model_copy(update={"model": invalid_model})
    with pytest.raises(ModelInferenceError, match="non-finite linear value"):
        TransparentLogisticPredictor(invalid_package).predict(vector)


def test_raw_prediction_and_development_calibration_reject_wrong_shapes() -> None:
    with pytest.raises(ValueError, match="Development prediction shape"):
        RawUrlPrediction(
            band=None,
            raw_likelihood=None,
            triggered_rules=(),
            predictor_version="test",
            placeholder=True,
            provider_mode=PredictorProviderMode.DEVELOPMENT,
        )
    with pytest.raises(ValueError, match="Learned prediction shape"):
        RawUrlPrediction(
            band=None,
            raw_likelihood=None,
            triggered_rules=(),
            predictor_version="test",
            placeholder=False,
            provider_mode=PredictorProviderMode.RESEARCH,
        )
    development = DevelopmentRulePredictor()
    package_prediction = RawUrlPrediction(
        band=None,
        raw_likelihood=0.5,
        triggered_rules=(),
        predictor_version="test",
        placeholder=False,
        provider_mode=PredictorProviderMode.RESEARCH,
    )
    assert development.placeholder is True
    with pytest.raises(ValueError, match="ordinal band"):
        DevelopmentOrdinalCalibrator().calibrate(package_prediction)
