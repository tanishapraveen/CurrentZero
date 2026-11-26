"""Fail if the release identity drifts across package and API metadata."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, cast

import tomllib
from security_analyzer_v1 import API_DISPLAY_VERSION, __version__

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PEP440_VERSION = "2.0.0.dev0"
DISPLAY_VERSION = "2.0.0-dev.0"
FLUTTER_VERSION = "2.0.0-dev.0+2"


def _project(path: Path) -> dict[str, Any]:
    document = tomllib.loads(path.read_text(encoding="utf-8"))
    return cast(dict[str, Any], document["project"])


def main() -> int:
    backend = _project(REPOSITORY_ROOT / "backend" / "pyproject.toml")
    ml = _project(REPOSITORY_ROOT / "ml" / "pyproject.toml")
    pubspec = (REPOSITORY_ROOT / "frontend" / "pubspec.yaml").read_text(
        encoding="utf-8"
    )
    flutter_match = re.search(r"(?m)^version:\s*([^\s]+)\s*$", pubspec)
    checks = {
        "backend_distribution": backend["version"] == PEP440_VERSION,
        "backend_package": __version__ == PEP440_VERSION,
        "api_display": API_DISPLAY_VERSION == DISPLAY_VERSION,
        "ml_distribution": ml["version"] == PEP440_VERSION,
        "ml_backend_requirement": (
            f"security-analyzer-v1-backend=={PEP440_VERSION}" in ml["dependencies"]
        ),
        "flutter_package": (
            flutter_match is not None and flutter_match.group(1) == FLUTTER_VERSION
        ),
    }
    failed = sorted(name for name, passed in checks.items() if not passed)
    if failed:
        raise RuntimeError(f"Release version drift: {', '.join(failed)}")
    print(
        "V2 development versions aligned: Python 2.0.0.dev0; "
        "API 2.0.0-dev.0; Flutter 2.0.0-dev.0+2"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
