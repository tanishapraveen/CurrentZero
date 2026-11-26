"""Strict synthetic empirical artifact boundary tests."""

from __future__ import annotations

import json
import math
import struct
from array import array
from pathlib import Path

import pytest

from security_analyzer_v1.analysis.url.empirical_preprocessing import HASH_DIMENSION
from security_analyzer_v1.modeling import empirical_artifacts as artifact_module
from security_analyzer_v1.modeling.artifacts import ArtifactValidationError
from security_analyzer_v1.modeling.empirical_artifacts import (
    EMPIRICAL_COEFFICIENT_BYTES,
    EMPIRICAL_COEFFICIENT_FILENAME,
    EmpiricalArtifactProvenance,
    EmpiricalRuntimeEvaluation,
    LocalEmpiricalArtifactRegistry,
)
from tests.empirical_artifact_support import (
    SYNTHETIC_ARTIFACT_ID,
    file_sha256,
    read_json,
    refresh_manifest,
    write_json,
    write_synthetic_empirical_package,
)


def _load(root: Path, digest: str):
    return LocalEmpiricalArtifactRegistry(artifact_root=root).load_research(
        manifest_relative_path="synthetic-empirical/manifest.json",
        expected_manifest_sha256=digest,
    )


def test_valid_synthetic_package_loads_as_bounded_data_only(tmp_path: Path) -> None:
    package, digest = write_synthetic_empirical_package(tmp_path)

    loaded = _load(tmp_path, digest)

    assert loaded.manifest.synthetic is True
    assert loaded.manifest.approval_state == "research_only"
    assert loaded.manifest.artifact_id == SYNTHETIC_ARTIFACT_ID
    assert loaded.manifest_sha256 == file_sha256(package / "manifest.json")
    assert len(loaded.coefficients) == HASH_DIMENSION
    assert loaded.coefficients[0] == pytest.approx(0.25)
    assert loaded.coefficients[17] == pytest.approx(-0.5)
    assert loaded.coefficients[-1] == pytest.approx(0.75)
    assert (package / EMPIRICAL_COEFFICIENT_FILENAME).stat().st_size == (
        EMPIRICAL_COEFFICIENT_BYTES
    )


@pytest.mark.parametrize(
    "relative",
    ["../manifest.json", "/manifest.json", "synthetic-empirical/model.json"],
)
def test_manifest_path_must_remain_relative_and_named_manifest(
    tmp_path: Path, relative: str
) -> None:
    _, digest = write_synthetic_empirical_package(tmp_path)

    with pytest.raises(ArtifactValidationError, match="path is forbidden"):
        LocalEmpiricalArtifactRegistry(artifact_root=tmp_path).load_research(
            manifest_relative_path=relative,
            expected_manifest_sha256=digest,
        )


def test_manifest_digest_format_and_integrity_fail_closed(tmp_path: Path) -> None:
    _, digest = write_synthetic_empirical_package(tmp_path)
    registry = LocalEmpiricalArtifactRegistry(artifact_root=tmp_path)

    with pytest.raises(ArtifactValidationError, match="digest is invalid"):
        registry.load_research(
            manifest_relative_path="synthetic-empirical/manifest.json",
            expected_manifest_sha256="not-a-digest",
        )
    with pytest.raises(ArtifactValidationError, match="integrity check failed"):
        registry.load_research(
            manifest_relative_path="synthetic-empirical/manifest.json",
            expected_manifest_sha256=("0" * 64 if digest != "0" * 64 else "1" * 64),
        )


@pytest.mark.parametrize("unexpected", ["extra.json", "nested"])
def test_unknown_file_or_directory_fails_closed(
    tmp_path: Path, unexpected: str
) -> None:
    package, digest = write_synthetic_empirical_package(tmp_path)
    path = package / unexpected
    if unexpected == "nested":
        path.mkdir()
    else:
        path.write_text("{}", encoding="ascii")

    with pytest.raises(ArtifactValidationError, match="unexpected entries"):
        _load(tmp_path, digest)


def test_missing_file_fails_closed(tmp_path: Path) -> None:
    package, digest = write_synthetic_empirical_package(tmp_path)
    (package / "evaluation.json").unlink()

    with pytest.raises(ArtifactValidationError, match="unexpected entries"):
        _load(tmp_path, digest)


def test_payload_size_and_digest_mismatches_fail_closed(tmp_path: Path) -> None:
    package, digest = write_synthetic_empirical_package(tmp_path)
    model_path = package / "model.json"
    model_path.write_bytes(model_path.read_bytes()[:-1])

    with pytest.raises(ArtifactValidationError, match="size check failed"):
        _load(tmp_path, digest)

    _, digest = write_synthetic_empirical_package(tmp_path / "second")
    package = tmp_path / "second" / "synthetic-empirical"
    model_path = package / "model.json"
    payload = bytearray(model_path.read_bytes())
    payload[-2] = ord(" ")
    model_path.write_bytes(payload)
    with pytest.raises(ArtifactValidationError, match="integrity check failed"):
        _load(tmp_path / "second", digest)


def test_duplicate_json_keys_non_ascii_and_unknown_fields_fail_closed(
    tmp_path: Path,
) -> None:
    for case in ("duplicate", "non_ascii", "unknown"):
        root = tmp_path / case
        package, _ = write_synthetic_empirical_package(root)
        model_path = package / "model.json"
        if case == "duplicate":
            model_path.write_text(
                '{"model_schema_version":"empirical-url-logistic-model-2.0.0",'
                '"model_schema_version":"empirical-url-logistic-model-2.0.0"}',
                encoding="ascii",
            )
        elif case == "non_ascii":
            model_path.write_bytes("é".encode())
        else:
            value = read_json(model_path)
            value["unexpected"] = True
            write_json(model_path, value)
        digest = refresh_manifest(package)

        with pytest.raises(ArtifactValidationError, match="model metadata is invalid"):
            _load(root, digest)


def test_legacy_schema_is_rejected_instead_of_silently_reinterpreted(
    tmp_path: Path,
) -> None:
    package, _ = write_synthetic_empirical_package(tmp_path)
    manifest = read_json(package / "manifest.json")
    manifest["manifest_schema_version"] = "empirical-url-research-manifest-1.0.0"
    write_json(package / "manifest.json", manifest)

    with pytest.raises(ArtifactValidationError, match="manifest metadata is invalid"):
        _load(tmp_path, file_sha256(package / "manifest.json"))


def test_reconstruction_metadata_requires_honest_identity_and_parity() -> None:
    digest = "0" * 64
    provenance = EmpiricalArtifactProvenance.model_validate(
        {
            "provenance_kind": "x2b_b1_reconstruction",
            "authored_by": "security-analyzer-project",
            "purpose": "deterministic-x2b-b1-protocol-reconstruction",
            "data_source": "frozen-x2a-private-research-database",
            "created_at": "2026-08-12T00:00:00Z",
            "reconstruction_protocol_sha256": digest,
            "source_database_sha256": digest,
            "source_database_schema_sha256": digest,
            "original_model_binary_retained": False,
            "reconstruction_identity": (
                "A deterministic reconstruction of the frozen X2B B1 training protocol."
            ),
        }
    )
    evaluation = EmpiricalRuntimeEvaluation.model_validate(
        {
            "evaluation_schema_version": ("x2b-b1-reconstruction-evaluation-1.0.0"),
            "artifact_id": "future-b1-reconstruction",
            "artifact_version": "future-b1-reconstruction-1",
            "synthetic": False,
            "empirical_metrics_present": True,
            "claim": (
                "A deterministic reconstruction of the frozen X2B B1 training protocol."
            ),
            "checks": ["run-a-run-b", "metric-parity"],
            "limitations": ["one", "two", "three", "four"],
            "reconstruction_protocol_sha256": digest,
            "x2b_stage_2_sha256": digest,
            "metric_parity_passed": True,
        }
    )

    assert provenance.original_model_binary_retained is False
    assert evaluation.metric_parity_passed is True
    with pytest.raises(ValueError, match="incomplete"):
        evaluation.model_copy(update={"metric_parity_passed": False}).model_validate(
            evaluation.model_dump() | {"metric_parity_passed": False}
        )


@pytest.mark.parametrize(
    ("filename", "field", "value", "message"),
    [
        ("model.json", "hash_dimension", 32, "model metadata is invalid"),
        ("model.json", "coefficient_count", 32, "model metadata is invalid"),
        ("model.json", "intercept", math.inf, "model metadata is invalid"),
        (
            "calibration.json",
            "coefficient",
            math.nan,
            "calibration metadata is invalid",
        ),
        (
            "evaluation.json",
            "empirical_metrics_present",
            True,
            "evaluation metadata is invalid",
        ),
    ],
)
def test_incompatible_or_nonfinite_metadata_fails_closed(
    tmp_path: Path,
    filename: str,
    field: str,
    value: object,
    message: str,
) -> None:
    package, _ = write_synthetic_empirical_package(tmp_path)
    payload = read_json(package / filename)
    payload[field] = value
    if isinstance(value, float) and not math.isfinite(value):
        (package / filename).write_text(
            json.dumps(payload, allow_nan=True, separators=(",", ":")),
            encoding="ascii",
        )
    else:
        write_json(package / filename, payload)
    digest = refresh_manifest(package)

    with pytest.raises(ArtifactValidationError, match=message):
        _load(tmp_path, digest)


def test_manifest_requires_synthetic_provenance_and_exact_coefficient_size(
    tmp_path: Path,
) -> None:
    for case in ("provenance", "coefficient_size"):
        root = tmp_path / case
        package, _ = write_synthetic_empirical_package(root)
        manifest_path = package / "manifest.json"
        manifest = read_json(manifest_path)
        if case == "provenance":
            del manifest["provenance"]
        else:
            entry = next(
                item
                for item in manifest["files"]
                if item["filename"] == EMPIRICAL_COEFFICIENT_FILENAME
            )
            entry["size_bytes"] -= 4
        write_json(manifest_path, manifest)
        digest = file_sha256(manifest_path)

        with pytest.raises(
            ArtifactValidationError, match="manifest metadata is invalid"
        ):
            _load(root, digest)


def test_nonfinite_coefficient_fails_closed(tmp_path: Path) -> None:
    package, _ = write_synthetic_empirical_package(tmp_path)
    coefficient_path = package / EMPIRICAL_COEFFICIENT_FILENAME
    with coefficient_path.open("r+b") as handle:
        handle.write(struct.pack("<f", float("nan")))
    digest = refresh_manifest(package)

    with pytest.raises(ArtifactValidationError, match="outside safe bounds"):
        _load(tmp_path, digest)


def test_artifact_root_must_exist_and_be_a_real_directory(tmp_path: Path) -> None:
    with pytest.raises(ArtifactValidationError, match="unavailable"):
        LocalEmpiricalArtifactRegistry(artifact_root=tmp_path / "missing")
    file_path = tmp_path / "file"
    file_path.write_text("x", encoding="ascii")
    with pytest.raises(ArtifactValidationError, match="must be a directory"):
        LocalEmpiricalArtifactRegistry(artifact_root=file_path)


def test_manifest_rejects_duplicate_entries_and_oversized_total(tmp_path: Path) -> None:
    for case in ("duplicate", "total"):
        root = tmp_path / case
        package, _ = write_synthetic_empirical_package(root)
        manifest_path = package / "manifest.json"
        manifest = read_json(manifest_path)
        if case == "duplicate":
            manifest["files"][1] = manifest["files"][0]
        else:
            for item in manifest["files"]:
                if item["filename"] != EMPIRICAL_COEFFICIENT_FILENAME:
                    item["size_bytes"] = EMPIRICAL_COEFFICIENT_BYTES
        write_json(manifest_path, manifest)

        with pytest.raises(ArtifactValidationError, match="manifest metadata"):
            _load(root, file_sha256(manifest_path))


def test_large_model_and_calibration_parameters_fail_closed(tmp_path: Path) -> None:
    for filename, field in (
        ("model.json", "intercept"),
        ("calibration.json", "coefficient"),
    ):
        root = tmp_path / filename
        package, _ = write_synthetic_empirical_package(root)
        payload = read_json(package / filename)
        payload[field] = 1_000_001.0
        write_json(package / filename, payload)
        digest = refresh_manifest(package)

        with pytest.raises(ArtifactValidationError, match="metadata is invalid"):
            _load(root, digest)


def test_expected_package_name_must_be_a_regular_file(tmp_path: Path) -> None:
    package, digest = write_synthetic_empirical_package(tmp_path)
    (package / "evaluation.json").unlink()
    (package / "evaluation.json").mkdir()

    with pytest.raises(ArtifactValidationError, match="regular files"):
        _load(tmp_path, digest)


def test_payload_read_size_change_is_detected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, digest = write_synthetic_empirical_package(tmp_path)
    original = artifact_module._bounded_read

    def shorten(path: Path, limit: int) -> bytes:
        payload = original(path, limit)
        return payload[:-1] if path.name == "model.json" else payload

    monkeypatch.setattr(artifact_module, "_bounded_read", shorten)
    with pytest.raises(ArtifactValidationError, match="size check failed"):
        _load(tmp_path, digest)


def test_cross_file_compatibility_checks_are_fail_closed(tmp_path: Path) -> None:
    _, digest = write_synthetic_empirical_package(tmp_path)
    package = _load(tmp_path, digest)
    base = (
        package.manifest,
        package.model,
        package.calibration,
        package.evaluation,
    )
    cases = (
        (
            base[0],
            base[1],
            base[2].model_copy(update={"artifact_version": "other"}),
            base[3],
            "identity",
        ),
        (
            base[0],
            base[1].model_copy(update={"preprocessing_version": "other"}),
            base[2],
            base[3],
            "preprocessing version differs",
        ),
        (
            base[0],
            base[1].model_copy(update={"feature_representation_version": "other"}),
            base[2],
            base[3],
            "feature representation differs",
        ),
        (
            base[0],
            base[1].model_copy(update={"representation": "other"}),
            base[2],
            base[3],
            "text representation differs",
        ),
        (
            base[0],
            base[1],
            base[2].model_copy(update={"calibration_version": "other"}),
            base[3],
            "calibration version differs",
        ),
        (
            base[0].model_copy(update={"preprocessing_version": "other"}),
            base[1].model_copy(update={"preprocessing_version": "other"}),
            base[2],
            base[3],
            "preprocessing is incompatible",
        ),
        (
            base[0].model_copy(update={"feature_representation_version": "other"}),
            base[1].model_copy(update={"feature_representation_version": "other"}),
            base[2],
            base[3],
            "hashing is incompatible",
        ),
        (
            base[0],
            base[1].model_copy(update={"hash_dimension": 8}),
            base[2],
            base[3],
            "hash dimension",
        ),
        (
            base[0],
            base[1].model_copy(update={"character_ngram_minimum": 4}),
            base[2],
            base[3],
            "hashing parameters",
        ),
    )

    for manifest, model, calibration, evaluation, message in cases:
        with pytest.raises(ArtifactValidationError, match=message):
            artifact_module._validate_compatibility(
                manifest, model, calibration, evaluation
            )


def test_low_level_coefficient_and_file_bounds_fail_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(ArtifactValidationError, match="cannot be loaded"):
        artifact_module._load_coefficients(b"x")
    with pytest.raises(ArtifactValidationError, match="dtype is unsupported"):
        artifact_module._load_coefficients(bytes(4), "float64")
    with pytest.raises(ArtifactValidationError, match="dimension"):
        artifact_module._load_coefficients(b"")
    values = array("f", [0.0]) * HASH_DIMENSION
    values[0] = 1_000_001.0
    with pytest.raises(ArtifactValidationError, match="outside safe bounds"):
        artifact_module._load_coefficients(values.tobytes())

    monkeypatch.setattr(artifact_module.sys, "byteorder", "big")
    assert (
        len(artifact_module._load_coefficients(bytes(EMPIRICAL_COEFFICIENT_BYTES)))
        == HASH_DIMENSION
    )

    file_path = tmp_path / "bounded.json"
    file_path.write_text("{}", encoding="ascii")
    with pytest.raises(ArtifactValidationError, match="byte limit"):
        artifact_module._bounded_package_file(file_path, root=tmp_path, max_bytes=0)
    with pytest.raises(ArtifactValidationError, match="metadata is too large"):
        artifact_module._bounded_read(file_path, 0)


def test_root_and_manifest_component_link_checks_fail_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package, digest = write_synthetic_empirical_package(tmp_path)
    original = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda self: self == tmp_path)
    with pytest.raises(ArtifactValidationError, match="root links"):
        LocalEmpiricalArtifactRegistry(artifact_root=tmp_path)

    monkeypatch.setattr(
        Path,
        "is_symlink",
        lambda self: self.name == package.name or original(self),
    )
    registry = LocalEmpiricalArtifactRegistry(artifact_root=tmp_path)
    with pytest.raises(ArtifactValidationError, match="links are forbidden"):
        registry.load_research(
            manifest_relative_path="synthetic-empirical/manifest.json",
            expected_manifest_sha256=digest,
        )
