"""Artifact integrity, compatibility, and approval-state security tests."""

import hashlib
import json
import socket
from pathlib import Path
from unittest.mock import patch

import pytest
from artifact_support import (
    rewrite_manifest,
    rewrite_referenced_file,
    write_test_artifact,
)

from security_analyzer_v1.modeling.artifacts import (
    ArtifactValidationError,
    LocalArtifactRegistry,
    ProductionArtifactError,
)
from security_analyzer_v1.modeling.json_io import canonical_json_bytes


def _manifest_value(package: Path) -> dict[str, object]:
    value = json.loads((package / "manifest.json").read_text(encoding="ascii"))
    assert isinstance(value, dict)
    return value


def test_valid_research_artifact_loads_without_network(tmp_path: Path) -> None:
    _, digest = write_test_artifact(tmp_path)
    with (
        patch.object(socket, "create_connection", side_effect=AssertionError),
        patch.object(socket, "getaddrinfo", side_effect=AssertionError),
    ):
        package = LocalArtifactRegistry(artifact_root=tmp_path).load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )

    assert package.manifest_sha256 == digest
    assert len(package.model.coefficients) == 26


def test_manifest_digest_and_path_fail_closed(tmp_path: Path) -> None:
    write_test_artifact(tmp_path)
    registry = LocalArtifactRegistry(artifact_root=tmp_path)
    with pytest.raises(ArtifactValidationError, match="digest is invalid"):
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256="invalid",
        )
    with pytest.raises(ArtifactValidationError, match="integrity"):
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256="0" * 64,
        )
    with pytest.raises(ArtifactValidationError, match="traversal"):
        registry.load_research(
            manifest_relative_path="../artifact/manifest.json",
            expected_manifest_sha256="0" * 64,
        )


def test_missing_manifest_and_referenced_file_fail_closed(tmp_path: Path) -> None:
    registry = LocalArtifactRegistry(artifact_root=tmp_path)
    with pytest.raises(ArtifactValidationError, match="approved root") as missing:
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256="0" * 64,
        )
    assert str(tmp_path) not in str(missing.value)

    _, digest = write_test_artifact(tmp_path)
    (tmp_path / "artifact" / "evaluation.json").unlink()
    with pytest.raises(ArtifactValidationError, match="unexpected files"):
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )


def test_artifact_failures_do_not_disclose_paths_or_payloads(tmp_path: Path) -> None:
    private_marker = "private-artifact-payload-marker"
    write_test_artifact(tmp_path)
    package = tmp_path / "artifact"
    digest = rewrite_referenced_file(
        package,
        _manifest_value(package),
        "model.json",
        private_marker.encode("ascii"),
    )

    with pytest.raises(ArtifactValidationError) as captured:
        LocalArtifactRegistry(artifact_root=tmp_path).load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )

    message = str(captured.value)
    assert str(tmp_path) not in message
    assert private_marker not in message
    assert "model metadata" in message


def test_missing_extra_and_corrupted_files_fail_closed(tmp_path: Path) -> None:
    _, digest = write_test_artifact(tmp_path)
    package = tmp_path / "artifact"
    registry = LocalArtifactRegistry(artifact_root=tmp_path)
    (package / "unexpected.json").write_text("{}", encoding="ascii")
    with pytest.raises(ArtifactValidationError, match="unexpected files"):
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )
    (package / "unexpected.json").unlink()
    (package / "model.json").write_bytes(b"corrupt")
    with pytest.raises(ArtifactValidationError, match="size verification"):
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("unknown", "model metadata"),
        ("dimension", "model metadata"),
        ("magnitude", "model metadata"),
        ("unsupported", "model metadata"),
        ("feature", "manifest metadata"),
        ("preprocessing", "Preprocessing version"),
        ("calibration", "Calibration version"),
        ("evaluation", "evaluation metadata"),
        ("missing_evaluation", "evaluation metadata"),
    ],
)
def test_malformed_or_incompatible_metadata_fails_closed(
    tmp_path: Path,
    mutation: str,
    message: str,
) -> None:
    write_test_artifact(tmp_path)
    package = tmp_path / "artifact"
    manifest = _manifest_value(package)
    filename = "model.json"
    value = json.loads((package / filename).read_text(encoding="ascii"))
    if mutation == "unknown":
        value["unexpected"] = True
    elif mutation == "dimension":
        value["coefficients"] = value["coefficients"][:-1]
    elif mutation == "magnitude":
        value["intercept"] = 1_000_001
    elif mutation == "unsupported":
        value["model_type"] = "executable_pickle"
    elif mutation == "feature":
        manifest["feature_schema_version"] = "incompatible"
    elif mutation == "preprocessing":
        manifest["preprocessing_version"] = "incompatible"
    elif mutation == "calibration":
        filename = "calibration.json"
        value = json.loads((package / filename).read_text(encoding="ascii"))
        value["calibration_version"] = "other"
    elif mutation in {"evaluation", "missing_evaluation"}:
        filename = "evaluation.json"
        value = json.loads((package / filename).read_text(encoding="ascii"))
        if mutation == "evaluation":
            value["evaluation_schema_version"] = "other"
        else:
            del value["evaluation_schema_version"]
    if mutation in {"feature", "preprocessing"}:
        _, digest = rewrite_manifest(package, manifest)
    else:
        digest = rewrite_referenced_file(
            package,
            manifest,
            filename,
            canonical_json_bytes(value),
        )

    with pytest.raises(ArtifactValidationError, match=message):
        LocalArtifactRegistry(artifact_root=tmp_path).load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )


@pytest.mark.parametrize(
    "payload",
    [
        b'{"model_schema_version":"x","model_schema_version":"y"}\n',
        b'{"intercept":NaN}\n',
        b"\x00\xffnot-json",
    ],
)
def test_duplicate_nonfinite_and_binary_model_payloads_fail_closed(
    tmp_path: Path,
    payload: bytes,
) -> None:
    write_test_artifact(tmp_path)
    package = tmp_path / "artifact"
    digest = rewrite_referenced_file(
        package,
        _manifest_value(package),
        "model.json",
        payload,
    )

    with pytest.raises(ArtifactValidationError, match="model metadata"):
        LocalArtifactRegistry(artifact_root=tmp_path).load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )


def test_size_symlink_and_root_boundaries_fail_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, digest = write_test_artifact(tmp_path)
    registry = LocalArtifactRegistry(artifact_root=tmp_path)
    monkeypatch.setattr(
        "security_analyzer_v1.modeling.artifacts.MAX_ARTIFACT_FILE_BYTES",
        1,
    )
    with pytest.raises(ArtifactValidationError, match="byte limit"):
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )

    monkeypatch.undo()
    original = Path.is_symlink
    with (
        patch.object(
            Path,
            "is_symlink",
            lambda self: self.name == "model.json" or original(self),
        ),
        pytest.raises(ArtifactValidationError, match="symlinks"),
    ):
        registry.load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )


def test_production_cannot_accept_research_or_boolean_relabel(
    tmp_path: Path,
) -> None:
    _, digest = write_test_artifact(tmp_path)
    package = tmp_path / "artifact"
    registry = LocalArtifactRegistry(artifact_root=tmp_path)
    with pytest.raises(ProductionArtifactError, match="not approved"):
        registry.load_for_production(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )

    manifest = _manifest_value(package)
    manifest["approval_state"] = "approved_for_production"
    provenance = manifest["provenance"]
    assert isinstance(provenance, dict)
    provenance["synthetic"] = False
    _, relabeled_digest = rewrite_manifest(package, manifest)
    with pytest.raises(ProductionArtifactError, match="no reviewed human-approval"):
        registry.load_for_production(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=relabeled_digest,
        )


def test_manifest_duplicate_keys_and_total_size_fail_closed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path, _ = write_test_artifact(tmp_path)
    payload = b'{"manifest_schema_version":"x","manifest_schema_version":"y"}\n'
    path.write_bytes(payload)
    with pytest.raises(ArtifactValidationError, match="manifest metadata"):
        LocalArtifactRegistry(artifact_root=tmp_path).load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=hashlib.sha256(payload).hexdigest(),
        )

    _, digest = write_test_artifact(tmp_path / "total")
    monkeypatch.setattr(
        "security_analyzer_v1.modeling.artifacts.MAX_ARTIFACT_PACKAGE_BYTES",
        1,
    )
    with pytest.raises(ArtifactValidationError, match="total byte limit"):
        LocalArtifactRegistry(artifact_root=tmp_path / "total").load_research(
            manifest_relative_path="artifact/manifest.json",
            expected_manifest_sha256=digest,
        )
