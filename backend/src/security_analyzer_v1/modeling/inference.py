"""Bounded dependency-light inference for transparent logistic JSON artifacts."""

import math
import time
from dataclasses import dataclass

from security_analyzer_v1.analysis.url.calibration import CalibratedUrlRisk
from security_analyzer_v1.analysis.url.predictor import (
    PredictorProviderMode,
    RawUrlPrediction,
)
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES, UrlFeatureVector
from security_analyzer_v1.modeling.artifacts import LoadedArtifactPackage
from security_analyzer_v1.schemas import RiskLevel

MAX_INFERENCE_SECONDS = 0.050
MAX_DIAGNOSTIC_CONTRIBUTIONS = 10


class ModelInferenceError(RuntimeError):
    """Typed inference failure without raw-input disclosure."""


@dataclass(frozen=True, slots=True)
class FeatureContribution:
    """A mathematical term for research diagnostics, not a causal explanation."""

    feature_name: str
    term_value: float


class TransparentLogisticPredictor:
    def __init__(self, package: LoadedArtifactPackage) -> None:
        self._package = package

    @property
    def version(self) -> str:
        return self._package.model.model_version

    @property
    def placeholder(self) -> bool:
        return False

    def predict(self, vector: UrlFeatureVector) -> RawUrlPrediction:
        started = time.perf_counter()
        likelihood, _ = self._calculate(vector)
        if time.perf_counter() - started > MAX_INFERENCE_SECONDS:
            raise ModelInferenceError("Model inference exceeded its duration limit")
        return RawUrlPrediction(
            band=None,
            raw_likelihood=likelihood,
            triggered_rules=(),
            predictor_version=self.version,
            placeholder=False,
            provider_mode=PredictorProviderMode.RESEARCH,
        )

    def diagnostic_contributions(
        self,
        vector: UrlFeatureVector,
        *,
        limit: int = 5,
    ) -> tuple[FeatureContribution, ...]:
        if limit < 1 or limit > MAX_DIAGNOSTIC_CONTRIBUTIONS:
            raise ModelInferenceError("Contribution limit is outside the safe range")
        _, terms = self._calculate(vector)
        ordered = sorted(
            zip(URL_FEATURE_NAMES, terms, strict=True),
            key=lambda item: (-abs(item[1]), item[0]),
        )
        return tuple(
            FeatureContribution(feature_name=name, term_value=value)
            for name, value in ordered[:limit]
        )

    def _calculate(self, vector: UrlFeatureVector) -> tuple[float, tuple[float, ...]]:
        model = self._package.model
        if vector.names != model.feature_names:
            raise ModelInferenceError("Inference feature order is incompatible")
        if vector.schema_version != model.feature_schema_version:
            raise ModelInferenceError("Inference feature schema is incompatible")
        standardized = tuple(
            (value - mean) / scale
            for value, mean, scale in zip(
                vector.values,
                model.means,
                model.scales,
                strict=True,
            )
        )
        terms = tuple(
            value * coefficient
            for value, coefficient in zip(
                standardized,
                model.coefficients,
                strict=True,
            )
        )
        linear = model.intercept + math.fsum(terms)
        if not math.isfinite(linear):
            raise ModelInferenceError("Inference produced a non-finite linear value")
        return _stable_sigmoid(linear), terms


class ArtifactSigmoidRiskCalibrator:
    def __init__(self, package: LoadedArtifactPackage) -> None:
        self._package = package

    def calibrate(self, prediction: RawUrlPrediction) -> CalibratedUrlRisk:
        if prediction.raw_likelihood is None:
            raise ModelInferenceError("Learned calibration requires a likelihood")
        artifact = self._package.calibration
        clipped = min(
            max(prediction.raw_likelihood, artifact.input_clip_epsilon),
            1.0 - artifact.input_clip_epsilon,
        )
        logit = math.log(clipped / (1.0 - clipped))
        likelihood = _stable_sigmoid(artifact.coefficient * logit + artifact.intercept)
        manifest = self._package.manifest
        if likelihood >= manifest.high_risk_minimum:
            level = RiskLevel.HIGH_RISK
        elif likelihood >= manifest.caution_minimum:
            level = RiskLevel.CAUTION
        else:
            level = RiskLevel.LOW_RISK
        return CalibratedUrlRisk(
            level=level,
            calibration_version=artifact.calibration_version,
            placeholder=False,
        )


def _stable_sigmoid(value: float) -> float:
    if value >= 0:
        return 1.0 / (1.0 + math.exp(-value))
    exponential = math.exp(value)
    return exponential / (1.0 + exponential)
