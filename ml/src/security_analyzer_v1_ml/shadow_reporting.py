"""Privacy-enforcing aggregate report writer for Sprint 3C-B."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Final

from security_analyzer_v1.modeling.json_io import canonical_json_bytes

from security_analyzer_v1_ml.shadow_protocol import ShadowProtocolError

FORBIDDEN_KEYS: Final = frozenset(
    {
        "raw_url",
        "normalized_readable_url",
        "query_value",
        "fragment",
        "private_identifier",
        "feature_blob",
        "per_row_raw_score",
        "per_row_calibrated_probability",
        "record_id",
        "domain_preserving_suffix_text",
        "features",
    }
)


def validate_safe_shadow_report(report: Mapping[str, Any]) -> None:
    """Reject prohibited fields and any accidental row-level collection."""

    _walk(report, path="report")
    serialized = canonical_json_bytes(dict(report)).decode("ascii").casefold()
    forbidden_markers = (
        "http://",
        "https://",
        "<query_value>",
        "<private_id>",
        "<token>",
        "@example",
    )
    if any(marker in serialized for marker in forbidden_markers):
        raise ShadowProtocolError("Shadow report contains prohibited URL material")


def write_safe_shadow_report(path: Path, report: Mapping[str, Any]) -> None:
    """Atomically write only a report that passes the privacy allowlist gate."""

    validate_safe_shadow_report(report)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(f"{path.suffix}.tmp")
    payload = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
    try:
        temporary.write_text(payload, encoding="ascii", newline="\n")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _walk(value: object, *, path: str) -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalized = str(key).casefold()
            if normalized in FORBIDDEN_KEYS:
                raise ShadowProtocolError(
                    f"Shadow report contains prohibited field at {path}"
                )
            _walk(child, path=f"{path}.{normalized}")
        return
    if isinstance(value, (list, tuple)):
        # Aggregate reports may contain only bounded bins/checks, never one item
        # per private row.
        if len(value) > 100:
            raise ShadowProtocolError("Shadow report contains a row-like collection")
        for index, child in enumerate(value):
            _walk(child, path=f"{path}[{index}]")
