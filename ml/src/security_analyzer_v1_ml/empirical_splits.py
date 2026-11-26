"""Leakage-connected empirical grouping and mechanically sealed four-way splits."""

import argparse
import hashlib
import json
import sqlite3
import struct
from array import array
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.empirical_config import (
    EmpiricalExperimentConfig,
    load_empirical_config,
    repository_path,
)


class EmpiricalSplitError(RuntimeError):
    """Raised when leakage isolation or final-test sealing cannot be guaranteed."""


class EmpiricalSplitName(StrEnum):
    TRAIN = "train"
    VALIDATION = "validation"
    CALIBRATION = "calibration"
    FINAL_TEST = "final_test"


@dataclass(frozen=True, slots=True)
class RelationFinding:
    relation: str
    repeated_buckets: int
    related_rows: int
    duplicate_rows: int
    oversized_buckets: int


@dataclass(frozen=True, slots=True)
class SplitStatistics:
    rows: int
    phishing_verified: int
    legitimate_reference: int
    independent_groups: int
    registered_domains: int


@dataclass(frozen=True, slots=True)
class LeakageSplitSummary:
    summary_version: str
    config_digest: str
    source_records_digest: str
    grouping_algorithm: str
    split_algorithm: str
    split_digest: str
    relation_findings: tuple[RelationFinding, ...]
    near_duplicate_algorithm: str
    near_duplicate_anchor_rule: str
    near_duplicate_hamming_max: int
    near_duplicate_pairs: int
    near_duplicate_oversized_buckets: int
    conflicting_groups: int
    conflicting_rows_quarantined: int
    oversized_relation_rows_quarantined: int
    independent_groups: int
    split_statistics: dict[str, SplitStatistics]
    final_test_sealed: bool
    final_test_labels_separate: bool
    unseal_event: None
    temporal_statement: str


class _UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = array("I", range(size + 1))
        self.rank = bytearray(size + 1)

    def find(self, value: int) -> int:
        parent = self.parent
        root = value
        while parent[root] != root:
            root = parent[root]
        while parent[value] != value:
            next_value = parent[value]
            parent[value] = root
            value = next_value
        return root

    def union(self, left: int, right: int) -> None:
        left_root = self.find(left)
        right_root = self.find(right)
        if left_root == right_root:
            return
        if self.rank[left_root] < self.rank[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        if self.rank[left_root] == self.rank[right_root]:
            self.rank[left_root] += 1


def create_leakage_safe_splits(
    *, repository_root: Path, config_path: Path
) -> LeakageSplitSummary:
    config = load_empirical_config(config_path)
    work = repository_path(repository_root, config.work_directory)
    source_path = work / "ingestion.sqlite3"
    ingestion_summary_path = work / "ingestion-summary.json"
    if not source_path.is_file() or not ingestion_summary_path.is_file():
        raise EmpiricalSplitError("Completed empirical ingestion is required")
    ingestion_summary = json.loads(ingestion_summary_path.read_text(encoding="ascii"))
    if ingestion_summary.get("config_digest") != config.digest:
        raise EmpiricalSplitError("Ingestion and split configuration digests differ")
    existing_summary = work / "split-summary.json"
    if existing_summary.is_file():
        return _read_summary(existing_summary)

    with closing(sqlite3.connect(source_path)) as source:
        _configure_source(source)
        max_row = int(
            source.execute(
                "SELECT COALESCE(MAX(row_number), 0) FROM records"
            ).fetchone()[0]
        )
        if max_row > config.max_rows:
            raise EmpiricalSplitError("Stored row number exceeds the configured bound")
        union_find = _UnionFind(max_row)
        quarantined_rows: set[int] = set()
        findings = []
        for relation, field, group_cap, quarantine_oversized in (
            (
                "exact_url",
                "exact_digest",
                config.leakage.oversized_relation_bucket_cap,
                True,
            ),
            (
                "normalized_url",
                "normalized_digest",
                config.leakage.oversized_relation_bucket_cap,
                True,
            ),
            (
                "registered_domain",
                "registered_domain_digest",
                config.leakage.oversized_relation_bucket_cap,
                True,
            ),
            (
                "path_query_template",
                "path_template_digest",
                0,
                False,
            ),
            ("source_format", "source_format_digest", 0, False),
        ):
            finding = _group_relation(
                source=source,
                union_find=union_find,
                relation=relation,
                field=field,
                group_cap=group_cap,
                quarantine_oversized=quarantine_oversized,
                quarantined_rows=quarantined_rows,
            )
            findings.append(finding)
        near_pairs, near_oversized = _group_near_duplicates(
            source=source,
            union_find=union_find,
            config=config,
        )
        conflicting_roots = _conflicting_roots(source, union_find)
        conflict_rows = {
            row_number
            for (row_number,) in source.execute("SELECT row_number FROM records")
            if union_find.find(int(row_number)) in conflicting_roots
        }
        quarantined_rows.update(conflict_rows)
        components = _component_inventory(source, union_find, quarantined_rows)
        root_to_split = _assign_components(components, config)
        split_digest = _split_digest(
            source, union_find, quarantined_rows, root_to_split
        )
        summary = _materialize_partitions(
            source=source,
            work=work,
            config=config,
            union_find=union_find,
            quarantined_rows=quarantined_rows,
            conflict_rows=conflict_rows,
            root_to_split=root_to_split,
            split_digest=split_digest,
            findings=tuple(findings),
            near_pairs=near_pairs,
            near_oversized=near_oversized,
            source_records_digest=str(ingestion_summary["records_digest"]),
            independent_groups=len(components),
        )
    existing_summary.write_bytes(canonical_json_bytes(asdict(summary)))
    return summary


def _group_relation(
    *,
    source: sqlite3.Connection,
    union_find: _UnionFind,
    relation: str,
    field: str,
    group_cap: int,
    quarantine_oversized: bool,
    quarantined_rows: set[int],
) -> RelationFinding:
    if field not in {
        "exact_digest",
        "normalized_digest",
        "registered_domain_digest",
        "path_template_digest",
        "source_format_digest",
    }:
        raise EmpiricalSplitError("Unsafe relation field")
    specificity = (
        "AND template_specificity >= 2" if field == "path_template_digest" else ""
    )
    # The identifier and optional clause are selected exclusively from the
    # closed allowlist above; SQLite parameters cannot represent identifiers.
    query = (
        f"SELECT {field}, row_number FROM records WHERE 1=1 {specificity} "  # nosec B608
        f"ORDER BY {field}, row_number"
    )
    rows = source.execute(query)
    repeated = related = duplicate = oversized = 0
    current: str | None = None
    bucket: list[int] = []

    def consume() -> None:
        nonlocal repeated, related, duplicate, oversized
        if len(bucket) < 2:
            return
        repeated += 1
        related += len(bucket)
        duplicate += len(bucket) - 1
        if group_cap == 0:
            return
        if len(bucket) > group_cap:
            oversized += 1
            if quarantine_oversized:
                quarantined_rows.update(bucket)
            return
        first = bucket[0]
        for row_number in bucket[1:]:
            union_find.union(first, row_number)

    for digest, row_number in rows:
        if current is not None and digest != current:
            consume()
            bucket = []
        current = str(digest)
        bucket.append(int(row_number))
    consume()
    return RelationFinding(
        relation=relation,
        repeated_buckets=repeated,
        related_rows=related,
        duplicate_rows=duplicate,
        oversized_buckets=oversized,
    )


def _group_near_duplicates(
    *,
    source: sqlite3.Connection,
    union_find: _UnionFind,
    config: EmpiricalExperimentConfig,
) -> tuple[int, int]:
    source.execute("DROP TABLE IF EXISTS temp.near_bands")
    source.execute(
        """CREATE TEMP TABLE near_bands (
             band_key INTEGER NOT NULL,
             row_number INTEGER NOT NULL,
             signature INTEGER NOT NULL,
             path_template_digest TEXT NOT NULL,
             source_format_digest TEXT NOT NULL,
             tld TEXT NOT NULL,
             template_specificity INTEGER NOT NULL,
             url_length INTEGER NOT NULL
           )"""
    )
    source.execute(
        "CREATE TEMP TABLE near_pairs (pair_digest BLOB PRIMARY KEY) WITHOUT ROWID"
    )
    band_bits = config.leakage.near_duplicate_band_bits
    mask = (1 << band_bits) - 1
    band_count = 64 // band_bits
    pending: list[tuple[int, int, int, str, str, str, int, int]] = []
    for values in source.execute(
        """SELECT row_number, near_signature, path_template_digest,
                  source_format_digest, tld, template_specificity, features
           FROM records ORDER BY row_number"""
    ):
        row_number, signed_signature = int(values[0]), int(values[1])
        signature = int(signed_signature) & ((1 << 64) - 1)
        url_length = int(struct.unpack_from("<d", values[6], 2 * 8)[0])
        for band in range(band_count):
            band_value = (signature >> (band * band_bits)) & mask
            pending.append(
                (
                    (band << band_bits) | band_value,
                    row_number,
                    signed_signature,
                    str(values[2]),
                    str(values[3]),
                    str(values[4]),
                    int(values[5]),
                    url_length,
                )
            )
        if len(pending) >= 4000:
            source.executemany(
                "INSERT INTO near_bands VALUES (?, ?, ?, ?, ?, ?, ?, ?)", pending
            )
            pending.clear()
    if pending:
        source.executemany(
            "INSERT INTO near_bands VALUES (?, ?, ?, ?, ?, ?, ?, ?)", pending
        )
    source.execute(
        "CREATE INDEX temp.ix_near_bands ON near_bands(band_key, row_number)"
    )
    oversized = 0
    current: int | None = None
    bucket: list[tuple[int, int, str, str, str, int, int]] = []

    def consume() -> None:
        nonlocal oversized
        if len(bucket) > config.leakage.near_duplicate_candidate_cap:
            oversized += 1
            return
        for left_index, left in enumerate(bucket):
            (
                left_row,
                left_signature,
                left_template,
                left_format,
                left_tld,
                left_specificity,
                left_length,
            ) = left
            unsigned_left = left_signature & ((1 << 64) - 1)
            for right in bucket[left_index + 1 :]:
                (
                    right_row,
                    right_signature,
                    right_template,
                    right_format,
                    right_tld,
                    right_specificity,
                    right_length,
                ) = right
                if (
                    min(left_specificity, right_specificity) < 2
                    or left_template != right_template
                    or left_format != right_format
                    or left_tld != right_tld
                    or abs(left_length - right_length) > 8
                ):
                    continue
                unsigned_right = right_signature & ((1 << 64) - 1)
                if (
                    unsigned_left ^ unsigned_right
                ).bit_count() > config.leakage.near_duplicate_hamming_max:
                    continue
                pair = f"{left_row}:{right_row}".encode("ascii")
                pair_digest = hashlib.blake2b(
                    pair, digest_size=16, person=b"qg-near-pair"
                ).digest()
                inserted = source.execute(
                    "INSERT OR IGNORE INTO near_pairs VALUES (?)", (pair_digest,)
                ).rowcount
                if not inserted:
                    continue
                union_find.union(left_row, right_row)

    for values in source.execute(
        """SELECT band_key, row_number, signature, path_template_digest,
                  source_format_digest, tld, template_specificity, url_length
           FROM near_bands ORDER BY band_key, row_number"""
    ):
        band_key, row_number, signature = int(values[0]), int(values[1]), int(values[2])
        if current is not None and band_key != current:
            consume()
            bucket = []
        current = band_key
        bucket.append(
            (
                row_number,
                signature,
                str(values[3]),
                str(values[4]),
                str(values[5]),
                int(values[6]),
                int(values[7]),
            )
        )
    consume()
    pair_count = int(source.execute("SELECT COUNT(*) FROM near_pairs").fetchone()[0])
    return pair_count, oversized


def _conflicting_roots(source: sqlite3.Connection, union_find: _UnionFind) -> set[int]:
    masks: dict[int, int] = defaultdict(int)
    for row_number, label in source.execute("SELECT row_number, label FROM records"):
        masks[union_find.find(int(row_number))] |= 1 << int(label)
    return {root for root, mask in masks.items() if mask == 0b11}


def _component_inventory(
    source: sqlite3.Connection,
    union_find: _UnionFind,
    quarantined_rows: set[int],
) -> dict[int, tuple[int, int, str]]:
    mutable: dict[int, list[Any]] = {}
    for row_number, record_id, label in source.execute(
        "SELECT row_number, record_id, label FROM records ORDER BY row_number"
    ):
        row = int(row_number)
        if row in quarantined_rows:
            continue
        root = union_find.find(row)
        if root not in mutable:
            mutable[root] = [0, int(label), str(record_id)]
        entry = mutable[root]
        if entry[1] != int(label):
            raise EmpiricalSplitError("Mixed-label component escaped quarantine")
        entry[0] += 1
        entry[2] = min(str(entry[2]), str(record_id))
    return {
        root: (int(value[0]), int(value[1]), str(value[2]))
        for root, value in mutable.items()
    }


def _assign_components(
    components: dict[int, tuple[int, int, str]], config: EmpiricalExperimentConfig
) -> dict[int, EmpiricalSplitName]:
    ratios = {
        EmpiricalSplitName.TRAIN: config.split.train,
        EmpiricalSplitName.VALIDATION: config.split.validation,
        EmpiricalSplitName.CALIBRATION: config.split.calibration,
        EmpiricalSplitName.FINAL_TEST: config.split.final_test,
    }
    assignments: dict[int, EmpiricalSplitName] = {}
    for label in (0, 1):
        selected = [
            (root, value) for root, value in components.items() if value[1] == label
        ]
        if len(selected) < config.split.minimum_groups_per_class_per_split * 4:
            raise EmpiricalSplitError(
                "Too few independent groups for the four-way split"
            )
        total = sum(value[0] for _, value in selected)
        targets = {split: total * ratio for split, ratio in ratios.items()}
        actual = Counter[EmpiricalSplitName]()
        group_counts = Counter[EmpiricalSplitName]()
        ordered = sorted(
            selected,
            key=lambda item: (
                -item[1][0],
                hashlib.sha256(f"{config.seed}:{item[1][2]}".encode()).hexdigest(),
            ),
        )
        for root, (count, _label, _key) in ordered:
            split = max(
                ratios,
                key=lambda name: (
                    targets[name] - actual[name],
                    -group_counts[name],
                    name.value,
                ),
            )
            assignments[root] = split
            actual[split] += count
            group_counts[split] += 1
        if any(
            group_counts[name] < config.split.minimum_groups_per_class_per_split
            for name in ratios
        ):
            raise EmpiricalSplitError("A split lacks minimum independent-group support")
    return assignments


def _split_digest(
    source: sqlite3.Connection,
    union_find: _UnionFind,
    quarantined_rows: set[int],
    assignments: dict[int, EmpiricalSplitName],
) -> str:
    digest = hashlib.sha256()
    for row_number, record_id in source.execute(
        "SELECT row_number, record_id FROM records ORDER BY record_id"
    ):
        row = int(row_number)
        split = (
            "quarantine"
            if row in quarantined_rows
            else assignments[union_find.find(row)].value
        )
        digest.update(f"{record_id}:{split}\n".encode("ascii"))
    return digest.hexdigest()


def _materialize_partitions(
    *,
    source: sqlite3.Connection,
    work: Path,
    config: EmpiricalExperimentConfig,
    union_find: _UnionFind,
    quarantined_rows: set[int],
    conflict_rows: set[int],
    root_to_split: dict[int, EmpiricalSplitName],
    split_digest: str,
    findings: tuple[RelationFinding, ...],
    near_pairs: int,
    near_oversized: int,
    source_records_digest: str,
    independent_groups: int,
) -> LeakageSplitSummary:
    partition_path = work / "supervised-partitions.sqlite3"
    feature_vault_path = work / "sealed-final-test-features.sqlite3"
    label_vault_path = work / "sealed-final-test-labels.sqlite3"
    for path in (partition_path, feature_vault_path, label_vault_path):
        if path.exists() or path.is_symlink():
            raise EmpiricalSplitError(
                "Partition target already exists without a summary"
            )
    with (
        closing(sqlite3.connect(partition_path)) as partitions,
        closing(sqlite3.connect(feature_vault_path)) as feature_vault,
        closing(sqlite3.connect(label_vault_path)) as label_vault,
    ):
        _create_partition_databases(partitions, feature_vault, label_vault)
        group_ids: dict[int, str] = {}
        for values in source.execute(
            """SELECT row_number, record_id, label, features,
                      registered_domain_digest, tld, has_query, used_assumed_scheme
               FROM records ORDER BY row_number"""
        ):
            row = int(values[0])
            record_id = str(values[1])
            if row in quarantined_rows:
                reason = (
                    "label_conflict" if row in conflict_rows else "oversized_relation"
                )
                partitions.execute(
                    "INSERT INTO quarantine VALUES (?, ?)", (record_id, reason)
                )
                continue
            root = union_find.find(row)
            group_id = group_ids.setdefault(
                root,
                hashlib.sha256(f"group:{root}:{split_digest}".encode()).hexdigest(),
            )
            split = root_to_split[root]
            common = (
                record_id,
                group_id,
                values[3],
                values[4],
                values[5],
                values[6],
                values[7],
            )
            if split is EmpiricalSplitName.FINAL_TEST:
                feature_vault.execute(
                    "INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?)", common
                )
                label_vault.execute(
                    "INSERT INTO labels VALUES (?, ?)", (record_id, int(values[2]))
                )
            else:
                partitions.execute(
                    "INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (split.value, record_id, group_id, int(values[2]), *common[2:]),
                )
        for database in (partitions, feature_vault, label_vault):
            database.execute(
                "INSERT INTO metadata VALUES ('config_digest', ?)", (config.digest,)
            )
            database.execute(
                "INSERT INTO metadata VALUES ('split_digest', ?)", (split_digest,)
            )
            database.commit()

    statistics = _split_statistics(partition_path, feature_vault_path, label_vault_path)
    conflict_groups = len({union_find.find(row_number) for row_number in conflict_rows})
    return LeakageSplitSummary(
        summary_version="empirical-url-leakage-split-summary-1.0.0",
        config_digest=config.digest,
        source_records_digest=source_records_digest,
        grouping_algorithm=config.leakage.algorithm_version,
        split_algorithm=config.split.algorithm_version,
        split_digest=split_digest,
        relation_findings=findings,
        near_duplicate_algorithm=config.leakage.near_duplicate_algorithm,
        near_duplicate_anchor_rule=(
            "same path/query template, same source-format shape, same TLD, "
            "template specificity at least two, URL-length delta at most eight"
        ),
        near_duplicate_hamming_max=config.leakage.near_duplicate_hamming_max,
        near_duplicate_pairs=near_pairs,
        near_duplicate_oversized_buckets=near_oversized,
        conflicting_groups=conflict_groups,
        conflicting_rows_quarantined=len(conflict_rows),
        oversized_relation_rows_quarantined=len(quarantined_rows - conflict_rows),
        independent_groups=independent_groups,
        split_statistics=statistics,
        final_test_sealed=True,
        final_test_labels_separate=True,
        unseal_event=None,
        temporal_statement=(
            "Temporal generalization was not empirically established from PhiUSIIL."
        ),
    )


def _create_partition_databases(
    partitions: sqlite3.Connection,
    feature_vault: sqlite3.Connection,
    label_vault: sqlite3.Connection,
) -> None:
    partitions.executescript(
        """
        CREATE TABLE records (
          split TEXT NOT NULL, record_id TEXT PRIMARY KEY, group_id TEXT NOT NULL,
          label INTEGER NOT NULL CHECK(label IN (0,1)), features BLOB NOT NULL,
          registered_domain_digest TEXT NOT NULL, tld TEXT NOT NULL,
          has_query INTEGER NOT NULL, used_assumed_scheme INTEGER NOT NULL
        );
        CREATE INDEX ix_partition_split ON records(split);
        CREATE TABLE quarantine (record_id TEXT PRIMARY KEY, reason TEXT NOT NULL);
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        """
    )
    feature_vault.executescript(
        """
        CREATE TABLE records (
          record_id TEXT PRIMARY KEY, group_id TEXT NOT NULL, features BLOB NOT NULL,
          registered_domain_digest TEXT NOT NULL, tld TEXT NOT NULL,
          has_query INTEGER NOT NULL, used_assumed_scheme INTEGER NOT NULL
        );
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        """
    )
    label_vault.executescript(
        """
        CREATE TABLE labels (
          record_id TEXT PRIMARY KEY, label INTEGER NOT NULL CHECK(label IN (0,1))
        );
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        """
    )


def _split_statistics(
    partitions_path: Path, feature_vault_path: Path, label_vault_path: Path
) -> dict[str, SplitStatistics]:
    statistics: dict[str, SplitStatistics] = {}
    with closing(sqlite3.connect(partitions_path)) as partitions:
        for split in (
            EmpiricalSplitName.TRAIN,
            EmpiricalSplitName.VALIDATION,
            EmpiricalSplitName.CALIBRATION,
        ):
            row = partitions.execute(
                """SELECT COUNT(*), SUM(label=1), SUM(label=0),
                          COUNT(DISTINCT group_id),
                          COUNT(DISTINCT registered_domain_digest)
                   FROM records WHERE split = ?""",
                (split.value,),
            ).fetchone()
            statistics[split.value] = SplitStatistics(*map(int, row))
    with (
        closing(sqlite3.connect(feature_vault_path)) as features,
        closing(sqlite3.connect(label_vault_path)) as labels,
    ):
        row = features.execute(
            """SELECT COUNT(*), COUNT(DISTINCT group_id),
                      COUNT(DISTINCT registered_domain_digest)
               FROM records"""
        ).fetchone()
        label_row = labels.execute(
            "SELECT SUM(label=1), SUM(label=0) FROM labels"
        ).fetchone()
        statistics[EmpiricalSplitName.FINAL_TEST.value] = SplitStatistics(
            rows=int(row[0]),
            phishing_verified=int(label_row[0]),
            legitimate_reference=int(label_row[1]),
            independent_groups=int(row[1]),
            registered_domains=int(row[2]),
        )
    return statistics


def load_supervised_rows(
    database_path: Path, split: EmpiricalSplitName
) -> list[tuple[Any, ...]]:
    if split is EmpiricalSplitName.FINAL_TEST:
        raise EmpiricalSplitError(
            "Final-test labels are sealed from supervised loaders"
        )
    with closing(sqlite3.connect(database_path)) as database:
        return list(
            database.execute(
                """SELECT record_id, group_id, label, features FROM records
                   WHERE split = ? ORDER BY record_id""",
                (split.value,),
            )
        )


def unseal_final_test(
    *,
    repository_root: Path,
    config_path: Path,
    authorize: bool,
) -> None:
    config = load_empirical_config(config_path)
    if not authorize:
        raise EmpiricalSplitError(
            "Final-test unsealing requires the explicit authorization flag"
        )
    approval_path = repository_path(repository_root, config.final_test.approval_record)
    registry_path = repository_path(repository_root, config.final_test.global_registry)
    if not approval_path.is_file():
        raise EmpiricalSplitError("Human-approved frozen final-test gate is absent")
    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    required = {
        "experiment_id",
        "config_digest",
        "split_digest",
        "frozen_gate_digest",
        "approved_by",
        "approved_at",
    }
    if (
        set(approval) != required
        or approval["experiment_id"] != config.experiment_id
        or approval["config_digest"] != config.digest
    ):
        raise EmpiricalSplitError("Final-test approval record is incompatible")
    if registry_path.exists():
        raise EmpiricalSplitError("Final test was already unsealed for this experiment")
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    registry_path.write_bytes(
        canonical_json_bytes(
            {
                "registry_version": "empirical-final-test-registry-1.0.0",
                "experiment_id": config.experiment_id,
                "config_digest": config.digest,
                "split_digest": approval["split_digest"],
                "frozen_gate_digest": approval["frozen_gate_digest"],
                "unsealed_at": datetime.now(UTC).isoformat(),
            }
        )
    )


def _configure_source(source: sqlite3.Connection) -> None:
    source.execute("PRAGMA temp_store=FILE")
    source.execute("PRAGMA trusted_schema=OFF")


def _read_summary(path: Path) -> LeakageSplitSummary:
    value = json.loads(path.read_text(encoding="ascii"))
    value["relation_findings"] = tuple(
        RelationFinding(**item) for item in value["relation_findings"]
    )
    value["split_statistics"] = {
        key: SplitStatistics(**item) for key, item in value["split_statistics"].items()
    }
    return LeakageSplitSummary(**value)


def main() -> None:  # pragma: no cover - thin CLI exercised by checkpoint commands
    parser = argparse.ArgumentParser(
        description="Create leakage-safe, sealed empirical URL partitions."
    )
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--config", type=Path, default=Path("ml/configs/empirical_phiusiil.toml")
    )
    args = parser.parse_args()
    root = args.repository_root.resolve(strict=True)
    config_path = args.config if args.config.is_absolute() else root / args.config
    summary = create_leakage_safe_splits(repository_root=root, config_path=config_path)
    print(
        "splits_complete "
        f"groups={summary.independent_groups} "
        f"split_digest={summary.split_digest} "
        "final_test_sealed=true"
    )


if __name__ == "__main__":  # pragma: no cover - module entrypoint
    main()
