"""Pinned, HTML-free PhreshPhish X0 metadata and transport evidence.

This research-only tool may contact the immutable Hugging Face dataset revision
declared below. It never contacts URLs contained in the dataset, never writes
row values, and fails if a remote range response would return a complete shard.
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import http.client
import io
import json
import os
import re
import struct
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, BinaryIO, TypedDict, cast

import pyarrow as pa
import pyarrow.parquet as pq

DATASET_NAME = "phreshphish/phreshphish"
DATASET_RELEASE = "v1.0.1"
DATASET_REVISION = "eabec4b7a66324b79cc8a0ad856d1731dc26fe1a"
MANIFEST_SCHEMA_VERSION = "phreshphish-pinned-manifest-1.0.0"
EVIDENCE_SCHEMA_VERSION = "phreshphish-x0-evidence-1.0.0"
PROJECTED_COLUMNS = ("sha256", "url", "label", "date", "target")
EXCLUDED_COLUMNS = ("html", "lang", "lang_score")
_DATA_FILE = re.compile(r"^data/(train|test)-(\d{3})\.parquet$")
_BENCHMARK_FILE = re.compile(r"^benchmark/(benchmark-\d{3})/(\d+)\.txt$")
_BENCHMARK_SUPPORT_FILE = re.compile(r"^benchmark/benign\.txt$")
_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_APPROVED_REDIRECT_SUFFIXES = (
    ".huggingface.co",
    ".xethub.hf.co",
)
_APPROVED_REDIRECT_HOSTS = frozenset({"us.aws.cdn.hf.co"})


class X0SafetyError(RuntimeError):
    """Fail-closed X0 error whose message never includes dataset row values."""


@dataclass(frozen=True, slots=True)
class ByteInterval:
    start: int
    end: int

    @property
    def length(self) -> int:
        return self.end - self.start + 1


@dataclass(frozen=True, slots=True)
class TransferRecord:
    purpose: str
    start: int
    end: int
    status: int
    bytes_received: int
    response_host: str


def canonical_json_bytes(value: object) -> bytes:
    """Serialize safe evidence deterministically."""

    return (
        json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        + "\n"
    ).encode("utf-8")


def sha256_json(value: object) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def _approved_transport_url(url: str) -> bool:
    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or "").casefold()
    return parsed.scheme == "https" and (
        host == "huggingface.co"
        or host in _APPROVED_REDIRECT_HOSTS
        or any(host.endswith(suffix) for suffix in _APPROVED_REDIRECT_SUFFIXES)
    )


class _PinnedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(  # type: ignore[override]
        self,
        req: urllib.request.Request,
        fp: BinaryIO,
        code: int,
        msg: str,
        headers: http.client.HTTPMessage,
        newurl: str,
    ) -> urllib.request.Request | None:
        if not _approved_transport_url(newurl):
            raise X0SafetyError("Remote storage redirected outside the allowlist")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _pinned_resolve_url(path: str) -> str:
    if not (_DATA_FILE.fullmatch(path) and ".." not in path):
        raise X0SafetyError("Only a declared data shard may be ranged")
    encoded = urllib.parse.quote(path, safe="/")
    return (
        "https://huggingface.co/datasets/"
        f"{DATASET_NAME}/resolve/{DATASET_REVISION}/{encoded}"
    )


class PinnedSparseRangeFile(io.RawIOBase):
    """Seekable sparse view that fetches only explicitly allowed byte ranges."""

    def __init__(self, *, path: str, size: int, timeout_seconds: float = 30.0):
        super().__init__()
        if size < 12:
            raise X0SafetyError("Parquet shard size is invalid")
        self.path = path
        self.size = size
        self.timeout_seconds = timeout_seconds
        self.position = 0
        self.stage = "metadata"
        self.transfers: list[TransferRecord] = []
        self.client_reads: list[dict[str, int | str]] = []
        self._opener = urllib.request.build_opener(_PinnedRedirectHandler())
        trailer = self._fetch(size - 8, size - 1, purpose="footer-trailer")
        if trailer[4:] != b"PAR1":
            raise X0SafetyError("Pinned shard lacks the Parquet footer marker")
        footer_length = struct.unpack("<I", trailer[:4])[0]
        footer_start = size - footer_length - 8
        if footer_start < 4 or footer_length > 16 * 1024 * 1024:
            raise X0SafetyError("Pinned shard Parquet footer is outside its bound")
        self.footer = ByteInterval(footer_start, size - 1)
        self.allowed = merge_intervals((ByteInterval(0, 3), self.footer))

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.position

    def seek(self, offset: int, whence: int = os.SEEK_SET) -> int:
        if whence == os.SEEK_SET:
            target = offset
        elif whence == os.SEEK_CUR:
            target = self.position + offset
        elif whence == os.SEEK_END:
            target = self.size + offset
        else:
            raise X0SafetyError("Unsupported sparse-reader seek mode")
        if target < 0 or target > self.size:
            raise X0SafetyError("Sparse-reader seek is outside the shard")
        self.position = target
        return target

    def read(self, size: int = -1) -> bytes:
        if size is None or size < 0:
            size = self.size - self.position
        if size == 0 or self.position == self.size:
            return b""
        size = min(size, self.size - self.position)
        if size > 16 * 1024 * 1024:
            raise X0SafetyError("Client requested an unbounded shard read")
        start = self.position
        end = start + size - 1
        self.client_reads.append(
            {"stage": self.stage, "start": start, "end": end, "bytes": size}
        )
        result = bytearray(size)
        for permitted in intersections(ByteInterval(start, end), self.allowed):
            payload = self._fetch(
                permitted.start,
                permitted.end,
                purpose=self.stage,
            )
            relative = permitted.start - start
            result[relative : relative + len(payload)] = payload
        self.position += size
        return bytes(result)

    def permit_projection(self, intervals: Iterable[ByteInterval]) -> None:
        self.allowed = merge_intervals(
            (ByteInterval(0, 3), self.footer, *tuple(intervals))
        )
        self.stage = "projection"

    @property
    def transferred_bytes(self) -> int:
        return sum(item.bytes_received for item in self.transfers)

    def _fetch(self, start: int, end: int, *, purpose: str) -> bytes:
        if start < 0 or end < start or end >= self.size:
            raise X0SafetyError("Remote byte range is outside the pinned shard")
        request = urllib.request.Request(
            _pinned_resolve_url(self.path),
            headers={
                "Accept-Encoding": "identity",
                "Range": f"bytes={start}-{end}",
                "User-Agent": "QuishGuard-PhreshPhish-X0/1.0",
            },
            method="GET",
        )
        try:
            with self._opener.open(request, timeout=self.timeout_seconds) as response:
                status = int(response.status)
                if status != 206:
                    raise X0SafetyError(
                        "Range server did not honor bounded partial transfer"
                    )
                expected_range = f"bytes {start}-{end}/{self.size}"
                if response.headers.get("Content-Range") != expected_range:
                    raise X0SafetyError("Range server returned unexpected boundaries")
                payload = response.read(end - start + 2)
                if len(payload) != end - start + 1:
                    raise X0SafetyError(
                        "Range server returned an unexpected byte count"
                    )
                final_url = response.geturl()
                if not _approved_transport_url(final_url):
                    raise X0SafetyError("Range response host is outside the allowlist")
                host = urllib.parse.urlsplit(final_url).hostname or "unknown"
        except (OSError, urllib.error.URLError) as error:
            if isinstance(error, X0SafetyError):
                raise
            raise X0SafetyError("Pinned range request failed safely") from error
        self.transfers.append(
            TransferRecord(purpose, start, end, status, len(payload), host)
        )
        return cast(bytes, payload)


def merge_intervals(intervals: Iterable[ByteInterval]) -> tuple[ByteInterval, ...]:
    ordered = sorted(intervals, key=lambda item: (item.start, item.end))
    merged: list[ByteInterval] = []
    for item in ordered:
        if item.start < 0 or item.end < item.start:
            raise X0SafetyError("Invalid Parquet byte interval")
        if not merged or item.start > merged[-1].end + 1:
            merged.append(item)
        else:
            merged[-1] = ByteInterval(merged[-1].start, max(merged[-1].end, item.end))
    return tuple(merged)


def intersections(
    requested: ByteInterval, allowed: Iterable[ByteInterval]
) -> tuple[ByteInterval, ...]:
    return tuple(
        ByteInterval(max(requested.start, item.start), min(requested.end, item.end))
        for item in allowed
        if max(requested.start, item.start) <= min(requested.end, item.end)
    )


def intervals_overlap(left: ByteInterval, right: ByteInterval) -> bool:
    return max(left.start, right.start) <= min(left.end, right.end)


def parquet_column_intervals(
    metadata: pq.FileMetaData,
) -> dict[str, tuple[ByteInterval, ...]]:
    by_column: dict[str, list[ByteInterval]] = {}
    for row_group_index in range(metadata.num_row_groups):
        row_group = metadata.row_group(row_group_index)
        for column_index in range(row_group.num_columns):
            column = row_group.column(column_index)
            page_offsets = [
                value
                for value in (
                    column.dictionary_page_offset,
                    column.data_page_offset,
                )
                if isinstance(value, int) and value >= 0
            ]
            offsets = page_offsets or (
                [column.file_offset]
                if isinstance(column.file_offset, int) and column.file_offset >= 0
                else []
            )
            if not offsets or column.total_compressed_size <= 0:
                raise X0SafetyError("Parquet column lacks bounded byte metadata")
            start = min(offsets)
            interval = ByteInterval(start, start + column.total_compressed_size - 1)
            by_column.setdefault(column.path_in_schema, []).append(interval)
    return {name: tuple(items) for name, items in by_column.items()}


def _manifest_file(entry: Mapping[str, Any]) -> dict[str, Any] | None:
    path = entry.get("path")
    if not isinstance(path, str):
        raise X0SafetyError("Manifest entry path is invalid")
    data_match = _DATA_FILE.fullmatch(path)
    benchmark_match = _BENCHMARK_FILE.fullmatch(path)
    benchmark_support_match = _BENCHMARK_SUPPORT_FILE.fullmatch(path)
    if data_match:
        category = "data"
        split = data_match.group(1)
        shard_index = int(data_match.group(2))
    elif benchmark_match:
        category = "benchmark"
        split = benchmark_match.group(1)
        shard_index = int(benchmark_match.group(2))
    elif benchmark_support_match:
        category = "benchmark_support"
        split = "benchmark-support"
        shard_index = None
    else:
        return None
    size = entry.get("size")
    oid = entry.get("oid")
    if not isinstance(size, int) or size < 0 or not isinstance(oid, str):
        raise X0SafetyError("Manifest file metadata is invalid")
    lfs = entry.get("lfs")
    lfs_oid = lfs.get("oid") if isinstance(lfs, Mapping) else None
    xet_hash = entry.get("xetHash")
    if lfs_oid is not None and (
        not isinstance(lfs_oid, str) or not _SHA256.fullmatch(lfs_oid)
    ):
        raise X0SafetyError("Manifest LFS digest is invalid")
    if xet_hash is not None and (
        not isinstance(xet_hash, str) or not _SHA256.fullmatch(xet_hash)
    ):
        raise X0SafetyError("Manifest Xet digest is invalid")
    backend = "xet" if xet_hash else "lfs" if lfs_oid else "git"
    return {
        "path": path,
        "category": category,
        "split": split,
        "shard_index": shard_index,
        "repository_object_identifier": oid,
        "size_bytes": size,
        "storage_backend": backend,
        "lfs_sha256": lfs_oid,
        "xet_hash": xet_hash,
    }


def _repository_metadata_file(entry: Mapping[str, Any]) -> dict[str, Any]:
    path = entry.get("path")
    size = entry.get("size")
    oid = entry.get("oid")
    if (
        not isinstance(path, str)
        or not path
        or ".." in path
        or not isinstance(size, int)
        or size < 0
        or not isinstance(oid, str)
    ):
        raise X0SafetyError("Repository metadata file is invalid")
    lfs = entry.get("lfs")
    lfs_oid = lfs.get("oid") if isinstance(lfs, Mapping) else None
    xet_hash = entry.get("xetHash")
    backend = "xet" if xet_hash else "lfs" if lfs_oid else "git"
    return {
        "path": path,
        "repository_object_identifier": oid,
        "size_bytes": size,
        "storage_backend": backend,
        "lfs_sha256": lfs_oid,
        "xet_hash": xet_hash,
    }


def build_manifest(
    entries: Sequence[Mapping[str, Any]], *, retrieved_at: str
) -> dict[str, Any]:
    files = sorted(
        (item for entry in entries if (item := _manifest_file(entry)) is not None),
        key=lambda item: cast(str, item["path"]),
    )
    if len(files) != 1053:
        raise X0SafetyError("Pinned manifest file count differs from approval")
    payload_paths = {cast(str, item["path"]) for item in files}
    repository_metadata_files = sorted(
        (
            _repository_metadata_file(entry)
            for entry in entries
            if entry.get("type") == "file" and entry.get("path") not in payload_paths
        ),
        key=lambda item: cast(str, item["path"]),
    )
    if len(repository_metadata_files) != 3:
        raise X0SafetyError("Pinned repository metadata file count changed")
    totals = {
        "train_bytes": sum(
            cast(int, item["size_bytes"]) for item in files if item["split"] == "train"
        ),
        "test_bytes": sum(
            cast(int, item["size_bytes"]) for item in files if item["split"] == "test"
        ),
        "benchmark_bytes": sum(
            cast(int, item["size_bytes"])
            for item in files
            if cast(str, item["category"]).startswith("benchmark")
        ),
    }
    totals["dataset_payload_bytes"] = sum(totals.values())
    totals["repository_metadata_bytes"] = sum(
        cast(int, item["size_bytes"]) for item in repository_metadata_files
    )
    totals["repository_all_files_bytes"] = (
        totals["dataset_payload_bytes"] + totals["repository_metadata_bytes"]
    )
    counts = {
        "train_shards": sum(item["split"] == "train" for item in files),
        "test_shards": sum(item["split"] == "test" for item in files),
        "benchmark_shards": sum(item["category"] == "benchmark" for item in files),
        "benchmark_support_files": sum(
            item["category"] == "benchmark_support" for item in files
        ),
        "benchmark_files_total": sum(
            cast(str, item["category"]).startswith("benchmark") for item in files
        ),
        "total_payload_files": len(files),
        "repository_metadata_files": len(repository_metadata_files),
        "repository_files_total": len(files) + len(repository_metadata_files),
    }
    return {
        "manifest_schema_version": MANIFEST_SCHEMA_VERSION,
        "dataset_name": DATASET_NAME,
        "dataset_release": DATASET_RELEASE,
        "dataset_revision": DATASET_REVISION,
        "retrieved_at": retrieved_at,
        "license_declaration": "CC BY 4.0",
        "intended_use_statement": "anti-phishing research only",
        "counts": counts,
        "totals": totals,
        "files_digest": sha256_json(files),
        "repository_metadata_files_digest": sha256_json(repository_metadata_files),
        "files": files,
        "repository_metadata_files": repository_metadata_files,
    }


def _parse_next_link(value: str | None) -> str | None:
    if not value:
        return None
    for segment in value.split(","):
        match = re.fullmatch(r'\s*<([^>]+)>;\s*rel="([^"]+)"\s*', segment)
        if match and match.group(2) == "next":
            url = match.group(1)
            prefix = (
                "https://huggingface.co/api/datasets/"
                f"{DATASET_NAME}/tree/{DATASET_REVISION}"
            )
            if not url.startswith(prefix):
                raise X0SafetyError("Manifest pagination left the pinned revision")
            return url
    return None


def fetch_manifest_entries() -> list[Mapping[str, Any]]:
    prefix = (
        f"https://huggingface.co/api/datasets/{DATASET_NAME}/tree/{DATASET_REVISION}"
    )
    next_url: str | None = f"{prefix}?recursive=true&expand=true&limit=100"
    entries: list[Mapping[str, Any]] = []
    while next_url is not None:
        request = urllib.request.Request(
            next_url,
            headers={"Accept": "application/json", "User-Agent": "QuishGuard-X0/1.0"},
        )
        try:
            # Exact HTTPS host/path/revision and every next link are validated above.
            with urllib.request.urlopen(  # nosec B310
                request, timeout=30
            ) as response:
                if response.status != 200:
                    raise X0SafetyError("Pinned manifest request failed")
                payload = response.read(2 * 1024 * 1024 + 1)
                if len(payload) > 2 * 1024 * 1024:
                    raise X0SafetyError("Pinned manifest page exceeded its bound")
                page = json.loads(payload)
                if not isinstance(page, list):
                    raise X0SafetyError("Pinned manifest page is invalid")
                entries.extend(cast(list[Mapping[str, Any]], page))
                next_url = _parse_next_link(response.headers.get("Link"))
        except (OSError, ValueError, urllib.error.URLError) as error:
            if isinstance(error, X0SafetyError):
                raise
            raise X0SafetyError("Pinned manifest request failed safely") from error
        if len(entries) > 2000:
            raise X0SafetyError("Pinned manifest exceeded its entry bound")
    return entries


def _open_parquet(
    file_record: Mapping[str, Any],
) -> tuple[PinnedSparseRangeFile, pq.ParquetFile]:
    path = cast(str, file_record["path"])
    size = cast(int, file_record["size_bytes"])
    source = PinnedSparseRangeFile(path=path, size=size)
    parquet = pq.ParquetFile(pa.PythonFile(source, mode="r"), pre_buffer=False)
    expected = {
        "sha256",
        "url",
        "label",
        "target",
        "date",
        "lang",
        "lang_score",
        "html",
    }
    if set(parquet.schema.names) != expected:
        raise X0SafetyError("Pinned shard schema differs from the approved fields")
    return source, parquet


def inventory_data_shards(manifest: Mapping[str, Any]) -> dict[str, Any]:
    split_rows: Counter[str] = Counter()
    split_labels: dict[str, Counter[str]] = {
        "train": Counter(),
        "test": Counter(),
    }
    projected_bytes: Counter[str] = Counter()
    date_nulls: Counter[str] = Counter()
    target_nulls: Counter[str] = Counter()
    sha256_nulls: Counter[str] = Counter()
    date_minimums: dict[str, list[str]] = {"train": [], "test": []}
    date_maximums: dict[str, list[str]] = {"train": [], "test": []}
    metadata_transfer_bytes = 0
    label_transfer_bytes = 0
    shards: list[dict[str, Any]] = []
    for file_record in cast(list[Mapping[str, Any]], manifest["files"]):
        split = cast(str, file_record["split"])
        if split not in split_labels:
            continue
        source, parquet = _open_parquet(file_record)
        metadata = parquet.metadata
        if metadata is None:
            raise X0SafetyError("Pinned shard lacks Parquet metadata")
        columns = parquet_column_intervals(metadata)
        if any(name not in columns for name in (*PROJECTED_COLUMNS, *EXCLUDED_COLUMNS)):
            raise X0SafetyError("Pinned shard lacks an approved projection column")
        split_rows[split] += metadata.num_rows
        for row_group_index in range(metadata.num_row_groups):
            row_group = metadata.row_group(row_group_index)
            for column_index in range(row_group.num_columns):
                column = row_group.column(column_index)
                if column.path_in_schema not in {"date", "target", "sha256"}:
                    continue
                statistics = column.statistics
                if statistics is None or statistics.null_count is None:
                    raise X0SafetyError("Required footer statistics are unavailable")
                if column.path_in_schema == "date":
                    date_nulls[split] += statistics.null_count
                    if statistics.has_min_max:
                        date_minimums[split].append(str(statistics.min))
                        date_maximums[split].append(str(statistics.max))
                elif column.path_in_schema == "target":
                    target_nulls[split] += statistics.null_count
                else:
                    sha256_nulls[split] += statistics.null_count
        column_bytes = {
            name: sum(interval.length for interval in columns[name])
            for name in PROJECTED_COLUMNS
        }
        projected_bytes[split] += sum(column_bytes.values())
        before_labels = source.transferred_bytes
        source.permit_projection(columns["label"])
        label_table = parquet.read(columns=["label"], use_threads=False)
        labels = Counter(
            cast(list[str | None], label_table.column("label").to_pylist())
        )
        if None in labels:
            raise X0SafetyError("Pinned shard contains an unlabelled row")
        if not set(labels).issubset({"benign", "phish"}):
            raise X0SafetyError("Pinned shard contains an unexpected label")
        split_labels[split].update(cast(Counter[str], labels))
        after_labels = source.transferred_bytes
        footer_bytes = sum(
            record.bytes_received
            for record in source.transfers
            if record.purpose in {"footer-trailer", "metadata"}
        )
        metadata_transfer_bytes += footer_bytes
        label_transfer_bytes += after_labels - before_labels
        html_ranges = columns["html"]
        html_transferred = any(
            intervals_overlap(ByteInterval(record.start, record.end), html_range)
            for record in source.transfers
            for html_range in html_ranges
        )
        if html_transferred:
            raise X0SafetyError("HTML column bytes were transferred during inventory")
        shards.append(
            {
                "path": file_record["path"],
                "split": split,
                "rows": metadata.num_rows,
                "labels": dict(sorted(labels.items())),
                "projected_column_bytes": column_bytes,
                "metadata_transfer_bytes": footer_bytes,
                "label_transfer_bytes": after_labels - before_labels,
                "html_transferred": False,
            }
        )
        del label_table, parquet, source
        gc.collect()
    total_rows = sum(split_rows.values())
    return {
        "aggregate_method": "pinned Parquet footers plus label-column pages only",
        "rows": {**dict(split_rows), "total": total_rows},
        "labels": {
            split: dict(sorted(counts.items()))
            for split, counts in split_labels.items()
        },
        "projected_column_bytes": {
            **dict(projected_bytes),
            "total": sum(projected_bytes.values()),
        },
        "footer_field_metadata": {
            split: {
                "date_null_count": date_nulls[split],
                "date_min": min(date_minimums[split]),
                "date_max": max(date_maximums[split]),
                "target_null_count": target_nulls[split],
                "sha256_null_count": sha256_nulls[split],
            }
            for split in ("train", "test")
        },
        "metadata_transfer_bytes": metadata_transfer_bytes,
        "label_transfer_bytes": label_transfer_bytes,
        "html_transferred": False,
        "shards_digest": sha256_json(shards),
        "shards": shards,
    }


class DirectorySnapshot(TypedDict):
    file_count: int
    total_bytes: int
    inventory_digest: str


def _directory_snapshot(paths: Iterable[Path]) -> DirectorySnapshot:
    files: list[tuple[str, int]] = []
    for root in paths:
        if not root.exists():
            continue
        for candidate in sorted(root.rglob("*")):
            if candidate.is_file() and not candidate.is_symlink():
                files.append((str(candidate.resolve()), candidate.stat().st_size))
    return {
        "file_count": len(files),
        "total_bytes": sum(size for _, size in files),
        "inventory_digest": sha256_json(files),
    }


def _windows_peak_working_set() -> int | None:
    if os.name != "nt":
        return None
    import ctypes
    from ctypes import wintypes

    class ProcessMemoryCounters(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    counters = ProcessMemoryCounters()
    counters.cb = ctypes.sizeof(counters)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    psapi.GetProcessMemoryInfo.argtypes = (
        wintypes.HANDLE,
        ctypes.POINTER(ProcessMemoryCounters),
        wintypes.DWORD,
    )
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    ok = psapi.GetProcessMemoryInfo(
        kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb
    )
    if not ok:
        raise X0SafetyError("Peak-memory measurement failed")
    return int(counters.PeakWorkingSetSize)


def run_projection_probe(
    manifest: Mapping[str, Any], *, audited_paths: Sequence[Path]
) -> dict[str, Any]:
    train_files = [
        item
        for item in cast(list[Mapping[str, Any]], manifest["files"])
        if item["split"] == "train"
    ]
    selected_file = min(train_files, key=lambda item: cast(int, item["size_bytes"]))
    before = _directory_snapshot(audited_paths)
    started = time.perf_counter()
    peak_before = _windows_peak_working_set()
    source, parquet = _open_parquet(selected_file)
    metadata = parquet.metadata
    if metadata is None or metadata.num_row_groups < 1:
        raise X0SafetyError("Probe shard has no Parquet row groups")
    columns = parquet_column_intervals(metadata)
    projected_intervals = tuple(
        interval for name in PROJECTED_COLUMNS for interval in columns[name]
    )
    html_intervals = columns["html"]
    metadata_bytes = source.transferred_bytes
    source.permit_projection(projected_intervals)
    small = parquet.read_row_group(0, columns=["sha256", "label"], use_threads=False)
    small_rows = small.num_rows
    del small
    full = parquet.read_row_group(0, columns=list(PROJECTED_COLUMNS), use_threads=False)
    if tuple(full.column_names) != PROJECTED_COLUMNS:
        raise X0SafetyError("Probe returned an unexpected projection")
    identifier_digest = hashlib.sha256()
    for value in cast(list[str | None], full.column("sha256").to_pylist()):
        if value is None or not _SHA256.fullmatch(value):
            raise X0SafetyError("Probe encountered an invalid source identifier")
        identifier_digest.update(value.encode("ascii"))
        identifier_digest.update(b"\n")
    probe_rows = full.num_rows
    del full, parquet
    gc.collect()
    elapsed = time.perf_counter() - started
    peak_after = _windows_peak_working_set()
    after = _directory_snapshot(audited_paths)
    transferred_ranges = [
        ByteInterval(item.start, item.end) for item in source.transfers
    ]
    html_transferred = any(
        intervals_overlap(requested, html_range)
        for requested in transferred_ranges
        for html_range in html_intervals
    )
    if html_transferred:
        raise X0SafetyError("HTML column bytes were transferred during the probe")
    projection_client_html_overlaps = sum(
        cast(str, read["stage"]) == "projection"
        and any(
            intervals_overlap(
                ByteInterval(cast(int, read["start"]), cast(int, read["end"])),
                html_range,
            )
            for html_range in html_intervals
        )
        for read in source.client_reads
    )
    if projection_client_html_overlaps:
        raise X0SafetyError("Projection client requested an HTML column byte range")
    full_size = cast(int, selected_file["size_bytes"])
    transferred = source.transferred_bytes
    if transferred >= full_size:
        raise X0SafetyError("Projection probe transferred a complete shard")
    report = {
        "shard_path": selected_file["path"],
        "storage_backend": selected_file["storage_backend"],
        "expected_full_shard_bytes": full_size,
        "projected_columns": list(PROJECTED_COLUMNS),
        "excluded_columns": list(EXCLUDED_COLUMNS),
        "small_projection_columns": ["sha256", "label"],
        "small_projection_rows": small_rows,
        "full_projection_rows": probe_rows,
        "row_group_count": metadata.num_row_groups,
        "shard_rows": metadata.num_rows,
        "metadata_bytes_transferred": metadata_bytes,
        "total_bytes_transferred": transferred,
        "fraction_of_full_shard": transferred / full_size,
        "http_request_count": len(source.transfers),
        "http_requests": [asdict(item) for item in source.transfers],
        "client_read_count": len(source.client_reads),
        "client_reads": source.client_reads,
        "html_column_range_count": len(html_intervals),
        "html_column_ranges": [asdict(item) for item in html_intervals],
        "projection_client_html_overlap_count": projection_client_html_overlaps,
        "html_bytes_transferred": 0,
        "html_cached": False,
        "html_written_to_disk": False,
        "raw_urls_logged": False,
        "raw_urls_persisted": False,
        "source_identifier_digest": identifier_digest.hexdigest(),
        "cache_temp_before": before,
        "cache_temp_after": after,
        "cache_temp_files_created": after["file_count"] - before["file_count"],
        "cache_temp_bytes_created": after["total_bytes"] - before["total_bytes"],
        "peak_working_set_before_bytes": peak_before,
        "peak_working_set_after_bytes": peak_after,
        "elapsed_seconds": elapsed,
    }
    if report["cache_temp_files_created"] != 0:
        raise X0SafetyError("Projection probe created an unexpected cache or temp file")
    return report


def _write_safe_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json_bytes(value))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--manifest-output",
        type=Path,
        default=Path("ml/configs/phreshphish_manifest_v1_0_1.json"),
    )
    parser.add_argument(
        "--evidence-output",
        type=Path,
        default=Path("ml/configs/phreshphish_x0_evidence.json"),
    )
    args = parser.parse_args()
    root = args.repository_root.resolve(strict=True)
    manifest_path = (root / args.manifest_output).resolve()
    evidence_path = (root / args.evidence_output).resolve()
    for candidate in (manifest_path, evidence_path):
        try:
            candidate.relative_to(root)
        except ValueError as error:
            raise X0SafetyError("Evidence output leaves the repository") from error
    retrieved_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    manifest = build_manifest(fetch_manifest_entries(), retrieved_at=retrieved_at)
    _write_safe_json(manifest_path, manifest)
    inventory = inventory_data_shards(manifest)
    runtime = root / "tmp" / "phreshphish-x0-runtime"
    runtime.mkdir(parents=True, exist_ok=True)
    hf_cache = Path.home() / ".cache" / "huggingface"
    probe = run_projection_probe(manifest, audited_paths=(runtime, hf_cache))
    evidence = {
        "evidence_schema_version": EVIDENCE_SCHEMA_VERSION,
        "dataset_name": DATASET_NAME,
        "dataset_release": DATASET_RELEASE,
        "dataset_revision": DATASET_REVISION,
        "retrieved_at": retrieved_at,
        "pyarrow_version": pa.__version__,
        "manifest_files_digest": manifest["files_digest"],
        "inventory": inventory,
        "projection_probe": probe,
        "test_split_model_scored": False,
        "final_tests_unsealed": False,
        "full_dataset_acquired": False,
        "active_destination_contact": False,
    }
    _write_safe_json(evidence_path, evidence)
    print(
        json.dumps(
            {
                "manifest": str(manifest_path.relative_to(root)),
                "evidence": str(evidence_path.relative_to(root)),
                "rows": inventory["rows"],
                "labels": inventory["labels"],
                "probe_bytes": probe["total_bytes_transferred"],
                "html_bytes": probe["html_bytes_transferred"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
