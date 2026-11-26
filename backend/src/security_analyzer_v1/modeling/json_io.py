"""Strict and reproducible JSON handling for scientific and runtime metadata."""

import json
from collections.abc import Iterable
from typing import Any


class StrictJsonError(ValueError):
    """Raised when JSON is ambiguous, non-standard, or otherwise unsafe."""


def strict_json_loads(value: str) -> Any:
    try:
        return json.loads(
            value,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_non_finite,
        )
    except json.JSONDecodeError as error:
        raise StrictJsonError("Invalid JSON") from error


def canonical_json_bytes(value: object) -> bytes:
    try:
        serialized = json.dumps(
            value,
            allow_nan=False,
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        )
    except (TypeError, ValueError) as error:
        raise StrictJsonError(
            "Value cannot be represented as canonical JSON"
        ) from error
    return (serialized + "\n").encode("ascii")


def _unique_object(pairs: Iterable[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise StrictJsonError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_non_finite(value: str) -> None:
    raise StrictJsonError(f"Non-finite JSON number is forbidden: {value}")
