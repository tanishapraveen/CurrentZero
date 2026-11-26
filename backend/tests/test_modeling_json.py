"""Strict canonical JSON regression tests."""

import pytest

from security_analyzer_v1.modeling.json_io import (
    StrictJsonError,
    canonical_json_bytes,
    strict_json_loads,
)


def test_canonical_json_has_stable_order_format_and_newline() -> None:
    assert canonical_json_bytes({"z": 1, "a": [True, 2.5]}) == (
        b'{"a":[true,2.5],"z":1}\n'
    )


@pytest.mark.parametrize(
    "value",
    [
        '{"duplicate":1,"duplicate":2}',
        '{"value":NaN}',
        '{"value":Infinity}',
        "not-json",
    ],
)
def test_strict_json_rejects_ambiguous_or_nonstandard_values(value: str) -> None:
    with pytest.raises(StrictJsonError):
        strict_json_loads(value)


def test_canonical_json_rejects_non_finite_or_unsupported_values() -> None:
    with pytest.raises(StrictJsonError):
        canonical_json_bytes({"value": float("nan")})
    with pytest.raises(StrictJsonError):
        canonical_json_bytes({"value": object()})
