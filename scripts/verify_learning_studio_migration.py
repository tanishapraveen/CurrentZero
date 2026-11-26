"""Exercise the Sprint 6A learning-progress migration on disposable PostgreSQL."""

from __future__ import annotations

import os
import subprocess  # nosec B404 - fixed local Alembic command
import sys
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import psycopg
from psycopg import sql

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPOSITORY_ROOT / "backend"
COMPOSE_ENV = REPOSITORY_ROOT / ".env.compose"
BASE_REVISION = "6f8b3c4a2d11"
LEARNING_TABLES = {
    "learning_activity_progress",
    "learning_concept_evidence",
}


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


def _run_alembic(environment: dict[str, str], *arguments: str) -> None:
    subprocess.run(  # nosec B603 - fixed interpreter/module/cwd
        [sys.executable, "-m", "alembic", "-c", "alembic.ini", *arguments],
        cwd=BACKEND_ROOT,
        env=environment,
        check=True,
    )


def _learning_tables(
    connection: psycopg.Connection[tuple[object, ...]],
) -> set[str]:
    rows = connection.execute(
        "SELECT table_name FROM information_schema.tables "
        "WHERE table_schema = 'public' AND table_name = ANY(%s)",
        (sorted(LEARNING_TABLES),),
    ).fetchall()
    return {str(row[0]) for row in rows}


def main() -> int:
    values = _read_environment()
    database_name = f"security_analyzer_learning_migration_{uuid4().hex[:12]}"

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
    try:
        _run_alembic(child_environment, "upgrade", BASE_REVISION)
        with connect(database_name) as database:
            if _learning_tables(database):
                raise RuntimeError("Learning tables exist before the migration")

        _run_alembic(child_environment, "upgrade", "head")
        _run_alembic(child_environment, "check")
        with connect(database_name) as database:
            if _learning_tables(database) != LEARNING_TABLES:
                raise RuntimeError("Learning tables were not created")

        _run_alembic(child_environment, "downgrade", BASE_REVISION)
        with connect(database_name) as database:
            if _learning_tables(database):
                raise RuntimeError("Learning tables remain after downgrade")

        _run_alembic(child_environment, "upgrade", "head")
        _run_alembic(child_environment, "check")
        with connect(database_name) as database:
            if _learning_tables(database) != LEARNING_TABLES:
                raise RuntimeError("Learning tables were not recreated")
        print(
            "Learning Studio migration PASS: absent -> created -> removed -> "
            "recreated; Alembic drift clean."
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
