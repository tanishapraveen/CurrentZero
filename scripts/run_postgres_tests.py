"""Run migrations and tests against a disposable local PostgreSQL database."""

from __future__ import annotations

import os
import subprocess  # nosec B404
import sys
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import psycopg
from psycopg import sql

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPOSITORY_ROOT / "backend"
COMPOSE_ENV = REPOSITORY_ROOT / ".env.compose"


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


def main() -> int:
    values = _read_environment()
    database_name = f"quishguard_test_{uuid4().hex[:12]}"

    def connect_to_admin() -> psycopg.Connection[tuple[object, ...]]:
        return psycopg.connect(
            host="127.0.0.1",
            port=int(values["POSTGRES_PORT"]),
            user=values["POSTGRES_USER"],
            password=values["POSTGRES_PASSWORD"],
            dbname="postgres",
            autocommit=True,
        )

    with connect_to_admin() as admin:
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
    child_environment["TEST_DATABASE_URL"] = database_url
    try:
        migration = subprocess.run(  # nosec B603
            [
                sys.executable,
                "-m",
                "alembic",
                "-c",
                "alembic.ini",
                "upgrade",
                "head",
            ],
            cwd=BACKEND_ROOT,
            env=child_environment,
            check=False,
        )
        if migration.returncode != 0:
            return migration.returncode
        test_arguments = sys.argv[1:] or ["tests/integration", "--no-cov"]
        completed = subprocess.run(  # nosec B603
            [sys.executable, "-m", "pytest", *test_arguments],
            cwd=BACKEND_ROOT,
            env=child_environment,
            check=False,
        )
        return completed.returncode
    finally:
        with connect_to_admin() as admin:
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
