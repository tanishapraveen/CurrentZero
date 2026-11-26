"""Research-only packaging and byte-for-byte reproducibility tests."""

from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from security_analyzer_v1.modeling.artifacts import (
    ArtifactApprovalState,
    LocalArtifactRegistry,
)
from support import build_frozen_package

from security_analyzer_v1_ml.packaging import (
    ArtifactPackagingError,
    _model_artifact,
    build_research_artifact,
)


def test_package_is_research_only_complete_and_loadable(tmp_path: Path) -> None:
    package, _, _, _, _, _, _ = build_frozen_package(tmp_path)

    loaded = LocalArtifactRegistry(artifact_root=tmp_path).load_research(
        manifest_relative_path="artifact/manifest.json",
        expected_manifest_sha256=package.manifest_sha256,
    )

    assert loaded.manifest.approval_state is ArtifactApprovalState.RESEARCH_ONLY
    assert loaded.manifest.provenance.synthetic is True
    assert loaded.manifest.dependencies
    assert loaded.evaluation.final_test_consumed is True
    assert set(package.file_sha256) == {
        "model.json",
        "calibration.json",
        "evaluation.json",
    }


def test_two_clean_runs_produce_byte_identical_artifacts(tmp_path: Path) -> None:
    first, *_ = build_frozen_package(tmp_path / "first")
    second, *_ = build_frozen_package(tmp_path / "second")

    assert first.manifest_sha256 == second.manifest_sha256
    assert first.file_sha256 == second.file_sha256
    for name in ("manifest.json", *sorted(first.file_sha256)):
        assert (first.package_directory / name).read_bytes() == (
            second.package_directory / name
        ).read_bytes()
    assert (
        tmp_path / "first" / "operational" / "final-test-state.json"
    ).read_bytes() != b""


def test_packaging_rejects_existing_output_and_non_logistic_candidate(
    tmp_path: Path,
) -> None:
    package, config, dataset, split, selection, calibrator, evaluation = (
        build_frozen_package(tmp_path)
    )
    with pytest.raises(ArtifactPackagingError, match="already exist"):
        build_research_artifact(
            output_directory=package.package_directory,
            candidate=selection.selected,
            calibrator=calibrator,
            evaluation=evaluation,
            dataset=dataset,
            split=split,
            config=config,
        )

    tree = next(
        item
        for item in selection.candidate_results
        if item.candidate == "constrained_tree"
    )
    invalid_candidate = replace(selection.selected, kind=tree.candidate)
    with pytest.raises(ArtifactPackagingError, match="only transparent logistic"):
        build_research_artifact(
            output_directory=tmp_path / "tree",
            candidate=invalid_candidate,
            calibrator=calibrator,
            evaluation=evaluation,
            dataset=dataset,
            split=split,
            config=config,
        )


def test_packaging_rejects_split_or_calibration_identity_mismatch(
    tmp_path: Path,
) -> None:
    _, config, dataset, split, selection, calibrator, evaluation = build_frozen_package(
        tmp_path
    )
    wrong_evaluation = evaluation.model_copy(
        update={"final_test_split_digest": "0" * 64}
    )
    with pytest.raises(ArtifactPackagingError, match="split digests"):
        build_research_artifact(
            output_directory=tmp_path / "wrong-evaluation",
            candidate=selection.selected,
            calibrator=calibrator,
            evaluation=wrong_evaluation,
            dataset=dataset,
            split=split,
            config=config,
        )

    wrong_calibrator = replace(calibrator, calibration_record_ids=("other",))
    with pytest.raises(ArtifactPackagingError, match="Calibration record"):
        build_research_artifact(
            output_directory=tmp_path / "wrong-calibration",
            candidate=selection.selected,
            calibrator=wrong_calibrator,
            evaluation=evaluation,
            dataset=dataset,
            split=split,
            config=config,
        )


def test_packaging_rejects_symlink_output_and_incomplete_logistic_candidate(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, config, dataset, split, selection, calibrator, evaluation = build_frozen_package(
        tmp_path
    )
    symlink_output = tmp_path / "symlink-output"
    original_is_symlink = Path.is_symlink
    monkeypatch.setattr(
        Path,
        "is_symlink",
        lambda path: path == symlink_output or original_is_symlink(path),
    )

    with pytest.raises(ArtifactPackagingError, match="symlinks are forbidden"):
        build_research_artifact(
            output_directory=symlink_output,
            candidate=selection.selected,
            calibrator=calibrator,
            evaluation=evaluation,
            dataset=dataset,
            split=split,
            config=config,
        )

    incomplete = replace(selection.selected, scaler=None)
    with pytest.raises(ArtifactPackagingError, match="candidate is incomplete"):
        build_research_artifact(
            output_directory=tmp_path / "incomplete",
            candidate=incomplete,
            calibrator=calibrator,
            evaluation=evaluation,
            dataset=dataset,
            split=split,
            config=config,
        )


def test_model_packaging_rejects_invalid_shapes_and_non_finite_parameters(
    tmp_path: Path,
) -> None:
    _, _, _, _, selection, _, _ = build_frozen_package(tmp_path)
    selected = selection.selected

    with pytest.raises(ArtifactPackagingError, match="not a fitted logistic"):
        _model_artifact(replace(selected, scaler=None))

    wrong_coefficients = deepcopy(selected.estimator)
    wrong_coefficients.coef_ = np.vstack(
        (wrong_coefficients.coef_, wrong_coefficients.coef_)
    )
    with pytest.raises(ArtifactPackagingError, match="coefficient shape"):
        _model_artifact(replace(selected, estimator=wrong_coefficients))

    wrong_intercept = deepcopy(selected.estimator)
    wrong_intercept.intercept_ = np.asarray([0.0, 0.0])
    with pytest.raises(ArtifactPackagingError, match="intercept shape"):
        _model_artifact(replace(selected, estimator=wrong_intercept))

    non_finite = deepcopy(selected.estimator)
    non_finite.coef_[0, 0] = np.nan
    with pytest.raises(ArtifactPackagingError, match="non-finite parameters"):
        _model_artifact(replace(selected, estimator=non_finite))
