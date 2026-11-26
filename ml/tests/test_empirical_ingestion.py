"""Security, privacy, boundedness, and parity tests for empirical URL ingestion."""

import json
import socket
import sqlite3
import struct
import zipfile
from pathlib import Path

import pytest
from security_analyzer_v1.analysis.url.vector import URL_FEATURE_NAMES

from security_analyzer_v1_ml.data import extract_feature_vector
from security_analyzer_v1_ml.empirical_config import (
    EmpiricalConfigError,
    load_empirical_config,
    repository_path,
)
from security_analyzer_v1_ml.empirical_ingestion import (
    EmpiricalIngestionError,
    _privacy_reasons,
    ingest_phiusiil,
)
from security_analyzer_v1_ml.network_guard import (
    DestinationNetworkBlocked,
    assert_network_guard_operates,
    block_destination_network,
)

PROJECT_CONFIG = Path(__file__).parents[1] / "configs" / "empirical_phiusiil.toml"


def _fixture_repository(
    tmp_path: Path, rows: list[tuple[str, str]]
) -> tuple[Path, Path]:
    config_text = PROJECT_CONFIG.read_text(encoding="utf-8")
    config_text = config_text.replace(
        'archive_path = "ml/data/external/phiusiil/phiusiil+phishing+url+dataset.zip"',
        'archive_path = "ml/data/external/phiusiil/source.zip"',
    )
    config_path = tmp_path / "ml" / "configs" / "experiment.toml"
    config_path.parent.mkdir(parents=True)
    config_path.write_text(config_text, encoding="utf-8")
    archive_path = tmp_path / "ml" / "data" / "external" / "phiusiil" / "source.zip"
    archive_path.parent.mkdir(parents=True)
    payload = "URL,label\n" + "".join(f'"{url}",{label}\n' for url, label in rows)
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("PhiUSIIL_Phishing_URL_Dataset.csv", payload)
    return tmp_path, config_path


def test_streaming_ingestion_reuses_exact_feature_contract_and_retains_no_raw_url(
    tmp_path: Path,
) -> None:
    safe_url = "https://example.com/help?topic=security"
    private_url = "https://example.net/reset?email=person@example.org"
    root, config = _fixture_repository(
        tmp_path,
        [(safe_url, "1"), (private_url, "0"), ("https://example.org/login", "0")],
    )

    first = ingest_phiusiil(repository_root=root, config_path=config)
    second = ingest_phiusiil(repository_root=root, config_path=config)

    assert first == second
    assert first.rows_observed == 3
    assert first.rows_accepted == 2
    assert first.rows_quarantined == 1
    assert first.raw_urls_retained is False
    assert first.destination_network_contact is False
    assert first.feature_names == URL_FEATURE_NAMES
    database_path = root / "ml/data/processed/phiusiil-lexical-1.0.0/ingestion.sqlite3"
    with sqlite3.connect(database_path) as database:
        feature_blob = database.execute(
            "SELECT features FROM records WHERE row_number = 1"
        ).fetchone()[0]
        assert database.execute("SELECT COUNT(*) FROM records").fetchone()[0] == 2
    expected = extract_feature_vector(safe_url)[1]
    actual = struct.unpack(f"<{len(URL_FEATURE_NAMES)}d", feature_blob)
    assert actual == expected.values
    assert safe_url.encode() not in database_path.read_bytes()
    assert private_url.encode() not in database_path.read_bytes()
    summary = json.loads(
        (database_path.parent / "ingestion-summary.json").read_text(encoding="ascii")
    )
    assert safe_url not in json.dumps(summary)
    assert private_url not in json.dumps(summary)


@pytest.mark.parametrize(
    ("url", "reason"),
    [
        ("https://example.com/u/person@example.org", "apparent_email_address"),
        ("https://example.com/call/312-555-0100", "apparent_phone_number"),
        ("https://user:secret@example.com/", "embedded_credentials"),
        ("https://example.com/?access_token=abc", "sensitive_query_parameter"),
        ("https://example.com/?ref=Abcdefghijk0123456789", "token_like_value"),
        ("https://example.com/?otp=123456", "verification_code"),
        ("https://example.com/ssn/123-45-6789", "private_identifier"),
    ],
)
def test_privacy_quarantine_patterns(url: str, reason: str) -> None:
    assert reason in _privacy_reasons(url)


def test_network_guard_denies_dns_and_connections() -> None:
    assert_network_guard_operates()
    with block_destination_network(), pytest.raises(DestinationNetworkBlocked):
        socket.gethostbyname("example.com")


def test_ingestion_does_not_call_destination_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, config = _fixture_repository(tmp_path, [("https://example.com/", "1")])
    calls: list[str] = []

    def record_call(*_args: object, **_kwargs: object) -> None:
        calls.append("network")
        raise AssertionError("Destination contact attempted")

    monkeypatch.setattr(socket, "getaddrinfo", record_call)
    summary = ingest_phiusiil(repository_root=root, config_path=config)
    assert summary.rows_accepted == 1
    assert calls == []


def test_archive_and_config_boundaries_fail_closed(tmp_path: Path) -> None:
    root, config_path = _fixture_repository(tmp_path, [("https://example.com/", "1")])
    config = load_empirical_config(config_path)
    assert config.feature_schema_version == "url-lexical-1.0.0"
    with pytest.raises(EmpiricalConfigError, match="leaves"):
        repository_path(root, "../outside")

    archive = root / "ml/data/external/phiusiil/source.zip"
    archive.unlink()
    with zipfile.ZipFile(archive, "w") as invalid:
        invalid.writestr("other.csv", "URL,label\n")
    with pytest.raises(EmpiricalIngestionError, match="approved CSV"):
        ingest_phiusiil(repository_root=root, config_path=config_path)
