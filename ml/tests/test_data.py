"""Dataset governance, inert-input, and feature-parity tests."""

import hashlib
import json
import shutil
import socket
from pathlib import Path
from unittest.mock import patch

import pytest
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.data import (
    DatasetKind,
    DatasetManifest,
    DatasetValidationError,
    ResearchLabel,
    extract_feature_vector,
    load_dataset,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = REPOSITORY_ROOT / "ml" / "fixtures" / "synthetic"


def test_governed_synthetic_dataset_is_bounded_reserved_and_complete() -> None:
    dataset = load_dataset(
        FIXTURE_ROOT / "dataset_manifest.json",
        approved_root=FIXTURE_ROOT,
    )

    assert len(dataset.records) == 40
    assert {record.label for record in dataset.records} == set(ResearchLabel)
    assert all(len(record.vector.values) == 26 for record in dataset.records)
    assert all(len(record.normalized_digest) == 64 for record in dataset.records)
    assert dataset.manifest.includes_personal_data is False
    assert dataset.manifest.download_size_bytes == 0
    assert ResearchLabel.CONSTRUCTED_NEUTRAL.binary_value == 0
    assert ResearchLabel.CONSTRUCTED_PHISHING_LIKE.binary_value == 1


def test_manifest_governance_rejects_incomplete_or_private_synthetic_claims() -> None:
    value = json.loads(
        (FIXTURE_ROOT / "dataset_manifest.json").read_text(encoding="utf-8")
    )
    value["label_definition"].pop("constructed_neutral")
    with pytest.raises(ValueError, match="Both research label"):
        DatasetManifest.model_validate(value)

    value = json.loads(
        (FIXTURE_ROOT / "dataset_manifest.json").read_text(encoding="utf-8")
    )
    value["download_size_bytes"] = 1
    with pytest.raises(ValueError, match="must not claim a download"):
        DatasetManifest.model_validate(value)

    value["download_size_bytes"] = 0
    value["includes_personal_data"] = True
    with pytest.raises(ValueError, match="must not include private data"):
        DatasetManifest.model_validate(value)

    value["dataset_kind"] = DatasetKind.APPROVED_EXTERNAL.value
    assert DatasetManifest.model_validate(value).dataset_kind is (
        DatasetKind.APPROVED_EXTERNAL
    )


def test_ingestion_does_not_request_network() -> None:
    with (
        patch.object(socket, "create_connection", side_effect=AssertionError),
        patch.object(socket, "getaddrinfo", side_effect=AssertionError),
    ):
        dataset = load_dataset(
            FIXTURE_ROOT / "dataset_manifest.json",
            approved_root=FIXTURE_ROOT,
        )

    assert len(dataset.records) == 40


def test_ml_extraction_matches_application_canonical_fixture() -> None:
    fixture = json.loads(
        (
            REPOSITORY_ROOT / "shared" / "fixtures" / "url_feature_vector_contract.json"
        ).read_text(encoding="utf-8")
    )
    _, vector = extract_feature_vector(fixture["source_url"])

    assert vector.schema_version == fixture["feature_schema_version"]
    assert vector.preprocessing_version == fixture["preprocessing_version"]
    assert [
        {"name": name, "value": value}
        for name, value in zip(vector.names, vector.values, strict=True)
    ] == [
        {"name": item["name"], "value": item["value"]} for item in fixture["features"]
    ]


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("unknown_field", "row 1"),
        ("active_destination", "not reserved"),
        ("duplicate_exact", "Duplicate exact URL"),
        ("duplicate_normalized", "Duplicate normalized URL"),
    ],
)
def test_invalid_dataset_rows_fail_closed(
    tmp_path: Path,
    mutation: str,
    message: str,
) -> None:
    root = _copy_fixture(tmp_path)
    records_path = root / "records.jsonl"
    lines = records_path.read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    if mutation == "unknown_field":
        first["unexpected"] = True
        lines[0] = json.dumps(first, separators=(",", ":"))
    elif mutation == "active_destination":
        first["url"] = "https://openai.com/"
        lines[0] = json.dumps(first, separators=(",", ":"))
    elif mutation == "duplicate_exact":
        second = json.loads(lines[1])
        second["url"] = first["url"]
        lines[1] = json.dumps(second, separators=(",", ":"))
    else:
        second = json.loads(lines[1])
        second["url"] = first["url"].removeprefix("https://")
        lines[1] = json.dumps(second, separators=(",", ":"))
    _write_records_and_manifest(root, lines)

    with pytest.raises(DatasetValidationError, match=message):
        load_dataset(root / "dataset_manifest.json", approved_root=root)


def test_missing_license_and_digest_mismatch_fail_closed(tmp_path: Path) -> None:
    root = _copy_fixture(tmp_path)
    manifest_path = root / "dataset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["license"] = ""
    manifest_path.write_bytes(canonical_json_bytes(manifest))
    with pytest.raises(DatasetValidationError, match="manifest"):
        load_dataset(manifest_path, approved_root=root)

    root = _copy_fixture(tmp_path / "digest")
    with (root / "records.jsonl").open("ab") as stream:
        stream.write(b"\n")
    with pytest.raises(DatasetValidationError, match="digest"):
        load_dataset(root / "dataset_manifest.json", approved_root=root)


def test_blank_rows_are_ignored_but_declared_count_is_enforced(tmp_path: Path) -> None:
    root = _copy_fixture(tmp_path)
    lines = (root / "records.jsonl").read_text(encoding="utf-8").splitlines()
    lines.insert(1, "")
    _write_records_and_manifest(root, lines)
    assert (
        len(load_dataset(root / "dataset_manifest.json", approved_root=root).records)
        == 40
    )

    manifest_path = root / "dataset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["expected_record_count"] = 39
    manifest_path.write_bytes(canonical_json_bytes(manifest))
    with pytest.raises(DatasetValidationError, match="record count"):
        load_dataset(manifest_path, approved_root=root)


def test_dataset_size_and_row_limits_fail_closed(tmp_path: Path) -> None:
    root = _copy_fixture(tmp_path)
    with (
        patch("security_analyzer_v1_ml.data.MAX_MANIFEST_BYTES", 1),
        pytest.raises(DatasetValidationError, match="byte limit"),
    ):
        load_dataset(root / "dataset_manifest.json", approved_root=root)

    with (
        patch("security_analyzer_v1_ml.data.MAX_RECORD_BYTES", 1),
        pytest.raises(DatasetValidationError, match="row 1 is too large"),
    ):
        load_dataset(root / "dataset_manifest.json", approved_root=root)

    with (
        patch("security_analyzer_v1_ml.data.MAX_DATASET_RECORDS", 1),
        pytest.raises(DatasetValidationError, match="record limit"),
    ):
        load_dataset(root / "dataset_manifest.json", approved_root=root)


def test_manifest_outside_approved_root_is_rejected(tmp_path: Path) -> None:
    root = _copy_fixture(tmp_path / "approved")
    outside = _copy_fixture(tmp_path / "outside")

    with pytest.raises(DatasetValidationError, match="approved root"):
        load_dataset(outside / "dataset_manifest.json", approved_root=root)

    with pytest.raises(DatasetValidationError, match="real directory"):
        load_dataset(
            root / "dataset_manifest.json", approved_root=root / "records.jsonl"
        )


def test_records_path_must_be_a_file(tmp_path: Path) -> None:
    root = _copy_fixture(tmp_path)
    directory = root / "records-directory"
    directory.mkdir()
    manifest_path = root / "dataset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["records_filename"] = directory.name
    manifest_path.write_bytes(canonical_json_bytes(manifest))

    with pytest.raises(DatasetValidationError, match="identify a file"):
        load_dataset(manifest_path, approved_root=root)


def _copy_fixture(destination: Path) -> Path:
    root = destination / "fixture"
    shutil.copytree(FIXTURE_ROOT, root)
    return root


def _write_records_and_manifest(root: Path, lines: list[str]) -> None:
    records = ("\n".join(lines) + "\n").encode()
    (root / "records.jsonl").write_bytes(records)
    manifest_path = root / "dataset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["records_sha256"] = hashlib.sha256(records).hexdigest()
    manifest_path.write_bytes(canonical_json_bytes(manifest))
