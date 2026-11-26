"""Deterministic split, leakage, and final-test isolation tests."""

from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from security_analyzer_v1_ml.data import IngestedDataset, ResearchLabel, load_dataset
from security_analyzer_v1_ml.run_state import (
    FinalTestStateError,
    consume_final_test,
    read_final_test_state,
)
from security_analyzer_v1_ml.splits import (
    SplitConfig,
    SplitManifest,
    SplitName,
    SplitValidationError,
    create_split_manifest,
    records_for_split,
    validate_split_manifest,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = REPOSITORY_ROOT / "ml" / "fixtures" / "synthetic"
CONFIG = SplitConfig(
    seed=20260729,
    train_ratio=0.4,
    validation_ratio=0.2,
    calibration_ratio=0.2,
    test_ratio=0.2,
)


def _dataset() -> IngestedDataset:
    return load_dataset(
        FIXTURE_ROOT / "dataset_manifest.json",
        approved_root=FIXTURE_ROOT,
    )


def test_split_is_deterministic_stratified_and_complete() -> None:
    dataset = _dataset()
    first = create_split_manifest(dataset, CONFIG)
    second = create_split_manifest(dataset, CONFIG)

    assert first == second
    assert len(first.assignments) == len(dataset.records)
    for split in SplitName:
        selected = [item for item in first.assignments if item.split is split]
        assert {item.label for item in selected} == set(ResearchLabel)
        assert {
            record.record_id for record in records_for_split(dataset, first, split)
        } == {item.record_id for item in selected}
    validate_split_manifest(dataset, first)


def test_split_configuration_requires_complete_ratios() -> None:
    with pytest.raises(ValueError, match=r"sum to 1\.0"):
        SplitConfig(
            seed=1,
            train_ratio=0.5,
            validation_ratio=0.2,
            calibration_ratio=0.2,
            test_ratio=0.2,
        )


def test_related_group_mutation_duplicate_and_domain_stay_together() -> None:
    dataset = _dataset()
    first, second, *remaining = dataset.records
    related = replace(
        second,
        related_group_id=first.related_group_id,
        mutation_family_id=first.mutation_family_id,
        duplicate_identity=first.duplicate_identity,
        domain_identity=first.domain_identity,
    )
    changed = replace(dataset, records=(first, related, *remaining))

    manifest = create_split_manifest(changed, CONFIG)
    assignments = {item.record_id: item for item in manifest.assignments}

    assert assignments[first.record_id].split is assignments[related.record_id].split
    assert assignments[first.record_id].component_id == (
        assignments[related.record_id].component_id
    )


def test_related_records_with_conflicting_labels_are_rejected() -> None:
    dataset = _dataset()
    neutral = next(
        record
        for record in dataset.records
        if record.label is ResearchLabel.CONSTRUCTED_NEUTRAL
    )
    phishing = next(
        record
        for record in dataset.records
        if record.label is ResearchLabel.CONSTRUCTED_PHISHING_LIKE
    )
    changed_phishing = replace(
        phishing,
        related_group_id=neutral.related_group_id,
    )
    changed = replace(
        dataset,
        records=tuple(
            changed_phishing if item is phishing else item for item in dataset.records
        ),
    )

    with pytest.raises(SplitValidationError, match="conflicting labels"):
        create_split_manifest(changed, CONFIG)


def test_tampered_or_incompatible_split_manifest_is_rejected() -> None:
    dataset = _dataset()
    manifest = create_split_manifest(dataset, CONFIG)
    wrong_digest = manifest.model_copy(update={"split_digest": "0" * 64})
    with pytest.raises(SplitValidationError, match="digest"):
        validate_split_manifest(dataset, wrong_digest)

    missing = SplitManifest(
        **manifest.model_dump(mode="python", exclude={"assignments"}),
        assignments=manifest.assignments[:-1],
    )
    with pytest.raises(SplitValidationError, match="assignments"):
        validate_split_manifest(dataset, missing)

    wrong_version = manifest.model_copy(update={"dataset_version": "other"})
    with pytest.raises(SplitValidationError, match="version"):
        validate_split_manifest(dataset, wrong_version)

    wrong_dataset_digest = manifest.model_copy(
        update={"dataset_records_digest": "f" * 64}
    )
    with pytest.raises(SplitValidationError, match="dataset digest"):
        validate_split_manifest(dataset, wrong_dataset_digest)

    first, second, *remaining = dataset.records
    related = replace(second, related_group_id=first.related_group_id)
    related_dataset = replace(dataset, records=(first, related, *remaining))
    related_manifest = create_split_manifest(related_dataset, CONFIG)
    assignments = list(related_manifest.assignments)
    first_index = next(
        index
        for index, assignment in enumerate(assignments)
        if assignment.record_id == first.record_id
    )
    first_assignment = assignments[first_index]
    replacement_split = (
        SplitName.TEST
        if first_assignment.split is not SplitName.TEST
        else SplitName.TRAIN
    )
    assignments[first_index] = first_assignment.model_copy(
        update={"split": replacement_split}
    )
    crossing = related_manifest.model_copy(
        update={
            "assignments": tuple(assignments),
        }
    )
    with pytest.raises(SplitValidationError, match="crosses split"):
        validate_split_manifest(related_dataset, crossing)


def test_split_rejects_insufficient_independent_groups() -> None:
    dataset = _dataset()
    selected = tuple(
        record
        for record in dataset.records
        if record.record_id in {"n01", "n02", "n03", "p01", "p02", "p03"}
    )

    with pytest.raises(SplitValidationError, match="at least four"):
        create_split_manifest(replace(dataset, records=selected), CONFIG)


def test_split_count_allocation_handles_rounding_without_losing_records() -> None:
    dataset = _dataset()
    config = SplitConfig(
        seed=1,
        train_ratio=0.7,
        validation_ratio=0.1,
        calibration_ratio=0.1,
        test_ratio=0.1,
    )

    manifest = create_split_manifest(dataset, config)

    assert len(manifest.assignments) == len(dataset.records)


def test_final_test_requires_explicit_one_time_consumption(tmp_path: Path) -> None:
    state_path = tmp_path / "operational" / "final-test-state.json"
    timestamp = datetime(2026, 7, 29, tzinfo=UTC)
    with pytest.raises(FinalTestStateError, match="explicit override"):
        consume_final_test(
            state_path,
            experiment_id="synthetic-proof-1",
            split_digest="a" * 64,
            reason="synthetic pipeline verification",
            allow_final_test=False,
        )

    state = consume_final_test(
        state_path,
        experiment_id="synthetic-proof-1",
        split_digest="a" * 64,
        reason="synthetic pipeline verification",
        allow_final_test=True,
        clock=lambda: timestamp,
    )

    assert state.consumed_at == timestamp
    assert read_final_test_state(state_path) == state
    with pytest.raises(FinalTestStateError, match="already consumed"):
        consume_final_test(
            state_path,
            experiment_id="synthetic-proof-1",
            split_digest="a" * 64,
            reason="retry for preferred metrics",
            allow_final_test=True,
        )


def test_invalid_final_test_state_fails_closed(tmp_path: Path) -> None:
    path = tmp_path / "state.json"
    path.write_text('{"unexpected":true}', encoding="ascii")

    with pytest.raises(FinalTestStateError, match="invalid"):
        read_final_test_state(path)
