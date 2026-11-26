"""Bounded, privacy-filtered PhiUSIIL ingestion without retaining raw URLs."""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import struct
import zipfile
from collections import Counter
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol
from urllib.parse import parse_qsl, urlsplit

from security_analyzer_v1.analysis.url.features import FEATURE_SCHEMA_VERSION
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES
from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.data import extract_feature_vector
from security_analyzer_v1_ml.empirical_config import (
    EmpiricalExperimentConfig,
    load_empirical_config,
    repository_path,
)
from security_analyzer_v1_ml.network_guard import block_destination_network

_EMAIL = re.compile(r"(?i)(?<![a-z0-9._%+-])[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}")
_PHONE = re.compile(r"(?<!\d)(?:\+?\d[ .()\-]*){8,15}(?!\d)")
_PRIVATE_ID = re.compile(
    r"(?i)(?:\b\d{3}-\d{2}-\d{4}\b|\b(?:passport|ssn|national.?id|driver.?licen[cs]e)\b)"
)
_TOKEN_VALUE = re.compile(r"(?i)^(?=.{20,}$)(?:[a-z0-9_\-.~+/]+=*)$")
_VERIFY_VALUE = re.compile(r"^\d{4,8}$")
_SHAPE_TOKEN = re.compile(r"[a-z]+|\d+|%[0-9a-f]{2}|[^a-z0-9]", re.I)
_SENSITIVE_QUERY_KEYS = frozenset(
    {
        "access_token",
        "account",
        "api_key",
        "apikey",
        "auth",
        "authorization",
        "code",
        "credential",
        "email",
        "jwt",
        "key",
        "login",
        "otp",
        "password",
        "phone",
        "pin",
        "refresh_token",
        "secret",
        "session",
        "sessionid",
        "ssn",
        "token",
        "verification",
        "verify",
        "userid",
    }
)


class EmpiricalIngestionError(RuntimeError):
    """Safe failure for empirical archive or row processing."""


class _Digest(Protocol):
    def update(self, data: bytes) -> None: ...


@dataclass(frozen=True, slots=True)
class IngestionSummary:
    summary_version: str
    config_digest: str
    source_archive_sha256: str
    source_csv_sha256: str
    rows_observed: int
    rows_accepted: int
    rows_excluded: int
    rows_quarantined: int
    source_class_distribution: dict[str, int]
    accepted_class_distribution: dict[str, int]
    exclusion_reasons: dict[str, int]
    quarantine_reasons: dict[str, int]
    feature_schema_version: str
    feature_names: tuple[str, ...]
    raw_urls_retained: bool
    destination_network_contact: bool
    records_digest: str


def sha256_file(path: Path, *, chunk_bytes: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(chunk_bytes):
            digest.update(chunk)
    return digest.hexdigest()


def extract_approved_csv(
    *, archive_path: Path, csv_path: Path, config: EmpiricalExperimentConfig
) -> None:
    if (
        archive_path.is_symlink()
        or archive_path.stat().st_size > config.max_archive_bytes
    ):
        raise EmpiricalIngestionError("Dataset archive is unsafe or exceeds its limit")
    if csv_path.exists() or csv_path.is_symlink():
        raise EmpiricalIngestionError("CSV target must be a new regular path")
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    expected_name = Path(config.csv_path).name
    with zipfile.ZipFile(archive_path) as archive:
        matching = [
            item
            for item in archive.infolist()
            if Path(item.filename).name == expected_name
        ]
        if len(matching) != 1:
            raise EmpiricalIngestionError(
                "Archive does not contain exactly one approved CSV"
            )
        member = matching[0]
        if member.is_dir() or member.file_size > config.max_extracted_bytes:
            raise EmpiricalIngestionError("Approved CSV exceeds its extraction limit")
        if member.flag_bits & 0x1:
            raise EmpiricalIngestionError("Encrypted dataset archives are forbidden")
        temporary = csv_path.with_suffix(".partial")
        written = 0
        try:
            with archive.open(member) as source, temporary.open("xb") as target:
                while chunk := source.read(1024 * 1024):
                    written += len(chunk)
                    if written > config.max_extracted_bytes:
                        raise EmpiricalIngestionError(
                            "Extracted CSV exceeded its limit"
                        )
                    target.write(chunk)
            temporary.replace(csv_path)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise


def ingest_phiusiil(*, repository_root: Path, config_path: Path) -> IngestionSummary:
    config = load_empirical_config(config_path)
    archive_path = repository_path(repository_root, config.archive_path)
    csv_path = repository_path(repository_root, config.csv_path)
    work = repository_path(repository_root, config.work_directory)
    if not archive_path.is_file() or archive_path.is_symlink():
        raise EmpiricalIngestionError("Approved dataset archive is missing")
    if not csv_path.exists():
        extract_approved_csv(
            archive_path=archive_path, csv_path=csv_path, config=config
        )
    if csv_path.is_symlink() or not csv_path.is_file():
        raise EmpiricalIngestionError("Approved CSV must be a regular file")
    if csv_path.stat().st_size > config.max_extracted_bytes:
        raise EmpiricalIngestionError("Approved CSV exceeds its byte limit")

    work.mkdir(parents=True, exist_ok=True)
    database_path = work / "ingestion.sqlite3"
    summary_path = work / "ingestion-summary.json"
    archive_digest = sha256_file(archive_path)
    csv_digest = sha256_file(csv_path)
    with closing(sqlite3.connect(database_path)) as database:
        _configure_database(database)
        _initialize_database(database)
        prior_csv = _metadata(database, "source_csv_sha256")
        prior_config = _metadata(database, "config_digest")
        if prior_csv and (prior_csv != csv_digest or prior_config != config.digest):
            raise EmpiricalIngestionError(
                "Existing ingestion checkpoint is incompatible"
            )
        _set_metadata(database, "source_csv_sha256", csv_digest)
        _set_metadata(database, "source_archive_sha256", archive_digest)
        _set_metadata(database, "config_digest", config.digest)
        start_row = int(_metadata(database, "rows_observed") or "0")
        counters = _load_counters(database)
        records_digest = hashlib.sha256()
        for record_id, label, features in database.execute(
            "SELECT record_id, label, features FROM records ORDER BY row_number"
        ):
            records_digest.update(_record_digest_payload(record_id, label, features))
        with block_destination_network():
            _stream_rows(
                csv_path=csv_path,
                database=database,
                config=config,
                start_row=start_row,
                counters=counters,
                records_digest=records_digest,
            )
        summary = _build_summary(
            database=database,
            config=config,
            archive_digest=archive_digest,
            csv_digest=csv_digest,
            counters=counters,
            records_digest=records_digest.hexdigest(),
        )
        summary_path.write_bytes(canonical_json_bytes(asdict(summary)))
        _set_metadata(database, "stage", "ingestion_complete")
        database.commit()
    return summary


def _stream_rows(
    *,
    csv_path: Path,
    database: sqlite3.Connection,
    config: EmpiricalExperimentConfig,
    start_row: int,
    counters: Counter[str],
    records_digest: _Digest,
) -> None:
    digest = records_digest
    last_row = start_row
    with csv_path.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or not {"URL", "label"}.issubset(
            reader.fieldnames
        ):
            raise EmpiricalIngestionError("Dataset CSV lacks the approved columns")
        for row_number, row in enumerate(reader, start=1):
            if row_number <= start_row:
                continue
            last_row = row_number
            if row_number > config.max_rows:
                raise EmpiricalIngestionError(
                    "Dataset row count exceeds its configured bound"
                )
            counters["rows_observed"] += 1
            label = _label_value(row.get("label"))
            if label is None:
                counters["excluded:invalid_label"] += 1
                _checkpoint(database, counters, row_number, config)
                continue
            label_name = "phishing_verified" if label == 1 else "legitimate_reference"
            counters[f"source:{label_name}"] += 1
            raw_url = row.get("URL")
            if raw_url is None or not raw_url.strip():
                counters["excluded:missing_url"] += 1
                _checkpoint(database, counters, row_number, config)
                continue
            try:
                raw_bytes = raw_url.encode("utf-8")
            except UnicodeEncodeError:
                counters["excluded:invalid_encoding"] += 1
                _checkpoint(database, counters, row_number, config)
                continue
            if len(raw_bytes) > config.max_url_bytes:
                counters["excluded:url_too_large"] += 1
                _checkpoint(database, counters, row_number, config)
                continue
            reasons = _privacy_reasons(raw_url)
            if reasons:
                counters["rows_quarantined"] += 1
                for reason in reasons:
                    counters[f"quarantine:{reason}"] += 1
                _insert_quarantine(database, row_number, label_name, reasons, raw_bytes)
                _checkpoint(database, counters, row_number, config)
                continue
            try:
                normalized, vector = extract_feature_vector(raw_url)
                feature_blob = struct.pack(f"<{len(vector.values)}d", *vector.values)
                record_id = _digest_text(f"phiusiil\0{row_number}")
                exact_digest = hashlib.sha256(raw_bytes).hexdigest()
                registered_domain = (
                    normalized.registered_domain or normalized.hostname_ascii
                )
                path_template = _path_query_template(normalized.path, normalized.query)
                format_key = _source_format_key(raw_url, normalized.normalized_url)
                near_signature = _signed_64(_simhash64(normalized.normalized_url))
                database.execute(
                    """INSERT INTO records (
                       row_number, record_id, label, label_name, exact_digest,
                       normalized_digest, registered_domain_digest, tld,
                       path_template_digest, source_format_digest, near_signature,
                       template_specificity, features, has_query, used_assumed_scheme
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        row_number,
                        record_id,
                        label,
                        label_name,
                        exact_digest,
                        _digest_text(normalized.normalized_url),
                        _digest_text(registered_domain),
                        _safe_tld(registered_domain),
                        _digest_text(path_template),
                        _digest_text(format_key),
                        near_signature,
                        int(vector.values[8] + vector.values[9]),
                        feature_blob,
                        int(bool(normalized.query)),
                        int(normalized.used_assumed_scheme),
                    ),
                )
            except (ValueError, sqlite3.IntegrityError):
                counters["excluded:transformation_failure"] += 1
                _checkpoint(database, counters, row_number, config)
                continue
            counters["rows_accepted"] += 1
            counters[f"accepted:{label_name}"] += 1
            digest.update(_record_digest_payload(record_id, label, feature_blob))
            _checkpoint(database, counters, row_number, config)
        _checkpoint(database, counters, last_row, config, force=True)


def _privacy_reasons(raw_url: str) -> tuple[str, ...]:
    reasons: set[str] = set()
    if _EMAIL.search(raw_url):
        reasons.add("apparent_email_address")
    if _PHONE.search(raw_url):
        reasons.add("apparent_phone_number")
    if _PRIVATE_ID.search(raw_url):
        reasons.add("private_identifier")
    candidate = raw_url if "://" in raw_url else f"http://{raw_url}"
    try:
        parsed = urlsplit(candidate)
        if parsed.username is not None or parsed.password is not None:
            reasons.add("embedded_credentials")
        for key, value in parse_qsl(parsed.query, keep_blank_values=True):
            folded = key.casefold().replace("-", "_")
            if folded in _SENSITIVE_QUERY_KEYS:
                reasons.add("sensitive_query_parameter")
            if _TOKEN_VALUE.fullmatch(value) and any(
                character.isdigit() for character in value
            ):
                reasons.add("token_like_value")
            if _VERIFY_VALUE.fullmatch(value) and folded in {
                "code",
                "otp",
                "pin",
                "verification",
                "verify",
            }:
                reasons.add("verification_code")
    except ValueError:
        pass
    return tuple(sorted(reasons))


def _path_query_template(path: str, query: str) -> str:
    path_parts = []
    for token in _SHAPE_TOKEN.findall(path.casefold()):
        if token.isdigit():
            path_parts.append("{d}")
        elif token.isalpha() and len(token) > 20:
            path_parts.append("{long}")
        elif token.startswith("%"):
            path_parts.append("{pct}")
        else:
            path_parts.append(token)
    query_parts = []
    for key, value in parse_qsl(query, keep_blank_values=True):
        value_shape = "d" if value.isdigit() else "x" if value else "empty"
        query_parts.append(f"{key.casefold()}={value_shape}")
    return "".join(path_parts) + "?" + "&".join(sorted(query_parts))


def _source_format_key(raw: str, normalized: str) -> str:
    stripped = raw.strip()
    parsed = urlsplit(normalized)
    path_shapes = "/".join(_shape(part) for part in parsed.path.split("/"))
    query_shapes = "&".join(
        sorted(
            f"{_shape(key)}={_shape(value)}"
            for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        )
    )
    return "|".join(
        (
            str("://" in stripped),
            parsed.scheme,
            str(str(parsed.hostname or "").startswith("www.")),
            str(stripped.endswith("/")),
            str(any(character.isupper() for character in stripped)),
            str(len((parsed.hostname or "").split("."))),
            path_shapes,
            query_shapes,
        )
    )


def _shape(value: str) -> str:
    if not value:
        return "empty"
    categories = set(
        "d" if character.isdigit() else "a" if character.isalpha() else "s"
        for character in value
    )
    return "".join(sorted(categories)) + f":{min(len(value) // 8, 8)}"


def _simhash64(value: str) -> int:
    tokens = re.findall(r"[a-z0-9]+|[^a-z0-9\s]", value.casefold())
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
                token.encode("utf-8"), digest_size=8, person=b"qg-url-v1"
            ).digest(),
            "big",
        )
        for bit in range(64):
            weights[bit] += 1 if hashed & (1 << bit) else -1
    return sum((1 << bit) for bit, weight in enumerate(weights) if weight >= 0)


def _configure_database(database: sqlite3.Connection) -> None:
    database.execute("PRAGMA journal_mode=WAL")
    database.execute("PRAGMA synchronous=FULL")
    database.execute("PRAGMA foreign_keys=ON")
    database.execute("PRAGMA temp_store=FILE")


def _initialize_database(database: sqlite3.Connection) -> None:
    database.executescript(
        """
        CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS counters (
          key TEXT PRIMARY KEY, value INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS records (
          row_number INTEGER PRIMARY KEY, record_id TEXT UNIQUE NOT NULL,
          label INTEGER NOT NULL CHECK(label IN (0,1)), label_name TEXT NOT NULL,
          exact_digest TEXT NOT NULL, normalized_digest TEXT NOT NULL,
          registered_domain_digest TEXT NOT NULL, tld TEXT NOT NULL,
          path_template_digest TEXT NOT NULL, source_format_digest TEXT NOT NULL,
          near_signature INTEGER NOT NULL, template_specificity INTEGER NOT NULL,
          features BLOB NOT NULL,
          has_query INTEGER NOT NULL CHECK(has_query IN (0,1)),
          used_assumed_scheme INTEGER NOT NULL CHECK(used_assumed_scheme IN (0,1))
        );
        CREATE TABLE IF NOT EXISTS quarantine (
          row_number INTEGER PRIMARY KEY, safe_record_id TEXT NOT NULL,
          label_name TEXT NOT NULL, reason_codes TEXT NOT NULL, raw_sha256 TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS ix_records_exact ON records(exact_digest);
        CREATE INDEX IF NOT EXISTS ix_records_normalized ON records(normalized_digest);
        CREATE INDEX IF NOT EXISTS ix_records_domain
          ON records(registered_domain_digest);
        CREATE INDEX IF NOT EXISTS ix_records_template ON records(path_template_digest);
        CREATE INDEX IF NOT EXISTS ix_records_format ON records(source_format_digest);
        """
    )


def _insert_quarantine(
    database: sqlite3.Connection,
    row_number: int,
    label_name: str,
    reasons: tuple[str, ...],
    raw: bytes,
) -> None:
    database.execute(
        "INSERT OR REPLACE INTO quarantine VALUES (?, ?, ?, ?, ?)",
        (
            row_number,
            _digest_text(f"phiusiil\0{row_number}"),
            label_name,
            json.dumps(reasons, separators=(",", ":")),
            hashlib.sha256(raw).hexdigest(),
        ),
    )


def _checkpoint(
    database: sqlite3.Connection,
    counters: Counter[str],
    row_number: int,
    config: EmpiricalExperimentConfig,
    *,
    force: bool = False,
) -> None:
    if not force and row_number % config.sqlite_batch_rows:
        return
    for key, value in counters.items():
        database.execute("INSERT OR REPLACE INTO counters VALUES (?, ?)", (key, value))
    _set_metadata(database, "rows_observed", str(row_number))
    database.commit()


def _load_counters(database: sqlite3.Connection) -> Counter[str]:
    return Counter(
        {
            key: int(value)
            for key, value in database.execute("SELECT key, value FROM counters")
        }
    )


def _metadata(database: sqlite3.Connection, key: str) -> str | None:
    row = database.execute(
        "SELECT value FROM metadata WHERE key = ?", (key,)
    ).fetchone()
    return None if row is None else str(row[0])


def _set_metadata(database: sqlite3.Connection, key: str, value: str) -> None:
    database.execute("INSERT OR REPLACE INTO metadata VALUES (?, ?)", (key, value))


def _build_summary(
    *,
    database: sqlite3.Connection,
    config: EmpiricalExperimentConfig,
    archive_digest: str,
    csv_digest: str,
    counters: Counter[str],
    records_digest: str,
) -> IngestionSummary:
    observed = counters["rows_observed"]
    accepted = counters["rows_accepted"]
    quarantined = counters["rows_quarantined"]
    excluded = sum(
        value for key, value in counters.items() if key.startswith("excluded:")
    )
    if observed != accepted + quarantined + excluded:
        raise EmpiricalIngestionError("Ingestion accounting is inconsistent")
    if database.execute("SELECT COUNT(*) FROM records").fetchone()[0] != accepted:
        raise EmpiricalIngestionError("Accepted count differs from stored records")
    return IngestionSummary(
        summary_version="empirical-url-ingestion-summary-1.0.0",
        config_digest=config.digest,
        source_archive_sha256=archive_digest,
        source_csv_sha256=csv_digest,
        rows_observed=observed,
        rows_accepted=accepted,
        rows_excluded=excluded,
        rows_quarantined=quarantined,
        source_class_distribution={
            name: counters[f"source:{name}"]
            for name in ("phishing_verified", "legitimate_reference")
        },
        accepted_class_distribution={
            name: counters[f"accepted:{name}"]
            for name in ("phishing_verified", "legitimate_reference")
        },
        exclusion_reasons={
            key.removeprefix("excluded:"): value
            for key, value in sorted(counters.items())
            if key.startswith("excluded:")
        },
        quarantine_reasons={
            key.removeprefix("quarantine:"): value
            for key, value in sorted(counters.items())
            if key.startswith("quarantine:")
        },
        feature_schema_version=FEATURE_SCHEMA_VERSION,
        feature_names=URL_FEATURE_NAMES,
        raw_urls_retained=False,
        destination_network_contact=False,
        records_digest=records_digest,
    )


def _record_digest_payload(record_id: str, label: int, features: bytes) -> bytes:
    return record_id.encode("ascii") + bytes((label,)) + features


def _label_value(raw: str | None) -> int | None:
    if raw == "0":
        return 1
    if raw == "1":
        return 0
    return None


def _safe_tld(domain: str) -> str:
    candidate = domain.rsplit(".", 1)[-1].casefold()
    return candidate if re.fullmatch(r"[a-z0-9-]{1,63}", candidate) else "other"


def _digest_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _signed_64(value: int) -> int:
    return value if value < (1 << 63) else value - (1 << 64)


def main() -> None:  # pragma: no cover - thin CLI exercised by checkpoint commands
    parser = argparse.ArgumentParser(
        description=(
            "Ingest approved PhiUSIIL URL research data without destination contact."
        )
    )
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--config", type=Path, default=Path("ml/configs/empirical_phiusiil.toml")
    )
    args = parser.parse_args()
    root = args.repository_root.resolve(strict=True)
    config_path = args.config if args.config.is_absolute() else root / args.config
    summary = ingest_phiusiil(repository_root=root, config_path=config_path)
    print(
        "ingestion_complete "
        f"accepted={summary.rows_accepted} "
        f"quarantined={summary.rows_quarantined} "
        f"records_digest={summary.records_digest}"
    )


if __name__ == "__main__":  # pragma: no cover - module entrypoint
    main()
