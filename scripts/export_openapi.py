"""Export deterministic, version-scoped V1 and V2 OpenAPI snapshots."""

import json
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_SOURCE = REPOSITORY_ROOT / "backend" / "src"
sys.path.insert(0, str(BACKEND_SOURCE))
FROZEN_V1_OPENAPI_VERSION = "1.0.0"


def main() -> None:
    from security_analyzer_v1.config import AppEnvironment, Settings
    from security_analyzer_v1.main import create_app
    from security_analyzer_v1.openapi_contracts import versioned_openapi_view

    settings = Settings(
        app_environment=AppEnvironment.TESTING,
        cors_allowed_origins=["http://localhost:7357"],
    )
    combined = create_app(settings=settings).openapi()
    snapshots = {
        "v1.json": versioned_openapi_view(
            combined,
            path_prefix="/api/v1/",
            version=FROZEN_V1_OPENAPI_VERSION,
            title="Security Analyzer V1 API",
        ),
        "v2.json": versioned_openapi_view(
            combined,
            path_prefix="/api/v2/",
            version="2.0.0-dev.0",
            title="CurrentZero V2 Result Experience API",
        ),
    }
    destination_directory = REPOSITORY_ROOT / "shared" / "openapi"
    destination_directory.mkdir(parents=True, exist_ok=True)
    for name, generated in snapshots.items():
        (destination_directory / name).write_text(
            json.dumps(generated, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
