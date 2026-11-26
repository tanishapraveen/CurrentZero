"""Governed PhreshPhish TRAIN acquisition and X2A dataset construction.

Only the pinned official TRAIN shards and the five approved projected columns
may be accessed. Raw URLs are processed in bounded batches and never written.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import sqlite3
import sys
import time
from collections import Counter
from collections.abc import Mapping
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from typing import Any, cast

import pyarrow as pa

SCRIPT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPT_ROOT / "backend" / "src"))
sys.path.insert(0, str(SCRIPT_ROOT / "ml" / "src"))
sys.path.insert(0, str(SCRIPT_ROOT / "scripts"))

import phreshphish_x0 as x0  # type: ignore[import-not-found]
from security_analyzer_v1.modeling.json_io import canonical_json_bytes
from security_analyzer_v1_ml.network_guard import (
    assert_network_guard_operates,
)
from security_analyzer_v1_ml.x2a_analysis import analyze_development_dataset
from security_analyzer_v1_ml.x2a_dataset import (
    SOURCE_PHRESHPHISH,
    AdaptedSourceRow,
    initialize_x2a_database,
    parse_observed_date,
    process_adapted_rows,
    process_phiusiil_non_final,
    source_summary,
    write_source_counters,
)
from security_analyzer_v1_ml.x2a_leakage import (
    build_leakage_graph_and_partitions,
)

PROTOCOL = Path("ml/configs/phreshphish_x2a_protocol.json")
MANIFEST = Path("ml/configs/phreshphish_manifest_v1_0_1.json")
X0_EVIDENCE = Path("ml/configs/phreshphish_x0_evidence.json")
X1_RESULTS = Path("ml/configs/phreshphish_x1_results.json")
X1_REGISTRY = Path("ml/data/processed/phreshphish-x1-consumption-registry.json")
OUTPUT_ROOT = Path("ml/data/processed/x2a-url-development-1.0.0")
OUTPUT_DATABASE = OUTPUT_ROOT / "development.sqlite3"
PHI_CSV = Path("ml/data/raw/phiusiil/PhiUSIIL_Phishing_URL_Dataset.csv")
PHI_PARTITIONS = Path(
    "ml/data/processed/phiusiil-lexical-1.0.0/supervised-partitions.sqlite3"
)
PROJECTED_COLUMNS = ("sha256", "url", "label", "date", "target")
EXCLUDED_COLUMNS = ("html", "lang", "lang_score")
EXPECTED_ARROW_SCHEMA = {
    "sha256": "large_string",
    "url": "large_string",
    "label": "large_string",
    "date": "date32[day]",
    "target": "large_string",
}


class X2ASafetyError(RuntimeError):
    """A row-value-free, fail-closed X2A safety error."""


def _load_json(path: Path, *, maximum_bytes: int = 2 * 1024 * 1024) -> dict[str, Any]:
    if not path.is_file() or path.is_symlink() or path.stat().st_size > maximum_bytes:
        raise X2ASafetyError("A required governed JSON record is unavailable")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise X2ASafetyError("A required governed JSON record is invalid") from error
    if not isinstance(value, dict):
        raise X2ASafetyError("A required governed JSON record has the wrong shape")
    return cast(dict[str, Any], value)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise X2ASafetyError(message)


def _train_records(
    manifest: Mapping[str, Any], evidence: Mapping[str, Any]
) -> tuple[list[Mapping[str, Any]], list[Mapping[str, Any]]]:
    files = manifest.get("files")
    inventory = evidence.get("inventory")
    if not isinstance(files, list):
        raise X2ASafetyError("Pinned manifest files are invalid")
    if not isinstance(inventory, Mapping):
        raise X2ASafetyError("X0 inventory is invalid")
    shards = inventory.get("shards")
    if not isinstance(shards, list):
        raise X2ASafetyError("X0 shard inventory is invalid")
    train_files = sorted(
        (
            cast(Mapping[str, Any], item)
            for item in files
            if isinstance(item, Mapping) and item.get("split") == "train"
        ),
        key=lambda item: str(item.get("path")),
    )
    train_inventory = sorted(
        (
            cast(Mapping[str, Any], item)
            for item in shards
            if isinstance(item, Mapping) and item.get("split") == "train"
        ),
        key=lambda item: str(item.get("path")),
    )
    return train_files, train_inventory


def validate_preaccess(root: Path) -> dict[str, int | str]:
    """Validate every frozen TRAIN and sealed/consumed state boundary."""

    protocol = _load_json(root / PROTOCOL)
    manifest = _load_json(root / MANIFEST, maximum_bytes=512 * 1024)
    evidence = _load_json(root / X0_EVIDENCE, maximum_bytes=512 * 1024)
    x1_results = _load_json(root / X1_RESULTS, maximum_bytes=2 * 1024 * 1024)
    registry = _load_json(root / X1_REGISTRY, maximum_bytes=8 * 1024)
    dataset = cast(Mapping[str, Any], protocol.get("dataset"))
    transport = cast(Mapping[str, Any], protocol.get("transport"))
    privacy = cast(Mapping[str, Any], protocol.get("privacy"))
    boundaries = cast(Mapping[str, Any], protocol.get("state_boundaries"))
    _require(
        protocol.get("protocol_schema_version") == "phreshphish-x2a-protocol-1.0.0",
        "X2A protocol version changed",
    )
    _require(
        dataset.get("revision") == x0.DATASET_REVISION
        and manifest.get("dataset_revision") == x0.DATASET_REVISION
        and evidence.get("dataset_revision") == x0.DATASET_REVISION,
        "Pinned PhreshPhish revision changed",
    )
    _require(dataset.get("split") == "official TRAIN only", "TRAIN scope changed")
    _require(
        dataset.get("manifest_files_digest") == manifest.get("files_digest"),
        "Pinned manifest files digest changed",
    )
    _require(
        evidence.get("pyarrow_version") == pa.__version__ == "25.0.0",
        "Pinned Parquet runtime changed",
    )
    _require(
        tuple(transport.get("projected_columns", ())) == PROJECTED_COLUMNS
        and tuple(transport.get("excluded_columns", ())) == EXCLUDED_COLUMNS,
        "Frozen projection changed",
    )
    _require(
        transport.get("expected_schema") == EXPECTED_ARROW_SCHEMA,
        "Frozen projected schema changed",
    )
    _require(
        privacy.get("policy_version") == "url-text-privacy-1.0.0"
        and privacy.get("normalization_contract") == "url-text-normalized-1.0.0",
        "Privacy contract changed",
    )
    _require(
        registry.get("state") == "CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS"
        and cast(Mapping[str, Any], x1_results.get("consumption", {})).get("state")
        == "CONSUMED_FOR_MODEL_DEVELOPMENT_DECISIONS",
        "PhreshPhish TEST consumption boundary changed",
    )
    _require(
        boundaries.get("phreshphish_test_consumed_and_excluded") is True
        and boundaries.get("phiusiil_original_final_test_sealed") is True
        and boundaries.get("phiusiil_https_control_final_test_sealed") is True,
        "Final/consumed source boundary changed",
    )
    files, inventory = _train_records(manifest, evidence)
    _require(len(files) == len(inventory) == 56, "TRAIN shard count changed")
    _require(
        [item.get("path") for item in files]
        == [item.get("path") for item in inventory],
        "TRAIN manifest and X0 inventory differ",
    )
    train_manifest_digest = x0.sha256_json(files)
    projection_records = [
        {
            "path": item["path"],
            "rows": item["rows"],
            "projected_column_bytes": item["projected_column_bytes"],
            "metadata_transfer_bytes": item["metadata_transfer_bytes"],
        }
        for item in inventory
    ]
    projection_digest = x0.sha256_json(projection_records)
    rows = sum(int(item["rows"]) for item in inventory)
    projected = sum(
        sum(
            int(value)
            for value in cast(
                Mapping[str, Any], item["projected_column_bytes"]
            ).values()
        )
        for item in inventory
    )
    metadata = sum(int(item["metadata_transfer_bytes"]) for item in inventory)
    _require(
        train_manifest_digest == dataset.get("train_manifest_digest"),
        "TRAIN manifest digest changed",
    )
    _require(
        projection_digest == transport.get("projection_digest"),
        "TRAIN projection digest changed",
    )
    _require(
        rows == dataset.get("train_rows") == 498_255
        and projected == transport.get("expected_projected_column_bytes") == 34_037_387
        and metadata == transport.get("expected_footer_and_trailer_bytes") == 112_549
        and projected + metadata
        == transport.get("expected_response_body_bytes")
        == 34_149_936,
        "TRAIN transfer budget changed",
    )
    return {
        "train_shards": len(files),
        "train_rows": rows,
        "projected_bytes": projected,
        "metadata_bytes": metadata,
        "response_body_bytes": projected + metadata,
        "train_manifest_digest": train_manifest_digest,
        "projection_digest": projection_digest,
        "protocol_digest": hashlib.sha256(canonical_json_bytes(protocol)).hexdigest(),
    }


def _batch_rows(
    batch: pa.RecordBatch, *, path: str, offset: int
) -> list[AdaptedSourceRow]:
    _require(tuple(batch.schema.names) == PROJECTED_COLUMNS, "Batch projection changed")
    columns = {
        name: batch.column(index).to_pylist()
        for index, name in enumerate(PROJECTED_COLUMNS)
    }
    output: list[AdaptedSourceRow] = []
    for index in range(batch.num_rows):
        source_sha256 = columns["sha256"][index]
        raw_url = columns["url"][index]
        raw_label = columns["label"][index]
        raw_target = columns["target"][index]
        _require(
            isinstance(source_sha256, str)
            and len(source_sha256) == 64
            and all(character in "0123456789abcdef" for character in source_sha256),
            "TRAIN source identifier is invalid",
        )
        _require(isinstance(raw_url, str), "TRAIN URL field is invalid")
        _require(raw_label in {"benign", "phish"}, "TRAIN label is invalid")
        _require(
            raw_target is None or isinstance(raw_target, str),
            "TRAIN target field is invalid",
        )
        output.append(
            AdaptedSourceRow(
                source=SOURCE_PHRESHPHISH,
                source_key=f"{path}:{offset + index}",
                raw_url=raw_url,
                label=1 if raw_label == "phish" else 0,
                source_sha256=source_sha256,
                observed_date=parse_observed_date(columns["date"][index]),
                raw_target=raw_target,
            )
        )
    return output


def acquire_phreshphish_train(root: Path) -> dict[str, Any]:
    """Acquire and immediately minimize the approved TRAIN projection."""

    expected = validate_preaccess(root)
    manifest = _load_json(root / MANIFEST, maximum_bytes=512 * 1024)
    evidence = _load_json(root / X0_EVIDENCE, maximum_bytes=512 * 1024)
    files, inventory = _train_records(manifest, evidence)
    inventory_by_path = {str(item["path"]): item for item in inventory}
    output_root = root / OUTPUT_ROOT
    output_root.mkdir(parents=True, exist_ok=True)
    database_path = root / OUTPUT_DATABASE
    counters: Counter[str] = Counter()
    records_digest = hashlib.sha256()
    runtime = root / "tmp" / "phreshphish-x2a-runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    hf_cache = Path.home() / ".cache" / "huggingface"
    cache_before = x0._directory_snapshot((runtime, hf_cache))
    total_transferred = 0
    total_metadata = 0
    total_projection = 0
    request_count = 0
    response_hosts: Counter[str] = Counter()
    shards: list[dict[str, Any]] = []
    started = time.perf_counter()
    peak_before = x0._windows_peak_working_set()
    assert_network_guard_operates()
    with closing(sqlite3.connect(database_path)) as database:
        initialize_x2a_database(database)
        existing = int(
            database.execute(
                "SELECT COUNT(*) FROM records WHERE source = ?",
                (SOURCE_PHRESHPHISH,),
            ).fetchone()[0]
        )
        _require(existing == 0, "PhreshPhish TRAIN output already exists")
        for file_record in files:
            path = str(file_record["path"])
            _require(path.startswith("data/train-"), "Non-TRAIN shard entered X2A")
            inventory_record = inventory_by_path[path]
            source, parquet = x0._open_parquet(file_record)
            metadata = parquet.metadata
            _require(metadata is not None, "Pinned TRAIN shard lacks metadata")
            columns = x0.parquet_column_intervals(metadata)
            _require(
                all(
                    name in columns for name in (*PROJECTED_COLUMNS, *EXCLUDED_COLUMNS)
                ),
                "Pinned TRAIN shard projection schema changed",
            )
            projected_intervals = tuple(
                interval for name in PROJECTED_COLUMNS for interval in columns[name]
            )
            expected_projection = sum(
                interval.length for interval in projected_intervals
            )
            expected_from_x0 = sum(
                int(value)
                for value in cast(
                    Mapping[str, Any], inventory_record["projected_column_bytes"]
                ).values()
            )
            _require(
                expected_projection == expected_from_x0,
                "TRAIN shard projection bytes changed",
            )
            metadata_bytes = source.transferred_bytes
            _require(
                metadata_bytes == int(inventory_record["metadata_transfer_bytes"]),
                "TRAIN shard footer transfer changed",
            )
            source.permit_projection(projected_intervals)
            row_offset = 0
            observed_schema: dict[str, str] | None = None
            for batch in parquet.iter_batches(
                batch_size=1_024,
                columns=list(PROJECTED_COLUMNS),
                use_threads=False,
            ):
                if observed_schema is None:
                    observed_schema = {
                        field.name: str(field.type) for field in batch.schema
                    }
                    _require(
                        observed_schema == EXPECTED_ARROW_SCHEMA,
                        "TRAIN projected Arrow schema changed",
                    )
                adapted = _batch_rows(batch, path=path, offset=row_offset)
                process_adapted_rows(
                    database=database,
                    rows=adapted,
                    counters=counters,
                    records_digest=records_digest,
                )
                row_offset += batch.num_rows
                del adapted, batch
            _require(
                row_offset == metadata.num_rows == int(inventory_record["rows"]),
                "TRAIN shard row count changed",
            )
            actual_shard = source.transferred_bytes
            actual_projection = actual_shard - metadata_bytes
            _require(
                actual_projection == expected_projection,
                "TRAIN shard projection transfer changed",
            )
            html_ranges = columns["html"]
            _require(
                not any(
                    x0.intervals_overlap(
                        x0.ByteInterval(item.start, item.end), html_interval
                    )
                    for item in source.transfers
                    for html_interval in html_ranges
                ),
                "HTML bytes were transferred",
            )
            _require(
                not any(
                    str(read["stage"]) == "projection"
                    and any(
                        x0.intervals_overlap(
                            x0.ByteInterval(int(read["start"]), int(read["end"])),
                            html_interval,
                        )
                        for html_interval in html_ranges
                    )
                    for read in source.client_reads
                ),
                "Projection client requested an HTML range",
            )
            for transfer in source.transfers:
                response_hosts[transfer.response_host] += 1
            total_transferred += actual_shard
            total_metadata += metadata_bytes
            total_projection += actual_projection
            request_count += len(source.transfers)
            shards.append(
                {
                    "path": path,
                    "rows": metadata.num_rows,
                    "projected_column_bytes": actual_projection,
                    "metadata_bytes": metadata_bytes,
                    "actual_response_body_bytes": actual_shard,
                    "request_count": len(source.transfers),
                    "html_bytes_transferred": 0,
                }
            )
            write_source_counters(database, SOURCE_PHRESHPHISH, counters)
            database.commit()
            del parquet, source
            gc.collect()
        summary = source_summary(
            source=SOURCE_PHRESHPHISH,
            counters=counters,
            records_digest=records_digest.hexdigest(),
        )
    cache_after = x0._directory_snapshot((runtime, hf_cache))
    _require(cache_after == cache_before, "Transport cache or temp state changed")
    _require(
        total_projection == expected["projected_bytes"]
        and total_metadata == expected["metadata_bytes"]
        and total_transferred == expected["response_body_bytes"],
        "Aggregate TRAIN transfer changed",
    )
    _require(
        counters["rows_observed"] == expected["train_rows"],
        "Aggregate TRAIN row count changed",
    )
    peak_after = x0._windows_peak_working_set()
    report = {
        "report_version": "phreshphish-x2a-train-acquisition-1.0.0",
        "protocol_digest": expected["protocol_digest"],
        "dataset_revision": x0.DATASET_REVISION,
        "split": "official TRAIN only",
        "projected_columns": list(PROJECTED_COLUMNS),
        "excluded_columns": list(EXCLUDED_COLUMNS),
        "train_shards": len(files),
        "actual_projected_column_bytes": total_projection,
        "actual_footer_and_trailer_bytes": total_metadata,
        "actual_response_body_bytes": total_transferred,
        "request_count": request_count,
        "response_hosts": dict(sorted(response_hosts.items())),
        "html_bytes_transferred": 0,
        "transport_cache_bytes_created": 0,
        "transport_cache_files_created": 0,
        "raw_urls_logged": False,
        "raw_urls_persisted": False,
        "elapsed_seconds": time.perf_counter() - started,
        "peak_working_set_before_bytes": peak_before,
        "peak_working_set_after_bytes": peak_after,
        "source_processing": asdict(summary),
        "shards_digest": x0.sha256_json(shards),
        "shards": shards,
    }
    (output_root / "phreshphish-train-acquisition.json").write_bytes(
        canonical_json_bytes(report)
    )
    return report


def build_partitions(root: Path) -> dict[str, Any]:
    database_path = root / OUTPUT_DATABASE
    if not database_path.is_file() or database_path.is_symlink():
        raise X2ASafetyError("X2A development database is unavailable")
    with closing(sqlite3.connect(database_path)) as database:
        report = build_leakage_graph_and_partitions(database)
    value = asdict(report)
    (root / OUTPUT_ROOT / "leakage-partitions.json").write_bytes(
        canonical_json_bytes(value)
    )
    return value


def process_phiusiil(root: Path) -> dict[str, Any]:
    output_root = root / OUTPUT_ROOT
    output_root.mkdir(parents=True, exist_ok=True)
    summary = process_phiusiil_non_final(
        csv_path=root / PHI_CSV,
        partition_database_path=root / PHI_PARTITIONS,
        output_database_path=root / OUTPUT_DATABASE,
        summary_path=output_root / "phiusiil-non-final-processing.json",
    )
    return asdict(summary)


def analyze_x2a(root: Path) -> dict[str, Any]:
    database_path = root / OUTPUT_DATABASE
    if not database_path.is_file() or database_path.is_symlink():
        raise X2ASafetyError("X2A development database is unavailable")
    with closing(sqlite3.connect(database_path)) as database:
        report = analyze_development_dataset(database)
    (root / OUTPUT_ROOT / "aggregate-analysis.json").write_bytes(
        canonical_json_bytes(report)
    )
    return report


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--validate-preaccess", action="store_true")
    actions.add_argument("--process-phiusiil", action="store_true")
    actions.add_argument("--acquire-phreshphish-train", action="store_true")
    actions.add_argument("--build-partitions", action="store_true")
    actions.add_argument("--analyze", action="store_true")
    parser.add_argument("--authorize-approved-train-acquisition", action="store_true")
    return parser


def main() -> None:  # pragma: no cover - thin governed CLI
    args = _parser().parse_args()
    root = args.repository_root.resolve(strict=True)
    if args.validate_preaccess:
        preaccess = validate_preaccess(root)
        print(
            "x2a_preaccess_valid "
            f"train_shards={preaccess['train_shards']} "
            f"train_rows={preaccess['train_rows']} "
            f"response_body_bytes={preaccess['response_body_bytes']}"
        )
        return
    if args.acquire_phreshphish_train:
        if not args.authorize_approved_train_acquisition:
            raise X2ASafetyError("Explicit approved TRAIN acquisition flag is required")
        acquisition = acquire_phreshphish_train(root)
        source = cast(Mapping[str, Any], acquisition["source_processing"])
        print(
            "x2a_train_acquisition_complete "
            f"observed={source['rows_observed']} accepted={source['rows_accepted']} "
            f"response_body_bytes={acquisition['actual_response_body_bytes']}"
        )
        return
    if args.process_phiusiil:
        phi_summary = process_phiusiil(root)
        print(
            "x2a_phiusiil_complete "
            f"observed={phi_summary['rows_observed']} "
            f"accepted={phi_summary['rows_accepted']}"
        )
        return
    if args.analyze:
        analysis = analyze_x2a(root)
        print(
            "x2a_analysis_complete "
            f"usable_rows={analysis['usable_partitioned_rows']} "
            f"selected_dimension={analysis['hashing']['selected_dimension_for_x2b']}"
        )
        return
    partitions = build_partitions(root)
    print(
        "x2a_partitions_complete "
        f"units={partitions['partition_unit_count']} "
        f"mixed_rows={partitions['mixed_label_rows_quarantined']}"
    )


if __name__ == "__main__":
    main()
