"""HTTPS-only corpus and source-shortcut remediation boundary tests."""

import json
import sqlite3
import struct
import zipfile
from collections import Counter
from pathlib import Path

import pytest
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

import security_analyzer_v1_ml.empirical_remediation as remediation
from security_analyzer_v1_ml.empirical_config import load_empirical_config
from security_analyzer_v1_ml.empirical_ingestion import ingest_phiusiil
from security_analyzer_v1_ml.empirical_remediation import (
    HTTPS_CONTROL_RULE_VERSION,
    SCHEME_CONTROLLED_FEATURES,
    SCHEME_CONTROLLED_RESEARCH_VIEW,
    EmpiricalRemediationError,
    _delete_rows,
    _load_json_object,
    _named_counts,
    _validate_control_config,
    prepare_https_control_corpus,
)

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
    for source, target in (
        (BASE_CONFIG, base_path),
        (CONTROL_CONFIG, control_path),
    ):
        text = source.read_text(encoding="utf-8").replace(
            ARCHIVE_SETTING,
            'archive_path = "ml/data/external/phiusiil/source.zip"',
        )
        text = text.replace(
            "minimum_groups_per_class_per_split = 2",
            "minimum_groups_per_class_per_split = 1",
        )
        target.write_text(text, encoding="utf-8")
    archive_path = tmp_path / "ml/data/external/phiusiil/source.zip"
    archive_path.parent.mkdir(parents=True)
    legitimate = tuple(f"legitimate-{index}" for index in range(14))
    phishing = tuple(f"phishing-{index}" for index in range(16))
    rows = [(f"https://{word}.test/{word}/reference", "1") for word in legitimate[:12]]
    rows.extend(
        (f"http://{word}.test/{word}/reference", "1") for word in legitimate[12:]
    )
    rows.extend(
        (f"https://{word}.test/{word}/account/signin", "0") for word in phishing[:12]
    )
    rows.extend(
        (f"http://{word}.test/{word}/account/signin", "0") for word in phishing[12:]
    )
    rows.append(("https://privacy.test/?email=person@example.test", "0"))
    payload = "URL,label\n" + "".join(f'"{url}",{label}\n' for url, label in rows)
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("PhiUSIIL_Phishing_URL_Dataset.csv", payload)
    ingest_phiusiil(repository_root=tmp_path, config_path=base_path)
    return tmp_path, base_path, control_path


def test_https_control_is_symmetric_rawless_and_reproducible(tmp_path: Path) -> None:
    root, base_path, control_path = _prepared_repository(tmp_path)

    first = prepare_https_control_corpus(
        repository_root=root,
        base_config_path=base_path,
        control_config_path=control_path,
    )
    second = prepare_https_control_corpus(
        repository_root=root,
        base_config_path=base_path,
        control_config_path=control_path,
    )

    assert first == second
    assert first.restriction_rule == HTTPS_CONTROL_RULE_VERSION
    assert first.research_feature_view == SCHEME_CONTROLLED_RESEARCH_VIEW
    assert first.removed_from_research_view == SCHEME_CONTROLLED_FEATURES
    assert first.privacy_policy_preserved is True
    assert first.privacy_quarantined_before_restriction == 1
    assert first.rows_considered_after_privacy == 30
    assert first.rows_retained == 24
    assert first.rows_excluded_non_https == 6
    assert first.retained_class_distribution == {
        "legitimate_reference": 12,
        "phishing_verified": 12,
    }
    assert first.excluded_class_distribution == {
        "legitimate_reference": 2,
        "phishing_verified": 4,
    }
    assert first.raw_urls_retained is False
    assert first.destination_network_contact is False

    work = root / "ml/data/processed/phiusiil-https-control-lexical-1.0.0"
    database_path = work / "ingestion.sqlite3"
    with sqlite3.connect(database_path) as database:
        records = database.execute(
            "SELECT features, used_assumed_scheme FROM records"
        ).fetchall()
        metadata = dict(database.execute("SELECT key, value FROM metadata"))
    scheme_index = URL_FEATURE_NAMES.index("scheme_is_https")
    assert len(records) == 24
    assert all(
        struct.unpack_from("<d", bytes(features), scheme_index * 8)[0] == 1.0
        and int(assumed) == 0
        for features, assumed in records
    )
    assert metadata["restriction_rule"] == HTTPS_CONTROL_RULE_VERSION
    assert b"http://" not in database_path.read_bytes()
    assert b"https://" not in database_path.read_bytes()


def test_https_control_rejects_incompatible_or_partial_outputs(tmp_path: Path) -> None:
    root, base_path, control_path = _prepared_repository(tmp_path)
    prepare_https_control_corpus(
        repository_root=root,
        base_config_path=base_path,
        control_config_path=control_path,
    )
    changed = control_path.with_name("changed.toml")
    changed.write_text(
        control_path.read_text(encoding="utf-8").replace(
            "seed = 2026080701", "seed = 2026080702"
        ),
        encoding="utf-8",
    )
    with pytest.raises(EmpiricalRemediationError, match="incompatible"):
        prepare_https_control_corpus(
            repository_root=root,
            base_config_path=base_path,
            control_config_path=changed,
        )

    work = root / "ml/data/processed/phiusiil-https-control-lexical-1.0.0"
    (work / "ingestion-summary.json").unlink()
    with pytest.raises(EmpiricalRemediationError, match="without a completed"):
        prepare_https_control_corpus(
            repository_root=root,
            base_config_path=base_path,
            control_config_path=control_path,
        )


def test_https_control_config_must_preserve_research_boundaries() -> None:
    base = load_empirical_config(BASE_CONFIG)
    control = load_empirical_config(CONTROL_CONFIG)
    _validate_control_config(base, control)
    for changed, message in (
        (control.model_copy(update={"experiment_id": base.experiment_id}), "identity"),
        (control.model_copy(update={"seed": base.seed}), "independent seed"),
        (
            control.model_copy(update={"work_directory": base.work_directory}),
            "outputs",
        ),
        (
            control.model_copy(update={"final_test": base.final_test}),
            "authorization",
        ),
        (
            control.model_copy(update={"max_rows": base.max_rows - 1}),
            "protected",
        ),
    ):
        with pytest.raises(EmpiricalRemediationError, match=message):
            _validate_control_config(base, changed)


def test_https_control_requires_completed_compatible_rawless_base(
    tmp_path: Path,
) -> None:
    root, base_path, control_path = _prepared_repository(tmp_path)
    base_work = root / "ml/data/processed/phiusiil-lexical-1.0.0"
    summary_path = base_work / "ingestion-summary.json"
    summary = json.loads(summary_path.read_text(encoding="ascii"))
    summary["raw_urls_retained"] = True
    summary_path.write_text(json.dumps(summary), encoding="ascii")
    with pytest.raises(EmpiricalRemediationError, match="raw-data"):
        prepare_https_control_corpus(
            repository_root=root,
            base_config_path=base_path,
            control_config_path=control_path,
        )
    summary_path.unlink()
    with pytest.raises(EmpiricalRemediationError, match="Completed"):
        prepare_https_control_corpus(
            repository_root=root,
            base_config_path=base_path,
            control_config_path=control_path,
        )


def test_https_control_rejects_incomplete_targets_and_cleans_failed_partial(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    summary_root, summary_base, summary_control = _prepared_repository(
        tmp_path / "summary"
    )
    summary_work = summary_root / (
        "ml/data/processed/phiusiil-https-control-lexical-1.0.0"
    )
    summary_work.mkdir(parents=True)
    (summary_work / "ingestion-summary.json").write_text("{}", encoding="ascii")
    with pytest.raises(EmpiricalRemediationError, match="lacks"):
        prepare_https_control_corpus(
            repository_root=summary_root,
            base_config_path=summary_base,
            control_config_path=summary_control,
        )

    partial_root, partial_base, partial_control = _prepared_repository(
        tmp_path / "partial"
    )
    partial_work = partial_root / (
        "ml/data/processed/phiusiil-https-control-lexical-1.0.0"
    )
    partial_work.mkdir(parents=True)
    (partial_work / "ingestion.partial").touch()
    with pytest.raises(EmpiricalRemediationError, match="partial"):
        prepare_https_control_corpus(
            repository_root=partial_root,
            base_config_path=partial_base,
            control_config_path=partial_control,
        )

    failed_root, failed_base, failed_control = _prepared_repository(tmp_path / "failed")

    def fail_copy(**_kwargs: object) -> None:
        target = _kwargs["target_path"]
        assert isinstance(target, Path)
        target.touch()
        raise EmpiricalRemediationError("synthetic failure")

    monkeypatch.setattr(remediation, "_copy_https_records", fail_copy)
    with pytest.raises(EmpiricalRemediationError, match="synthetic"):
        prepare_https_control_corpus(
            repository_root=failed_root,
            base_config_path=failed_base,
            control_config_path=failed_control,
        )
    failed_partial = failed_root / (
        "ml/data/processed/phiusiil-https-control-lexical-1.0.0/ingestion.partial"
    )
    assert not failed_partial.exists()


def test_remediation_summary_helpers_fail_closed(tmp_path: Path) -> None:
    missing = tmp_path / "missing.json"
    with pytest.raises(EmpiricalRemediationError, match="invalid"):
        _load_json_object(missing)
    invalid = tmp_path / "invalid.json"
    invalid.write_text("[]", encoding="ascii")
    with pytest.raises(EmpiricalRemediationError, match="object"):
        _load_json_object(invalid)
    database = sqlite3.connect(":memory:")
    database.execute("CREATE TABLE records (row_number INTEGER PRIMARY KEY)")
    _delete_rows(database, [])
    assert _named_counts(Counter({0: 2, 1: 3})) == {
        "legitimate_reference": 2,
        "phishing_verified": 3,
    }
    database.close()
