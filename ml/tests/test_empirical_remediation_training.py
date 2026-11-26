"""Shortcut-controlled training, concentration, and sealing tests."""

import hashlib
import json
import socket
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

import security_analyzer_v1_ml.empirical_remediation_training as remediation_training
from security_analyzer_v1_ml.empirical_ingestion import ingest_phiusiil
from security_analyzer_v1_ml.empirical_remediation import SCHEME_CONTROLLED_FEATURES
from security_analyzer_v1_ml.empirical_remediation_training import (
    MODEL_SELECTION_STATUS,
    NUMERICAL_GATES_STATUS,
    SOURCE_PROXY_LABEL,
    EmpiricalRemediationTrainingError,
    _effective_count,
    _load_json_object,
    _remove_operational_fields,
    _retained_indices,
    _safe_domain_ranks,
    _subset_metrics,
    run_source_shortcut_remediation,
)
from security_analyzer_v1_ml.empirical_splits import create_leakage_safe_splits
from security_analyzer_v1_ml.empirical_training import run_pre_final_training
from security_analyzer_v1_ml.network_guard import DestinationNetworkBlocked

BASE_CONFIG = Path(__file__).parents[1] / "configs" / "empirical_phiusiil.toml"
CONTROL_CONFIG = (
    Path(__file__).parents[1] / "configs" / "empirical_phiusiil_https_control.toml"
)
ARCHIVE_SETTING = (
    'archive_path = "ml/data/external/phiusiil/phiusiil+phishing+url+dataset.zip"'
)


def _prepared_repository(tmp_path: Path) -> tuple[Path, Path, Path]:
    config_directory = tmp_path / "ml/configs"
    config_directory.mkdir(parents=True)
    base_path = config_directory / "base.toml"
    control_path = config_directory / "control.toml"
    replacements = {
        ARCHIVE_SETTING: 'archive_path = "ml/data/external/phiusiil/source.zip"',
        "minimum_groups_per_class_per_split = 2": (
            "minimum_groups_per_class_per_split = 1"
        ),
        "logistic_c = [0.1, 1.0]": "logistic_c = [1.0]",
        "tree_max_depth = [4, 8]": "tree_max_depth = [8]",
        "tree_min_samples_leaf = [100, 500]": ("tree_min_samples_leaf = [500]"),
        "forest_estimators = [100]": "forest_estimators = [5]",
        "forest_max_depth = [8, 12]": "forest_max_depth = [8]",
        "forest_min_samples_leaf = [50, 200]": ("forest_min_samples_leaf = [200]"),
    }
    for source, target in (
        (BASE_CONFIG, base_path),
        (CONTROL_CONFIG, control_path),
    ):
        text = source.read_text(encoding="utf-8")
        for old, new in replacements.items():
            text = text.replace(old, new)
        target.write_text(text, encoding="utf-8")

    archive_path = tmp_path / "ml/data/external/phiusiil/source.zip"
    archive_path.parent.mkdir(parents=True)
    rows: list[tuple[str, str]] = []
    rows.extend(
        (f"https://legitimate-{index}.test/reference/{index}", "1")
        for index in range(40)
    )
    for cluster in range(4):
        rows.extend(
            (
                f"https://phishing-cluster-{cluster}.test/account/{index}",
                "0",
            )
            for index in range(5)
        )
    rows.extend(
        (f"https://phishing-{index}.test/account/signin/{index}", "0")
        for index in range(20)
    )
    rows.extend(
        (f"http://phishing-http-{index}.test/account/signin/{index}", "0")
        for index in range(20)
    )
    rows.append(("https://privacy.test/?email=person@example.test", "0"))
    payload = "URL,label\n" + "".join(f'"{url}",{label}\n' for url, label in rows)
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("PhiUSIIL_Phishing_URL_Dataset.csv", payload)
    ingest_phiusiil(repository_root=tmp_path, config_path=base_path)
    create_leakage_safe_splits(repository_root=tmp_path, config_path=base_path)
    run_pre_final_training(repository_root=tmp_path, config_path=base_path)
    return tmp_path, base_path, control_path


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_remediation_compares_controls_without_touching_either_final_test(
    tmp_path: Path,
) -> None:
    root, base, control = _prepared_repository(tmp_path)
    base_work = root / "ml/data/processed/phiusiil-lexical-1.0.0"
    base_vaults = (
        base_work / "sealed-final-test-features.sqlite3",
        base_work / "sealed-final-test-labels.sqlite3",
    )
    before = tuple(_digest(path) for path in base_vaults)

    report = run_source_shortcut_remediation(
        repository_root=root,
        base_config_path=base,
        control_config_path=control,
    )

    assert tuple(_digest(path) for path in base_vaults) == before
    assert report.original_final_test_sealed is True
    assert report.control_final_test_sealed is True
    assert report.final_test_metrics_present is False
    assert report.product_predictor_changed is False
    assert report.model_selection_status == MODEL_SELECTION_STATUS
    assert report.numerical_gates_status == NUMERICAL_GATES_STATUS
    assert report.scheme_controlled_original.removed_features == (
        SCHEME_CONTROLLED_FEATURES
    )
    assert not set(SCHEME_CONTROLLED_FEATURES) & set(
        report.scheme_controlled_original.feature_names
    )
    assert report.scheme_controlled_original.final_test_consulted is False
    assert report.https_only_control.removed_features == ()
    assert report.https_only_control.final_test_consulted is False
    assert len(report.scheme_controlled_original.candidate_reports) == 6
    assert len(report.https_only_control.candidate_reports) == 6
    assert len(report.original_candidate_comparison) == 6
    assert report.source_prediction_diagnostic.label == SOURCE_PROXY_LABEL
    assert report.source_prediction_diagnostic.actual_dataset_source_count == 1
    assert (
        report.source_prediction_diagnostic.actual_source_prediction_supported is False
    )
    assert len(report.source_prediction_diagnostic.candidate_metrics) == 3
    assert report.source_prediction_diagnostic.final_test_consulted is False
    domains = report.domain_concentration_diagnostic
    assert domains.privacy_safe_rank_labels_only is True
    assert domains.final_test_consulted is False
    assert all(
        item["aggregate_label"].startswith("phishing-domain-rank-")
        for item in domains.top_registered_domains_by_class["phishing_verified"]
    )
    control_work = root / ("ml/data/processed/phiusiil-https-control-lexical-1.0.0")
    assert (control_work / "sealed-final-test-features.sqlite3").is_file()
    assert (control_work / "sealed-final-test-labels.sqlite3").is_file()
    assert not (root / "ml/configs/final_test_approval.json").exists()
    assert not (root / "ml/configs/final_test_approval_https_control.json").exists()
    assert not (root / "ml/data/processed/final-test-registry.json").exists()
    assert not (
        root / "ml/data/processed/final-test-registry-https-control.json"
    ).exists()
    report_path = root / (
        "ml/runs/v2-sprint-3b-url-r-phiusiil-https-1/remediation-report.json"
    )
    payload = report_path.read_text(encoding="ascii")
    assert "http://" not in payload
    assert "https://" not in payload
    assert 'final_test_metrics_present":false' in payload


def test_remediation_scientific_digest_is_reproducible(tmp_path: Path) -> None:
    root, base, control = _prepared_repository(tmp_path)
    run_source_shortcut_remediation(
        repository_root=root,
        base_config_path=base,
        control_config_path=control,
    )
    digest_path = root / (
        "ml/runs/v2-sprint-3b-url-r-phiusiil-https-1/remediation-reproducibility.json"
    )
    first = json.loads(digest_path.read_text(encoding="ascii"))
    run_source_shortcut_remediation(
        repository_root=root,
        base_config_path=base,
        control_config_path=control,
    )
    second = json.loads(digest_path.read_text(encoding="ascii"))
    assert first["scientific_report_sha256"] == second["scientific_report_sha256"]
    assert first["original_final_test_unseal_event"] is None
    assert first["control_final_test_unseal_event"] is None


def test_remediation_refuses_any_unseal_state(tmp_path: Path) -> None:
    root, base, control = _prepared_repository(tmp_path)
    approval = root / "ml/configs/final_test_approval.json"
    approval.write_text("{}", encoding="ascii")
    with pytest.raises(EmpiricalRemediationTrainingError, match="must remain absent"):
        run_source_shortcut_remediation(
            repository_root=root,
            base_config_path=base,
            control_config_path=control,
        )


def test_remediation_runner_blocks_destination_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def attempt_network(**_kwargs: object) -> None:
        socket.getaddrinfo("example.test", 443)

    monkeypatch.setattr(
        remediation_training,
        "_run_source_shortcut_remediation",
        attempt_network,
    )
    with pytest.raises(DestinationNetworkBlocked, match="blocked"):
        run_source_shortcut_remediation(
            repository_root=tmp_path,
            base_config_path=tmp_path / "base.toml",
            control_config_path=tmp_path / "control.toml",
        )


def test_remediation_helpers_fail_closed_and_keep_safe_aggregates(
    tmp_path: Path,
) -> None:
    with pytest.raises(EmpiricalRemediationTrainingError, match="unknown"):
        _retained_indices(("not-a-feature",))
    with pytest.raises(EmpiricalRemediationTrainingError, match="every"):
        _retained_indices(tuple(URL_FEATURE_NAMES))
    assert _effective_count(Counter()) == 0.0
    ranks = _safe_domain_ranks(
        Counter({"private-digest-a": 3, "private-digest-b": 1}),
        "test",
        limit=1,
    )
    assert ranks == (
        {
            "aggregate_label": "test-domain-rank-1",
            "rank": 1,
            "rows": 3,
            "share": 0.75,
        },
    )
    labels = np.asarray([1, 1], dtype=np.int64)
    scores = np.asarray([0.8, 0.2], dtype=np.float64)
    metrics = _subset_metrics(
        labels,
        scores,
        np.asarray([True, True], dtype=np.bool_),
        0.5,
    )
    assert metrics["pr_auc"] is None
    assert metrics["roc_auc"] is None
    operational: dict[str, object] = {
        "training_seconds": 1,
        "nested": [{"median_inference_ms_per_1000": 2, "kept": True}],
    }
    _remove_operational_fields(operational)
    assert operational == {"nested": [{"kept": True}]}
    invalid = tmp_path / "invalid.json"
    invalid.write_text("[]", encoding="ascii")
    with pytest.raises(EmpiricalRemediationTrainingError, match="object"):
        _load_json_object(invalid)
    invalid.write_text("not-json", encoding="ascii")
    with pytest.raises(EmpiricalRemediationTrainingError, match="invalid"):
        _load_json_object(invalid)
