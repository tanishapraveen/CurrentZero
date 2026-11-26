"""Research-only source-shortcut remediation corpus preparation."""

import argparse
import hashlib
import json
import math
import sqlite3
import struct
from collections import Counter
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.empirical_config import (
    EmpiricalExperimentConfig,
    load_empirical_config,
    repository_path,
)
from security_analyzer_v1_ml.network_guard import block_destination_network

HTTPS_CONTROL_RULE_VERSION = "observed-https-only-control-1.0.0"
SCHEME_CONTROLLED_RESEARCH_VIEW = "url-lexical-1.0.0-scheme-controlled-research-view"
SCHEME_CONTROLLED_FEATURES = ("scheme_is_https", "used_assumed_scheme")


class EmpiricalRemediationError(RuntimeError):
    """Raised when a remediation experiment cannot preserve its research gate."""


@dataclass(frozen=True, slots=True)
class HttpsControlCorpusSummary:
    summary_version: str
    experiment_id: str
    config_digest: str
    base_experiment_id: str
    base_config_digest: str
    base_records_digest: str
    records_digest: str
    restriction_rule: str
    feature_schema_version: str
    research_feature_view: str
    removed_from_research_view: tuple[str, ...]
    privacy_policy_preserved: bool
    privacy_quarantined_before_restriction: int
    transformation_failures_before_restriction: int
    rows_considered_after_privacy: int
    rows_retained: int
    rows_excluded_non_https: int
    rows_excluded_assumed_scheme: int
    retained_class_distribution: dict[str, int]
    excluded_class_distribution: dict[str, int]
    raw_urls_retained: bool
    destination_network_contact: bool


def prepare_https_control_corpus(
    *,
    repository_root: Path,
    base_config_path: Path,
    control_config_path: Path,
) -> HttpsControlCorpusSummary:
    """Derive a rawless HTTPS-only corpus from the privacy-screened store."""

    base = load_empirical_config(base_config_path)
    control = load_empirical_config(control_config_path)
    _validate_control_config(base, control)
    base_work = repository_path(repository_root, base.work_directory)
    control_work = repository_path(repository_root, control.work_directory)
    source_path = base_work / "ingestion.sqlite3"
    source_summary_path = base_work / "ingestion-summary.json"
    if not source_path.is_file() or not source_summary_path.is_file():
        raise EmpiricalRemediationError("Completed base ingestion is required")
    if source_path.is_symlink() or source_summary_path.is_symlink():
        raise EmpiricalRemediationError("Base ingestion inputs must not be symlinks")
    source_summary = _load_json_object(source_summary_path)
    if source_summary.get("config_digest") != base.digest:
        raise EmpiricalRemediationError("Base ingestion configuration is incompatible")
    if source_summary.get("raw_urls_retained") is not False:
        raise EmpiricalRemediationError("Base ingestion raw-data boundary is invalid")

    control_work.mkdir(parents=True, exist_ok=True)
    database_path = control_work / "ingestion.sqlite3"
    summary_path = control_work / "ingestion-summary.json"
    if summary_path.is_file():
        if not database_path.is_file():
            raise EmpiricalRemediationError("HTTPS control summary lacks its database")
        stored_summary = _load_json_object(summary_path)
        stored_summary["removed_from_research_view"] = tuple(
            stored_summary["removed_from_research_view"]
        )
        summary = HttpsControlCorpusSummary(**stored_summary)
        if (
            summary.config_digest != control.digest
            or summary.base_config_digest != base.digest
            or summary.base_records_digest != source_summary.get("records_digest")
            or summary.restriction_rule != HTTPS_CONTROL_RULE_VERSION
        ):
            raise EmpiricalRemediationError("Existing HTTPS control is incompatible")
        return summary
    if database_path.exists() or database_path.is_symlink():
        raise EmpiricalRemediationError(
            "HTTPS control database exists without a completed summary"
        )

    temporary = database_path.with_suffix(".partial")
    if temporary.exists() or temporary.is_symlink():
        raise EmpiricalRemediationError("HTTPS control partial target already exists")
    try:
        with block_destination_network():
            summary = _copy_https_records(
                source_path=source_path,
                target_path=temporary,
                base=base,
                control=control,
                source_summary=source_summary,
            )
        temporary.replace(database_path)
        summary_path.write_bytes(canonical_json_bytes(asdict(summary)))
        return summary
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def _validate_control_config(
    base: EmpiricalExperimentConfig, control: EmpiricalExperimentConfig
) -> None:
    if base.experiment_id == control.experiment_id:
        raise EmpiricalRemediationError("Control experiment requires a new identity")
    if base.seed == control.seed:
        raise EmpiricalRemediationError(
            "Control experiment requires an independent seed"
        )
    if (
        base.work_directory == control.work_directory
        or base.run_directory == control.run_directory
    ):
        raise EmpiricalRemediationError("Control outputs must be isolated")
    if (
        base.final_test.approval_record == control.final_test.approval_record
        or base.final_test.global_registry == control.final_test.global_registry
    ):
        raise EmpiricalRemediationError(
            "Control final-test authorization must be isolated"
        )
    shared_fields = (
        "source_metadata",
        "archive_path",
        "csv_path",
        "feature_schema_version",
        "privacy",
        "leakage",
        "split",
        "candidates",
        "calibration",
        "selection",
        "max_rows",
        "max_url_bytes",
        "max_archive_bytes",
        "max_extracted_bytes",
    )
    if any(getattr(base, field) != getattr(control, field) for field in shared_fields):
        raise EmpiricalRemediationError(
            "Control experiment changed a protected research setting"
        )


def _copy_https_records(
    *,
    source_path: Path,
    target_path: Path,
    base: EmpiricalExperimentConfig,
    control: EmpiricalExperimentConfig,
    source_summary: dict[str, Any],
) -> HttpsControlCorpusSummary:
    scheme_index = URL_FEATURE_NAMES.index("scheme_is_https")
    feature_bytes = len(URL_FEATURE_NAMES) * 8
    retained = Counter[int]()
    excluded = Counter[int]()
    excluded_assumed = 0
    digest = hashlib.sha256()
    with (
        closing(sqlite3.connect(source_path)) as source,
        closing(sqlite3.connect(target_path)) as target,
    ):
        source.execute("PRAGMA query_only=ON")
        source.execute("PRAGMA trusted_schema=OFF")
        source.backup(target)
        target.execute("PRAGMA foreign_keys=ON")
        target.execute("PRAGMA trusted_schema=OFF")
        columns = {str(row[1]) for row in target.execute("PRAGMA table_info(records)")}
        required = {
            "row_number",
            "record_id",
            "label",
            "features",
            "used_assumed_scheme",
        }
        if not required.issubset(columns):
            raise EmpiricalRemediationError("Base ingestion schema is incompatible")
        pending_delete: list[int] = []
        for row_number, record_id, label, features, used_assumed in target.execute(
            """SELECT row_number, record_id, label, features, used_assumed_scheme
               FROM records ORDER BY row_number"""
        ):
            blob = bytes(features)
            if len(blob) != feature_bytes:
                raise EmpiricalRemediationError("Stored feature vector is malformed")
            scheme_value = struct.unpack_from("<d", blob, scheme_index * 8)[0]
            assumed = int(used_assumed)
            if not math.isfinite(scheme_value) or scheme_value not in (0.0, 1.0):
                raise EmpiricalRemediationError("Stored scheme feature is invalid")
            label_value = int(label)
            if label_value not in (0, 1):
                raise EmpiricalRemediationError("Stored label is invalid")
            if scheme_value == 1.0 and assumed == 0:
                retained[label_value] += 1
                digest.update(
                    str(record_id).encode("ascii") + bytes((label_value,)) + blob
                )
            else:
                excluded[label_value] += 1
                excluded_assumed += int(assumed != 0)
                pending_delete.append(int(row_number))
                if len(pending_delete) >= control.sqlite_batch_rows:
                    _delete_rows(target, pending_delete)
                    pending_delete.clear()
        _delete_rows(target, pending_delete)
        rows_retained = sum(retained.values())
        if rows_retained < 2 or set(retained) != {0, 1}:
            raise EmpiricalRemediationError(
                "HTTPS control must retain both source-label classes"
            )
        stored_rows = int(target.execute("SELECT COUNT(*) FROM records").fetchone()[0])
        if stored_rows != rows_retained:
            raise EmpiricalRemediationError("HTTPS control row accounting failed")
        target.execute("DELETE FROM counters")
        target.executemany(
            "INSERT INTO counters VALUES (?, ?)",
            (
                ("rows_accepted", rows_retained),
                ("accepted:legitimate_reference", retained[0]),
                ("accepted:phishing_verified", retained[1]),
                ("excluded:non_https_control", sum(excluded.values())),
                ("excluded:assumed_scheme_control", excluded_assumed),
            ),
        )
        target.executemany(
            "INSERT OR REPLACE INTO metadata VALUES (?, ?)",
            (
                ("config_digest", control.digest),
                ("base_config_digest", base.digest),
                ("base_records_digest", str(source_summary["records_digest"])),
                ("records_digest", digest.hexdigest()),
                ("restriction_rule", HTTPS_CONTROL_RULE_VERSION),
                ("stage", "https_control_complete"),
            ),
        )
        target.commit()
        target.execute("VACUUM")

    return HttpsControlCorpusSummary(
        summary_version="empirical-url-https-control-summary-1.0.0",
        experiment_id=control.experiment_id,
        config_digest=control.digest,
        base_experiment_id=base.experiment_id,
        base_config_digest=base.digest,
        base_records_digest=str(source_summary["records_digest"]),
        records_digest=digest.hexdigest(),
        restriction_rule=HTTPS_CONTROL_RULE_VERSION,
        feature_schema_version=control.feature_schema_version,
        research_feature_view=SCHEME_CONTROLLED_RESEARCH_VIEW,
        removed_from_research_view=SCHEME_CONTROLLED_FEATURES,
        privacy_policy_preserved=True,
        privacy_quarantined_before_restriction=int(source_summary["rows_quarantined"]),
        transformation_failures_before_restriction=int(
            source_summary.get("exclusion_reasons", {}).get("transformation_failure", 0)
        ),
        rows_considered_after_privacy=int(source_summary["rows_accepted"]),
        rows_retained=sum(retained.values()),
        rows_excluded_non_https=sum(excluded.values()),
        rows_excluded_assumed_scheme=excluded_assumed,
        retained_class_distribution=_named_counts(retained),
        excluded_class_distribution=_named_counts(excluded),
        raw_urls_retained=False,
        destination_network_contact=False,
    )


def _delete_rows(database: sqlite3.Connection, rows: list[int]) -> None:
    if not rows:
        return
    database.executemany(
        "DELETE FROM records WHERE row_number = ?",
        ((row,) for row in rows),
    )


def _named_counts(counts: Counter[int]) -> dict[str, int]:
    return {
        "legitimate_reference": counts[0],
        "phishing_verified": counts[1],
    }


def _load_json_object(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="ascii"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise EmpiricalRemediationError("Research summary is invalid") from error
    if not isinstance(value, dict):
        raise EmpiricalRemediationError("Research summary must be an object")
    return value


def main() -> None:  # pragma: no cover - thin CLI exercised by checkpoint commands
    parser = argparse.ArgumentParser(
        description="Prepare the privacy-preserving PhiUSIIL HTTPS-only control."
    )
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--base-config",
        type=Path,
        default=Path("ml/configs/empirical_phiusiil.toml"),
    )
    parser.add_argument(
        "--control-config",
        type=Path,
        default=Path("ml/configs/empirical_phiusiil_https_control.toml"),
    )
    args = parser.parse_args()
    root = args.repository_root.resolve(strict=True)
    base_config = (
        args.base_config if args.base_config.is_absolute() else root / args.base_config
    )
    control_config = (
        args.control_config
        if args.control_config.is_absolute()
        else root / args.control_config
    )
    summary = prepare_https_control_corpus(
        repository_root=root,
        base_config_path=base_config,
        control_config_path=control_config,
    )
    print(json.dumps(asdict(summary), indent=2, sort_keys=True))


if __name__ == "__main__":  # pragma: no cover
    main()
