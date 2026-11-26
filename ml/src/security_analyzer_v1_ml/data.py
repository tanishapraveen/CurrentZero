"""Governed, bounded ingestion using the application's feature implementation."""

import hashlib
import ipaddress
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from security_analyzer_v1.analysis.url.features import LexicalUrlFeatureExtractor
from security_analyzer_v1.analysis.url.normalization import (
    NormalizedUrl,
    PassiveUrlNormalizer,
)
from security_analyzer_v1.analysis.url.vector import (
    LexicalUrlFeatureVectorBuilder,
    UrlFeatureVector,
)
from security_analyzer_v1.modeling.json_io import strict_json_loads
from security_analyzer_v1.schemas import UrlAnalysisRequest

MAX_DATASET_BYTES = 5 * 1024 * 1024
MAX_DATASET_RECORDS = 100_000
MAX_RECORD_BYTES = 32_768
MAX_MANIFEST_BYTES = 128 * 1024

Identifier = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z0-9][a-z0-9._-]{0,127}$"),
]
NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class DatasetValidationError(ValueError):
    """Safe typed failure for dataset governance or content problems."""


class DatasetKind(StrEnum):
    SYNTHETIC = "synthetic"
    APPROVED_EXTERNAL = "approved_external"


class ResearchLabel(StrEnum):
    CONSTRUCTED_NEUTRAL = "constructed_neutral"
    CONSTRUCTED_PHISHING_LIKE = "constructed_phishing_like"

    @property
    def binary_value(self) -> int:
        return 1 if self is ResearchLabel.CONSTRUCTED_PHISHING_LIKE else 0


class DatasetManifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    manifest_version: Identifier
    dataset_version: Identifier
    dataset_name: NonBlank
    dataset_kind: DatasetKind
    owner: NonBlank
    publisher: NonBlank
    license: NonBlank
    permitted_use: list[NonBlank] = Field(min_length=1)
    redistribution: NonBlank
    collection_date: date
    label_definition: dict[ResearchLabel, NonBlank]
    known_bias: list[NonBlank] = Field(min_length=1)
    privacy_review: list[NonBlank] = Field(min_length=1)
    expected_record_count: int = Field(ge=1, le=MAX_DATASET_RECORDS)
    download_size_bytes: int = Field(ge=0)
    includes_raw_urls: bool
    includes_private_messages: bool
    includes_personal_data: bool
    local_storage_policy: NonBlank
    deletion_policy: NonBlank
    records_filename: Identifier
    records_sha256: Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]

    @model_validator(mode="after")
    def validate_synthetic_boundary(self) -> "DatasetManifest":
        if set(self.label_definition) != set(ResearchLabel):
            raise ValueError("Both research label definitions are required")
        if self.dataset_kind is DatasetKind.SYNTHETIC:
            if self.download_size_bytes != 0:
                raise ValueError("A local synthetic fixture must not claim a download")
            if self.includes_private_messages or self.includes_personal_data:
                raise ValueError("Synthetic fixtures must not include private data")
        return self


class DatasetRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    record_id: Identifier
    source_record_id: Identifier
    source_id: Identifier
    related_group_id: Identifier
    mutation_family_id: Identifier
    duplicate_identity: Identifier
    label: ResearchLabel
    url: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


@dataclass(frozen=True, slots=True)
class IngestedRecord:
    record_id: str
    source_record_id: str
    source_id: str
    related_group_id: str
    mutation_family_id: str
    duplicate_identity: str
    label: ResearchLabel
    normalized_digest: str
    domain_identity: str
    vector: UrlFeatureVector


@dataclass(frozen=True, slots=True)
class IngestedDataset:
    manifest: DatasetManifest
    records: tuple[IngestedRecord, ...]
    records_digest: str


def load_dataset(manifest_path: Path, *, approved_root: Path) -> IngestedDataset:
    root = _approved_root(approved_root)
    manifest_file = _approved_file(manifest_path, root=root)
    manifest = _load_manifest(manifest_file)
    records_file = _approved_file(
        manifest_file.parent / manifest.records_filename,
        root=root,
    )
    records_bytes = _bounded_read(records_file, max_bytes=MAX_DATASET_BYTES)
    digest = hashlib.sha256(records_bytes).hexdigest()
    if digest != manifest.records_sha256:
        raise DatasetValidationError("Dataset record digest does not match manifest")

    records = _parse_records(records_bytes, manifest=manifest)
    return IngestedDataset(
        manifest=manifest,
        records=records,
        records_digest=digest,
    )


def extract_feature_vector(url: str) -> tuple[NormalizedUrl, UrlFeatureVector]:
    validated = UrlAnalysisRequest(url=url)
    normalized = PassiveUrlNormalizer().normalize(validated.url)
    features = LexicalUrlFeatureExtractor().extract(normalized)
    return normalized, LexicalUrlFeatureVectorBuilder().build(features)


def _load_manifest(path: Path) -> DatasetManifest:
    raw = _bounded_read(path, max_bytes=MAX_MANIFEST_BYTES)
    try:
        value = strict_json_loads(raw.decode("utf-8"))
        return DatasetManifest.model_validate(value)
    except (UnicodeDecodeError, ValueError) as error:
        raise DatasetValidationError("Dataset manifest is invalid") from error


def _parse_records(
    raw: bytes,
    *,
    manifest: DatasetManifest,
) -> tuple[IngestedRecord, ...]:
    parsed: list[IngestedRecord] = []
    record_ids: set[str] = set()
    source_record_ids: set[str] = set()
    exact_urls: set[str] = set()
    normalized_urls: set[str] = set()

    for line_number, line in enumerate(raw.splitlines(), start=1):
        if not line.strip():
            continue
        if len(line) > MAX_RECORD_BYTES:
            raise DatasetValidationError(f"Dataset row {line_number} is too large")
        if len(parsed) >= MAX_DATASET_RECORDS:
            raise DatasetValidationError("Dataset record limit exceeded")
        try:
            value = strict_json_loads(line.decode("utf-8"))
            record = DatasetRecord.model_validate(value)
            normalized, vector = extract_feature_vector(record.url)
        except (UnicodeDecodeError, ValueError) as error:
            raise DatasetValidationError(
                f"Dataset row {line_number} is invalid"
            ) from error
        if manifest.dataset_kind is DatasetKind.SYNTHETIC:
            _require_reserved_destination(normalized)
        _require_unique(record.record_id, record_ids, "record_id")
        _require_unique(record.source_record_id, source_record_ids, "source_record_id")
        _require_unique(record.url, exact_urls, "exact URL")
        _require_unique(normalized.normalized_url, normalized_urls, "normalized URL")
        parsed.append(
            IngestedRecord(
                record_id=record.record_id,
                source_record_id=record.source_record_id,
                source_id=record.source_id,
                related_group_id=record.related_group_id,
                mutation_family_id=record.mutation_family_id,
                duplicate_identity=record.duplicate_identity,
                label=record.label,
                normalized_digest=hashlib.sha256(
                    normalized.normalized_url.encode("utf-8")
                ).hexdigest(),
                domain_identity=(
                    normalized.registered_domain or normalized.hostname_ascii
                ),
                vector=vector,
            )
        )
    if len(parsed) != manifest.expected_record_count:
        raise DatasetValidationError("Dataset record count does not match manifest")
    return tuple(parsed)


def _require_reserved_destination(normalized: NormalizedUrl) -> None:
    hostname = normalized.hostname_ascii
    if normalized.is_ip_address:
        address = ipaddress.ip_address(hostname.strip("[]"))
        documentation_networks = (
            ipaddress.ip_network("192.0.2.0/24"),
            ipaddress.ip_network("198.51.100.0/24"),
            ipaddress.ip_network("203.0.113.0/24"),
            ipaddress.ip_network("2001:db8::/32"),
        )
        if any(address in network for network in documentation_networks):
            return
    reserved_names = (".test", ".invalid", ".example")
    example_domains = ("example.com", "example.net", "example.org")
    if hostname.endswith(reserved_names) or any(
        hostname == domain or hostname.endswith(f".{domain}")
        for domain in example_domains
    ):
        return
    raise DatasetValidationError("Synthetic fixture destination is not reserved")


def _require_unique(value: str, seen: set[str], label: str) -> None:
    if value in seen:
        raise DatasetValidationError(f"Duplicate {label} detected")
    seen.add(value)


def _approved_root(path: Path) -> Path:
    resolved = path.resolve(strict=True)
    if resolved.is_symlink() or not resolved.is_dir():
        raise DatasetValidationError("Approved dataset root must be a real directory")
    return resolved


def _approved_file(path: Path, *, root: Path) -> Path:
    if path.is_symlink():
        raise DatasetValidationError("Dataset symlinks are forbidden")
    resolved = path.resolve(strict=True)
    try:
        resolved.relative_to(root)
    except ValueError as error:
        raise DatasetValidationError("Dataset path leaves the approved root") from error
    if not resolved.is_file():
        raise DatasetValidationError("Dataset path must identify a file")
    return resolved


def _bounded_read(path: Path, *, max_bytes: int) -> bytes:
    size = path.stat().st_size
    if size > max_bytes:
        raise DatasetValidationError("Dataset input exceeds its byte limit")
    return path.read_bytes()
