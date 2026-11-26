"""Exercise the Sprint 4A status-width migration on disposable PostgreSQL."""

from __future__ import annotations

import os
import subprocess  # nosec B404 - fixed local Alembic command
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPOSITORY_ROOT / "backend"
COMPOSE_ENV = REPOSITORY_ROOT / ".env.compose"
BASE_REVISION = "410d5679314f"


def _read_environment() -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in COMPOSE_ENV.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator:
            raise RuntimeError("Malformed local Compose environment")
        values[key] = value
    required = {"POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_PORT"}
    if not required.issubset(values):
        raise RuntimeError("Local Compose environment is incomplete")
    return values


def _column_width(connection: psycopg.Connection[tuple[object, ...]]) -> int:
    row = connection.execute(
        "SELECT character_maximum_length FROM information_schema.columns "
        "WHERE table_schema = 'public' AND table_name = 'analyses' "
        "AND column_name = 'status'"
    ).fetchone()
    if row is None or not isinstance(row[0], int):
        raise RuntimeError("The analyses.status column was not found")
    return row[0]


def _run_alembic(environment: dict[str, str], *arguments: str) -> None:
    subprocess.run(  # nosec B603 - fixed interpreter/module/cwd
        [sys.executable, "-m", "alembic", "-c", "alembic.ini", *arguments],
        cwd=BACKEND_ROOT,
        env=environment,
        check=True,
    )


def main() -> int:
    values = _read_environment()
    database_name = f"quishguard_migration_{uuid4().hex[:12]}"

    def connect(database: str) -> psycopg.Connection[tuple[object, ...]]:
        return psycopg.connect(
            host="127.0.0.1",
            port=int(values["POSTGRES_PORT"]),
            user=values["POSTGRES_USER"],
            password=values["POSTGRES_PASSWORD"],
            dbname=database,
            autocommit=True,
        )

    with connect("postgres") as admin:
        admin.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name))
        )

    encoded_user = quote(values["POSTGRES_USER"], safe="")
    encoded_password = quote(values["POSTGRES_PASSWORD"], safe="")
    database_url = (
        f"postgresql+psycopg://{encoded_user}:{encoded_password}"
        f"@127.0.0.1:{values['POSTGRES_PORT']}/{database_name}"
    )
    child_environment = os.environ.copy()
    child_environment["DATABASE_URL"] = database_url
    session_id = uuid4()
    analysis_id = uuid4()
    now = datetime.now(UTC)
    try:
        _run_alembic(child_environment, "upgrade", BASE_REVISION)
        with connect(database_name) as database:
            if _column_width(database) != 16:
                raise RuntimeError("Pre-migration status width is not 16")
            database.execute(
                "INSERT INTO sessions "
                "(id, user_id, session_kind, transport, credential_digest, "
                "csrf_digest, created_at, expires_at, revoked_at) "
                "VALUES (%s, NULL, 'anonymous', 'web', %s, %s, %s, %s, NULL)",
                (session_id, b"a" * 32, b"b" * 32, now, now + timedelta(hours=1)),
            )
            database.execute(
                "INSERT INTO analyses "
                "(id, anonymous_session_id, authenticated_session_id, "
                "saved_user_id, input_type, status, risk_level, confidence_level, "
                "snapshot, snapshot_version, created_at, updated_at, expires_at, "
                "saved_at) VALUES (%s, %s, NULL, NULL, 'url', 'complete', "
                "'low_risk', 'high', %s, 'trusted-result-snapshot-1.0.0', %s, %s, "
                "%s, NULL)",
                (
                    analysis_id,
                    session_id,
                    Jsonb({"schema_version": "historical-migration-fixture-1.0.0"}),
                    now,
                    now,
                    now + timedelta(hours=1),
                ),
            )

        _run_alembic(child_environment, "upgrade", "head")
        _run_alembic(child_environment, "check")
        with connect(database_name) as database:
            if _column_width(database) != 32:
                raise RuntimeError("Upgraded status width is not 32")
            row = database.execute(
                "SELECT status, snapshot->>'schema_version' FROM analyses WHERE id = %s",
                (analysis_id,),
            ).fetchone()
            if row != ("complete", "historical-migration-fixture-1.0.0"):
                raise RuntimeError("Historical analysis changed during upgrade")

        _run_alembic(child_environment, "downgrade", BASE_REVISION)
        with connect(database_name) as database:
            if _column_width(database) != 16:
                raise RuntimeError("Downgraded status width is not 16")
            if database.execute(
                "SELECT count(*) FROM analyses WHERE id = %s", (analysis_id,)
            ).fetchone() != (1,):
                raise RuntimeError("Historical analysis changed during downgrade")

        _run_alembic(child_environment, "upgrade", "head")
        print(
            "Screenshot migration PASS: 16 -> 32 -> 16 -> 32; "
            "historical row preserved; Alembic drift clean."
        )
        return 0
    finally:
        with connect("postgres") as admin:
            admin.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE datname = %s AND pid <> pg_backend_pid()",
                (database_name,),
            )
            admin.execute(
                sql.SQL("DROP DATABASE IF EXISTS {}").format(
                    sql.Identifier(database_name)
                )
            )


if __name__ == "__main__":
    raise SystemExit(main())
