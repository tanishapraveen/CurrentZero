"""Audit the exact resolved hosted Dart packages with the OSV batch API."""

from __future__ import annotations

import argparse
import json
import subprocess  # nosec B404
import urllib.request
from pathlib import Path
from typing import Any, cast

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_ROOT = REPOSITORY_ROOT / "frontend"
OSV_BATCH_URL = "https://api.osv.dev/v1/querybatch"


def _resolved_packages(dart: Path) -> list[tuple[str, str]]:
    completed = subprocess.run(  # nosec B603 - reviewed SDK executable
        [str(dart), "pub", "deps", "--json"],
        cwd=FRONTEND_ROOT,
        capture_output=True,
        check=True,
        text=True,
        timeout=60,
    )
    payload = cast(dict[str, Any], json.loads(completed.stdout))
    packages = {
        (str(item["name"]), str(item["version"]))
        for item in cast(list[dict[str, object]], payload["packages"])
        if item.get("source") == "hosted"
    }
    return sorted(packages)


def _query(packages: list[tuple[str, str]]) -> list[str]:
    body = json.dumps(
        {
            "queries": [
                {
                    "package": {"ecosystem": "Pub", "name": name},
                    "version": version,
                }
                for name, version in packages
            ]
        },
        separators=(",", ":"),
    ).encode("utf-8")
    request = urllib.request.Request(  # nosec B310 - fixed HTTPS OSV endpoint
        OSV_BATCH_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:  # nosec B310
        payload = cast(dict[str, Any], json.load(response))
    identifiers: set[str] = set()
    for result in cast(list[dict[str, object]], payload.get("results", [])):
        for vulnerability in cast(list[dict[str, object]], result.get("vulns", [])):
            identifier = vulnerability.get("id")
            if isinstance(identifier, str):
                identifiers.add(identifier)
    return sorted(identifiers)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dart", required=True, type=Path)
    args = parser.parse_args()
    dart = args.dart.resolve(strict=True)
    packages = _resolved_packages(dart)
    advisories = _query(packages)
    print(
        json.dumps(
            {
                "schema_version": "dart-osv-audit-1.0.0",
                "hosted_package_count": len(packages),
                "advisory_count": len(advisories),
                "advisory_ids": advisories,
                "all_passed": not advisories,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if not advisories else 1


if __name__ == "__main__":
    raise SystemExit(main())
