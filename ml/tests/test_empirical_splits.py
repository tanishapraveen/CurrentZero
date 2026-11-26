"""Leakage grouping, split integrity, and final-test sealing tests."""

import sqlite3
import zipfile
from pathlib import Path

import pytest

from security_analyzer_v1_ml.empirical_ingestion import ingest_phiusiil
from security_analyzer_v1_ml.empirical_splits import (
    EmpiricalSplitError,
    EmpiricalSplitName,
    create_leakage_safe_splits,
    load_supervised_rows,
    unseal_final_test,
)

PROJECT_CONFIG = Path(__file__).parents[1] / "configs" / "empirical_phiusiil.toml"


def _prepared_repository(tmp_path: Path) -> tuple[Path, Path]:
    config_text = PROJECT_CONFIG.read_text(encoding="utf-8")
    config_text = config_text.replace(
        'archive_path = "ml/data/external/phiusiil/phiusiil+phishing+url+dataset.zip"',
        'archive_path = "ml/data/external/phiusiil/source.zip"',
    ).replace(
        "minimum_groups_per_class_per_split = 2",
        "minimum_groups_per_class_per_split = 1",
    )
    config_path = tmp_path / "ml/configs/experiment.toml"
    config_path.parent.mkdir(parents=True)
    config_path.write_text(config_text, encoding="utf-8")
    archive_path = tmp_path / "ml/data/external/phiusiil/source.zip"
    archive_path.parent.mkdir(parents=True)
    legitimate_words = (
        "orchard",
        "library",
        "weather",
        "museum",
        "garden",
        "transit",
        "school",
        "calendar",
    )
    phishing_words = (
        "cobalt",
        "ember",
        "falcon",
        "harbor",
        "isotope",
        "jigsaw",
        "keystone",
        "lantern",
    )
    rows = [
        (f"https://{word}.test/{word}/reference", "1") for word in legitimate_words
    ] + [(f"http://{word}.test/{word}/signin", "0") for word in phishing_words]
    rows.extend(
        (
            ("https://conflict.test/alpha", "1"),
            ("https://CONFLICT.test/alpha", "0"),
        )
    )
    payload = "URL,label\n" + "".join(f'"{url}",{label}\n' for url, label in rows)
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("PhiUSIIL_Phishing_URL_Dataset.csv", payload)
    ingest_phiusiil(repository_root=tmp_path, config_path=config_path)
    return tmp_path, config_path


def test_leakage_groups_are_isolated_and_conflicts_are_quarantined(
    tmp_path: Path,
) -> None:
    root, config = _prepared_repository(tmp_path)
    first = create_leakage_safe_splits(repository_root=root, config_path=config)
    second = create_leakage_safe_splits(repository_root=root, config_path=config)

    assert first == second
    assert first.final_test_sealed is True
    assert first.final_test_labels_separate is True
    assert first.unseal_event is None
    assert first.near_duplicate_algorithm == "token-simhash64-1.0.0"
    assert first.near_duplicate_hamming_max == 8
    assert "same path/query template" in first.near_duplicate_anchor_rule
    assert first.conflicting_groups >= 1
    assert first.conflicting_rows_quarantined >= 2
    assert sum(item.rows for item in first.split_statistics.values()) == 16
    assert set(first.split_statistics) == {item.value for item in EmpiricalSplitName}
    assert all(item.independent_groups >= 2 for item in first.split_statistics.values())

    work = root / "ml/data/processed/phiusiil-lexical-1.0.0"
    with sqlite3.connect(work / "supervised-partitions.sqlite3") as database:
        split_values = {
            row[0] for row in database.execute("SELECT DISTINCT split FROM records")
        }
        assert EmpiricalSplitName.FINAL_TEST.value not in split_values
        crossings = database.execute(
            """SELECT group_id FROM records GROUP BY group_id
               HAVING COUNT(DISTINCT split) > 1"""
        ).fetchall()
        assert crossings == []
        assert database.execute("SELECT COUNT(*) FROM quarantine").fetchone()[0] >= 2


def test_final_test_labels_are_mechanically_separate_and_loader_refuses_them(
    tmp_path: Path,
) -> None:
    root, config = _prepared_repository(tmp_path)
    create_leakage_safe_splits(repository_root=root, config_path=config)
    work = root / "ml/data/processed/phiusiil-lexical-1.0.0"
    partitions = work / "supervised-partitions.sqlite3"
    feature_vault = work / "sealed-final-test-features.sqlite3"
    label_vault = work / "sealed-final-test-labels.sqlite3"

    with sqlite3.connect(feature_vault) as database:
        feature_columns = {
            row[1] for row in database.execute("PRAGMA table_info(records)")
        }
    with sqlite3.connect(label_vault) as database:
        label_columns = {
            row[1] for row in database.execute("PRAGMA table_info(labels)")
        }
    assert "label" not in feature_columns
    assert "features" not in label_columns
    with pytest.raises(EmpiricalSplitError, match="sealed"):
        load_supervised_rows(partitions, EmpiricalSplitName.FINAL_TEST)
    with pytest.raises(EmpiricalSplitError, match="explicit"):
        unseal_final_test(
            repository_root=root,
            config_path=config,
            authorize=False,
        )
    with pytest.raises(EmpiricalSplitError, match="approved"):
        unseal_final_test(
            repository_root=root,
            config_path=config,
            authorize=True,
        )
    assert not (root / "ml/data/processed/final-test-registry.json").exists()


def test_split_fails_when_independent_group_support_is_inadequate(
    tmp_path: Path,
) -> None:
    config_text = PROJECT_CONFIG.read_text(encoding="utf-8").replace(
        'archive_path = "ml/data/external/phiusiil/phiusiil+phishing+url+dataset.zip"',
        'archive_path = "ml/data/external/phiusiil/source.zip"',
    )
    config_path = tmp_path / "ml/configs/experiment.toml"
    config_path.parent.mkdir(parents=True)
    config_path.write_text(config_text, encoding="utf-8")
    archive_path = tmp_path / "ml/data/external/phiusiil/source.zip"
    archive_path.parent.mkdir(parents=True)
    payload = (
        "URL,label\n"
        '"https://one.test/",1\n'
        '"https://two.test/",1\n'
        '"https://three.test/",0\n'
        '"https://four.test/",0\n'
    )
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("PhiUSIIL_Phishing_URL_Dataset.csv", payload)
    ingest_phiusiil(repository_root=tmp_path, config_path=config_path)
    with pytest.raises(EmpiricalSplitError, match="Too few"):
        create_leakage_safe_splits(
            repository_root=tmp_path,
            config_path=config_path,
        )
