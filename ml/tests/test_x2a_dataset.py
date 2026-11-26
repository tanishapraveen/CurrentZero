"""Shared-pipeline and raw-lifecycle tests for X2A dataset construction."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import Counter
from datetime import date, datetime
from pathlib import Path

import pytest
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

from security_analyzer_v1_ml.url_text_normalization import UrlTextNormalizationError
from security_analyzer_v1_ml.x2a_dataset import (
    SOURCE_PHIUSIIL,
    SOURCE_PHRESHPHISH,
    AdaptedSourceRow,
    X2ADatasetError,
    X2ARowProcessor,
    _digest_text,
    _load_non_final_phi_ids,
    _process_adapted_row,
    initialize_x2a_database,
    parse_observed_date,
    process_adapted_rows,
    process_phiusiil_non_final,
    source_summary,
)


def test_source_adapters_produce_identical_shared_outputs() -> None:
    processor = X2ARowProcessor()
    phi = processor.process(
        AdaptedSourceRow(
            source=SOURCE_PHIUSIIL,
            source_key="1",
            raw_url="https://example.com/help?q=private",
            label=0,
        )
    )
    phresh = processor.process(
        AdaptedSourceRow(
            source=SOURCE_PHRESHPHISH,
            source_key="shard:1",
            raw_url="https://example.com/help?q=private",
            label=0,
        )
    )
    assert phi.normalized_digest == phresh.normalized_digest
    assert phi.features == phresh.features
    assert phi.domain_preserving_suffix_text == phresh.domain_preserving_suffix_text
    assert phi.domain_masked_suffix_removed == phresh.domain_masked_suffix_removed
    assert phi.record_id != phresh.record_id
    assert len(phi.features) == len(URL_FEATURE_NAMES) * 8


def test_database_schema_has_no_raw_url_column_and_values_are_redacted() -> None:
    database = sqlite3.connect(":memory:")
    initialize_x2a_database(database)
    counters: Counter[str] = Counter()
    digest = hashlib.sha256()
    secret = "local-test-secret-8675309"
    process_adapted_rows(
        database=database,
        rows=[
            AdaptedSourceRow(
                source=SOURCE_PHRESHPHISH,
                source_key="train-000:0",
                raw_url=f"https://example.com/help?token={secret}#fragment-private",
                label=1,
                observed_date=date(2025, 1, 2),
                raw_target="Example Brand",
            )
        ],
        counters=counters,
        records_digest=digest,
    )
    columns = [row[1] for row in database.execute("PRAGMA table_info(records)")]
    assert "raw_url" not in columns and "url" not in columns
    persisted = "\n".join(
        str(value)
        for row in database.execute("SELECT * FROM records")
        for value in row
        if isinstance(value, str)
    )
    assert secret not in persisted
    assert "fragment-private" not in persisted
    assert "Example Brand" not in persisted
    assert counters["rows_accepted"] == 1
    summary = source_summary(
        source=SOURCE_PHRESHPHISH,
        counters=counters,
        records_digest=digest.hexdigest(),
    )
    assert summary.rows_accepted == 1
    assert summary.raw_urls_retained is False
    database.close()


def test_processor_rejects_unapproved_source_and_label() -> None:
    processor = X2ARowProcessor()
    with pytest.raises(X2ADatasetError, match="Source adapter"):
        processor.process(
            AdaptedSourceRow(
                source="other",
                source_key="1",
                raw_url="https://example.com",
                label=0,
            )
        )
    with pytest.raises(X2ADatasetError, match="invalid label"):
        processor.process(
            AdaptedSourceRow(
                source=SOURCE_PHIUSIIL,
                source_key="1",
                raw_url="https://example.com",
                label=2,
            )
        )


def test_bounded_batch_and_safe_date_parsing() -> None:
    database = sqlite3.connect(":memory:")
    initialize_x2a_database(database)
    with pytest.raises(X2ADatasetError, match="batch"):
        process_adapted_rows(
            database=database,
            rows=[
                AdaptedSourceRow(
                    source=SOURCE_PHRESHPHISH,
                    source_key=str(index),
                    raw_url="https://example.com",
                    label=0,
                )
                for index in range(10_001)
            ],
            counters=Counter(),
            records_digest=hashlib.sha256(),
        )
    assert parse_observed_date("2025-01-02T00:00:00") == date(2025, 1, 2)
    assert parse_observed_date(datetime(2025, 1, 3, 4, 5)) == date(2025, 1, 3)
    assert parse_observed_date(date(2025, 1, 4)) == date(2025, 1, 4)
    assert parse_observed_date("invalid") is None
    assert parse_observed_date(None) is None
    assert parse_observed_date(123) is None
    database.close()


def test_phiusiil_processing_streams_only_selected_non_final_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    csv_path = tmp_path / "phi.csv"
    csv_path.write_text(
        "URL,label\n"
        "https://example.com/help,1\n"
        "https://example.test/login,0\n"
        "ftp://example.com/file,0\n",
        encoding="utf-8",
    )
    selected = frozenset(_digest_text(f"phiusiil\0{index}") for index in range(1, 4))
    monkeypatch.setattr(
        "security_analyzer_v1_ml.x2a_dataset._load_non_final_phi_ids",
        lambda _path: selected,
    )
    output = tmp_path / "output.sqlite3"
    summary_path = tmp_path / "summary.json"
    summary = process_phiusiil_non_final(
        csv_path=csv_path,
        partition_database_path=tmp_path / "unused.sqlite3",
        output_database_path=output,
        summary_path=summary_path,
        batch_rows=1,
    )
    assert summary.rows_observed == 3
    assert summary.rows_accepted == 2
    assert summary.transformation_excluded == 1
    safe_summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert safe_summary["raw_urls_retained"] is False
    with pytest.raises(X2ADatasetError, match="already exists"):
        process_phiusiil_non_final(
            csv_path=csv_path,
            partition_database_path=tmp_path / "unused.sqlite3",
            output_database_path=output,
            summary_path=summary_path,
        )


def test_phiusiil_selection_and_processing_preconditions_fail_closed(
    tmp_path: Path,
) -> None:
    with pytest.raises(X2ADatasetError, match="batch size"):
        process_phiusiil_non_final(
            csv_path=tmp_path / "missing.csv",
            partition_database_path=tmp_path / "missing.sqlite3",
            output_database_path=tmp_path / "output.sqlite3",
            summary_path=tmp_path / "summary.json",
            batch_rows=0,
        )
    with pytest.raises(X2ADatasetError, match="CSV is unavailable"):
        process_phiusiil_non_final(
            csv_path=tmp_path / "missing.csv",
            partition_database_path=tmp_path / "missing.sqlite3",
            output_database_path=tmp_path / "output.sqlite3",
            summary_path=tmp_path / "summary.json",
        )
    with pytest.raises(X2ADatasetError, match="database is unavailable"):
        _load_non_final_phi_ids(tmp_path / "missing.sqlite3")
    wrong = tmp_path / "wrong.sqlite3"
    database = sqlite3.connect(wrong)
    database.execute("CREATE TABLE unexpected (id INTEGER)")
    database.close()
    with pytest.raises(X2ADatasetError, match="schema changed"):
        _load_non_final_phi_ids(wrong)


def test_processing_error_accounting_paths(monkeypatch: pytest.MonkeyPatch) -> None:
    database = sqlite3.connect(":memory:")
    initialize_x2a_database(database)
    counters: Counter[str] = Counter()
    digest = hashlib.sha256()
    row = AdaptedSourceRow(
        source=SOURCE_PHRESHPHISH,
        source_key="1",
        raw_url="https://example.com/help",
        label=0,
    )
    process_adapted_rows(
        database=database,
        rows=[row, row],
        counters=counters,
        records_digest=digest,
    )
    assert counters["excluded:duplicate_safe_record"] == 1
    monkeypatch.setattr(
        "security_analyzer_v1_ml.x2a_dataset._post_transform_privacy_reasons",
        lambda _bundle: ("residual",),
    )
    _process_adapted_row(
        database=database,
        processor=X2ARowProcessor(),
        row=AdaptedSourceRow(
            source=SOURCE_PHRESHPHISH,
            source_key="2",
            raw_url="https://example.test/help",
            label=1,
        ),
        counters=counters,
        records_digest=digest,
    )
    assert counters["quarantine:post_transform_privacy_failure"] == 1
    with pytest.raises(X2ADatasetError, match="inconsistent"):
        source_summary(
            source=SOURCE_PHRESHPHISH,
            counters=Counter({"rows_observed": 2, "rows_accepted": 1}),
            records_digest="a" * 64,
        )
    with pytest.raises(UrlTextNormalizationError, match="invalid encoding"):
        X2ARowProcessor().process(
            AdaptedSourceRow(
                source=SOURCE_PHRESHPHISH,
                source_key="3",
                raw_url="https://example.com/\ud800",
                label=0,
            )
        )
    database.close()
