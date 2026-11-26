"""Create ignored, development-only Compose credentials without printing them."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TARGET = REPOSITORY_ROOT / ".env.compose"


def main() -> int:
    values = (
        "POSTGRES_DB=quishguard_dev\n"
        "POSTGRES_USER=quishguard_dev\n"
        f"POSTGRES_PASSWORD={secrets.token_urlsafe(32)}\n"
        "POSTGRES_PORT=45432\n"
        "MAILPIT_SMTP_PORT=41025\n"
        "MAILPIT_HTTP_PORT=48025\n"
    )
    if TARGET.exists():
        print("Local Compose environment already exists; left unchanged.")
    else:
        descriptor = os.open(TARGET, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(values)
        print("Created ignored local Compose environment with a random password.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
