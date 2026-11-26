"""Aggregate report privacy enforcement tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from security_analyzer_v1_ml.shadow_protocol import ShadowProtocolError
from security_analyzer_v1_ml.shadow_reporting import (
    validate_safe_shadow_report,
    write_safe_shadow_report,
)


def test_safe_aggregate_report_writes_atomically(tmp_path: Path) -> None:
    path = tmp_path / "report.json"
    report = {"counts": {"evaluated": 80679}, "bins": [{"count": 10}]}

    write_safe_shadow_report(path, report)

    assert json.loads(path.read_text(encoding="ascii")) == report
    assert not path.with_suffix(".json.tmp").exists()


@pytest.mark.parametrize(
    "report",
    (
        {"raw_url": "hidden"},
        {"nested": {"record_id": "private"}},
        {"message": "https://example.com/private"},
        {"rows": list(range(101))},
    ),
)
def test_report_rejects_prohibited_material(report: dict[str, object]) -> None:
    with pytest.raises(ShadowProtocolError):
        validate_safe_shadow_report(report)
