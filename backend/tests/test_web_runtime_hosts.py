"""Regression coverage for the local Web cookie hostname contract."""

from __future__ import annotations

import pytest
from scripts.run_web_e2e import (
    API_BASE_URL,
    WEB_ORIGIN,
    validate_web_runtime_hosts,
    verified_test_exit_code,
)


def test_committed_web_e2e_hosts_are_cookie_compatible() -> None:
    validate_web_runtime_hosts(WEB_ORIGIN, API_BASE_URL)


def test_mixed_loopback_hostnames_are_rejected_before_browser_launch() -> None:
    with pytest.raises(
        ValueError,
        match="must use the same hostname for cookie sessions",
    ):
        validate_web_runtime_hosts(
            "http://127.0.0.1:7357",
            "http://localhost:8000",
        )


@pytest.mark.parametrize(
    ("code", "output", "expected"),
    [
        (0, b"All tests passed.\nApplication finished.", 0),
        (1, b"All tests passed.", 1),
        (0, b"Application finished.", 1),
        (0, b"All tests passed.\nFailure Details: regression", 1),
    ],
)
def test_browser_gate_requires_explicit_pass_receipt(
    code: int, output: bytes, expected: int
) -> None:
    assert verified_test_exit_code(code, output) == expected
