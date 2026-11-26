"""Safe authored and immutable private corpus adapters for Sprint 3C-B."""

from __future__ import annotations

import json
import sqlite3
import struct
from collections.abc import Iterator
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, cast

from security_analyzer_v1.analysis.url.features import FEATURE_SCHEMA_VERSION
from security_analyzer_v1.analysis.url.vector import (
    URL_FEATURE_NAMES,
    URL_PREPROCESSING_VERSION,
    UrlFeatureVector,
)

from security_analyzer_v1_ml.shadow_protocol import (
    EXPECTED_AUTHORED_CASES,
    EXPECTED_SOURCE_CLASS_COUNTS,
    EXPECTED_VALIDATION_ROWS,
    ShadowProtocolError,
)

PRIVATE_BATCH_ROWS: Final = 2_048
PRIVATE_FEATURE_BYTES: Final = len(URL_FEATURE_NAMES) * 8
PRIVATE_SELECT: Final = (
    "SELECT record_id, source, label, features, partition_name, "
    "domain_preserving_suffix_text FROM records "
    "WHERE partition_name = 'validation' ORDER BY record_id"
)


@dataclass(frozen=True, slots=True)
class AuthoredCase:
    case_number: int
    family_id: str
    raw_url: str


@dataclass(frozen=True, slots=True)
class PrivateValidationRow:
    record_id: str
    source: str
    label: int
    vector: UrlFeatureVector
    privacy_normalized_text: str


def load_authored_cases(path: Path) -> tuple[AuthoredCase, ...]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ShadowProtocolError(
            "Authored corpus is unavailable or invalid"
        ) from error
    if not isinstance(value, dict) or not isinstance(value.get("families"), list):
        raise ShadowProtocolError("Authored corpus structure is invalid")
    result: list[AuthoredCase] = []
    for family in cast(list[Any], value["families"]):
        if not isinstance(family, dict) or not isinstance(family.get("urls"), list):
            raise ShadowProtocolError("Authored family structure is invalid")
        family_id = family.get("family_id")
        if not isinstance(family_id, str) or not family_id:
            raise ShadowProtocolError("Authored family identity is invalid")
        for raw_url in cast(list[Any], family["urls"]):
            if not isinstance(raw_url, str) or not raw_url:
                raise ShadowProtocolError("Authored URL fixture is invalid")
            result.append(AuthoredCase(len(result) + 1, family_id, raw_url))
    if len(result) != EXPECTED_AUTHORED_CASES:
        raise ShadowProtocolError("Authored case accounting changed")
    return tuple(result)


class PrivateValidationCorpus:
    """Open one immutable query-only stream over exactly the validation rows."""

    def __init__(self, database_path: Path) -> None:
        path = database_path.resolve(strict=True)
        if not path.is_file() or path.is_symlink():
            raise ShadowProtocolError("Private database path is invalid")
        self._path = path
        self._stream_started = False

    def stream_once(self) -> Iterator[PrivateValidationRow]:
        if self._stream_started:
            raise ShadowProtocolError("Private validation corpus may be streamed once")
        self._stream_started = True
        uri = f"file:{self._path.as_posix()}?mode=ro&immutable=1"
        counts: dict[tuple[str, int], int] = {}
        observed = 0
        with closing(sqlite3.connect(uri, uri=True)) as database:
            database.execute("PRAGMA query_only=ON")
            if int(database.execute("PRAGMA query_only").fetchone()[0]) != 1:
                raise ShadowProtocolError("Private database query-only mode failed")
            cursor = database.execute(PRIVATE_SELECT)
            while rows := cursor.fetchmany(PRIVATE_BATCH_ROWS):
                for row in rows:
                    parsed = _parse_private_row(row)
                    counts[(parsed.source, parsed.label)] = (
                        counts.get((parsed.source, parsed.label), 0) + 1
                    )
                    observed += 1
                    yield parsed
        expected = {
            (source, label): count
            for source, label, count in EXPECTED_SOURCE_CLASS_COUNTS
        }
        if observed != EXPECTED_VALIDATION_ROWS or counts != expected:
            raise ShadowProtocolError("Private validation accounting changed")


def _parse_private_row(row: tuple[Any, ...]) -> PrivateValidationRow:
    if len(row) != 6:
        raise ShadowProtocolError("Private validation row shape changed")
    record_id, source, label, packed, partition, text = row
    if not isinstance(record_id, str) or not record_id:
        raise ShadowProtocolError("Private record identity is invalid")
    if source not in {item[0] for item in EXPECTED_SOURCE_CLASS_COUNTS}:
        raise ShadowProtocolError("Private row source is invalid")
    if label not in {0, 1} or partition != "validation":
        raise ShadowProtocolError("Private row label or partition is invalid")
    if not isinstance(packed, bytes) or len(packed) != PRIVATE_FEATURE_BYTES:
        raise ShadowProtocolError("Private lexical feature blob is invalid")
    if not isinstance(text, str) or not text:
        raise ShadowProtocolError("Private normalized representation is invalid")
    values = tuple(struct.unpack(f"<{len(URL_FEATURE_NAMES)}d", packed))
    try:
        vector = UrlFeatureVector(
            schema_version=FEATURE_SCHEMA_VERSION,
            preprocessing_version=URL_PREPROCESSING_VERSION,
            names=URL_FEATURE_NAMES,
            values=values,
        )
    except ValueError as error:
        raise ShadowProtocolError("Private lexical vector is invalid") from error
    return PrivateValidationRow(
        record_id=record_id,
        source=str(source),
        label=int(label),
        vector=vector,
        privacy_normalized_text=text,
    )
