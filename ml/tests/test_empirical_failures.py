"""Fail-closed regression coverage for empirical research boundaries."""

import hashlib
import json
import sqlite3
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from numpy.typing import NDArray
from pydantic import ValidationError

from security_analyzer_v1_ml.empirical_config import (
    CandidateConfig,
    EmpiricalConfigError,
    EmpiricalExperimentConfig,
    SplitConfig,
    load_empirical_config,
    repository_path,
)
from security_analyzer_v1_ml.empirical_ingestion import (
    EmpiricalIngestionError,
    _build_summary,
    _initialize_database,
    _safe_tld,
    _stream_rows,
    extract_approved_csv,
    ingest_phiusiil,
)
from security_analyzer_v1_ml.empirical_splits import (
    EmpiricalSplitError,
    EmpiricalSplitName,
    _group_relation,
    _UnionFind,
    create_leakage_safe_splits,
    load_supervised_rows,
    unseal_final_test,
)
from security_analyzer_v1_ml.empirical_training import (
    EmpiricalTrainingError,
    FittedModel,
    PartitionArrays,
    _choose_operating_point,
    _fit_model,
    _fit_platt,
    _group_bootstrap_uncertainty,
    _safe_model_parameters,
    _validate_partition,
    run_pre_final_training,
)

PROJECT_CONFIG = Path(__file__).parents[1] / "configs" / "empirical_phiusiil.toml"


def _config() -> EmpiricalExperimentConfig:
    return load_empirical_config(PROJECT_CONFIG)


def test_empirical_config_rejects_unbounded_or_incomplete_choices(
    tmp_path: Path,
) -> None:
    with pytest.raises(ValidationError, match="sum to one"):
        SplitConfig(
            algorithm_version="group-isolated-four-way-1.0.0",
            train=0.5,
            validation=0.2,
            calibration=0.2,
            final_test=0.2,
            minimum_groups_per_class_per_split=1,
        )
    base: dict[str, Any] = {
        "development_policy": True,
        "standardized_logistic": True,
        "constrained_tree": True,
        "bounded_random_forest": True,
        "class_weights": ["ordinary"],
        "logistic_c": [1.0],
        "tree_max_depth": [4],
        "tree_min_samples_leaf": [1],
        "forest_estimators": [5],
        "forest_max_depth": [4],
        "forest_min_samples_leaf": [1],
        "forest_max_features": ["sqrt"],
    }
    for update, message in (
        ({"development_policy": False}, "four approved"),
        ({"logistic_c": [0.0]}, "Logistic C"),
        ({"tree_max_depth": [17]}, "Tree depth"),
        ({"forest_estimators": [501]}, "Forest size"),
    ):
        with pytest.raises(ValidationError, match=message):
            CandidateConfig.model_validate(base | update)

    oversized = tmp_path / "large.toml"
    oversized.write_bytes(b"x" * (128 * 1024 + 1))
    with pytest.raises(EmpiricalConfigError, match="byte limit"):
        load_empirical_config(oversized)
    invalid = tmp_path / "invalid.toml"
    invalid.write_text("not = [valid", encoding="utf-8")
    with pytest.raises(EmpiricalConfigError, match="invalid"):
        load_empirical_config(invalid)
    with pytest.raises(EmpiricalConfigError, match="invalid"):
        load_empirical_config(tmp_path / "missing.toml")


def test_repository_path_rejects_symlink(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(Path, "is_symlink", lambda _self: True)
    with pytest.raises(EmpiricalConfigError, match="symlink"):
        repository_path(tmp_path, "inside")


def test_archive_extraction_limits_and_existing_target_fail_closed(
    tmp_path: Path,
) -> None:
    config = _config().model_copy(
        update={
            "archive_path": "source.zip",
            "csv_path": "PhiUSIIL_Phishing_URL_Dataset.csv",
            "max_archive_bytes": 1_000_000,
            "max_extracted_bytes": 1_000_000,
        }
    )
    oversized_archive = tmp_path / "large.zip"
    oversized_archive.write_bytes(b"x" * 1_000_001)
    with pytest.raises(EmpiricalIngestionError, match="archive"):
        extract_approved_csv(
            archive_path=oversized_archive,
            csv_path=tmp_path / "out.csv",
            config=config,
        )

    archive_path = tmp_path / "source.zip"
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "PhiUSIIL_Phishing_URL_Dataset.csv",
            b"URL,label\n" + b"x" * 1_000_001,
        )
    with pytest.raises(EmpiricalIngestionError, match="extraction limit"):
        extract_approved_csv(
            archive_path=archive_path,
            csv_path=tmp_path / "out.csv",
            config=config,
        )
    existing = tmp_path / "existing.csv"
    existing.write_text("existing", encoding="utf-8")
    with pytest.raises(EmpiricalIngestionError, match="new regular"):
        extract_approved_csv(
            archive_path=archive_path,
            csv_path=existing,
            config=config,
        )


def test_stream_rows_accounts_for_invalid_inputs_and_bounds(tmp_path: Path) -> None:
    config = _config().model_copy(update={"max_rows": 10, "max_url_bytes": 256})
    csv_path = tmp_path / "rows.csv"
    csv_path.write_text(
        "URL,label\n"
        "https://example.com/,bad\n"
        ",1\n" + "https://example.com/" + "x" * 300 + ",1\n" + "http://[invalid,1\n",
        encoding="utf-8",
    )
    database = sqlite3.connect(":memory:")
    _initialize_database(database)
    counters: Counter[str] = Counter()
    _stream_rows(
        csv_path=csv_path,
        database=database,
        config=config,
        start_row=0,
        counters=counters,
        records_digest=hashlib.sha256(),
    )
    assert counters["excluded:invalid_label"] == 1
    assert counters["excluded:missing_url"] == 1
    assert counters["excluded:url_too_large"] == 1
    assert counters["excluded:transformation_failure"] == 1
    assert _safe_tld("bad suffix!") == "other"
    database.close()

    bad_header = tmp_path / "bad.csv"
    bad_header.write_text("other,label\nvalue,1\n", encoding="utf-8")
    database = sqlite3.connect(":memory:")
    _initialize_database(database)
    with pytest.raises(EmpiricalIngestionError, match="approved columns"):
        _stream_rows(
            csv_path=bad_header,
            database=database,
            config=config,
            start_row=0,
            counters=Counter(),
            records_digest=hashlib.sha256(),
        )
    database.close()


def test_ingestion_summary_and_checkpoint_mismatch_fail_closed(tmp_path: Path) -> None:
    config = _config()
    database = sqlite3.connect(":memory:")
    _initialize_database(database)
    with pytest.raises(EmpiricalIngestionError, match="accounting"):
        _build_summary(
            database=database,
            config=config,
            archive_digest="a" * 64,
            csv_digest="b" * 64,
            counters=Counter({"rows_observed": 1}),
            records_digest="c" * 64,
        )
    with pytest.raises(EmpiricalIngestionError, match="stored records"):
        _build_summary(
            database=database,
            config=config,
            archive_digest="a" * 64,
            csv_digest="b" * 64,
            counters=Counter({"rows_observed": 1, "rows_accepted": 1}),
            records_digest="c" * 64,
        )
    database.close()
    with pytest.raises(EmpiricalIngestionError, match="missing"):
        ingest_phiusiil(repository_root=tmp_path, config_path=PROJECT_CONFIG)


def test_split_helpers_reject_unsafe_relations_and_unsealed_access(
    tmp_path: Path,
) -> None:
    database = sqlite3.connect(":memory:")
    database.execute("CREATE TABLE records (row_number INTEGER, unexpected TEXT)")
    with pytest.raises(EmpiricalSplitError, match="Unsafe relation"):
        _group_relation(
            source=database,
            union_find=_UnionFind(2),
            relation="unsafe",
            field="unexpected",
            group_cap=2,
            quarantine_oversized=False,
            quarantined_rows=set(),
        )
    union_find = _UnionFind(3)
    union_find.union(1, 2)
    union_find.union(1, 2)
    assert union_find.find(1) == union_find.find(2)
    database.close()

    with pytest.raises(EmpiricalSplitError, match="required"):
        create_leakage_safe_splits(
            repository_root=tmp_path,
            config_path=PROJECT_CONFIG,
        )
    partition = tmp_path / "partition.sqlite3"
    with sqlite3.connect(partition) as supervised:
        supervised.execute(
            "CREATE TABLE records (record_id, group_id, label, features, split)"
        )
    assert load_supervised_rows(partition, EmpiricalSplitName.TRAIN) == []


def test_final_test_unseal_registry_requires_matching_approval_and_is_one_time(
    tmp_path: Path,
) -> None:
    config = _config()
    approval_path = tmp_path / config.final_test.approval_record
    approval_path.parent.mkdir(parents=True)
    approval = {
        "experiment_id": "wrong",
        "config_digest": config.digest,
        "split_digest": "a" * 64,
        "frozen_gate_digest": "b" * 64,
        "approved_by": "test-reviewer",
        "approved_at": "2026-08-07T00:00:00Z",
    }
    approval_path.write_text(json.dumps(approval), encoding="utf-8")
    with pytest.raises(EmpiricalSplitError, match="incompatible"):
        unseal_final_test(
            repository_root=tmp_path,
            config_path=PROJECT_CONFIG,
            authorize=True,
        )
    approval["experiment_id"] = config.experiment_id
    approval_path.write_text(json.dumps(approval), encoding="utf-8")
    unseal_final_test(
        repository_root=tmp_path,
        config_path=PROJECT_CONFIG,
        authorize=True,
    )
    registry = tmp_path / config.final_test.global_registry
    assert registry.is_file()
    with pytest.raises(EmpiricalSplitError, match="already"):
        unseal_final_test(
            repository_root=tmp_path,
            config_path=PROJECT_CONFIG,
            authorize=True,
        )


FloatArray = NDArray[np.float64]


class _BadEstimator:
    def __init__(self, values: FloatArray) -> None:
        self.values = values

    def predict_proba(self, _values: FloatArray) -> FloatArray:
        return self.values


def test_training_boundaries_reject_invalid_arrays_models_and_calibration(
    tmp_path: Path,
) -> None:
    indices = np.asarray([0], dtype=np.int64)
    values = np.asarray([[0.0], [1.0]], dtype=np.float64)
    model = FittedModel(
        family="constrained_tree",
        class_weight="ordinary",
        hyperparameters={},
        estimator=cast(Any, _BadEstimator(np.ones((1, 2)))),
        scaler=None,
        feature_indices=indices,
    )
    with pytest.raises(EmpiricalTrainingError, match="shape"):
        model.scores(values)
    model.estimator = cast(Any, _BadEstimator(np.asarray([[0.0, np.nan]] * 2)))
    with pytest.raises(EmpiricalTrainingError, match="probabilities"):
        model.scores(values)

    invalid = PartitionArrays(
        values=np.zeros((2, 1)),
        labels=np.asarray([0, 1], dtype=np.int64),
        record_ids=["a", "b"],
        group_ids=["a", "b"],
    )
    with pytest.raises(EmpiricalTrainingError, match="shape"):
        _validate_partition("bad", invalid)
    invalid.values = np.zeros((2, 26))
    invalid.labels = np.asarray([0, 0], dtype=np.int64)
    with pytest.raises(EmpiricalTrainingError, match="both classes"):
        _validate_partition("bad", invalid)
    invalid.labels = np.asarray([0, 1], dtype=np.int64)
    invalid.values[0, 0] = np.nan
    with pytest.raises(EmpiricalTrainingError, match="non-finite"):
        _validate_partition("bad", invalid)
    invalid.values[0, 0] = 0
    invalid.record_ids = ["same", "same"]
    with pytest.raises(EmpiricalTrainingError, match="duplicate"):
        _validate_partition("bad", invalid)

    with pytest.raises(EmpiricalTrainingError, match="Unapproved"):
        _fit_model(
            family=cast(Any, "other"),
            class_weight="ordinary",
            parameters={},
            values=values,
            labels=np.asarray([0, 1], dtype=np.int64),
            seed=1,
            feature_indices=indices,
        )
    with pytest.raises(EmpiricalTrainingError, match="both classes"):
        _fit_platt(
            np.asarray([0.1, 0.2]),
            np.asarray([0, 0], dtype=np.int64),
            seed=1,
        )
    with pytest.raises(EmpiricalTrainingError, match="independent groups"):
        _group_bootstrap_uncertainty(
            np.asarray([0, 1], dtype=np.int64),
            np.asarray([0.1, 0.9]),
            ["same", "same"],
            threshold=0.5,
            seed=1,
        )
    fallback = _choose_operating_point(
        np.asarray([0, 1], dtype=np.int64),
        np.asarray([0.9, 0.1]),
        recall_goal=1.0,
        fpr_goal=0.0,
    )
    assert 0 <= fallback.threshold <= 1
    with pytest.raises(EmpiricalTrainingError, match="estimator"):
        _safe_model_parameters(model)
    with pytest.raises(EmpiricalTrainingError, match="required"):
        run_pre_final_training(repository_root=tmp_path, config_path=PROJECT_CONFIG)
