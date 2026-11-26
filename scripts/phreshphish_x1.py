"""Pinned, privacy-first PhreshPhish X1 source-shift evaluation.

The CLI has two deliberately separate phases. ``freeze`` reconstructs and
digests only the previously approved PhiUSIIL reference candidates without
contacting PhreshPhish. ``evaluate`` refuses to run unless that committed
protocol still matches, then ranges only the approved test Parquet columns.

Dataset URL values are processed only while the destination-network guard is
active. Raw URLs, query strings, fragments, HTML, and row-level derived data
are never written by this tool.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import hmac
import importlib.util
import json
import os
import re
import sqlite3
import struct
import sys
import time
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import numpy as np
import pyarrow as pa
from numpy.typing import NDArray
from security_analyzer_v1.analysis.url.features import FEATURE_SCHEMA_VERSION
from security_analyzer_v1.analysis.url.predictor import (
    DEVELOPMENT_PREDICTOR_VERSION,
    DevelopmentRiskBand,
    DevelopmentRulePredictor,
)
from security_analyzer_v1.analysis.url.vector import (
    URL_FEATURE_NAMES,
    URL_PREPROCESSING_VERSION,
    UrlFeatureVector,
)
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from security_analyzer_v1_ml.data import extract_feature_vector
from security_analyzer_v1_ml.empirical_config import load_empirical_config
from security_analyzer_v1_ml.empirical_ingestion import _privacy_reasons
from security_analyzer_v1_ml.empirical_training import (
    FittedModel,
    _fit_model,
    _fit_platt,
    _safe_model_parameters,
)
from security_analyzer_v1_ml.network_guard import (
    assert_network_guard_operates,
    block_destination_network,
)
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    log_loss,
    roc_auc_score,
)

if TYPE_CHECKING:
    from scripts import phreshphish_x0 as x0
else:
    _x0_path = Path(__file__).with_name("phreshphish_x0.py")
    _x0_spec = importlib.util.spec_from_file_location("phreshphish_x0", _x0_path)
    if _x0_spec is None or _x0_spec.loader is None:
        raise RuntimeError("X0 transport module is unavailable")
    x0 = importlib.util.module_from_spec(_x0_spec)
    sys.modules[_x0_spec.name] = x0
    _x0_spec.loader.exec_module(x0)

DATASET_REVISION = "eabec4b7a66324b79cc8a0ad856d1731dc26fe1a"
PROTOCOL_SCHEMA_VERSION = "phreshphish-x1-frozen-protocol-1.0.0"
RESULT_SCHEMA_VERSION = "phreshphish-x1-source-shift-result-1.0.0"
EXPERIMENT_ID = "v2-sprint-3b-url-x1-phreshphish-test-1"
PRIVACY_POLICY_VERSION = "url-corpus-privacy-1.0.0"
PYARROW_VERSION = "25.0.0"
PYARROW_WHEEL_SHA256 = (
    "3f356afe61186395c861d5cd63dc21ff7d5fa335012a4668d979257df7fea0f5"
)
REFERENCE_CANDIDATE_ID = "constrained_tree:ordinary:max_depth=8,min_samples_leaf=500"
PROJECTED_COLUMNS = ("sha256", "url", "label", "date", "target")
EXCLUDED_COLUMNS = ("html", "lang", "lang_score")
SCHEME_CONTROLLED_FEATURES = ("scheme_is_https", "used_assumed_scheme")
MAX_URL_BYTES = 16_384
BOOTSTRAP_REPLICATES = 500
BOOTSTRAP_SEED = 20260808
RELIABILITY_BINS = 10
MIN_TWO_CLASS_ROWS = 200
MIN_INDEPENDENT_GROUPS = 50
MIN_CLASS_CONDITIONAL_ROWS = 200
MIN_CLASS_CONDITIONAL_GROUPS = 20
FREQUENT_DOMAIN_MIN_ROWS = 5
RAW_RETENTION = "request/shard-processing lifetime only"
DERIVED_RETENTION_DAYS = 30
CONSUMED_STATE = "CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS"

FloatMatrix = NDArray[np.float64]
FloatVector = NDArray[np.float64]
IntVector = NDArray[np.int64]


class X1SafetyError(RuntimeError):
    """Fail-closed X1 error whose message contains no dataset row value."""


@dataclass(frozen=True, slots=True)
class CandidateRuntime:
    candidate_id: str
    view_id: str
    model: FittedModel | None
    calibration_coefficient: float | None
    calibration_intercept: float | None
    threshold: float
    probabilistic: bool
    artifact_digest: str
    model_digest: str | None
    source_config_digest: str | None
    source_split_digest: str | None
    feature_names: tuple[str, ...]


@dataclass(slots=True)
class EvaluationRows:
    values: FloatMatrix
    labels: IntVector
    domain_groups: IntVector
    date_ordinals: IntVector
    target_groups: IntVector
    tlds: list[str]
    observed_rows: int
    accepted_rows: int
    quarantined_rows: int
    excluded_rows: int
    class_counts: dict[str, int]
    quarantine_reasons: dict[str, int]
    exclusion_reasons: dict[str, int]
    source_identifier_digest: str
    accepted_records_digest: str
    unique_source_identifiers: int
    duplicate_source_identifiers: int
    unique_normalized_urls: int
    independent_domain_groups: int
    target_group_count: int
    acquisition: dict[str, Any]


@dataclass(frozen=True, slots=True)
class Confusion:
    true_negative: int
    false_positive: int
    false_negative: int
    true_positive: int


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _load_json(path: Path, *, max_bytes: int = 2 * 1024 * 1024) -> dict[str, Any]:
    try:
        raw = path.read_bytes()
        if not raw or len(raw) > max_bytes:
            raise X1SafetyError("Required JSON evidence is outside its size bound")
        value = json.loads(raw)
    except (OSError, ValueError) as error:
        if isinstance(error, X1SafetyError):
            raise
        raise X1SafetyError(
            "Required JSON evidence is unavailable or invalid"
        ) from error
    if not isinstance(value, dict):
        raise X1SafetyError("Required JSON evidence has an invalid shape")
    return cast(dict[str, Any], value)


def _repository_path(root: Path, relative: str) -> Path:
    base = root.resolve(strict=True)
    candidate = (base / relative).resolve(strict=False)
    try:
        candidate.relative_to(base)
    except ValueError as error:
        raise X1SafetyError("Configured path leaves the repository") from error
    if candidate.is_symlink():
        raise X1SafetyError("Configured path must not be a symlink")
    return candidate


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise X1SafetyError(message)


def _candidate_sources(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    original = _load_json(
        root / "ml/runs/v2-sprint-3b-url-phiusiil-1/pre-final-report.json"
    )
    remediation = _load_json(
        root / "ml/runs/v2-sprint-3b-url-r-phiusiil-https-1/remediation-report.json"
    )
    _require(
        original.get("final_test_sealed") is True, "Original final test is not sealed"
    )
    _require(
        original.get("final_test_metrics_present") is False,
        "Original final-test metrics unexpectedly exist",
    )
    _require(
        remediation.get("original_final_test_sealed") is True
        and remediation.get("control_final_test_sealed") is True,
        "A remediation final test is not sealed",
    )
    _require(
        remediation.get("final_test_metrics_present") is False,
        "Remediation final-test metrics unexpectedly exist",
    )
    _require(
        remediation.get("product_predictor_changed") is False,
        "Product predictor changed before X1",
    )
    return original, remediation


def _load_arrays(
    root: Path, relative: str
) -> tuple[FloatMatrix, IntVector, FloatMatrix, IntVector]:
    arrays = _repository_path(root, relative)
    try:
        train_values = np.load(arrays / "train-values.npy", mmap_mode="r")
        train_labels = np.load(arrays / "train-labels.npy", mmap_mode="r")
        calibration_values = np.load(arrays / "calibration-values.npy", mmap_mode="r")
        calibration_labels = np.load(arrays / "calibration-labels.npy", mmap_mode="r")
    except (OSError, ValueError) as error:
        raise X1SafetyError("Approved candidate arrays are unavailable") from error
    expected_features = len(URL_FEATURE_NAMES)
    _require(
        train_values.ndim == 2 and train_values.shape[1] == expected_features,
        "Approved training feature shape changed",
    )
    _require(
        calibration_values.ndim == 2
        and calibration_values.shape[1] == expected_features,
        "Approved calibration feature shape changed",
    )
    _require(
        train_labels.shape == (len(train_values),)
        and calibration_labels.shape == (len(calibration_values),),
        "Approved candidate label shape changed",
    )
    _require(
        set(cast(NDArray[np.int64], train_labels).tolist()) == {0, 1}
        and set(cast(NDArray[np.int64], calibration_labels).tolist()) == {0, 1},
        "Approved candidate partitions must contain both classes",
    )
    return (
        cast(FloatMatrix, train_values),
        cast(IntVector, train_labels),
        cast(FloatMatrix, calibration_values),
        cast(IntVector, calibration_labels),
    )


def _view_threshold(report: Mapping[str, Any]) -> float:
    point = report.get("calibrated_validation_operating_point")
    if not isinstance(point, Mapping):
        raise X1SafetyError("Frozen validation operating point is unavailable")
    value = point.get("threshold")
    if not isinstance(value, (int, float)) or not 0 < float(value) < 1:
        raise X1SafetyError("Frozen validation threshold is invalid")
    return float(value)


def _view_calibration(report: Mapping[str, Any]) -> tuple[float, float]:
    value = report.get("calibration")
    if not isinstance(value, Mapping):
        raise X1SafetyError("Frozen calibration evidence is unavailable")
    coefficient = value.get("coefficient")
    intercept = value.get("intercept")
    if not isinstance(coefficient, (int, float)) or not isinstance(
        intercept, (int, float)
    ):
        raise X1SafetyError("Frozen calibration parameters are invalid")
    return float(coefficient), float(intercept)


def _rebuild_candidate(
    *,
    root: Path,
    candidate_id: str,
    view_id: str,
    config_path: str,
    arrays_path: str,
    report: Mapping[str, Any],
    removed_features: tuple[str, ...],
    source_split_digest: str,
) -> CandidateRuntime:
    config = load_empirical_config(root / config_path)
    _require(
        config.feature_schema_version == FEATURE_SCHEMA_VERSION,
        "Feature schema changed",
    )
    train_values, train_labels, calibration_values, calibration_labels = _load_arrays(
        root, arrays_path
    )
    retained = np.asarray(
        [
            index
            for index, name in enumerate(URL_FEATURE_NAMES)
            if name not in removed_features
        ],
        dtype=np.int64,
    )
    fitted, _ = _fit_model(
        family="constrained_tree",
        class_weight="ordinary",
        parameters={"max_depth": 8, "min_samples_leaf": 500},
        values=train_values,
        labels=train_labels,
        seed=config.seed,
        feature_indices=retained,
    )
    calibrator = _fit_platt(
        fitted.scores(calibration_values), calibration_labels, seed=config.seed
    )
    coefficient = float(calibrator.coef_[0, 0])
    intercept = float(calibrator.intercept_[0])
    expected_coefficient, expected_intercept = _view_calibration(report)
    _require(
        coefficient == expected_coefficient and intercept == expected_intercept,
        "Rebuilt calibration does not match approved evidence",
    )
    model_payload = _safe_model_parameters(fitted)
    model_digest = _sha256_bytes(canonical_json_bytes(model_payload))
    payload = {
        "candidate_id": candidate_id,
        "view_id": view_id,
        "family": "constrained_tree",
        "class_weight": "ordinary",
        "hyperparameters": {"max_depth": 8, "min_samples_leaf": 500},
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "preprocessing_version": URL_PREPROCESSING_VERSION,
        "feature_names": [URL_FEATURE_NAMES[index] for index in retained],
        "model": model_payload,
        "calibration": {
            "method": "platt-logit-1.0.0",
            "coefficient": coefficient,
            "intercept": intercept,
        },
        "threshold": _view_threshold(report),
        "seed": config.seed,
        "source_config_digest": config.digest,
        "source_split_digest": source_split_digest,
        "training_role": "previously approved PhiUSIIL train partition only",
        "calibration_role": "previously approved PhiUSIIL calibration partition only",
        "phreshphish_used_for_fit_or_calibration": False,
    }
    return CandidateRuntime(
        candidate_id=candidate_id,
        view_id=view_id,
        model=fitted,
        calibration_coefficient=coefficient,
        calibration_intercept=intercept,
        threshold=_view_threshold(report),
        probabilistic=True,
        artifact_digest=_sha256_bytes(canonical_json_bytes(payload)),
        model_digest=model_digest,
        source_config_digest=config.digest,
        source_split_digest=source_split_digest,
        feature_names=tuple(cast(list[str], payload["feature_names"])),
    )


def rebuild_frozen_candidates(root: Path) -> tuple[CandidateRuntime, ...]:
    """Rebuild only the three fixed references plus the unchanged dev policy."""

    original, remediation = _candidate_sources(root)
    base_split = original.get("split_digest")
    control_split = remediation.get("control_split_digest")
    _require(isinstance(base_split, str), "Original split digest is invalid")
    _require(isinstance(control_split, str), "Control split digest is invalid")
    scheme = remediation.get("scheme_controlled_original")
    https = remediation.get("https_only_control")
    _require(isinstance(scheme, Mapping), "Scheme-controlled evidence is unavailable")
    _require(isinstance(https, Mapping), "HTTPS-control evidence is unavailable")

    development_payload = {
        "candidate_id": "deterministic_development_policy",
        "view_id": "url-lexical-1.0.0-full-product-contract",
        "version": DEVELOPMENT_PREDICTOR_VERSION,
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "preprocessing_version": URL_PREPROCESSING_VERSION,
        "classification_rule": "caution-or-high-is-positive",
        "probabilistic": False,
        "phreshphish_used_for_fit_or_calibration": False,
    }
    development = CandidateRuntime(
        candidate_id="deterministic_development_policy",
        view_id="url-lexical-1.0.0-full-product-contract",
        model=None,
        calibration_coefficient=None,
        calibration_intercept=None,
        threshold=0.5,
        probabilistic=False,
        artifact_digest=_sha256_bytes(canonical_json_bytes(development_payload)),
        model_digest=None,
        source_config_digest=None,
        source_split_digest=None,
        feature_names=URL_FEATURE_NAMES,
    )
    original_candidate = _rebuild_candidate(
        root=root,
        candidate_id=REFERENCE_CANDIDATE_ID,
        view_id="url-lexical-1.0.0-original-phiusiil-reference",
        config_path="ml/configs/empirical_phiusiil.toml",
        arrays_path="ml/data/processed/phiusiil-lexical-1.0.0/arrays",
        report=original,
        removed_features=(),
        source_split_digest=cast(str, base_split),
    )
    scheme_candidate = _rebuild_candidate(
        root=root,
        candidate_id=REFERENCE_CANDIDATE_ID,
        view_id="url-lexical-1.0.0-scheme-controlled-research-view",
        config_path="ml/configs/empirical_phiusiil.toml",
        arrays_path="ml/data/processed/phiusiil-lexical-1.0.0/remediation-arrays",
        report=cast(Mapping[str, Any], scheme),
        removed_features=SCHEME_CONTROLLED_FEATURES,
        source_split_digest=cast(str, base_split),
    )
    https_candidate = _rebuild_candidate(
        root=root,
        candidate_id=REFERENCE_CANDIDATE_ID,
        view_id="url-lexical-1.0.0-https-only-control-full-view",
        config_path="ml/configs/empirical_phiusiil_https_control.toml",
        arrays_path=(
            "ml/data/processed/phiusiil-https-control-lexical-1.0.0/remediation-arrays"
        ),
        report=cast(Mapping[str, Any], https),
        removed_features=(),
        source_split_digest=cast(str, control_split),
    )
    return development, original_candidate, https_candidate, scheme_candidate


def _selected_candidate_report(
    report: Mapping[str, Any], candidate_id: str
) -> Mapping[str, Any]:
    candidates = report.get("candidate_reports")
    if not isinstance(candidates, list):
        raise X1SafetyError("Candidate comparison evidence is unavailable")
    for candidate in candidates:
        if (
            isinstance(candidate, Mapping)
            and candidate.get("candidate_id") == candidate_id
        ):
            return cast(Mapping[str, Any], candidate)
    raise X1SafetyError("Fixed reference is absent from candidate evidence")


def _baseline_summary(
    *, original: Mapping[str, Any], remediation: Mapping[str, Any]
) -> dict[str, Any]:
    scheme = remediation.get("scheme_controlled_original")
    https = remediation.get("https_only_control")
    if not isinstance(scheme, Mapping) or not isinstance(https, Mapping):
        raise X1SafetyError("Remediation baseline evidence is invalid")

    def view(value: Mapping[str, Any]) -> dict[str, Any]:
        candidate = _selected_candidate_report(value, REFERENCE_CANDIDATE_ID)
        return {
            "view_id": value.get("view_id"),
            "candidate_id": REFERENCE_CANDIDATE_ID,
            "pr_auc": candidate.get("pr_auc"),
            "roc_auc": candidate.get("roc_auc"),
            "calibrated_operating_point": value.get(
                "calibrated_validation_operating_point"
            ),
            "calibration_quality": cast(Mapping[str, Any], value["calibration"]).get(
                "validation_quality_after_calibration"
            ),
            "final_test_consulted": False,
        }

    original_candidate = _selected_candidate_report(original, REFERENCE_CANDIDATE_ID)
    return {
        "phiusiil_validation": {
            "view_id": "url-lexical-1.0.0-original-phiusiil-reference",
            "candidate_id": REFERENCE_CANDIDATE_ID,
            "pr_auc": original_candidate.get("pr_auc"),
            "roc_auc": original_candidate.get("roc_auc"),
            "calibrated_operating_point": original.get(
                "calibrated_validation_operating_point"
            ),
            "calibration_quality": cast(Mapping[str, Any], original["calibration"]).get(
                "validation_quality_after_calibration"
            ),
            "final_test_consulted": False,
        },
        "phiusiil_https_control_validation": view(cast(Mapping[str, Any], https)),
        "phiusiil_scheme_controlled_validation": view(cast(Mapping[str, Any], scheme)),
    }


def _test_shard_records(
    manifest: Mapping[str, Any], evidence: Mapping[str, Any]
) -> tuple[list[Mapping[str, Any]], list[Mapping[str, Any]]]:
    files = manifest.get("files")
    inventory = evidence.get("inventory")
    if not isinstance(files, list) or not isinstance(inventory, Mapping):
        raise X1SafetyError("X0 manifest or inventory is invalid")
    shards = inventory.get("shards")
    if not isinstance(shards, list):
        raise X1SafetyError("X0 shard inventory is invalid")
    test_files = [
        cast(Mapping[str, Any], item)
        for item in files
        if isinstance(item, Mapping) and item.get("split") == "test"
    ]
    test_inventory = [
        cast(Mapping[str, Any], item)
        for item in shards
        if isinstance(item, Mapping) and item.get("split") == "test"
    ]
    test_files.sort(key=lambda item: str(item.get("path")))
    test_inventory.sort(key=lambda item: str(item.get("path")))
    return test_files, test_inventory


def _validate_x0(root: Path) -> tuple[dict[str, Any], dict[str, Any], dict[str, int]]:
    manifest = _load_json(
        root / "ml/configs/phreshphish_manifest_v1_0_1.json", max_bytes=512 * 1024
    )
    evidence = _load_json(
        root / "ml/configs/phreshphish_x0_evidence.json", max_bytes=256 * 1024
    )
    _require(
        manifest.get("dataset_revision") == DATASET_REVISION
        and evidence.get("dataset_revision") == DATASET_REVISION,
        "Pinned PhreshPhish revision changed",
    )
    _require(evidence.get("pyarrow_version") == PYARROW_VERSION, "X0 PyArrow changed")
    _require(pa.__version__ == PYARROW_VERSION, "Runtime PyArrow version changed")
    _require(evidence.get("test_split_model_scored") is False, "X0 test was scored")
    _require(evidence.get("final_tests_unsealed") is False, "A final test was unsealed")
    _require(
        evidence.get("active_destination_contact") is False,
        "X0 destination contact changed",
    )
    probe = evidence.get("projection_probe")
    inventory = evidence.get("inventory")
    counts = manifest.get("counts")
    totals = manifest.get("totals")
    _require(
        isinstance(probe, Mapping)
        and probe.get("html_bytes_transferred") == 0
        and probe.get("cache_temp_files_created") == 0
        and probe.get("raw_urls_logged") is False
        and probe.get("raw_urls_persisted") is False,
        "X0 HTML-free/cache/privacy proof regressed",
    )
    _require(
        isinstance(inventory, Mapping) and inventory.get("html_transferred") is False,
        "X0 inventory HTML proof regressed",
    )
    _require(
        isinstance(counts, Mapping)
        and counts.get("test_shards") == 21
        and isinstance(totals, Mapping)
        and totals.get("test_bytes") == 9_175_760_158,
        "Pinned test manifest no longer matches X0",
    )
    test_files, test_inventory = _test_shard_records(manifest, evidence)
    _require(
        len(test_files) == 21 and len(test_inventory) == 21,
        "Pinned test shard count changed",
    )
    _require(
        [item.get("path") for item in test_files]
        == [item.get("path") for item in test_inventory],
        "Manifest and X0 test shard inventories differ",
    )
    rows = sum(int(item.get("rows", -1)) for item in test_inventory)
    metadata_bytes = sum(
        int(item.get("metadata_transfer_bytes", -1)) for item in test_inventory
    )
    projected_bytes = sum(
        sum(
            int(value)
            for value in cast(
                Mapping[str, Any], item["projected_column_bytes"]
            ).values()
        )
        for item in test_inventory
    )
    _require(rows == 168_060, "Pinned test row count changed")
    _require(metadata_bytes == 45_386, "Pinned test footer transfer changed")
    _require(projected_bytes == 11_478_108, "Pinned test projection size changed")
    return (
        manifest,
        evidence,
        {
            "test_shards": len(test_files),
            "test_rows": rows,
            "full_test_shard_bytes": 9_175_760_158,
            "projected_column_bytes": projected_bytes,
            "footer_and_trailer_bytes": metadata_bytes,
            "expected_response_body_bytes": projected_bytes + metadata_bytes,
        },
    )


def _candidate_summary(candidate: CandidateRuntime) -> dict[str, Any]:
    return {
        "candidate_id": candidate.candidate_id,
        "view_id": candidate.view_id,
        "artifact_digest": candidate.artifact_digest,
        "model_digest": candidate.model_digest,
        "feature_names": list(candidate.feature_names),
        "feature_count": len(candidate.feature_names),
        "source_config_digest": candidate.source_config_digest,
        "source_split_digest": candidate.source_split_digest,
        "threshold": candidate.threshold,
        "probabilistic": candidate.probabilistic,
        "calibration": (
            {
                "method": "platt-logit-1.0.0",
                "coefficient": candidate.calibration_coefficient,
                "intercept": candidate.calibration_intercept,
            }
            if candidate.probabilistic
            else None
        ),
        "phreshphish_used_for_fit_threshold_or_calibration": False,
    }


def build_frozen_protocol(
    root: Path,
) -> tuple[dict[str, Any], tuple[CandidateRuntime, ...]]:
    manifest, _evidence, transfer = _validate_x0(root)
    original, remediation = _candidate_sources(root)
    candidates = rebuild_frozen_candidates(root)
    protocol = {
        "protocol_schema_version": PROTOCOL_SCHEMA_VERSION,
        "experiment_id": EXPERIMENT_ID,
        "frozen_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "approval_scope": "private anti-phishing independent source-shift research only",
        "dataset": {
            "name": "phreshphish/phreshphish",
            "release": "v1.0.1",
            "revision": DATASET_REVISION,
            "manifest_files_digest": manifest.get("files_digest"),
            "manifest_sha256": _sha256_file(
                root / "ml/configs/phreshphish_manifest_v1_0_1.json"
            ),
            "x0_evidence_sha256": _sha256_file(
                root / "ml/configs/phreshphish_x0_evidence.json"
            ),
            "split": "official test only",
            "projected_columns": list(PROJECTED_COLUMNS),
            "excluded_columns": list(EXCLUDED_COLUMNS),
            "full_test_acquisition_forbidden": True,
            "train_split_acquisition_forbidden": True,
            "benchmark_acquisition_forbidden": True,
        },
        "pre_acquisition_record": {
            **transfer,
            "observed_test_class_counts": {"benign": 91_260, "phish": 76_800},
            "published_count_discrepancy_status": (
                "UNRESOLVED_PUBLISHER_METADATA_MISMATCH_PINNED_SHARDS_CONTROL_X1"
            ),
            "published_test_phish_count": 76_876,
            "observed_pinned_test_phish_count": 76_800,
            "pyarrow_version": PYARROW_VERSION,
            "pyarrow_wheel_sha256": PYARROW_WHEEL_SHA256,
            "html_free_transport": {
                "x0_html_bytes_transferred": 0,
                "x0_projection_client_html_overlap_count": 0,
                "range_response_required": "HTTP 206 with exact Content-Range",
                "full_or_unexpected_response": "fail before body consumption",
            },
            "cache_and_temp": {
                "transport_cache_used": False,
                "x0_files_created": 0,
                "x0_bytes_created": 0,
                "x1_rule": "no cache/temp growth; delete any transient transport state",
            },
        },
        "feature_extraction": {
            "feature_schema_version": FEATURE_SCHEMA_VERSION,
            "preprocessing_version": URL_PREPROCESSING_VERSION,
            "extractor": "application PassiveUrlNormalizer and LexicalUrlFeatureExtractor",
            "privacy_policy_version": PRIVACY_POLICY_VERSION,
            "label_map": {"benign": 0, "phish": 1},
            "raw_url_lifecycle": RAW_RETENTION,
            "registered_domain_grouping": (
                "ephemeral keyed digest mapped to first-observation integer; key not retained"
            ),
            "safe_record_identifier": (
                "sha256(revision + shard path + ordinal); independent of URL content"
            ),
            "target_role": "diagnostic concentration/subgroup only; anonymous ranks",
            "target_predictive_input": False,
            "date_role": "descriptive research only; no temporal-performance claim",
            "destination_network_guard_required_for_every_processed batch": True,
        },
        "candidates": [_candidate_summary(candidate) for candidate in candidates],
        "comparison_baselines": _baseline_summary(
            original=original, remediation=remediation
        ),
        "frozen_evaluation": {
            "random_seeds": {
                "bootstrap": BOOTSTRAP_SEED,
                "original_candidate": 20260807,
                "https_control_candidate": 2026080701,
            },
            "metrics": [
                "confusion_matrix",
                "precision",
                "recall",
                "f1",
                "specificity",
                "fpr",
                "fnr",
                "pr_auc",
                "roc_auc",
                "brier",
                "log_loss",
                "ece",
                "runtime",
                "memory",
                "failure_count",
            ],
            "reliability_bins": RELIABILITY_BINS,
            "bootstrap": {
                "method": "registered-domain cluster percentile bootstrap",
                "replicates": BOOTSTRAP_REPLICATES,
                "confidence_level": 0.95,
                "metrics": ["precision", "recall", "f1", "specificity", "fpr", "fnr"],
            },
            "concentration": [
                "independent_registered_domain_count",
                "inverse_simpson_effective_domain_count",
                "top_1_share",
                "top_10_share",
                "top_100_share",
            ],
            "subgroups": {
                "domain_frequency": {
                    "frequent": f"domain rows >= {FREQUENT_DOMAIN_MIN_ROWS}",
                    "rare": "domain rows == 1",
                },
                "url_length": ["0-59", "60-99", "100-199", "200+"],
                "scheme": ["https", "http", "assumed_or_other"],
                "query_presence": ["absent", "present"],
                "subdomain_count": ["0", "1", "2", "3+"],
                "binary_indicators": [
                    "ip_hostname",
                    "idn_or_punycode",
                    "shortener",
                    "suspicious_token_presence",
                    "brand_mismatch_presence",
                ],
                "target": "anonymous target ranks with adequate class-conditional support",
                "collection_period": "calendar month, descriptive and supported only",
                "two_class_support": {
                    "minimum_rows_per_class": MIN_TWO_CLASS_ROWS,
                    "minimum_independent_groups": MIN_INDEPENDENT_GROUPS,
                },
                "class_conditional_support": {
                    "minimum_rows": MIN_CLASS_CONDITIONAL_ROWS,
                    "minimum_independent_groups": MIN_CLASS_CONDITIONAL_GROUPS,
                },
            },
            "transfer_classification": {
                "A_STRONG": (
                    "recall>=0.80, fpr<=0.10, pr_auc>=0.85, ece<=0.10, and no "
                    "adequately supported subgroup recall below 0.60"
                ),
                "C_POOR": (
                    "at least two of: recall<0.60; fpr>0.20; pr_auc<0.70; "
                    "ece>0.15; recall loss versus its frozen PhiUSIIL baseline>0.20; "
                    "or an adequately supported subgroup recall<0.40"
                ),
                "B_MODERATE": "neither A nor C; interpretation also considers concentration",
                "overall_rule": (
                    "scientific judgement centered on the original 26-feature reference, "
                    "with HTTPS/scheme controls used to diagnose shortcut sensitivity"
                ),
            },
            "failure_criteria": [
                "any X0 acceptance regression",
                "candidate/config/calibration/threshold digest mismatch",
                "existing X1 consumption registry",
                "non-206 or inexact bounded transport response",
                "any HTML-column transfer overlap",
                "any cache/temp growth or raw URL persistence",
                "schema, row, label, accounting, or projected-byte mismatch",
                "destination-network guard failure",
                "non-finite or malformed model output",
                "critical security or privacy failure",
            ],
        },
        "state_boundaries": {
            "phiusiil_original_final_test_sealed": True,
            "phiusiil_https_control_final_test_sealed": True,
            "phreshphish_training_forbidden": True,
            "phreshphish_recalibration_forbidden": True,
            "threshold_changes_forbidden": True,
            "product_predictor_changes_forbidden": True,
            "numerical_product_gate_freezing_forbidden": True,
            "message_modeling_forbidden": True,
            "sprint_3c_forbidden": True,
        },
        "retention": {
            "raw_urls": RAW_RETENTION,
            "transport_cache": "delete after verified processing",
            "minimized_derived_maximum_days": DERIVED_RETENTION_DAYS,
            "row_level_files_committed": False,
        },
    }
    return protocol, candidates


def write_frozen_protocol(root: Path, output: Path) -> dict[str, Any]:
    protocol, _ = build_frozen_protocol(root)
    target = _repository_path(root, str(output))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(canonical_json_bytes(protocol))
    return protocol


class _RowAccumulator:
    def __init__(self, *, expected_rows: int):
        self.values = np.empty(
            (expected_rows, len(URL_FEATURE_NAMES)), dtype=np.float64
        )
        self.labels = np.empty(expected_rows, dtype=np.int64)
        self.domain_groups = np.empty(expected_rows, dtype=np.int64)
        self.date_ordinals = np.full(expected_rows, -1, dtype=np.int64)
        self.target_groups = np.full(expected_rows, -1, dtype=np.int64)
        self.tlds: list[str] = []
        self.expected_rows = expected_rows
        self.observed_rows = 0
        self.accepted_rows = 0
        self.quarantined_rows = 0
        self.excluded_rows = 0
        self.class_counts: Counter[str] = Counter()
        self.quarantine_reasons: Counter[str] = Counter()
        self.exclusion_reasons: Counter[str] = Counter()
        self.source_identifier_digest = hashlib.sha256()
        self.accepted_records_digest = hashlib.sha256()
        self.source_identifiers: set[str] = set()
        self.duplicate_source_identifiers = 0
        self._digest_key = os.urandom(32)
        self._domain_ids: dict[bytes, int] = {}
        self._target_ids: dict[bytes, int] = {}
        self._normalized_urls: set[bytes] = set()

    def _ephemeral_digest(self, purpose: bytes, value: str) -> bytes:
        return hmac.new(
            self._digest_key, purpose + b"\0" + value.encode("utf-8"), hashlib.sha256
        ).digest()

    @staticmethod
    def _safe_record_id(shard_path: str, shard_ordinal: int) -> str:
        payload = f"{DATASET_REVISION}\0{shard_path}\0{shard_ordinal}".encode("ascii")
        return hashlib.sha256(payload).hexdigest()

    def process_batch(
        self, batch: pa.RecordBatch, *, shard_path: str, shard_offset: int
    ) -> None:
        _require(
            tuple(batch.schema.names) == PROJECTED_COLUMNS,
            "Projected batch schema changed",
        )
        columns = {
            name: batch.column(index) for index, name in enumerate(PROJECTED_COLUMNS)
        }
        with block_destination_network():
            for batch_index in range(batch.num_rows):
                source_id = columns["sha256"][batch_index].as_py()
                raw_url = columns["url"][batch_index].as_py()
                raw_label = columns["label"][batch_index].as_py()
                raw_date = columns["date"][batch_index].as_py()
                raw_target = columns["target"][batch_index].as_py()
                self._process_row(
                    source_id=source_id,
                    raw_url=raw_url,
                    raw_label=raw_label,
                    raw_date=raw_date,
                    raw_target=raw_target,
                    shard_path=shard_path,
                    shard_ordinal=shard_offset + batch_index,
                )

    def _process_row(
        self,
        *,
        source_id: object,
        raw_url: object,
        raw_label: object,
        raw_date: object,
        raw_target: object,
        shard_path: str,
        shard_ordinal: int,
    ) -> None:
        self.observed_rows += 1
        if not isinstance(source_id, str) or not re.fullmatch(
            r"[a-f0-9]{64}", source_id
        ):
            raise X1SafetyError("Projected source identifier is invalid")
        self.source_identifier_digest.update(source_id.encode("ascii") + b"\n")
        if source_id in self.source_identifiers:
            self.duplicate_source_identifiers += 1
        else:
            self.source_identifiers.add(source_id)
        if raw_label not in {"benign", "phish"}:
            raise X1SafetyError("Projected label is outside the approved map")
        label_name = raw_label
        self.class_counts[label_name] += 1
        if not isinstance(raw_url, str):
            self.excluded_rows += 1
            self.exclusion_reasons["invalid_url_type"] += 1
            return
        try:
            raw_bytes = raw_url.encode("utf-8")
        except UnicodeError:
            self.excluded_rows += 1
            self.exclusion_reasons["invalid_url_encoding"] += 1
            return
        if not raw_bytes or len(raw_bytes) > MAX_URL_BYTES:
            self.excluded_rows += 1
            self.exclusion_reasons["url_size_outside_bound"] += 1
            return
        reasons = _privacy_reasons(raw_url)
        if reasons:
            self.quarantined_rows += 1
            self.quarantine_reasons.update(reasons)
            return
        try:
            normalized, vector = extract_feature_vector(raw_url)
        except (TypeError, ValueError, UnicodeError):
            self.excluded_rows += 1
            self.exclusion_reasons["transformation_failure"] += 1
            return
        index = self.accepted_rows
        if index >= self.expected_rows:
            raise X1SafetyError("Accepted rows exceeded the pinned bound")
        feature_values = np.asarray(vector.values, dtype=np.float64)
        if feature_values.shape != (len(URL_FEATURE_NAMES),) or not np.all(
            np.isfinite(feature_values)
        ):
            raise X1SafetyError("Feature extraction produced invalid values")
        domain = normalized.registered_domain or normalized.hostname_ascii
        domain_digest = self._ephemeral_digest(b"domain", domain)
        domain_group = self._domain_ids.setdefault(domain_digest, len(self._domain_ids))
        normalized_digest = self._ephemeral_digest(
            b"normalized", normalized.normalized_url
        )
        self._normalized_urls.add(normalized_digest)
        target_group = self._target_group(raw_target)
        date_ordinal = self._date_ordinal(raw_date)
        self.values[index] = feature_values
        self.labels[index] = 1 if label_name == "phish" else 0
        self.domain_groups[index] = domain_group
        self.date_ordinals[index] = date_ordinal
        self.target_groups[index] = target_group
        self.tlds.append(_safe_tld(domain))
        safe_id = self._safe_record_id(shard_path, shard_ordinal)
        self.accepted_records_digest.update(safe_id.encode("ascii"))
        self.accepted_records_digest.update(bytes((int(self.labels[index]),)))
        self.accepted_records_digest.update(feature_values.astype("<f8").tobytes())
        self.accepted_records_digest.update(struct.pack("<q", date_ordinal))
        self.accepted_rows += 1

    def _target_group(self, raw_target: object) -> int:
        if raw_target is None:
            return -1
        if not isinstance(raw_target, str):
            return -1
        normalized = " ".join(raw_target.casefold().strip().split())
        if not normalized or len(normalized.encode("utf-8")) > 256:
            return -1
        digest = self._ephemeral_digest(b"target", normalized)
        return self._target_ids.setdefault(digest, len(self._target_ids))

    def _date_ordinal(self, raw_date: object) -> int:
        if raw_date is None:
            return -1
        if isinstance(raw_date, datetime):
            return raw_date.date().toordinal()
        if isinstance(raw_date, date):
            return raw_date.toordinal()
        return -1

    def finish(self, *, acquisition: dict[str, Any]) -> EvaluationRows:
        _require(self.observed_rows == self.expected_rows, "Observed test rows changed")
        _require(
            self.observed_rows
            == self.accepted_rows + self.quarantined_rows + self.excluded_rows,
            "Privacy accounting identity failed",
        )
        _require(
            self.class_counts == Counter({"benign": 91_260, "phish": 76_800}),
            "Pinned class counts changed",
        )
        return EvaluationRows(
            values=self.values[: self.accepted_rows].copy(),
            labels=self.labels[: self.accepted_rows].copy(),
            domain_groups=self.domain_groups[: self.accepted_rows].copy(),
            date_ordinals=self.date_ordinals[: self.accepted_rows].copy(),
            target_groups=self.target_groups[: self.accepted_rows].copy(),
            tlds=self.tlds,
            observed_rows=self.observed_rows,
            accepted_rows=self.accepted_rows,
            quarantined_rows=self.quarantined_rows,
            excluded_rows=self.excluded_rows,
            class_counts=dict(sorted(self.class_counts.items())),
            quarantine_reasons=dict(sorted(self.quarantine_reasons.items())),
            exclusion_reasons=dict(sorted(self.exclusion_reasons.items())),
            source_identifier_digest=self.source_identifier_digest.hexdigest(),
            accepted_records_digest=self.accepted_records_digest.hexdigest(),
            unique_source_identifiers=len(self.source_identifiers),
            duplicate_source_identifiers=self.duplicate_source_identifiers,
            unique_normalized_urls=len(self._normalized_urls),
            independent_domain_groups=len(self._domain_ids),
            target_group_count=len(self._target_ids),
            acquisition=acquisition,
        )


def _safe_tld(domain: str) -> str:
    value = domain.rsplit(".", maxsplit=1)[-1].casefold()
    return value if re.fullmatch(r"(?:xn--)?[a-z0-9-]{1,63}", value) else "other"


def acquire_test_projection(
    *, root: Path, protocol: Mapping[str, Any]
) -> EvaluationRows:
    manifest, evidence, expected = _validate_x0(root)
    pre_acquisition = protocol.get("pre_acquisition_record")
    dataset = protocol.get("dataset")
    _require(
        isinstance(pre_acquisition, Mapping)
        and pre_acquisition.get("expected_response_body_bytes")
        == expected["expected_response_body_bytes"],
        "Frozen projected-byte plan changed",
    )
    _require(
        isinstance(dataset, Mapping)
        and dataset.get("revision") == DATASET_REVISION
        and dataset.get("projected_columns") == list(PROJECTED_COLUMNS),
        "Frozen dataset projection changed",
    )
    test_files, test_inventory = _test_shard_records(manifest, evidence)
    inventory_by_path = {str(item["path"]): item for item in test_inventory}
    runtime = root / "tmp" / "phreshphish-x1-runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    hf_cache = Path.home() / ".cache" / "huggingface"
    cache_before = x0._directory_snapshot((runtime, hf_cache))
    accumulator = _RowAccumulator(expected_rows=expected["test_rows"])
    transfer_started = time.perf_counter()
    peak_before = x0._windows_peak_working_set()
    total_transferred = 0
    total_metadata = 0
    total_projection = 0
    request_count = 0
    guarded_batches = 0
    response_hosts: Counter[str] = Counter()
    shard_results: list[dict[str, Any]] = []
    assert_network_guard_operates()
    for file_record in test_files:
        path = str(file_record["path"])
        _require(path.startswith("data/test-"), "Non-test shard entered X1")
        inventory_record = inventory_by_path[path]
        source, parquet = x0._open_parquet(file_record)
        metadata = parquet.metadata
        if metadata is None:
            raise X1SafetyError("Pinned test shard lacks metadata")
        columns = x0.parquet_column_intervals(metadata)
        _require(
            all(name in columns for name in (*PROJECTED_COLUMNS, *EXCLUDED_COLUMNS)),
            "Pinned test shard projection schema changed",
        )
        projected_intervals = tuple(
            interval for name in PROJECTED_COLUMNS for interval in columns[name]
        )
        expected_projection = sum(interval.length for interval in projected_intervals)
        expected_from_x0 = sum(
            int(value)
            for value in cast(
                Mapping[str, Any], inventory_record["projected_column_bytes"]
            ).values()
        )
        _require(
            expected_projection == expected_from_x0, "Shard projection bytes changed"
        )
        metadata_bytes = source.transferred_bytes
        source.permit_projection(projected_intervals)
        table = parquet.read(columns=list(PROJECTED_COLUMNS), use_threads=False)
        _require(
            table.num_rows == metadata.num_rows, "Projected shard row count changed"
        )
        _require(
            tuple(table.column_names) == PROJECTED_COLUMNS, "Projection order changed"
        )
        shard_offset = 0
        for batch in table.to_batches(max_chunksize=1024):
            accumulator.process_batch(batch, shard_path=path, shard_offset=shard_offset)
            shard_offset += batch.num_rows
            guarded_batches += 1
            del batch
        _require(
            shard_offset == metadata.num_rows,
            "Projected shard processing was incomplete",
        )
        actual_shard = source.transferred_bytes
        actual_projection = actual_shard - metadata_bytes
        _require(
            actual_projection == expected_projection,
            "Shard projection transfer changed",
        )
        html_ranges = columns["html"]
        _require(
            not any(
                x0.intervals_overlap(
                    x0.ByteInterval(item.start, item.end), html_interval
                )
                for item in source.transfers
                for html_interval in html_ranges
            ),
            "HTML bytes were transferred",
        )
        _require(
            not any(
                str(read["stage"]) == "projection"
                and any(
                    x0.intervals_overlap(
                        x0.ByteInterval(int(read["start"]), int(read["end"])),
                        html_interval,
                    )
                    for html_interval in html_ranges
                )
                for read in source.client_reads
            ),
            "Projection client requested an HTML range",
        )
        for item in source.transfers:
            response_hosts[item.response_host] += 1
        total_transferred += actual_shard
        total_metadata += metadata_bytes
        total_projection += actual_projection
        request_count += len(source.transfers)
        shard_results.append(
            {
                "path": path,
                "rows": metadata.num_rows,
                "projected_column_bytes": expected_projection,
                "metadata_bytes": metadata_bytes,
                "actual_response_body_bytes": actual_shard,
                "request_count": len(source.transfers),
                "html_bytes_transferred": 0,
            }
        )
        del table, parquet, source
        gc.collect()
    cache_after = x0._directory_snapshot((runtime, hf_cache))
    _require(cache_after == cache_before, "Transport cache or temp state changed")
    _require(
        total_projection == expected["projected_column_bytes"]
        and total_metadata == expected["footer_and_trailer_bytes"]
        and total_transferred == expected["expected_response_body_bytes"],
        "Aggregate projected transfer changed",
    )
    peak_after = x0._windows_peak_working_set()
    acquisition = {
        "source": "approved pinned Hugging Face dataset transport only",
        "revision": DATASET_REVISION,
        "projected_columns": list(PROJECTED_COLUMNS),
        "excluded_columns": list(EXCLUDED_COLUMNS),
        "test_shards": len(test_files),
        "full_test_shard_bytes": expected["full_test_shard_bytes"],
        "full_test_shard_bytes_avoided": (
            expected["full_test_shard_bytes"] - total_transferred
        ),
        "expected_projected_column_bytes": expected["projected_column_bytes"],
        "actual_projected_column_bytes": total_projection,
        "expected_footer_and_trailer_bytes": expected["footer_and_trailer_bytes"],
        "actual_footer_and_trailer_bytes": total_metadata,
        "expected_response_body_bytes": expected["expected_response_body_bytes"],
        "actual_response_body_bytes": total_transferred,
        "fraction_of_full_test_shards": total_transferred
        / expected["full_test_shard_bytes"],
        "http_request_count": request_count,
        "response_hosts": dict(sorted(response_hosts.items())),
        "guarded_batch_count": guarded_batches,
        "destination_network_guard_verified": True,
        "html_bytes_transferred": 0,
        "raw_urls_logged": False,
        "raw_urls_persisted": False,
        "transport_cache_files_created": 0,
        "transport_cache_bytes_created": 0,
        "cache_temp_before": cache_before,
        "cache_temp_after": cache_after,
        "elapsed_seconds": time.perf_counter() - transfer_started,
        "peak_working_set_before_bytes": peak_before,
        "peak_working_set_after_bytes": peak_after,
        "shards_digest": _sha256_bytes(canonical_json_bytes(shard_results)),
        "shards": shard_results,
    }
    return accumulator.finish(acquisition=acquisition)


def _feature(values: FloatMatrix, name: str) -> FloatVector:
    return values[:, URL_FEATURE_NAMES.index(name)]


def _bucket_counts(values: Iterable[str]) -> dict[str, int]:
    return dict(sorted(Counter(values).items()))


def _numeric_distribution(values: FloatMatrix) -> dict[str, float | int]:
    if len(values) == 0:
        return {"count": 0}
    percentiles = np.percentile(values, [0, 25, 50, 75, 90, 95, 99, 100])
    return {
        "count": len(values),
        "minimum": float(percentiles[0]),
        "p25": float(percentiles[1]),
        "median": float(percentiles[2]),
        "p75": float(percentiles[3]),
        "p90": float(percentiles[4]),
        "p95": float(percentiles[5]),
        "p99": float(percentiles[6]),
        "maximum": float(percentiles[7]),
        "mean": float(np.mean(values)),
    }


def _prevalence(values: NDArray[Any]) -> dict[str, float | int]:
    count = int(np.count_nonzero(values))
    total = len(values)
    return {
        "present": count,
        "total": total,
        "prevalence": count / total if total else 0.0,
    }


def _effective_count(counts: Sequence[int]) -> float:
    total = sum(counts)
    return 0.0 if total == 0 else 1.0 / sum((count / total) ** 2 for count in counts)


def _concentration(groups: IntVector) -> dict[str, float | int]:
    if len(groups) == 0:
        return {
            "rows": 0,
            "independent_groups": 0,
            "effective_groups": 0.0,
            "top_1_share": 0.0,
            "top_10_share": 0.0,
            "top_100_share": 0.0,
        }
    counts = sorted(Counter(int(value) for value in groups).values(), reverse=True)
    total = len(groups)
    return {
        "rows": total,
        "independent_groups": len(counts),
        "effective_groups": _effective_count(counts),
        "top_1_share": sum(counts[:1]) / total,
        "top_10_share": sum(counts[:10]) / total,
        "top_100_share": sum(counts[:100]) / total,
    }


def _tld_distribution(tlds: Sequence[str]) -> dict[str, Any]:
    counts = Counter(tlds)
    total = len(tlds)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return {
        "rows": total,
        "unique_tlds": len(counts),
        "top_20": [
            {"tld": name, "rows": count, "share": count / total}
            for name, count in ordered[:20]
        ]
        if total
        else [],
    }


def _date_diagnostics(ordinals: IntVector, labels: IntVector) -> dict[str, Any]:
    result: dict[str, Any] = {"role": "descriptive only; not temporal evaluation"}
    monthly_by_class: dict[str, Counter[str]] = {}
    for label_value, label_name in ((0, "benign"), (1, "phish")):
        selected = ordinals[labels == label_value]
        valid = sorted({int(value) for value in selected if int(value) >= 0})
        monthly = Counter(
            date.fromordinal(int(value)).strftime("%Y-%m")
            for value in selected
            if int(value) >= 0
        )
        monthly_by_class[label_name] = monthly
        gaps: list[tuple[int, int, int]] = []
        for left, right in pairwise(valid):
            if right - left > 1:
                gaps.append((right - left - 1, left + 1, right - 1))
        gaps.sort(reverse=True)
        result[label_name] = {
            "rows": len(selected),
            "missing_dates": int(np.count_nonzero(selected < 0)),
            "minimum": date.fromordinal(valid[0]).isoformat() if valid else None,
            "maximum": date.fromordinal(valid[-1]).isoformat() if valid else None,
            "month_counts": dict(sorted(monthly.items())),
            "largest_collection_gaps": [
                {
                    "days_without_observation": length,
                    "start": date.fromordinal(start).isoformat(),
                    "end": date.fromordinal(end).isoformat(),
                }
                for length, start, end in gaps[:10]
            ],
        }
    months = sorted(set(monthly_by_class["benign"]) | set(monthly_by_class["phish"]))
    benign_total = sum(monthly_by_class["benign"].values())
    phish_total = sum(monthly_by_class["phish"].values())
    total_variation = (
        0.5
        * sum(
            abs(
                monthly_by_class["benign"][month] / benign_total
                - monthly_by_class["phish"][month] / phish_total
            )
            for month in months
        )
        if benign_total and phish_total
        else 0.0
    )
    result["class_conditioned_month_total_variation"] = total_variation
    result["class_date_behavior_differs_substantially"] = total_variation > 0.25
    return result


def _target_diagnostics(
    target_groups: IntVector, labels: IntVector, domain_groups: IntVector
) -> tuple[dict[str, Any], dict[int, str]]:
    counts = Counter(int(value) for value in target_groups if int(value) >= 0)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ranks = {
        target: f"target_rank_{index:03d}"
        for index, (target, _) in enumerate(ordered, 1)
    }
    result: dict[str, Any] = {
        "target_is_predictive_input": False,
        "target_is_campaign_id": False,
        "anonymous_target_categories": len(counts),
    }
    for label_value, label_name in ((0, "benign"), (1, "phish")):
        mask = labels == label_value
        selected = target_groups[mask]
        selected_counts = Counter(int(value) for value in selected if int(value) >= 0)
        total = len(selected)
        non_null = sum(selected_counts.values())
        ranked = sorted(selected_counts.items(), key=lambda item: (-item[1], item[0]))
        result[label_name] = {
            "rows": total,
            "null_rows": total - non_null,
            "null_rate": (total - non_null) / total if total else 0.0,
            "effective_target_count": _effective_count(list(selected_counts.values())),
            "top_1_share_of_non_null": sum(value for _, value in ranked[:1]) / non_null
            if non_null
            else 0.0,
            "top_10_share_of_non_null": sum(value for _, value in ranked[:10])
            / non_null
            if non_null
            else 0.0,
            "top_20_anonymous": [
                {
                    "target_rank": ranks[target],
                    "rows": count,
                    "share_of_non_null": count / non_null,
                    "independent_domain_groups": len(
                        {
                            int(domain)
                            for domain in domain_groups[
                                mask & (target_groups == target)
                            ]
                        }
                    ),
                }
                for target, count in ranked[:20]
            ]
            if non_null
            else [],
        }
    return result, ranks


def descriptive_diagnostics(
    rows: EvaluationRows,
) -> tuple[dict[str, Any], dict[int, str]]:
    values = rows.values
    labels = rows.labels
    diagnostics: dict[str, Any] = {
        "feature_schema_version": FEATURE_SCHEMA_VERSION,
        "accepted_rows": rows.accepted_rows,
        "by_class": {},
    }
    for label_value, label_name in ((0, "benign"), (1, "phish")):
        mask = labels == label_value
        class_values = values[mask]
        class_groups = rows.domain_groups[mask]
        class_tlds = [
            tld for tld, selected in zip(rows.tlds, mask, strict=True) if selected
        ]
        scheme = np.where(
            _feature(class_values, "scheme_is_https") == 1,
            "https",
            np.where(
                _feature(class_values, "used_assumed_scheme") == 1,
                "assumed_or_other",
                "http",
            ),
        )
        subdomains = _feature(class_values, "subdomain_count").astype(np.int64)
        suspicious = _feature(class_values, "suspicious_token_count").astype(np.int64)
        brands = _feature(class_values, "mismatched_brand_count").astype(np.int64)
        diagnostics["by_class"][label_name] = {
            "rows": int(np.count_nonzero(mask)),
            "independent_domain_groups": len(set(class_groups.tolist())),
            "domain_concentration": _concentration(class_groups),
            "scheme_distribution": _bucket_counts(str(value) for value in scheme),
            "url_length": _numeric_distribution(_feature(class_values, "url_length")),
            "hostname_length": _numeric_distribution(
                _feature(class_values, "hostname_length")
            ),
            "path_prevalence": _prevalence(_feature(class_values, "path_length") > 0),
            "query_prevalence": _prevalence(_feature(class_values, "query_length") > 0),
            "tld_distribution": _tld_distribution(class_tlds),
            "subdomain_distribution": {
                "0": int(np.count_nonzero(subdomains == 0)),
                "1": int(np.count_nonzero(subdomains == 1)),
                "2": int(np.count_nonzero(subdomains == 2)),
                "3+": int(np.count_nonzero(subdomains >= 3)),
            },
            "ip_host_prevalence": _prevalence(_feature(class_values, "is_ip_hostname")),
            "idn_or_punycode_prevalence": _prevalence(
                (_feature(class_values, "uses_idn") > 0)
                | (_feature(class_values, "punycode_label_count") > 0)
            ),
            "shortener_prevalence": _prevalence(
                _feature(class_values, "is_known_shortener")
            ),
            "suspicious_token_distribution": {
                "0": int(np.count_nonzero(suspicious == 0)),
                "1": int(np.count_nonzero(suspicious == 1)),
                "2": int(np.count_nonzero(suspicious == 2)),
                "3+": int(np.count_nonzero(suspicious >= 3)),
            },
            "brand_mismatch_distribution": {
                "0": int(np.count_nonzero(brands == 0)),
                "1": int(np.count_nonzero(brands == 1)),
                "2+": int(np.count_nonzero(brands >= 2)),
            },
        }
    diagnostics["overall_domain_concentration"] = _concentration(rows.domain_groups)
    diagnostics["date"] = _date_diagnostics(rows.date_ordinals, labels)
    target, ranks = _target_diagnostics(rows.target_groups, labels, rows.domain_groups)
    diagnostics["target"] = target
    return diagnostics, ranks


def _load_phiusiil_validation(
    root: Path, relative_database: str
) -> tuple[FloatMatrix, IntVector, IntVector, list[str]]:
    path = _repository_path(root, relative_database)
    feature_rows: list[tuple[float, ...]] = []
    labels: list[int] = []
    groups: list[int] = []
    tlds: list[str] = []
    group_ids: dict[str, int] = {}
    with closing(sqlite3.connect(path)) as database:
        for group_id, label, features, tld in database.execute(
            """SELECT group_id, label, features, tld FROM records
               WHERE split = 'validation' ORDER BY record_id"""
        ):
            feature_rows.append(struct.unpack(f"<{len(URL_FEATURE_NAMES)}d", features))
            labels.append(int(label))
            groups.append(group_ids.setdefault(str(group_id), len(group_ids)))
            tlds.append(_safe_tld(str(tld)))
    values = np.asarray(feature_rows, dtype=np.float64)
    label_array = np.asarray(labels, dtype=np.int64)
    group_array = np.asarray(groups, dtype=np.int64)
    _require(
        values.ndim == 2
        and values.shape[1] == len(URL_FEATURE_NAMES)
        and set(label_array.tolist()) == {0, 1},
        "PhiUSIIL validation diagnostics are invalid",
    )
    return values, label_array, group_array, tlds


def _format_diagnostics(
    values: FloatMatrix, labels: IntVector, groups: IntVector, tlds: list[str]
) -> dict[str, Any]:
    empty_dates = np.full(len(labels), -1, dtype=np.int64)
    empty_targets = np.full(len(labels), -1, dtype=np.int64)
    rows = EvaluationRows(
        values=values,
        labels=labels,
        domain_groups=groups,
        date_ordinals=empty_dates,
        target_groups=empty_targets,
        tlds=tlds,
        observed_rows=len(labels),
        accepted_rows=len(labels),
        quarantined_rows=0,
        excluded_rows=0,
        class_counts={
            "benign": int(np.count_nonzero(labels == 0)),
            "phish": int(np.count_nonzero(labels == 1)),
        },
        quarantine_reasons={},
        exclusion_reasons={},
        source_identifier_digest="not_applicable",
        accepted_records_digest="not_applicable",
        unique_source_identifiers=0,
        duplicate_source_identifiers=0,
        unique_normalized_urls=0,
        independent_domain_groups=len(set(groups.tolist())),
        target_group_count=0,
        acquisition={},
    )
    diagnostics, _ = descriptive_diagnostics(rows)
    diagnostics.pop("date", None)
    diagnostics.pop("target", None)
    return diagnostics


def phiusiil_format_comparison(root: Path, phresh: Mapping[str, Any]) -> dict[str, Any]:
    original = _load_phiusiil_validation(
        root,
        "ml/data/processed/phiusiil-lexical-1.0.0/supervised-partitions.sqlite3",
    )
    control = _load_phiusiil_validation(
        root,
        (
            "ml/data/processed/phiusiil-https-control-lexical-1.0.0/"
            "supervised-partitions.sqlite3"
        ),
    )
    return {
        "comparison_role": "descriptive source-format interpretation only",
        "threshold_model_or_calibration_changes_permitted": False,
        "phiusiil_validation": _format_diagnostics(*original),
        "phiusiil_https_control_validation": _format_diagnostics(*control),
        "phreshphish_test_before_scoring": phresh,
    }


def _confusion(labels: IntVector, predictions: IntVector) -> Confusion:
    return Confusion(
        true_negative=int(np.count_nonzero((labels == 0) & (predictions == 0))),
        false_positive=int(np.count_nonzero((labels == 0) & (predictions == 1))),
        false_negative=int(np.count_nonzero((labels == 1) & (predictions == 0))),
        true_positive=int(np.count_nonzero((labels == 1) & (predictions == 1))),
    )


def _ratio(numerator: float, denominator: float) -> float:
    return float(numerator) / float(denominator) if denominator else 0.0


def _confusion_metrics(confusion: Confusion) -> dict[str, Any]:
    precision = _ratio(
        confusion.true_positive, confusion.true_positive + confusion.false_positive
    )
    recall = _ratio(
        confusion.true_positive, confusion.true_positive + confusion.false_negative
    )
    specificity = _ratio(
        confusion.true_negative, confusion.true_negative + confusion.false_positive
    )
    return {
        "confusion_matrix": asdict(confusion),
        "precision": precision,
        "recall": recall,
        "f1": _ratio(2 * precision * recall, precision + recall),
        "specificity": specificity,
        "false_positive_rate": 1 - specificity,
        "false_negative_rate": 1 - recall,
    }


def _calibration_quality(
    labels: IntVector, probabilities: FloatVector
) -> dict[str, Any]:
    clipped = np.clip(probabilities, 1e-15, 1 - 1e-15)
    bins: list[dict[str, float | int]] = []
    ece = 0.0
    for index in range(RELIABILITY_BINS):
        lower = index / RELIABILITY_BINS
        upper = (index + 1) / RELIABILITY_BINS
        mask = (probabilities >= lower) & (
            probabilities <= upper
            if index == RELIABILITY_BINS - 1
            else probabilities < upper
        )
        count = int(np.count_nonzero(mask))
        if count:
            mean_probability = float(np.mean(probabilities[mask]))
            observed_rate = float(np.mean(labels[mask]))
            ece += count / len(labels) * abs(mean_probability - observed_rate)
        else:
            mean_probability = 0.0
            observed_rate = 0.0
        bins.append(
            {
                "lower": lower,
                "upper": upper,
                "count": count,
                "mean_probability": mean_probability,
                "observed_positive_rate": observed_rate,
            }
        )
    return {
        "brier_score": float(brier_score_loss(labels, probabilities)),
        "log_loss": float(log_loss(labels, clipped, labels=[0, 1])),
        "expected_calibration_error": ece,
        "reliability_bins": bins,
        "benign_brier_score": float(np.mean(np.square(probabilities[labels == 0]))),
        "phish_brier_score": float(np.mean(np.square(1 - probabilities[labels == 1]))),
    }


def _metric_payload(
    *,
    labels: IntVector,
    predictions: IntVector,
    probabilities: FloatVector | None,
) -> dict[str, Any]:
    payload = _confusion_metrics(_confusion(labels, predictions))
    if probabilities is None:
        payload.update(
            {
                "pr_auc": None,
                "roc_auc": None,
                "calibration": None,
                "probability_limitation": (
                    "Deterministic development policy has no probability output."
                ),
            }
        )
    else:
        payload.update(
            {
                "pr_auc": float(average_precision_score(labels, probabilities)),
                "roc_auc": float(roc_auc_score(labels, probabilities)),
                "calibration": _calibration_quality(labels, probabilities),
            }
        )
    return payload


def _group_bootstrap(
    *, labels: IntVector, predictions: IntVector, groups: IntVector
) -> dict[str, Any]:
    group_count = int(groups.max()) + 1
    _require(group_count >= 2, "Group bootstrap requires independent groups")
    arrays = {
        "true_negative": np.bincount(
            groups, weights=((labels == 0) & (predictions == 0)), minlength=group_count
        ),
        "false_positive": np.bincount(
            groups, weights=((labels == 0) & (predictions == 1)), minlength=group_count
        ),
        "false_negative": np.bincount(
            groups, weights=((labels == 1) & (predictions == 0)), minlength=group_count
        ),
        "true_positive": np.bincount(
            groups, weights=((labels == 1) & (predictions == 1)), minlength=group_count
        ),
    }
    samples: defaultdict[str, list[float]] = defaultdict(list)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    successful = 0
    for _ in range(BOOTSTRAP_REPLICATES):
        selected = rng.integers(0, group_count, size=group_count)
        confusion = Confusion(
            true_negative=int(np.sum(arrays["true_negative"][selected])),
            false_positive=int(np.sum(arrays["false_positive"][selected])),
            false_negative=int(np.sum(arrays["false_negative"][selected])),
            true_positive=int(np.sum(arrays["true_positive"][selected])),
        )
        if not (
            confusion.true_positive + confusion.false_negative
            and confusion.true_negative + confusion.false_positive
        ):
            continue
        metrics = _confusion_metrics(confusion)
        for name in (
            "precision",
            "recall",
            "f1",
            "specificity",
            "false_positive_rate",
            "false_negative_rate",
        ):
            samples[name].append(float(metrics[name]))
        successful += 1
    _require(successful >= int(BOOTSTRAP_REPLICATES * 0.95), "Bootstrap support failed")
    intervals = {
        name: {
            "lower": float(np.percentile(values, 2.5)),
            "upper": float(np.percentile(values, 97.5)),
        }
        for name, values in sorted(samples.items())
    }
    return {
        "method": "registered-domain cluster percentile bootstrap",
        "seed": BOOTSTRAP_SEED,
        "requested_replicates": BOOTSTRAP_REPLICATES,
        "successful_replicates": successful,
        "confidence_level": 0.95,
        "independent_groups": group_count,
        "intervals": intervals,
    }


def _calibrate(candidate: CandidateRuntime, raw_scores: FloatVector) -> FloatVector:
    coefficient = candidate.calibration_coefficient
    intercept = candidate.calibration_intercept
    if coefficient is None or intercept is None:
        raise X1SafetyError("Probabilistic candidate lacks frozen calibration")
    clipped = np.clip(raw_scores, 1e-8, 1 - 1e-8)
    logits = np.log(clipped / (1 - clipped))
    linear = np.clip(coefficient * logits + intercept, -700, 700)
    return 1 / (1 + np.exp(-linear))


def _development_predictions(values: FloatMatrix) -> IntVector:
    predictor = DevelopmentRulePredictor()
    output = np.empty(len(values), dtype=np.int64)
    for index, row in enumerate(values):
        vector = UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=tuple(float(value) for value in row),
        )
        band = predictor.predict(vector).band
        output[index] = int(band is not DevelopmentRiskBand.LOW)
    return output


def _subgroup_report(
    *,
    name: str,
    mask: NDArray[np.bool_],
    labels: IntVector,
    groups: IntVector,
    predictions: IntVector,
    probabilities: FloatVector | None,
) -> dict[str, Any]:
    selected_labels = labels[mask]
    selected_groups = groups[mask]
    row_count = len(selected_labels)
    independent_groups = len(set(selected_groups.tolist()))
    benign = int(np.count_nonzero(selected_labels == 0))
    phish = int(np.count_nonzero(selected_labels == 1))
    result: dict[str, Any] = {
        "subgroup": name,
        "row_count": row_count,
        "independent_group_count": independent_groups,
        "class_counts": {"benign": benign, "phish": phish},
    }
    if (
        benign >= MIN_TWO_CLASS_ROWS
        and phish >= MIN_TWO_CLASS_ROWS
        and independent_groups >= MIN_INDEPENDENT_GROUPS
    ):
        result["status"] = "ADEQUATE_TWO_CLASS_SUPPORT"
        result["metrics"] = _metric_payload(
            labels=selected_labels,
            predictions=predictions[mask],
            probabilities=probabilities[mask] if probabilities is not None else None,
        )
        return result
    conditional: dict[str, float] = {}
    if phish >= MIN_CLASS_CONDITIONAL_ROWS:
        phish_groups = len(set(selected_groups[selected_labels == 1].tolist()))
        if phish_groups >= MIN_CLASS_CONDITIONAL_GROUPS:
            false_negative = int(
                np.count_nonzero(predictions[mask][selected_labels == 1] == 0)
            )
            conditional["phishing_recall"] = 1 - false_negative / phish
            conditional["phishing_false_negative_rate"] = false_negative / phish
    if benign >= MIN_CLASS_CONDITIONAL_ROWS:
        benign_groups = len(set(selected_groups[selected_labels == 0].tolist()))
        if benign_groups >= MIN_CLASS_CONDITIONAL_GROUPS:
            false_positive = int(
                np.count_nonzero(predictions[mask][selected_labels == 0] == 1)
            )
            conditional["benign_specificity"] = 1 - false_positive / benign
            conditional["benign_false_positive_rate"] = false_positive / benign
    result["status"] = (
        "ADEQUATE_CLASS_CONDITIONAL_SUPPORT" if conditional else "INSUFFICIENT_SUPPORT"
    )
    result["class_conditional_metrics"] = conditional or None
    result["limitation"] = (
        "Two-class metrics withheld under the frozen subgroup support rule."
    )
    return result


def _subgroup_masks(
    rows: EvaluationRows, target_ranks: Mapping[int, str]
) -> list[tuple[str, NDArray[np.bool_]]]:
    values = rows.values
    domain_counts = np.bincount(rows.domain_groups)
    per_row_domain_counts = domain_counts[rows.domain_groups]
    lengths = _feature(values, "url_length")
    scheme_https = _feature(values, "scheme_is_https") == 1
    assumed = _feature(values, "used_assumed_scheme") == 1
    subdomains = _feature(values, "subdomain_count")
    masks: list[tuple[str, NDArray[np.bool_]]] = [
        (
            "domain_frequency:frequent_5_plus",
            per_row_domain_counts >= FREQUENT_DOMAIN_MIN_ROWS,
        ),
        ("domain_frequency:rare_singleton", per_row_domain_counts == 1),
        ("url_length:0_59", lengths < 60),
        ("url_length:60_99", (lengths >= 60) & (lengths < 100)),
        ("url_length:100_199", (lengths >= 100) & (lengths < 200)),
        ("url_length:200_plus", lengths >= 200),
        ("scheme:https", scheme_https),
        ("scheme:http", (~scheme_https) & (~assumed)),
        ("scheme:assumed_or_other", assumed),
        ("query:present", _feature(values, "query_length") > 0),
        ("query:absent", _feature(values, "query_length") == 0),
        ("subdomains:0", subdomains == 0),
        ("subdomains:1", subdomains == 1),
        ("subdomains:2", subdomains == 2),
        ("subdomains:3_plus", subdomains >= 3),
        ("ip_hostname:present", _feature(values, "is_ip_hostname") > 0),
        (
            "idn_or_punycode:present",
            (_feature(values, "uses_idn") > 0)
            | (_feature(values, "punycode_label_count") > 0),
        ),
        ("shortener:present", _feature(values, "is_known_shortener") > 0),
        (
            "suspicious_token:present",
            _feature(values, "suspicious_token_count") > 0,
        ),
        (
            "brand_mismatch:present",
            _feature(values, "mismatched_brand_count") > 0,
        ),
    ]
    for target_id, rank in sorted(target_ranks.items(), key=lambda item: item[1])[:20]:
        masks.append((f"target:{rank}", rows.target_groups == target_id))
    valid_dates = sorted(
        {
            date.fromordinal(int(value)).strftime("%Y-%m")
            for value in rows.date_ordinals
            if int(value) >= 0
        }
    )
    month_values = np.asarray(
        [
            date.fromordinal(int(value)).strftime("%Y-%m")
            if int(value) >= 0
            else "missing"
            for value in rows.date_ordinals
        ],
        dtype=str,
    )
    for month in valid_dates:
        masks.append((f"collection_month:{month}", month_values == month))
    return masks


def _supported_subgroup_recall_minimum(
    subgroups: Sequence[Mapping[str, Any]],
) -> float | None:
    values: list[float] = []
    for subgroup in subgroups:
        metrics = subgroup.get("metrics")
        conditional = subgroup.get("class_conditional_metrics")
        if isinstance(metrics, Mapping) and isinstance(
            metrics.get("recall"), (int, float)
        ):
            values.append(float(metrics["recall"]))
        elif isinstance(conditional, Mapping) and isinstance(
            conditional.get("phishing_recall"), (int, float)
        ):
            values.append(float(conditional["phishing_recall"]))
    return min(values) if values else None


def _baseline_recall(
    protocol: Mapping[str, Any], candidate: CandidateRuntime
) -> float | None:
    baselines = protocol.get("comparison_baselines")
    if not isinstance(baselines, Mapping):
        raise X1SafetyError("Frozen comparison baselines are unavailable")
    key = {
        "url-lexical-1.0.0-original-phiusiil-reference": "phiusiil_validation",
        "url-lexical-1.0.0-https-only-control-full-view": (
            "phiusiil_https_control_validation"
        ),
        "url-lexical-1.0.0-scheme-controlled-research-view": (
            "phiusiil_scheme_controlled_validation"
        ),
    }.get(candidate.view_id)
    if key is None:
        return None
    value = baselines.get(key)
    if not isinstance(value, Mapping):
        raise X1SafetyError("Frozen candidate baseline is unavailable")
    point = value.get("calibrated_operating_point")
    if not isinstance(point, Mapping) or not isinstance(
        point.get("recall"), (int, float)
    ):
        raise X1SafetyError("Frozen baseline recall is invalid")
    return float(point["recall"])


def _transfer_classification(
    *,
    candidate: CandidateRuntime,
    metrics: Mapping[str, Any],
    baseline_recall: float | None,
    subgroup_recall_minimum: float | None,
) -> dict[str, Any]:
    recall = float(metrics["recall"])
    fpr = float(metrics["false_positive_rate"])
    pr_auc = metrics.get("pr_auc")
    calibration = metrics.get("calibration")
    ece = (
        float(calibration["expected_calibration_error"])
        if isinstance(calibration, Mapping)
        else None
    )
    if not candidate.probabilistic:
        development_triggers: list[str] = []
        if recall < 0.60:
            development_triggers.append("recall_below_0.60")
        if fpr > 0.20:
            development_triggers.append("fpr_above_0.20")
        if subgroup_recall_minimum is not None and subgroup_recall_minimum < 0.40:
            development_triggers.append("supported_subgroup_recall_below_0.40")
        return {
            "classification": (
                "C_POOR" if len(development_triggers) >= 2 else "B_MODERATE"
            ),
            "triggers": development_triggers,
            "limitation": "Non-probabilistic development comparator cannot meet the A rubric.",
        }
    strong = (
        recall >= 0.80
        and fpr <= 0.10
        and isinstance(pr_auc, (int, float))
        and float(pr_auc) >= 0.85
        and ece is not None
        and ece <= 0.10
        and (subgroup_recall_minimum is None or subgroup_recall_minimum >= 0.60)
    )
    triggers: list[str] = []
    if recall < 0.60:
        triggers.append("recall_below_0.60")
    if fpr > 0.20:
        triggers.append("fpr_above_0.20")
    if isinstance(pr_auc, (int, float)) and float(pr_auc) < 0.70:
        triggers.append("pr_auc_below_0.70")
    if ece is not None and ece > 0.15:
        triggers.append("ece_above_0.15")
    if baseline_recall is not None and baseline_recall - recall > 0.20:
        triggers.append("recall_loss_from_frozen_baseline_above_0.20")
    if subgroup_recall_minimum is not None and subgroup_recall_minimum < 0.40:
        triggers.append("supported_subgroup_recall_below_0.40")
    return {
        "classification": "A_STRONG"
        if strong
        else "C_POOR"
        if len(triggers) >= 2
        else "B_MODERATE",
        "triggers": triggers,
        "baseline_recall": baseline_recall,
        "recall_change_from_baseline": recall - baseline_recall
        if baseline_recall is not None
        else None,
        "minimum_supported_subgroup_recall": subgroup_recall_minimum,
    }


def _write_registry(path: Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json_bytes(dict(value)))


def score_frozen_candidates_once(
    *,
    rows: EvaluationRows,
    candidates: Sequence[CandidateRuntime],
    protocol: Mapping[str, Any],
    protocol_sha256: str,
    registry_path: Path,
    target_ranks: Mapping[int, str],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if registry_path.exists():
        raise X1SafetyError("X1 one-time scoring registry already exists")
    started_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    registry: dict[str, Any] = {
        "registry_schema_version": "phreshphish-x1-consumption-registry-1.0.0",
        "experiment_id": EXPERIMENT_ID,
        "dataset_revision": DATASET_REVISION,
        "protocol_sha256": protocol_sha256,
        "state": "SCORING_STARTED_SOURCE_CONSUMED",
        "started_at": started_at,
        "candidate_views_completed": [],
        "raw_urls_persisted": False,
    }
    _write_registry(registry_path, registry)
    reports: list[dict[str, Any]] = []
    try:
        for candidate in candidates:
            started = time.perf_counter()
            peak_before = x0._windows_peak_working_set()
            if candidate.probabilistic:
                if candidate.model is None:
                    raise X1SafetyError(
                        "Frozen probabilistic candidate lacks its model"
                    )
                raw_scores = candidate.model.scores(rows.values)
                probabilities = _calibrate(candidate, raw_scores)
                predictions = np.asarray(
                    probabilities >= candidate.threshold, dtype=np.int64
                )
                del raw_scores
            else:
                probabilities = None
                predictions = _development_predictions(rows.values)
            _require(
                predictions.shape == rows.labels.shape
                and set(predictions.tolist()).issubset({0, 1}),
                "Frozen candidate returned malformed predictions",
            )
            if probabilities is not None:
                _require(
                    bool(
                        probabilities.shape == rows.labels.shape
                        and np.all(np.isfinite(probabilities))
                        and np.all((probabilities >= 0) & (probabilities <= 1))
                    ),
                    "Frozen candidate returned malformed probabilities",
                )
            metrics = _metric_payload(
                labels=rows.labels,
                predictions=predictions,
                probabilities=probabilities,
            )
            uncertainty = _group_bootstrap(
                labels=rows.labels,
                predictions=predictions,
                groups=rows.domain_groups,
            )
            subgroups = [
                _subgroup_report(
                    name=name,
                    mask=mask,
                    labels=rows.labels,
                    groups=rows.domain_groups,
                    predictions=predictions,
                    probabilities=probabilities,
                )
                for name, mask in _subgroup_masks(rows, target_ranks)
            ]
            minimum = _supported_subgroup_recall_minimum(subgroups)
            classification = _transfer_classification(
                candidate=candidate,
                metrics=metrics,
                baseline_recall=_baseline_recall(protocol, candidate),
                subgroup_recall_minimum=minimum,
            )
            peak_after = x0._windows_peak_working_set()
            reports.append(
                {
                    "candidate_id": candidate.candidate_id,
                    "view_id": candidate.view_id,
                    "artifact_digest": candidate.artifact_digest,
                    "model_digest": candidate.model_digest,
                    "feature_count": len(candidate.feature_names),
                    "frozen_threshold": candidate.threshold,
                    "frozen_calibration": (
                        {
                            "method": "platt-logit-1.0.0",
                            "coefficient": candidate.calibration_coefficient,
                            "intercept": candidate.calibration_intercept,
                        }
                        if candidate.probabilistic
                        else None
                    ),
                    "metrics": metrics,
                    "group_aware_uncertainty": uncertainty,
                    "subgroups": subgroups,
                    "transfer_classification": classification,
                    "runtime_seconds": time.perf_counter() - started,
                    "peak_working_set_before_bytes": peak_before,
                    "peak_working_set_after_bytes": peak_after,
                    "candidate_failure_count": 0,
                    "phreshphish_fit_recalibration_or_threshold_change": False,
                }
            )
            cast(list[str], registry["candidate_views_completed"]).append(
                candidate.view_id
            )
            _write_registry(registry_path, registry)
            del predictions, probabilities
            gc.collect()
    except Exception:
        registry["state"] = "FAILED_AFTER_SCORING_STARTED_SOURCE_REMAINS_CONSUMED"
        registry["failed_at"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")
        _write_registry(registry_path, registry)
        raise
    original = next(
        item
        for item in reports
        if item["view_id"] == "url-lexical-1.0.0-original-phiusiil-reference"
    )
    original_class = cast(Mapping[str, Any], original["transfer_classification"])[
        "classification"
    ]
    control_classes = {
        str(item["view_id"]): cast(Mapping[str, Any], item["transfer_classification"])[
            "classification"
        ]
        for item in reports
        if item["view_id"]
        in {
            "url-lexical-1.0.0-https-only-control-full-view",
            "url-lexical-1.0.0-scheme-controlled-research-view",
        }
    }
    overall = str(original_class)
    if original_class == "A_STRONG" and any(
        value == "C_POOR" for value in control_classes.values()
    ):
        overall = "B_MODERATE"
    interpretation = {
        "overall_transfer_classification": overall,
        "primary_basis": "fixed original 26-feature PhiUSIIL reference",
        "control_classifications": control_classes,
        "classification_is_artifact_or_product_approval": False,
        "classification_is_independent_validation_of_a_changed_model": False,
    }
    registry.update(
        {
            "state": CONSUMED_STATE,
            "completed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "candidate_report_digest": _sha256_bytes(canonical_json_bytes(reports)),
        }
    )
    _write_registry(registry_path, registry)
    return reports, interpretation


def _validate_protocol_candidates(
    protocol: Mapping[str, Any], candidates: Sequence[CandidateRuntime]
) -> None:
    frozen = protocol.get("candidates")
    if not isinstance(frozen, list) or len(frozen) != len(candidates):
        raise X1SafetyError("Frozen candidate set changed")
    by_view = {
        str(item.get("view_id")): item for item in frozen if isinstance(item, Mapping)
    }
    for candidate in candidates:
        expected = by_view.get(candidate.view_id)
        if not isinstance(expected, Mapping):
            raise X1SafetyError("Frozen candidate view is unavailable")
        _require(
            expected.get("candidate_id") == candidate.candidate_id
            and expected.get("artifact_digest") == candidate.artifact_digest
            and expected.get("model_digest") == candidate.model_digest
            and expected.get("threshold") == candidate.threshold
            and expected.get("feature_names") == list(candidate.feature_names),
            "Frozen candidate identity or digest changed",
        )


def _scientific_recommendation(
    interpretation: Mapping[str, Any], reports: Sequence[Mapping[str, Any]]
) -> dict[str, Any]:
    classification = str(interpretation["overall_transfer_classification"])
    original = next(
        report
        for report in reports
        if report["view_id"] == "url-lexical-1.0.0-original-phiusiil-reference"
    )
    original_metrics = cast(Mapping[str, Any], original["metrics"])
    if classification == "A_STRONG":
        viability = (
            "The fixed 26-feature lexical reference shows promising independent "
            "research transfer, but is not an approved product model."
        )
    elif classification == "B_MODERATE":
        viability = (
            "The fixed 26-feature lexical reference may be useful as a bounded "
            "component, but the source-shift evidence is insufficient for standalone use."
        )
    else:
        viability = (
            "The fixed 26-feature lexical reference is not viable as a standalone "
            "detector under this independent source shift."
        )
    return {
        "existing_26_feature_model_viability": viability,
        "more_source_diverse_training_justified": classification != "A_STRONG",
        "feature_schema_revision_should_be_considered": classification != "A_STRONG",
        "feature_schema_changed_in_x1": False,
        "url_model_should_remain_one_component_of_larger_detector": True,
        "untouched_evaluation_required_after_future_changes": (
            "Any retrained, pooled, recalibrated, threshold-adjusted, or schema-revised "
            "candidate requires a new untouched source with independent domain support; "
            "PhreshPhish X1 cannot serve that role again."
        ),
        "phreshphish_source_state": CONSUMED_STATE,
        "result_influences_future_research_decisions": True,
        "no_numerical_gate_frozen": True,
        "no_artifact_approved": True,
        "no_product_integration": True,
        "observed_original_recall": original_metrics.get("recall"),
        "observed_original_fpr": original_metrics.get("false_positive_rate"),
        "observed_original_pr_auc": original_metrics.get("pr_auc"),
    }


def run_evaluation(
    *,
    root: Path,
    protocol_path: Path,
    result_path: Path,
    registry_path: Path,
) -> dict[str, Any]:
    protocol_file = _repository_path(root, str(protocol_path))
    result_file = _repository_path(root, str(result_path))
    registry_file = _repository_path(root, str(registry_path))
    if result_file.exists():
        raise X1SafetyError("X1 safe result already exists")
    protocol = _load_json(protocol_file, max_bytes=512 * 1024)
    _require(
        protocol.get("protocol_schema_version") == PROTOCOL_SCHEMA_VERSION
        and protocol.get("experiment_id") == EXPERIMENT_ID,
        "Frozen X1 protocol is incompatible",
    )
    protocol_sha256 = _sha256_file(protocol_file)
    candidates = rebuild_frozen_candidates(root)
    _validate_protocol_candidates(protocol, candidates)

    rows = acquire_test_projection(root=root, protocol=protocol)
    diagnostics, target_ranks = descriptive_diagnostics(rows)
    source_format = phiusiil_format_comparison(root, diagnostics)
    reports, interpretation = score_frozen_candidates_once(
        rows=rows,
        candidates=candidates,
        protocol=protocol,
        protocol_sha256=protocol_sha256,
        registry_path=registry_file,
        target_ranks=target_ranks,
    )
    accepted_classes = {
        "benign": int(np.count_nonzero(rows.labels == 0)),
        "phish": int(np.count_nonzero(rows.labels == 1)),
    }
    result = {
        "result_schema_version": RESULT_SCHEMA_VERSION,
        "experiment_id": EXPERIMENT_ID,
        "completed_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "classification": "private anti-phishing research / source-shift evaluation",
        "protocol_sha256": protocol_sha256,
        "dataset": {
            "name": "phreshphish/phreshphish",
            "release": "v1.0.1",
            "revision": DATASET_REVISION,
            "split": "official test only",
            "test_shards": 21,
            "observed_rows": rows.observed_rows,
            "observed_source_class_counts": rows.class_counts,
            "published_count_discrepancy": {
                "status": ("UNRESOLVED_PUBLISHER_METADATA_MISMATCH_PINNED_SHARDS_USED"),
                "published_test_phish": 76_876,
                "observed_pinned_test_phish": 76_800,
                "difference": 76,
            },
        },
        "acquisition": rows.acquisition,
        "privacy_and_accounting": {
            "observed_rows": rows.observed_rows,
            "accepted_evaluation_rows": rows.accepted_rows,
            "accepted_class_counts": accepted_classes,
            "privacy_quarantined_rows": rows.quarantined_rows,
            "privacy_quarantine_reason_counts": rows.quarantine_reasons,
            "transformation_or_validation_excluded_rows": rows.excluded_rows,
            "exclusion_reason_counts": rows.exclusion_reasons,
            "accounting_identity_verified": (
                rows.observed_rows
                == rows.accepted_rows + rows.quarantined_rows + rows.excluded_rows
            ),
            "source_identifier_semantics": "opaque source-provided identifier",
            "source_identifier_digest": rows.source_identifier_digest,
            "unique_source_identifiers": rows.unique_source_identifiers,
            "duplicate_source_identifiers": rows.duplicate_source_identifiers,
            "accepted_records_digest": rows.accepted_records_digest,
            "unique_normalized_url_groups": rows.unique_normalized_urls,
            "independent_registered_domain_groups": rows.independent_domain_groups,
            "raw_url_retention": RAW_RETENTION,
            "raw_urls_persisted": False,
            "query_strings_or_fragments_persisted": False,
            "html_persisted": False,
            "row_level_derived_file_persisted": False,
        },
        "pre_scoring_source_characterization": diagnostics,
        "source_format_comparison": source_format,
        "fixed_candidate_results": reports,
        "source_shift_interpretation": interpretation,
        "scientific_recommendation": _scientific_recommendation(
            interpretation, reports
        ),
        "consumption": {
            "state": CONSUMED_STATE,
            "reason": "X1 results inform the recommended next scientific step",
            "retraining_on_phreshphish": False,
            "recalibration_on_phreshphish": False,
            "threshold_changed_from_phreshphish": False,
            "candidate_selected_from_phreshphish": False,
            "may_be_reused_as_untouched_evaluation": False,
        },
        "retention_and_cleanup": {
            "raw_urls": "discarded within each processed shard",
            "raw_test_shards_downloaded": False,
            "transport_cache_files_created": 0,
            "transport_cache_bytes_created": 0,
            "transport_cache_deleted_or_absent": True,
            "minimized_derived_row_files_created": False,
            "minimized_derived_retention_deadline": (
                datetime.now(UTC) + timedelta(days=DERIVED_RETENTION_DAYS)
            )
            .date()
            .isoformat(),
            "committed_row_level_files": False,
        },
        "unchanged_boundaries": {
            "phiusiil_original_final_test_unsealed": False,
            "phiusiil_https_control_final_test_unsealed": False,
            "phreshphish_train_acquired": False,
            "phreshphish_merged_into_training": False,
            "feature_schema_changed": False,
            "product_predictor_changed": False,
            "flutter_changed": False,
            "api_contract_changed": False,
            "message_modeling_started": False,
            "sprint_3c_started": False,
        },
    }
    result_file.parent.mkdir(parents=True, exist_ok=True)
    result_file.write_bytes(canonical_json_bytes(result))
    runtime = root / "tmp" / "phreshphish-x1-runtime"
    if runtime.exists() and not any(runtime.iterdir()):
        runtime.rmdir()
    return result


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("freeze", "evaluate"))
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--protocol",
        type=Path,
        default=Path("ml/configs/phreshphish_x1_protocol.json"),
    )
    parser.add_argument(
        "--result",
        type=Path,
        default=Path("ml/configs/phreshphish_x1_results.json"),
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path("ml/data/processed/phreshphish-x1-consumption-registry.json"),
    )
    return parser


def main() -> int:
    args = _parser().parse_args()
    try:
        root = args.repository_root.resolve(strict=True)
        if args.phase == "freeze":
            protocol = write_frozen_protocol(root, args.protocol)
            protocol_path = _repository_path(root, str(args.protocol))
            print(
                json.dumps(
                    {
                        "phase": "freeze",
                        "protocol": str(protocol_path.relative_to(root)),
                        "protocol_sha256": _sha256_file(protocol_path),
                        "candidate_count": len(cast(list[Any], protocol["candidates"])),
                        "phreshphish_rows_accessed": 0,
                        "final_tests_unsealed": False,
                    },
                    sort_keys=True,
                )
            )
            return 0
        result = run_evaluation(
            root=root,
            protocol_path=args.protocol,
            result_path=args.result,
            registry_path=args.registry,
        )
        result_path = _repository_path(root, str(args.result))
        print(
            json.dumps(
                {
                    "phase": "evaluate",
                    "result": str(result_path.relative_to(root)),
                    "result_sha256": _sha256_file(result_path),
                    "observed_rows": cast(Mapping[str, Any], result["dataset"])[
                        "observed_rows"
                    ],
                    "accepted_rows": cast(
                        Mapping[str, Any], result["privacy_and_accounting"]
                    )["accepted_evaluation_rows"],
                    "transfer_classification": cast(
                        Mapping[str, Any], result["source_shift_interpretation"]
                    )["overall_transfer_classification"],
                    "html_bytes": cast(Mapping[str, Any], result["acquisition"])[
                        "html_bytes_transferred"
                    ],
                },
                sort_keys=True,
            )
        )
        return 0
    except X1SafetyError as error:
        print(json.dumps({"error": str(error), "safe_failure": True}, sort_keys=True))
        return 2
    # Third-party exceptions may echo a row, so the CLI suppresses their text.
    except Exception:  # noqa: BLE001
        print(
            json.dumps(
                {
                    "error": "Unexpected X1 failure; row values were suppressed",
                    "safe_failure": True,
                },
                sort_keys=True,
            )
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
