"""Deterministic relationship-aware four-way dataset splitting."""

import hashlib
from collections import defaultdict
from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.data import IngestedDataset, IngestedRecord, ResearchLabel


class SplitValidationError(ValueError):
    """Raised when split construction cannot prove isolation."""


class SplitName(StrEnum):
    TRAIN = "train"
    VALIDATION = "validation"
    CALIBRATION = "calibration"
    TEST = "test"


class SplitConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    split_version: str = "group-stratified-split-1.0.0"
    seed: int = Field(ge=0, le=2**32 - 1)
    train_ratio: float = Field(gt=0, lt=1)
    validation_ratio: float = Field(gt=0, lt=1)
    calibration_ratio: float = Field(gt=0, lt=1)
    test_ratio: float = Field(gt=0, lt=1)

    @model_validator(mode="after")
    def ratios_total_one(self) -> "SplitConfig":
        total = sum(
            (
                self.train_ratio,
                self.validation_ratio,
                self.calibration_ratio,
                self.test_ratio,
            )
        )
        if abs(total - 1.0) > 1e-12:
            raise ValueError("Split ratios must sum to 1.0")
        return self

    def ratios(self) -> dict[SplitName, float]:
        return {
            SplitName.TRAIN: self.train_ratio,
            SplitName.VALIDATION: self.validation_ratio,
            SplitName.CALIBRATION: self.calibration_ratio,
            SplitName.TEST: self.test_ratio,
        }


class SplitAssignment(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    record_id: str
    split: SplitName
    component_id: str
    label: ResearchLabel
    normalized_digest: str


class SplitManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    split_version: str
    dataset_version: str
    dataset_records_digest: str
    seed: int
    assignments: tuple[SplitAssignment, ...]
    split_digest: str


@dataclass(frozen=True, slots=True)
class _Component:
    component_id: str
    label: ResearchLabel
    records: tuple[IngestedRecord, ...]


def create_split_manifest(
    dataset: IngestedDataset,
    config: SplitConfig,
) -> SplitManifest:
    components = _relationship_components(dataset.records)
    assignment_by_record: dict[str, tuple[SplitName, str]] = {}
    for label in ResearchLabel:
        label_components = [item for item in components if item.label is label]
        counts = _split_counts(len(label_components), config.ratios())
        ordered = sorted(
            label_components,
            key=lambda item: _seeded_key(config.seed, item.component_id),
        )
        offset = 0
        for split in SplitName:
            for component in ordered[offset : offset + counts[split]]:
                for record in component.records:
                    assignment_by_record[record.record_id] = (
                        split,
                        component.component_id,
                    )
            offset += counts[split]

    assignments = tuple(
        SplitAssignment(
            record_id=record.record_id,
            split=assignment_by_record[record.record_id][0],
            component_id=assignment_by_record[record.record_id][1],
            label=record.label,
            normalized_digest=record.normalized_digest,
        )
        for record in sorted(dataset.records, key=lambda item: item.record_id)
    )
    _validate_isolation(dataset.records, assignments)
    digest_payload = {
        "split_version": config.split_version,
        "dataset_version": dataset.manifest.dataset_version,
        "dataset_records_digest": dataset.records_digest,
        "seed": config.seed,
        "assignments": [item.model_dump(mode="json") for item in assignments],
    }
    split_digest = hashlib.sha256(canonical_json_bytes(digest_payload)).hexdigest()
    return SplitManifest(
        split_version=config.split_version,
        dataset_version=dataset.manifest.dataset_version,
        dataset_records_digest=dataset.records_digest,
        seed=config.seed,
        assignments=assignments,
        split_digest=split_digest,
    )


def records_for_split(
    dataset: IngestedDataset,
    manifest: SplitManifest,
    split: SplitName,
) -> tuple[IngestedRecord, ...]:
    selected_ids = {
        assignment.record_id
        for assignment in manifest.assignments
        if assignment.split is split
    }
    return tuple(
        record for record in dataset.records if record.record_id in selected_ids
    )


def validate_split_manifest(
    dataset: IngestedDataset,
    manifest: SplitManifest,
) -> None:
    if manifest.dataset_version != dataset.manifest.dataset_version:
        raise SplitValidationError("Split dataset version is incompatible")
    if manifest.dataset_records_digest != dataset.records_digest:
        raise SplitValidationError("Split dataset digest is incompatible")
    record_ids = {record.record_id for record in dataset.records}
    assigned_ids = {assignment.record_id for assignment in manifest.assignments}
    if assigned_ids != record_ids or len(assigned_ids) != len(manifest.assignments):
        raise SplitValidationError("Split assignments do not match dataset records")
    _validate_isolation(dataset.records, manifest.assignments)
    payload = manifest.model_dump(mode="json", exclude={"split_digest"})
    expected_digest = hashlib.sha256(canonical_json_bytes(payload)).hexdigest()
    if expected_digest != manifest.split_digest:
        raise SplitValidationError("Split manifest digest is invalid")


def _relationship_components(
    records: tuple[IngestedRecord, ...],
) -> tuple[_Component, ...]:
    parent = {record.record_id: record.record_id for record in records}

    def find(record_id: str) -> str:
        while parent[record_id] != record_id:
            parent[record_id] = parent[parent[record_id]]
            record_id = parent[record_id]
        return record_id

    def union(first: str, second: str) -> None:
        first_root = find(first)
        second_root = find(second)
        if first_root != second_root:
            parent[max(first_root, second_root)] = min(first_root, second_root)

    relation_owner: dict[tuple[str, str], str] = {}
    for record in records:
        relations = (
            ("group", record.related_group_id),
            ("mutation", record.mutation_family_id),
            ("duplicate", record.duplicate_identity),
            ("domain", record.domain_identity),
        )
        for relation in relations:
            previous = relation_owner.setdefault(relation, record.record_id)
            union(previous, record.record_id)

    grouped: dict[str, list[IngestedRecord]] = defaultdict(list)
    for record in records:
        grouped[find(record.record_id)].append(record)

    components: list[_Component] = []
    for members in grouped.values():
        labels = {member.label for member in members}
        if len(labels) != 1:
            raise SplitValidationError("Related records have conflicting labels")
        ordered_ids = sorted(member.record_id for member in members)
        component_id = hashlib.sha256("\n".join(ordered_ids).encode()).hexdigest()
        components.append(
            _Component(
                component_id=component_id,
                label=next(iter(labels)),
                records=tuple(sorted(members, key=lambda item: item.record_id)),
            )
        )
    return tuple(components)


def _split_counts(
    component_count: int,
    ratios: dict[SplitName, float],
) -> dict[SplitName, int]:
    if component_count < len(SplitName):
        raise SplitValidationError(
            "Each label needs at least four independent relationship groups"
        )
    raw = {split: component_count * ratio for split, ratio in ratios.items()}
    counts = {split: max(1, int(value)) for split, value in raw.items()}
    while sum(counts.values()) > component_count:
        candidates = [split for split in SplitName if counts[split] > 1]
        selected = min(candidates, key=lambda split: raw[split] - counts[split])
        counts[selected] -= 1
    while sum(counts.values()) < component_count:
        selected = max(
            SplitName,
            key=lambda split: (
                raw[split] - counts[split],
                -list(SplitName).index(split),
            ),
        )
        counts[selected] += 1
    return counts


def _validate_isolation(
    records: tuple[IngestedRecord, ...],
    assignments: tuple[SplitAssignment, ...],
) -> None:
    split_by_record = {item.record_id: item.split for item in assignments}
    relation_splits: dict[tuple[str, str], set[SplitName]] = defaultdict(set)
    for record in records:
        split = split_by_record[record.record_id]
        for relation in (
            ("group", record.related_group_id),
            ("mutation", record.mutation_family_id),
            ("duplicate", record.duplicate_identity),
            ("domain", record.domain_identity),
        ):
            relation_splits[relation].add(split)
    if any(len(splits) != 1 for splits in relation_splits.values()):
        raise SplitValidationError("A related-record identity crosses split boundaries")


def _seeded_key(seed: int, component_id: str) -> str:
    return hashlib.sha256(f"{seed}:{component_id}".encode()).hexdigest()
