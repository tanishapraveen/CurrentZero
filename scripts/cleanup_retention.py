"""Delete expired Sprint 5 records without logging credentials or private input."""

from __future__ import annotations

import os

from security_analyzer_v1.persistence.database import Database
from security_analyzer_v1.persistence.repositories import RetentionRepository


def main() -> int:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL is required")
    database = Database(database_url)
    try:
        with database.session() as session:
            deleted = RetentionRepository(session).cleanup()
        for category, count in sorted(deleted.items()):
            print(f"{category}: {count}")
    finally:
        database.dispose()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
