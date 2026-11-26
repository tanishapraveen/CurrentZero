"""Strict configuration for the bounded empirical URL research path."""

import hashlib
import tomllib
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from security_analyzer_v1.analysis.url.features import FEATURE_SCHEMA_VERSION
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

Sha256 = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]


class EmpiricalConfigError(ValueError):
    """Raised when an empirical experiment cannot be bounded safely."""


class PrivacyConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    policy_version: Literal["url-corpus-privacy-1.0.0"]
    quarantine_email_addresses: bool
    quarantine_phone_numbers: bool
    quarantine_embedded_credentials: bool
    quarantine_sensitive_query_parameters: bool
    quarantine_token_like_values: bool
    quarantine_verification_codes: bool
    quarantine_private_identifiers: bool


class LeakageConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    algorithm_version: Literal["url-leakage-groups-1.0.0"]
    near_duplicate_algorithm: Literal["token-simhash64-1.0.0"]
    near_duplicate_hamming_max: int = Field(ge=1, le=16)
    near_duplicate_band_bits: Literal[8, 16]
    near_duplicate_candidate_cap: int = Field(ge=8, le=1024)
    oversized_relation_bucket_cap: int = Field(ge=100, le=100_000)


class SplitConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    algorithm_version: Literal["group-isolated-four-way-1.0.0"]
    train: float = Field(gt=0, lt=1)
    validation: float = Field(gt=0, lt=1)
    calibration: float = Field(gt=0, lt=1)
    final_test: float = Field(gt=0, lt=1)
    minimum_groups_per_class_per_split: int = Field(ge=1)

    @model_validator(mode="after")
    def require_complete_partition(self) -> "SplitConfig":
        if (
            abs(
                sum((self.train, self.validation, self.calibration, self.final_test))
                - 1
            )
            > 1e-9
        ):
            raise ValueError("Empirical split ratios must sum to one")
        return self


class CandidateConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    development_policy: bool
    standardized_logistic: bool
    constrained_tree: bool
    bounded_random_forest: bool
    class_weights: list[Literal["ordinary", "balanced"]] = Field(min_length=1)
    logistic_c: list[float] = Field(min_length=1)
    tree_max_depth: list[int] = Field(min_length=1)
    tree_min_samples_leaf: list[int] = Field(min_length=1)
    forest_estimators: list[int] = Field(min_length=1)
    forest_max_depth: list[int] = Field(min_length=1)
    forest_min_samples_leaf: list[int] = Field(min_length=1)
    forest_max_features: list[Literal["sqrt"]] = Field(min_length=1)

    @model_validator(mode="after")
    def require_bounded_candidates(self) -> "CandidateConfig":
        if not all(
            (
                self.development_policy,
                self.standardized_logistic,
                self.constrained_tree,
                self.bounded_random_forest,
            )
        ):
            raise ValueError("All four approved candidate families are required")
        if any(value <= 0 or value > 100 for value in self.logistic_c):
            raise ValueError("Logistic C is outside its bounded range")
        if any(
            value < 1 or value > 16
            for value in (*self.tree_max_depth, *self.forest_max_depth)
        ):
            raise ValueError("Tree depth is outside its bounded range")
        if any(value < 1 or value > 500 for value in self.forest_estimators):
            raise ValueError("Forest size is outside its bounded range")
        return self


class CalibrationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    default_method: Literal["platt-logit-1.0.0"]
    isotonic_minimum_independent_groups_per_class: int = Field(ge=1000)
    reliability_bins: int = Field(ge=5, le=50)


class SelectionConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    rule_version: Literal["multi-criterion-simpler-when-equivalent-1.0.0"]
    provisional_phishing_recall_goal: float = Field(gt=0, le=1)
    provisional_benign_fpr_goal: float = Field(ge=0, lt=1)
    material_pr_auc_difference: float = Field(gt=0, lt=0.1)


class FinalTestConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    sealed: Literal[True]
    unseal_flag: Literal["--authorize-final-test-unseal"]
    approval_record: str
    global_registry: str


class EmpiricalExperimentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    config_schema_version: Literal["empirical-url-experiment-config-1.0.0"]
    experiment_id: str
    experiment_timestamp: str
    source_metadata: str
    archive_path: str
    csv_path: str
    work_directory: str
    run_directory: str
    feature_schema_version: Literal["url-lexical-1.0.0"]
    seed: int = Field(ge=0)
    thread_count: Literal[1]
    csv_chunk_rows: int = Field(ge=100, le=10_000)
    sqlite_batch_rows: int = Field(ge=100, le=10_000)
    max_rows: int = Field(ge=1, le=1_000_000)
    max_url_bytes: int = Field(ge=256, le=65_536)
    max_archive_bytes: int = Field(ge=1_000_000, le=1_000_000_000)
    max_extracted_bytes: int = Field(ge=1_000_000, le=2_000_000_000)
    privacy: PrivacyConfig
    leakage: LeakageConfig
    split: SplitConfig
    candidates: CandidateConfig
    calibration: CalibrationConfig
    selection: SelectionConfig
    final_test: FinalTestConfig

    @model_validator(mode="after")
    def require_feature_contract(self) -> "EmpiricalExperimentConfig":
        if self.feature_schema_version != FEATURE_SCHEMA_VERSION:
            raise EmpiricalConfigError("Empirical feature contract is incompatible")
        return self

    @property
    def digest(self) -> Sha256:
        return hashlib.sha256(
            canonical_json_bytes(self.model_dump(mode="json"))
        ).hexdigest()


def load_empirical_config(path: Path) -> EmpiricalExperimentConfig:
    try:
        raw = path.read_bytes()
        if len(raw) > 128 * 1024:
            raise EmpiricalConfigError("Empirical config exceeds its byte limit")
        return EmpiricalExperimentConfig.model_validate(
            tomllib.loads(raw.decode("utf-8"))
        )
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError, ValueError) as error:
        if isinstance(error, EmpiricalConfigError):
            raise
        raise EmpiricalConfigError("Empirical experiment config is invalid") from error


def repository_path(repository_root: Path, relative: str) -> Path:
    root = repository_root.resolve(strict=True)
    candidate = (root / relative).resolve(strict=False)
    try:
        candidate.relative_to(root)
    except ValueError as error:
        raise EmpiricalConfigError("Configured path leaves the repository") from error
    if candidate.is_symlink():
        raise EmpiricalConfigError("Configured path must not be a symlink")
    return candidate
