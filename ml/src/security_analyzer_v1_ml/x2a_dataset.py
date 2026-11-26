"""Privacy-minimized row construction for the X2A cross-source dataset."""

from __future__ import annotations

import csv
import hashlib
import re
import sqlite3
import struct
from collections import Counter
from contextlib import closing
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Protocol
from urllib.parse import parse_qsl

from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.network_guard import block_destination_network
from security_analyzer_v1_ml.url_text_normalization import (
    URL_TEXT_NORMALIZATION_VERSION,
    URL_TEXT_PRIVACY_POLICY_VERSION,
    DomainRepresentation,
    SuffixMode,
    UrlTextBundle,
    UrlTextNormalizationError,
    transform_url_text,
)

X2A_DATASET_SCHEMA_VERSION = "cross-source-url-development-1.0.0"
X2A_LEAKAGE_POLICY_VERSION = "cross-source-url-leakage-1.0.0"
SOURCE_PHIUSIIL = "phiusiil-non-final"
SOURCE_PHRESHPHISH = "phreshphish-train"
_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_PLACEHOLDER = re.compile(r"<[A-Z0-9_]+>")
_RESIDUAL_EMAIL = re.compile(
    r"(?i)(?<![a-z0-9._%+-])[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}"
)
_RESIDUAL_PHONE = re.compile(
    r"(?<!\d)(?=[+0-9 .()\-]{8,24}(?!\d))(?=[+0-9 .()\-]*[ .()\-])"
    r"\+?\d(?:[ .()\-]*\d){7,14}(?!\d)"
)
_RESIDUAL_TOKEN = re.compile(
    r"(?i)(?:\beyJ[a-z0-9_-]{12,}(?:\.[a-z0-9_-]{8,}){1,2}\b|"
    r"\b(?:api|access|refresh|session|secret|token|key)[_-]?[a-z0-9._~-]{12,}\b)"
)


class X2ADatasetError(RuntimeError):
    """Fail-closed X2A dataset error with a row-value-free message."""


class DigestUpdater(Protocol):
    def update(self, value: bytes) -> None: ...


@dataclass(frozen=True, slots=True)
class AdaptedSourceRow:
    """Request-lifetime source adaptation; raw fields are never represented."""

    source: str
    source_key: str = field(repr=False)
    raw_url: str = field(repr=False)
    label: int
    source_sha256: str | None = field(default=None, repr=False)
    observed_date: date | None = None
    raw_target: str | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True)
class SafeProcessedRow:
    record_id: str
    source: str
    label: int
    exact_digest: str
    normalized_digest: str
    registered_domain_digest: str
    template_digest: str
    near_signature: int
    target_digest: str | None
    observed_month: str | None
    observed_date_ordinal: int | None
    tld: str
    features: bytes = field(repr=False)
    domain_preserving_suffix_text: str = field(repr=False)
    domain_preserving_suffix_shape: str = field(repr=False)
    domain_preserving_suffix_removed: str = field(repr=False)
    domain_masked_suffix_text: str = field(repr=False)
    domain_masked_suffix_shape: str = field(repr=False)
    domain_masked_suffix_removed: str = field(repr=False)


@dataclass(frozen=True, slots=True)
class SourceProcessingSummary:
    summary_version: str
    source: str
    rows_observed: int
    rows_accepted: int
    privacy_quarantined: int
    transformation_excluded: int
    source_class_counts: dict[str, int]
    accepted_class_counts: dict[str, int]
    quarantine_reasons: dict[str, int]
    exclusion_reasons: dict[str, int]
    missing_date_count: int
    target_null_count: int
    records_digest: str
    raw_urls_retained: bool
    destination_contact: bool


class X2ARowProcessor:
    """Apply one source-independent parsing, feature, and privacy pipeline."""

    def process(self, row: AdaptedSourceRow) -> SafeProcessedRow:
        if row.source not in {SOURCE_PHIUSIIL, SOURCE_PHRESHPHISH}:
            raise X2ADatasetError("Source adapter is not approved")
        if row.label not in {0, 1}:
            raise X2ADatasetError("Source adapter supplied an invalid label")
        try:
            raw_bytes = row.raw_url.encode("utf-8")
        except UnicodeEncodeError as error:
            raise UrlTextNormalizationError("URL text has invalid encoding") from error
        bundle = transform_url_text(row.raw_url)
        privacy_reasons = _post_transform_privacy_reasons(bundle)
        if privacy_reasons:
            raise X2ADatasetError("Privacy normalization left a prohibited value")
        exact_digest = hashlib.sha256(raw_bytes).hexdigest()
        normalized_digest = _digest_text(bundle.normalized.normalized_url)
        registered_domain = (
            bundle.normalized.registered_domain or bundle.normalized.hostname_ascii
        )
        representations = _representations(bundle)
        template_text = bundle.text(
            DomainRepresentation.REGISTERED_DOMAIN_MASKED,
            SuffixMode.LEXICAL_IDENTITY_REMOVED,
        )
        feature_values = bundle.lexical_vector.values
        features = struct.pack(f"<{len(feature_values)}d", *feature_values)
        target_digest = (
            _digest_text(f"target\0{row.raw_target.casefold().strip()}")
            if row.raw_target and row.raw_target.strip()
            else None
        )
        observed_month = (
            row.observed_date.strftime("%Y-%m") if row.observed_date else None
        )
        observed_ordinal = row.observed_date.toordinal() if row.observed_date else None
        return SafeProcessedRow(
            record_id=_digest_text(f"{row.source}\0{row.source_key}"),
            source=row.source,
            label=row.label,
            exact_digest=exact_digest,
            normalized_digest=normalized_digest,
            registered_domain_digest=_digest_text(registered_domain),
            template_digest=_digest_text(template_text),
            near_signature=_signed_64(_simhash64(template_text)),
            target_digest=target_digest,
            observed_month=observed_month,
            observed_date_ordinal=observed_ordinal,
            tld=_safe_tld(bundle.normalized.public_suffix),
            features=features,
            **representations,
        )


def initialize_x2a_database(database: sqlite3.Connection) -> None:
    """Create the private derived-row store; no raw field is present."""

    database.executescript(
        """
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=FULL;
        PRAGMA foreign_keys=ON;
        PRAGMA temp_store=FILE;
        PRAGMA secure_delete=ON;
        CREATE TABLE IF NOT EXISTS metadata (
          key TEXT PRIMARY KEY, value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS counters (
          source TEXT NOT NULL, key TEXT NOT NULL, value INTEGER NOT NULL,
          PRIMARY KEY(source, key)
        );
        CREATE TABLE IF NOT EXISTS records (
          id INTEGER PRIMARY KEY,
          record_id TEXT NOT NULL UNIQUE,
          source TEXT NOT NULL
            CHECK(source IN ('phiusiil-non-final','phreshphish-train')),
          label INTEGER NOT NULL CHECK(label IN (0,1)),
          exact_digest TEXT NOT NULL,
          normalized_digest TEXT NOT NULL,
          registered_domain_digest TEXT NOT NULL,
          template_digest TEXT NOT NULL,
          near_signature INTEGER NOT NULL,
          target_digest TEXT,
          observed_month TEXT,
          observed_date_ordinal INTEGER,
          tld TEXT NOT NULL,
          features BLOB NOT NULL,
          domain_preserving_suffix_text TEXT NOT NULL,
          domain_preserving_suffix_shape TEXT NOT NULL,
          domain_preserving_suffix_removed TEXT NOT NULL,
          domain_masked_suffix_text TEXT NOT NULL,
          domain_masked_suffix_shape TEXT NOT NULL,
          domain_masked_suffix_removed TEXT NOT NULL,
          partition_name TEXT,
          hard_component_id TEXT,
          quarantine_reason TEXT
        );
        CREATE TABLE IF NOT EXISTS quarantine (
          source TEXT NOT NULL,
          record_id TEXT NOT NULL,
          label INTEGER,
          reason_code TEXT NOT NULL,
          PRIMARY KEY(source, record_id, reason_code)
        );
        CREATE INDEX IF NOT EXISTS ix_x2a_exact ON records(exact_digest);
        CREATE INDEX IF NOT EXISTS ix_x2a_normalized ON records(normalized_digest);
        CREATE INDEX IF NOT EXISTS ix_x2a_domain ON records(registered_domain_digest);
        CREATE INDEX IF NOT EXISTS ix_x2a_template ON records(template_digest);
        CREATE INDEX IF NOT EXISTS ix_x2a_source_label ON records(source, label);
        CREATE INDEX IF NOT EXISTS ix_x2a_target ON records(target_digest);
        """
    )
    metadata = {
        "dataset_schema_version": X2A_DATASET_SCHEMA_VERSION,
        "feature_schema_version": "url-lexical-1.0.0",
        "url_text_normalization_version": URL_TEXT_NORMALIZATION_VERSION,
        "privacy_policy_version": URL_TEXT_PRIVACY_POLICY_VERSION,
        "leakage_policy_version": X2A_LEAKAGE_POLICY_VERSION,
        "raw_urls_retained": "false",
        "source_identity_is_classifier_feature": "false",
    }
    database.executemany(
        "INSERT OR REPLACE INTO metadata VALUES (?, ?)", metadata.items()
    )
    database.commit()


def insert_processed_row(
    database: sqlite3.Connection,
    row: SafeProcessedRow,
) -> None:
    database.execute(
        """INSERT INTO records (
          record_id, source, label, exact_digest, normalized_digest,
          registered_domain_digest, template_digest, near_signature,
          target_digest, observed_month, observed_date_ordinal, tld, features,
          domain_preserving_suffix_text, domain_preserving_suffix_shape,
          domain_preserving_suffix_removed, domain_masked_suffix_text,
          domain_masked_suffix_shape, domain_masked_suffix_removed
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            row.record_id,
            row.source,
            row.label,
            row.exact_digest,
            row.normalized_digest,
            row.registered_domain_digest,
            row.template_digest,
            row.near_signature,
            row.target_digest,
            row.observed_month,
            row.observed_date_ordinal,
            row.tld,
            row.features,
            row.domain_preserving_suffix_text,
            row.domain_preserving_suffix_shape,
            row.domain_preserving_suffix_removed,
            row.domain_masked_suffix_text,
            row.domain_masked_suffix_shape,
            row.domain_masked_suffix_removed,
        ),
    )


def process_phiusiil_non_final(
    *,
    csv_path: Path,
    partition_database_path: Path,
    output_database_path: Path,
    summary_path: Path,
    batch_rows: int = 1_000,
) -> SourceProcessingSummary:
    """Reprocess only mechanically selected NON-FINAL PhiUSIIL records."""

    if batch_rows < 1 or batch_rows > 10_000:
        raise X2ADatasetError("PhiUSIIL batch size is outside its bound")
    if not csv_path.is_file() or csv_path.is_symlink():
        raise X2ADatasetError("Approved PhiUSIIL CSV is unavailable")
    non_final_ids = _load_non_final_phi_ids(partition_database_path)
    processor = X2ARowProcessor()
    counters: Counter[str] = Counter()
    records_digest = hashlib.sha256()
    with closing(sqlite3.connect(output_database_path)) as database:
        initialize_x2a_database(database)
        existing = database.execute(
            "SELECT COUNT(*) FROM records WHERE source = ?", (SOURCE_PHIUSIIL,)
        ).fetchone()[0]
        if existing:
            raise X2ADatasetError("PhiUSIIL X2A output already exists")
        with (
            block_destination_network(),
            csv_path.open("r", encoding="utf-8-sig", newline="") as source,
        ):
            reader = csv.DictReader(source)
            if reader.fieldnames is None or not {"URL", "label"}.issubset(
                reader.fieldnames
            ):
                raise X2ADatasetError("PhiUSIIL CSV schema is incompatible")
            for row_number, raw in enumerate(reader, start=1):
                record_id = _digest_text(f"phiusiil\0{row_number}")
                if record_id not in non_final_ids:
                    continue
                counters["rows_observed"] += 1
                label = _phi_label(raw.get("label"))
                raw_url = raw.get("URL")
                if label is None or raw_url is None or not raw_url.strip():
                    reason = "invalid_source_row"
                    counters[f"excluded:{reason}"] += 1
                    _insert_quarantine(
                        database, SOURCE_PHIUSIIL, record_id, label, reason
                    )
                    continue
                counters[f"source_label:{label}"] += 1
                adapted = AdaptedSourceRow(
                    source=SOURCE_PHIUSIIL,
                    source_key=str(row_number),
                    raw_url=raw_url,
                    label=label,
                )
                _process_adapted_row(
                    database=database,
                    processor=processor,
                    row=adapted,
                    counters=counters,
                    records_digest=records_digest,
                )
                if counters["rows_observed"] % batch_rows == 0:
                    _write_counters(database, SOURCE_PHIUSIIL, counters)
                    database.commit()
        if counters["rows_observed"] != len(non_final_ids):
            raise X2ADatasetError("PhiUSIIL NON-FINAL selection count changed")
        _write_counters(database, SOURCE_PHIUSIIL, counters)
        database.commit()
        summary = _source_summary(
            source=SOURCE_PHIUSIIL,
            counters=counters,
            records_digest=records_digest.hexdigest(),
        )
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_bytes(canonical_json_bytes(asdict(summary)))
    return summary


def process_adapted_rows(
    *,
    database: sqlite3.Connection,
    rows: list[AdaptedSourceRow],
    counters: Counter[str],
    records_digest: DigestUpdater,
) -> None:
    """Process one bounded PhreshPhish batch through the shared pipeline."""

    if len(rows) > 10_000:
        raise X2ADatasetError("Adapted source batch exceeds its row bound")
    processor = X2ARowProcessor()
    with block_destination_network():
        for row in rows:
            counters["rows_observed"] += 1
            counters[f"source_label:{row.label}"] += 1
            if row.observed_date is None:
                counters["missing_date"] += 1
            if row.raw_target is None or not row.raw_target.strip():
                counters["target_null"] += 1
            _process_adapted_row(
                database=database,
                processor=processor,
                row=row,
                counters=counters,
                records_digest=records_digest,
            )


def source_summary(
    *, source: str, counters: Counter[str], records_digest: str
) -> SourceProcessingSummary:
    return _source_summary(
        source=source, counters=counters, records_digest=records_digest
    )


def write_source_counters(
    database: sqlite3.Connection, source: str, counters: Counter[str]
) -> None:
    _write_counters(database, source, counters)


def _process_adapted_row(
    *,
    database: sqlite3.Connection,
    processor: X2ARowProcessor,
    row: AdaptedSourceRow,
    counters: Counter[str],
    records_digest: DigestUpdater,
) -> None:
    safe_record_id = _digest_text(f"{row.source}\0{row.source_key}")
    try:
        processed = processor.process(row)
        insert_processed_row(database, processed)
    except UrlTextNormalizationError:
        reason = "application_transform_failure"
        counters[f"excluded:{reason}"] += 1
        _insert_quarantine(database, row.source, safe_record_id, row.label, reason)
        return
    except X2ADatasetError:
        reason = "post_transform_privacy_failure"
        counters[f"quarantine:{reason}"] += 1
        _insert_quarantine(database, row.source, safe_record_id, row.label, reason)
        return
    except sqlite3.IntegrityError:
        reason = "duplicate_safe_record"
        counters[f"excluded:{reason}"] += 1
        _insert_quarantine(database, row.source, safe_record_id, row.label, reason)
        return
    counters["rows_accepted"] += 1
    counters[f"accepted_label:{row.label}"] += 1
    records_digest.update(_record_digest_payload(processed))


def _load_non_final_phi_ids(path: Path) -> frozenset[str]:
    if not path.is_file() or path.is_symlink():
        raise X2ADatasetError("PhiUSIIL NON-FINAL partition database is unavailable")
    uri = f"file:{path.resolve().as_posix()}?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as database:
        tables = {
            str(row[0])
            for row in database.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        if tables != {"metadata", "quarantine", "records"}:
            raise X2ADatasetError("PhiUSIIL NON-FINAL database schema changed")
        rows = frozenset(
            str(row[0]) for row in database.execute("SELECT record_id FROM records")
        )
    if len(rows) != 192_109 or not all(_SHA256.fullmatch(value) for value in rows):
        raise X2ADatasetError("PhiUSIIL NON-FINAL selection changed")
    return rows


def _representations(bundle: UrlTextBundle) -> dict[str, str]:
    return {
        "domain_preserving_suffix_text": bundle.domain_preserving_suffix_text,
        "domain_preserving_suffix_shape": bundle.domain_preserving_suffix_shape,
        "domain_preserving_suffix_removed": bundle.domain_preserving_suffix_removed,
        "domain_masked_suffix_text": bundle.domain_masked_suffix_text,
        "domain_masked_suffix_shape": bundle.domain_masked_suffix_shape,
        "domain_masked_suffix_removed": bundle.domain_masked_suffix_removed,
    }


def _post_transform_privacy_reasons(bundle: UrlTextBundle) -> tuple[str, ...]:
    reasons: set[str] = set()
    for text in _representations(bundle).values():
        without_placeholders = _PLACEHOLDER.sub("", text)
        if _RESIDUAL_EMAIL.search(without_placeholders):
            reasons.add("residual_email")
        if _RESIDUAL_PHONE.search(without_placeholders):
            reasons.add("residual_phone")
        if _RESIDUAL_TOKEN.search(without_placeholders):
            reasons.add("residual_token")
        for _key, value in parse_qsl(bundle.normalized.query, keep_blank_values=True):
            if len(value) >= 4 and value.casefold() in text.casefold():
                reasons.add("residual_query_value")
        if bundle.normalized.fragment and (
            len(bundle.normalized.fragment) >= 4
            and bundle.normalized.fragment.casefold() in text.casefold()
        ):
            reasons.add("residual_fragment")
    return tuple(sorted(reasons))


def _record_digest_payload(row: SafeProcessedRow) -> bytes:
    safe = {
        "record_id": row.record_id,
        "source": row.source,
        "label": row.label,
        "exact_digest": row.exact_digest,
        "normalized_digest": row.normalized_digest,
        "registered_domain_digest": row.registered_domain_digest,
        "template_digest": row.template_digest,
        "near_signature": row.near_signature,
        "target_digest": row.target_digest,
        "observed_month": row.observed_month,
        "tld": row.tld,
        "features_sha256": hashlib.sha256(row.features).hexdigest(),
        "representations_sha256": {
            key: _digest_text(value)
            for key, value in _representations_from_row(row).items()
        },
    }
    return canonical_json_bytes(safe)


def _representations_from_row(row: SafeProcessedRow) -> dict[str, str]:
    return {
        "domain_preserving_suffix_text": row.domain_preserving_suffix_text,
        "domain_preserving_suffix_shape": row.domain_preserving_suffix_shape,
        "domain_preserving_suffix_removed": row.domain_preserving_suffix_removed,
        "domain_masked_suffix_text": row.domain_masked_suffix_text,
        "domain_masked_suffix_shape": row.domain_masked_suffix_shape,
        "domain_masked_suffix_removed": row.domain_masked_suffix_removed,
    }


def _source_summary(
    *, source: str, counters: Counter[str], records_digest: str
) -> SourceProcessingSummary:
    excluded = sum(
        value for key, value in counters.items() if key.startswith("excluded:")
    )
    quarantined = sum(
        value for key, value in counters.items() if key.startswith("quarantine:")
    )
    if counters["rows_observed"] != counters["rows_accepted"] + excluded + quarantined:
        raise X2ADatasetError("Source row accounting is inconsistent")
    labels = {"benign": 0, "phish": 1}
    return SourceProcessingSummary(
        summary_version="x2a-source-processing-summary-1.0.0",
        source=source,
        rows_observed=counters["rows_observed"],
        rows_accepted=counters["rows_accepted"],
        privacy_quarantined=quarantined,
        transformation_excluded=excluded,
        source_class_counts={
            name: counters[f"source_label:{value}"] for name, value in labels.items()
        },
        accepted_class_counts={
            name: counters[f"accepted_label:{value}"] for name, value in labels.items()
        },
        quarantine_reasons={
            key.removeprefix("quarantine:"): value
            for key, value in sorted(counters.items())
            if key.startswith("quarantine:")
        },
        exclusion_reasons={
            key.removeprefix("excluded:"): value
            for key, value in sorted(counters.items())
            if key.startswith("excluded:")
        },
        missing_date_count=counters["missing_date"],
        target_null_count=counters["target_null"],
        records_digest=records_digest,
        raw_urls_retained=False,
        destination_contact=False,
    )


def _write_counters(
    database: sqlite3.Connection, source: str, counters: Counter[str]
) -> None:
    database.executemany(
        "INSERT OR REPLACE INTO counters VALUES (?, ?, ?)",
        ((source, key, value) for key, value in sorted(counters.items())),
    )


def _insert_quarantine(
    database: sqlite3.Connection,
    source: str,
    record_id: str,
    label: int | None,
    reason: str,
) -> None:
    database.execute(
        "INSERT OR IGNORE INTO quarantine VALUES (?, ?, ?, ?)",
        (source, record_id, label, reason),
    )


def _phi_label(value: str | None) -> int | None:
    if value == "0":
        return 1
    if value == "1":
        return 0
    return None


def parse_observed_date(value: object) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def _safe_tld(value: str | None) -> str:
    if value is None:
        return "none"
    candidate = value.casefold()
    return candidate if re.fullmatch(r"[a-z0-9.-]{1,127}", candidate) else "other"


def _simhash64(value: str) -> int:
    tokens = re.findall(r"<[A-Z0-9_]+>|[a-z0-9]+|[^a-z0-9\s]", value.casefold())
    shingles = (
        tokens
        if len(tokens) < 3
        else [
            "\x1f".join(tokens[index : index + 3]) for index in range(len(tokens) - 2)
        ]
    )
    weights = [0] * 64
    for token in shingles:
        hashed = int.from_bytes(
            hashlib.blake2b(
                token.encode("utf-8"), digest_size=8, person=b"qg-x2a-v1"
            ).digest(),
            "big",
        )
        for bit in range(64):
            weights[bit] += 1 if hashed & (1 << bit) else -1
    return sum((1 << bit) for bit, weight in enumerate(weights) if weight >= 0)


def _digest_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _signed_64(value: int) -> int:
    return value if value < (1 << 63) else value - (1 << 64)
