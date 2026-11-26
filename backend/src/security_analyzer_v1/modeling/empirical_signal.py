"""Internal, privacy-minimized signal emitted by dark empirical inference."""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


class EmpiricalInferenceStatus(StrEnum):
    DISABLED = "disabled"
    AVAILABLE = "available"
    ARTIFACT_MISSING = "artifact_missing"
    ARTIFACT_INVALID = "artifact_invalid"
    PREPROCESSING_REJECTED = "preprocessing_rejected"
    INCOMPATIBLE_RUNTIME = "incompatible_runtime"
    INFERENCE_FAILED = "inference_failed"
    TIME_BUDGET_EXCEEDED = "time_budget_exceeded"


class EmpiricalProvenanceStatus(StrEnum):
    NOT_EVALUATED = "not_evaluated"
    VERIFIED_RESEARCH = "verified_research"


class EmpiricalLimitationId(StrEnum):
    SYNTHETIC_ARTIFACT = "synthetic_artifact"
    DETERMINISTIC_RECONSTRUCTION = "deterministic_reconstruction"
    ORIGINAL_BINARY_NOT_RETAINED = "original_binary_not_retained"
    RESEARCH_ONLY = "research_only"
    NO_EXTERNAL_CONFIRMATION = "no_external_confirmation"
    NOT_PRODUCT_APPROVED = "not_product_approved"


@dataclass(frozen=True, slots=True)
class EmpiricalResearchSignal:
    """A non-public model signal containing no input or evidence material."""

    available: bool
    artifact_id: str | None
    artifact_version: str | None
    preprocessing_version: str | None
    feature_representation_version: str | None
    calibration_version: str | None
    linear_decision_score: float | None
    uncalibrated_probability: float | None
    calibrated_probability: float | None
    operating_threshold: float | None
    threshold_triggered: bool | None
    inference_status: EmpiricalInferenceStatus
    inference_duration_ms: float
    limitation_ids: tuple[EmpiricalLimitationId, ...]
    provenance_status: EmpiricalProvenanceStatus

    def __post_init__(self) -> None:
        if not math.isfinite(self.inference_duration_ms):
            raise ValueError("Inference duration must be finite")
        if self.inference_duration_ms < 0:
            raise ValueError("Inference duration cannot be negative")
        if len(set(self.limitation_ids)) != len(self.limitation_ids):
            raise ValueError("Empirical limitation IDs must be unique")
        if self.available:
            self._validate_available()
        else:
            self._validate_unavailable()

    def _validate_available(self) -> None:
        identifiers = (
            self.artifact_id,
            self.artifact_version,
            self.preprocessing_version,
            self.feature_representation_version,
            self.calibration_version,
        )
        if any(value is None or not value.strip() for value in identifiers):
            raise ValueError("Available empirical signal requires trusted identity")
        if self.inference_status is not EmpiricalInferenceStatus.AVAILABLE:
            raise ValueError("Available empirical signal requires successful status")
        if self.provenance_status is not EmpiricalProvenanceStatus.VERIFIED_RESEARCH:
            raise ValueError("Available empirical signal requires verified provenance")
        if self.linear_decision_score is None or not math.isfinite(
            self.linear_decision_score
        ):
            raise ValueError(
                "Available empirical signal requires a finite linear decision score"
            )
        if self.uncalibrated_probability is None or not math.isfinite(
            self.uncalibrated_probability
        ):
            raise ValueError(
                "Available empirical signal requires a finite uncalibrated probability"
            )
        if not 0 <= self.uncalibrated_probability <= 1:
            raise ValueError("Uncalibrated probability must be bounded")
        if self.calibrated_probability is None or not math.isfinite(
            self.calibrated_probability
        ):
            raise ValueError("Available empirical signal requires a finite probability")
        if not 0 <= self.calibrated_probability <= 1:
            raise ValueError("Calibrated probability must be bounded")
        if self.operating_threshold is None or not math.isfinite(
            self.operating_threshold
        ):
            raise ValueError("Available empirical signal requires a finite threshold")
        if not 0 <= self.operating_threshold <= 1:
            raise ValueError("Operating threshold is outside its declared score scale")
        expected = self.uncalibrated_probability >= self.operating_threshold
        if self.threshold_triggered is not expected:
            raise ValueError(
                "Threshold result is inconsistent with uncalibrated probability"
            )

    def _validate_unavailable(self) -> None:
        if self.inference_status is EmpiricalInferenceStatus.AVAILABLE:
            raise ValueError(
                "Unavailable empirical signal cannot have available status"
            )
        if any(
            value is not None
            for value in (
                self.artifact_id,
                self.artifact_version,
                self.preprocessing_version,
                self.feature_representation_version,
                self.calibration_version,
                self.linear_decision_score,
                self.uncalibrated_probability,
                self.calibrated_probability,
                self.operating_threshold,
                self.threshold_triggered,
            )
        ):
            raise ValueError("Unavailable empirical signal cannot retain model data")
        if self.provenance_status is not EmpiricalProvenanceStatus.NOT_EVALUATED:
            raise ValueError("Unavailable empirical provenance must be unevaluated")

    @classmethod
    def unavailable(
        cls,
        status: EmpiricalInferenceStatus,
        *,
        duration_ms: float = 0.0,
    ) -> EmpiricalResearchSignal:
        if status is EmpiricalInferenceStatus.AVAILABLE:
            raise ValueError("Available status requires a complete signal")
        return cls(
            available=False,
            artifact_id=None,
            artifact_version=None,
            preprocessing_version=None,
            feature_representation_version=None,
            calibration_version=None,
            linear_decision_score=None,
            uncalibrated_probability=None,
            calibrated_probability=None,
            operating_threshold=None,
            threshold_triggered=None,
            inference_status=status,
            inference_duration_ms=duration_ms,
            limitation_ids=(),
            provenance_status=EmpiricalProvenanceStatus.NOT_EVALUATED,
        )


DISABLED_EMPIRICAL_SIGNAL = EmpiricalResearchSignal.unavailable(
    EmpiricalInferenceStatus.DISABLED
)
