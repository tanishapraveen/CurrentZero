"""Strict, versioned experiment configuration with no notebook state."""

import tomllib
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from security_analyzer_v1_ml.splits import SplitConfig

NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
CandidateName = Literal["transparent_logistic", "constrained_tree"]


class ExperimentConfigError(ValueError):
    """Raised when a reproducible experiment configuration is invalid."""


class LogisticConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    solver: Literal["liblinear"]
    penalty: Literal["l2"]
    c: float = Field(gt=0, le=1_000)
    max_iter: int = Field(ge=100, le=10_000)


class TreeConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    criterion: Literal["gini"]
    max_depth: int = Field(ge=1, le=5)
    min_samples_leaf: int = Field(ge=2, le=1_000)


class CalibrationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    method: Literal["platt-logit-1.0.0"]
    solver: Literal["liblinear"]
    c: float = Field(gt=0, le=10_000)
    max_iter: int = Field(ge=100, le=10_000)
    minimum_samples_per_class: int = Field(ge=4, le=100_000)
    input_clip_epsilon: float = Field(ge=1e-12, le=0.01)


class ThresholdConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    method: Literal["fixed-synthetic-research-policy-1.0.0"]
    caution_minimum: float = Field(gt=0, lt=1)
    high_risk_minimum: float = Field(gt=0, lt=1)

    @field_validator("high_risk_minimum")
    @classmethod
    def high_exceeds_caution(cls, value: float, info: object) -> float:
        data = getattr(info, "data", {})
        caution = data.get("caution_minimum")
        if isinstance(caution, float) and value <= caution:
            raise ValueError("High Risk threshold must exceed Caution threshold")
        return value


class EvaluationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    ece_bins: int = Field(ge=2, le=20)
    threshold_grid: tuple[float, ...] = Field(min_length=2, max_length=20)
    final_test_reason: NonBlank

    @field_validator("threshold_grid")
    @classmethod
    def valid_threshold_grid(cls, value: tuple[float, ...]) -> tuple[float, ...]:
        if any(threshold <= 0 or threshold >= 1 for threshold in value):
            raise ValueError("Evaluation thresholds must be inside zero and one")
        if tuple(sorted(set(value))) != value:
            raise ValueError("Evaluation thresholds must be unique and increasing")
        return value


class ExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    experiment_id: NonBlank
    experiment_timestamp: datetime
    dataset_manifest: NonBlank
    output_directory: NonBlank
    python_seed: int = Field(ge=0, le=2**32 - 1)
    numpy_seed: int = Field(ge=0, le=2**32 - 1)
    sklearn_seed: int = Field(ge=0, le=2**32 - 1)
    thread_count: Literal[1]
    selection_metric: Literal["f1"]
    selection_tie_priority: tuple[CandidateName, CandidateName]
    synthetic_disclaimer: NonBlank
    split: SplitConfig
    logistic: LogisticConfig
    tree: TreeConfig
    calibration: CalibrationConfig
    thresholds: ThresholdConfig
    evaluation: EvaluationConfig

    @field_validator("selection_tie_priority")
    @classmethod
    def candidates_are_unique(
        cls,
        value: tuple[CandidateName, CandidateName],
    ) -> tuple[CandidateName, CandidateName]:
        if set(value) != {"transparent_logistic", "constrained_tree"}:
            raise ValueError("Selection priority must include each candidate once")
        return value


def load_experiment_config(path: Path) -> ExperimentConfig:
    try:
        raw = path.read_bytes()
        value = tomllib.loads(raw.decode("utf-8"))
        return ExperimentConfig.model_validate(value)
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError, ValueError) as error:
        raise ExperimentConfigError("Experiment configuration is invalid") from error
