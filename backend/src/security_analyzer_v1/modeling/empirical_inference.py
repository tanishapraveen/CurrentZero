"""Dependency-light inference over a validated research-only artifact."""

from __future__ import annotations

import math
import struct
import sys
from collections.abc import Callable, Sequence
from ctypes import CDLL, c_float
from ctypes.util import find_library
from functools import lru_cache
from time import perf_counter
from typing import Protocol, cast

from security_analyzer_v1.analysis.url.empirical_preprocessing import (
    DomainRepresentation,
    SuffixMode,
    UrlTextNormalizationError,
    hash_normalized_text,
    transform_url_text,
)
from security_analyzer_v1.modeling.empirical_artifacts import LoadedEmpiricalArtifact
from security_analyzer_v1.modeling.empirical_signal import (
    EmpiricalInferenceStatus,
    EmpiricalLimitationId,
    EmpiricalProvenanceStatus,
    EmpiricalResearchSignal,
)

# The approved 50 ms p95 is a benchmark target. The mandatory per-request hard
# stop is 250 ms; target misses are reported without weakening safety controls.
MAX_EMPIRICAL_INFERENCE_SECONDS = 0.250


class EmpiricalInferenceProvider(Protocol):
    def infer(self, raw_url: str) -> EmpiricalResearchSignal:
        """Return a private signal without retaining or exposing the URL."""


class ResearchEmpiricalInferenceService:
    """Score one request transiently with a prevalidated research package."""

    def __init__(
        self,
        package: LoadedEmpiricalArtifact,
        *,
        clock: Callable[[], float] = perf_counter,
    ) -> None:
        self._package = package
        self._clock = clock

    def infer(self, raw_url: str) -> EmpiricalResearchSignal:
        started = self._clock()
        try:
            bundle = transform_url_text(raw_url)
            text = bundle.text(
                DomainRepresentation.DOMAIN_TEXT_PRESERVING,
                SuffixMode.TEXT_RETAINED,
            )
            vector = hash_normalized_text(text)
            linear_decision_score = _float32_sparse_dot(
                self._package.model.intercept,
                self._package.coefficients,
                vector.indices,
                vector.values,
            )
            if not math.isfinite(linear_decision_score):
                raise ArithmeticError("Empirical linear score is not finite")
            uncalibrated_probability = _float32_sigmoid(linear_decision_score)
            calibrated_probability = _calibrate(uncalibrated_probability, self._package)
        except UrlTextNormalizationError:
            return EmpiricalResearchSignal.unavailable(
                EmpiricalInferenceStatus.PREPROCESSING_REJECTED,
                duration_ms=_duration_ms(started, self._clock()),
            )
        except Exception:
            return EmpiricalResearchSignal.unavailable(
                EmpiricalInferenceStatus.INFERENCE_FAILED,
                duration_ms=_duration_ms(started, self._clock()),
            )

        duration_ms = _duration_ms(started, self._clock())
        if duration_ms > MAX_EMPIRICAL_INFERENCE_SECONDS * 1000:
            return EmpiricalResearchSignal.unavailable(
                EmpiricalInferenceStatus.TIME_BUDGET_EXCEEDED,
                duration_ms=duration_ms,
            )
        manifest = self._package.manifest
        model = self._package.model
        artifact_limitations = (
            (EmpiricalLimitationId.SYNTHETIC_ARTIFACT,)
            if manifest.synthetic
            else (
                EmpiricalLimitationId.DETERMINISTIC_RECONSTRUCTION,
                EmpiricalLimitationId.ORIGINAL_BINARY_NOT_RETAINED,
            )
        )
        return EmpiricalResearchSignal(
            available=True,
            artifact_id=manifest.artifact_id,
            artifact_version=manifest.artifact_version,
            preprocessing_version=manifest.preprocessing_version,
            feature_representation_version=manifest.feature_representation_version,
            calibration_version=manifest.calibration_version,
            linear_decision_score=linear_decision_score,
            uncalibrated_probability=uncalibrated_probability,
            calibrated_probability=calibrated_probability,
            operating_threshold=model.operating_threshold,
            threshold_triggered=(uncalibrated_probability >= model.operating_threshold),
            inference_status=EmpiricalInferenceStatus.AVAILABLE,
            inference_duration_ms=duration_ms,
            limitation_ids=(
                *artifact_limitations,
                EmpiricalLimitationId.RESEARCH_ONLY,
                EmpiricalLimitationId.NO_EXTERNAL_CONFIRMATION,
                EmpiricalLimitationId.NOT_PRODUCT_APPROVED,
            ),
            provenance_status=EmpiricalProvenanceStatus.VERIFIED_RESEARCH,
        )


class UnavailableEmpiricalInferenceService:
    def __init__(self, status: EmpiricalInferenceStatus) -> None:
        if status is EmpiricalInferenceStatus.AVAILABLE:
            raise ValueError("Unavailable provider cannot use available status")
        self._status = status

    def infer(self, raw_url: str) -> EmpiricalResearchSignal:
        del raw_url
        return EmpiricalResearchSignal.unavailable(self._status)


def _calibrate(
    uncalibrated_probability: float, package: LoadedEmpiricalArtifact
) -> float:
    artifact = package.calibration
    calibrated = _stable_sigmoid(
        artifact.coefficient * uncalibrated_probability + artifact.intercept
    )
    if not math.isfinite(calibrated):
        raise ArithmeticError("Empirical calibrated probability is not finite")
    return calibrated


def _stable_sigmoid(value: float) -> float:
    if value >= 0:
        return 1.0 / (1.0 + math.exp(-value))
    exponential = math.exp(value)
    return exponential / (1.0 + exponential)


def _float32_sparse_dot(
    intercept: float,
    coefficients: Sequence[float],
    indices: tuple[int, ...],
    values: tuple[float, ...],
) -> float:
    """Reproduce the frozen CSR float32 dot order before adding intercept."""

    total = _float32(0.0)
    for index, value in zip(indices, values, strict=True):
        total = _float32(total + _float32(float(coefficients[index]) * value))
    return _float32(total + _float32(intercept))


def _float32_sigmoid(value: float) -> float:
    """Match scikit-learn/SciPy's native float32 positive probability."""

    if not math.isfinite(value):
        raise ArithmeticError("Empirical float32 sigmoid input is not finite")
    exponential = _native_expf(_float32(-value))
    if math.isinf(exponential):
        return 0.0
    return _float32(1.0 / _float32(1.0 + exponential))


@lru_cache(maxsize=1)
def _expf_function() -> Callable[[c_float], float]:
    library_name = "ucrtbase" if sys.platform == "win32" else find_library("m")
    if not library_name:
        raise ArithmeticError("Native float32 exponential is unavailable")
    function = CDLL(library_name).expf
    function.argtypes = [c_float]
    function.restype = c_float
    return cast(Callable[[c_float], float], function)


def _native_expf(value: float) -> float:
    result = float(_expf_function()(c_float(value)))
    if math.isnan(result):
        raise ArithmeticError("Native float32 exponential is invalid")
    return result


def _float32(value: float) -> float:
    return cast(float, struct.unpack("<f", struct.pack("<f", value))[0])


def _duration_ms(started: float, finished: float) -> float:
    duration = (finished - started) * 1000
    return max(0.0, duration) if math.isfinite(duration) else 0.0
