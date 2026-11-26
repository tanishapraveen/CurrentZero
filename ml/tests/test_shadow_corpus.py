"""Immutable, single-use private corpus adapter tests."""

from __future__ import annotations

import sqlite3
import struct
from pathlib import Path

import pytest
from security_analyzer_v1.analysis.url.empirical_preprocessing import transform_url_text

from security_analyzer_v1_ml import shadow_corpus
from security_analyzer_v1_ml.shadow_corpus import (
    PrivateValidationCorpus,
    _parse_private_row,
    load_authored_cases,
)
from security_analyzer_v1_ml.shadow_protocol import ShadowProtocolError

ROOT = Path(__file__).resolve().parents[2]


def test_authored_corpus_loads_all_safe_cases() -> None:
    cases = load_authored_cases(ROOT / "ml/configs/b1_shadow_authored_corpus.json")

    assert len(cases) == 148
    assert len({case.raw_url for case in cases}) == 148
    assert cases[0].case_number == 1
    assert cases[-1].case_number == 148


@pytest.mark.parametrize(
    "payload",
    (
        "not-json",
        "[]",
        '{"families":[1]}',
        '{"families":[{"family_id":"","urls":[]}]}',
        '{"families":[{"family_id":"family","urls":[1]}]}',
        '{"families":[]}',
    ),
)
def test_authored_loader_rejects_malformed_or_incomplete_corpus(
    tmp_path: Path, payload: str
) -> None:
    path = tmp_path / "corpus.json"
    path.write_text(payload, encoding="utf-8")
    with pytest.raises(ShadowProtocolError):
        load_authored_cases(path)


def test_private_stream_is_query_only_single_use(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    database_path = tmp_path / "private.sqlite3"
    vector = transform_url_text("https://example.com/help").lexical_vector
    packed = struct.pack(f"<{len(vector.values)}d", *vector.values)
    database = sqlite3.connect(database_path)
    database.execute(
        "CREATE TABLE records(record_id TEXT, source TEXT, label INTEGER, "
        "features BLOB, partition_name TEXT, domain_preserving_suffix_text TEXT)"
    )
    database.execute(
        "INSERT INTO records VALUES(?,?,?,?,?,?)",
        (
            "private-id",
            "phiusiil-non-final",
            0,
            packed,
            "validation",
            "https://example.com/help",
        ),
    )
    database.commit()
    database.close()
    monkeypatch.setattr(shadow_corpus, "EXPECTED_VALIDATION_ROWS", 1)
    monkeypatch.setattr(
        shadow_corpus,
        "EXPECTED_SOURCE_CLASS_COUNTS",
        (("phiusiil-non-final", 0, 1),),
    )
    corpus = PrivateValidationCorpus(database_path)

    rows = list(corpus.stream_once())

    assert len(rows) == 1
    assert rows[0].label == 0
    assert rows[0].vector.values == vector.values
    with pytest.raises(ShadowProtocolError, match="streamed once"):
        list(corpus.stream_once())


@pytest.mark.parametrize(
    "row",
    (
        (),
        ("", "phiusiil-non-final", 0, b"x", "validation", "text"),
        ("id", "other", 0, b"x", "validation", "text"),
        ("id", "phiusiil-non-final", 2, b"x", "validation", "text"),
        ("id", "phiusiil-non-final", 0, b"x", "validation", "text"),
        (
            "id",
            "phiusiil-non-final",
            0,
            b"\x00" * shadow_corpus.PRIVATE_FEATURE_BYTES,
            "validation",
            "",
        ),
    ),
)
def test_private_row_validation_fails_closed(row: tuple[object, ...]) -> None:
    with pytest.raises(ShadowProtocolError):
        _parse_private_row(row)


def test_private_stream_rejects_incomplete_accounting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "empty.sqlite3"
    database = sqlite3.connect(path)
    database.execute(
        "CREATE TABLE records(record_id TEXT, source TEXT, label INTEGER, "
        "features BLOB, partition_name TEXT, domain_preserving_suffix_text TEXT)"
    )
    database.close()
    monkeypatch.setattr(shadow_corpus, "EXPECTED_VALIDATION_ROWS", 1)

    with pytest.raises(ShadowProtocolError, match="accounting"):
        list(PrivateValidationCorpus(path).stream_once())


def test_private_corpus_rejects_directory_path(tmp_path: Path) -> None:
    with pytest.raises(ShadowProtocolError, match="path"):
        PrivateValidationCorpus(tmp_path)


def test_private_row_rejects_semantically_invalid_vector() -> None:
    values = [0.0] * len(shadow_corpus.URL_FEATURE_NAMES)
    values[0] = 0.5
    packed = struct.pack(f"<{len(values)}d", *values)

    with pytest.raises(ShadowProtocolError, match="vector"):
        _parse_private_row(
            (
                "id",
                "phiusiil-non-final",
                0,
                packed,
                "validation",
                "safe-text",
            )
        )
