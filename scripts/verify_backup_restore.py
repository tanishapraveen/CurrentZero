"""Verify a bounded synthetic PostgreSQL backup/restore without retaining a dump."""

from __future__ import annotations

import os
import re
import secrets
import subprocess  # nosec B404
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient
from psycopg import sql
from security_analyzer_v1.accounts.mailer import AccountMail
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.main import create_app
from security_analyzer_v1.persistence.database import Database

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPOSITORY_ROOT / "backend"
COMPOSE_ENV = REPOSITORY_ROOT / ".env.compose"
TEMP_ROOT = REPOSITORY_ROOT / "tmp"
CONTAINER_NAME = "quishguard-v1-dev-postgres-1"
EMAIL = "backup-demo@example.test"
TOKEN_PATTERN = re.compile(r"(?<![A-Za-z0-9_-])[A-Za-z0-9_-]{43}(?![A-Za-z0-9_-])")
DATABASE_NAME_PATTERN = re.compile(
    r"^quishguard_backup_(?:source|restore)_[a-f0-9]{8}$"
)
TABLES = (
    "users",
    "sessions",
    "analyses",
    "knowledge_check_attempts",
    "topic_progress",
    "account_tokens",
    "transfer_operations",
    "rate_limit_windows",
    "security_audit_events",
)
EXPECTED_CONSTRAINTS = {
    "ck_sessions_kind",
    "ck_sessions_transport",
    "ck_sessions_user_matches_kind",
    "ck_sessions_credential_digest_length",
    "ck_sessions_csrf_matches_transport",
    "ck_analyses_exactly_one_owner",
    "ck_analyses_retention_matches_owner",
    "ck_account_tokens_purpose",
    "ck_account_tokens_digest_length",
    "uq_transfer_idempotency_scope",
    "ck_transfer_digest_lengths",
}


@dataclass
class RecordingMailProvider:
    messages: list[AccountMail] = field(default_factory=list)

    def send(self, message: AccountMail) -> None:
        self.messages.append(message)


@dataclass(frozen=True)
class SeedState:
    authenticated_token: str
    verification_token: str
    reset_token: str
    analysis_id: str


@dataclass(frozen=True)
class SyntheticCredentials:
    auth_secret: str
    rate_secret: str
    password: str
    new_password: str


@dataclass(frozen=True)
class DatabaseEvidence:
    revision: str
    constraints: frozenset[str]
    row_counts: dict[str, int]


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
    if values["POSTGRES_PORT"] != "45432":
        raise RuntimeError("Backup verification requires the documented local port")
    return values


def _database_url(values: dict[str, str], database_name: str) -> str:
    if not DATABASE_NAME_PATTERN.fullmatch(database_name):
        raise RuntimeError("Unsafe synthetic database name")
    user = quote(values["POSTGRES_USER"], safe="")
    password = quote(values["POSTGRES_PASSWORD"], safe="")
    return (
        f"postgresql+psycopg://{user}:{password}"
        f"@127.0.0.1:{values['POSTGRES_PORT']}/{database_name}"
    )


def _admin_connection(
    values: dict[str, str],
) -> psycopg.Connection[tuple[object, ...]]:
    return psycopg.connect(
        host="127.0.0.1",
        port=int(values["POSTGRES_PORT"]),
        user=values["POSTGRES_USER"],
        password=values["POSTGRES_PASSWORD"],
        dbname="postgres",
        autocommit=True,
        connect_timeout=5,
    )


def _create_database(values: dict[str, str], database_name: str) -> None:
    if not DATABASE_NAME_PATTERN.fullmatch(database_name):
        raise RuntimeError("Unsafe synthetic database name")
    with _admin_connection(values) as admin:
        admin.execute(
            sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name))
        )


def _drop_database(values: dict[str, str], database_name: str) -> None:
    if not DATABASE_NAME_PATTERN.fullmatch(database_name):
        raise RuntimeError("Unsafe synthetic database name")
    with _admin_connection(values) as admin:
        admin.execute(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
            "WHERE datname = %s AND pid <> pg_backend_pid()",
            (database_name,),
        )
        admin.execute(
            sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(database_name))
        )


def _migrate(database_url: str) -> None:
    environment = os.environ.copy()
    environment["DATABASE_URL"] = database_url
    completed = subprocess.run(  # nosec B603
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
        env=environment,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError("Synthetic source migration failed")


def _settings(
    database_url: str,
    credentials: SyntheticCredentials,
) -> Settings:
    return Settings.model_validate(
        {
            "app_environment": AppEnvironment.TESTING,
            "cors_allowed_origins": ["http://localhost:7357"],
            "enable_account_system": True,
            "database_url": database_url,
            "auth_session_secret": credentials.auth_secret,
            "rate_limit_secret": credentials.rate_secret,
        }
    )


def _mail_token(message: AccountMail) -> str:
    matched = TOKEN_PATTERN.search(message.body)
    if matched is None:
        raise RuntimeError("Expected a synthetic one-time code")
    return matched.group()


def _seed(
    database_url: str,
    credentials: SyntheticCredentials,
) -> SeedState:
    database = Database(database_url)
    mailer = RecordingMailProvider()
    try:
        with TestClient(
            create_app(
                settings=_settings(database_url, credentials),
                database=database,
                mail_provider=mailer,
            )
        ) as client:
            anonymous = client.post("/api/v1/anonymous/native")
            if anonymous.status_code != 200:
                raise RuntimeError("Synthetic anonymous bootstrap failed")
            anonymous_token = str(anonymous.json()["access_token"])
            analysis = client.post(
                "/api/v1/analyses/url",
                headers={"Authorization": f"Bearer {anonymous_token}"},
                json={"url": "https://example.test/backup-demonstration"},
            )
            if analysis.status_code != 200:
                raise RuntimeError("Synthetic passive analysis failed")
            analysis_id = str(analysis.json()["analysis_id"])

            registration = client.post(
                "/api/v1/auth/register",
                json={"email": EMAIL, "password": credentials.password},
            )
            if registration.status_code != 202 or mailer.messages:
                raise RuntimeError("Synthetic registration failed")
            verification_request = client.post(
                "/api/v1/auth/email-verification/request",
                json={"email": EMAIL},
            )
            if verification_request.status_code != 202 or len(mailer.messages) != 1:
                raise RuntimeError("Synthetic verification request failed")
            verification_token = _mail_token(mailer.messages[-1])
            login = client.post(
                "/api/v1/auth/native/login",
                json={"email": EMAIL, "password": credentials.password},
            )
            if login.status_code != 200:
                raise RuntimeError("Synthetic login failed")
            authenticated_token = str(login.json()["access_token"])
            headers = {
                "Authorization": f"Bearer {authenticated_token}",
                "X-Anonymous-Authorization": f"Bearer {anonymous_token}",
                "Idempotency-Key": "backup_transfer_key_000000000001",
            }
            transfer = client.post(
                "/api/v1/transfer",
                headers=headers,
                json={"analysis_ids": [analysis_id]},
            )
            if transfer.status_code != 200:
                raise RuntimeError("Synthetic transfer failed")

            check = client.get(
                f"/api/v1/analyses/{analysis_id}/knowledge-check",
                headers=headers,
            )
            if check.status_code != 200:
                raise RuntimeError("Synthetic Knowledge Check failed")
            check_value = check.json()
            answer = client.post(
                f"/api/v1/analyses/{analysis_id}/knowledge-check/answer",
                headers=headers,
                json={
                    "check_id": check_value["check_id"],
                    "selected_answer_id": check_value["options"][0]["answer_id"],
                },
            )
            if answer.status_code != 200:
                raise RuntimeError("Synthetic Knowledge Check answer failed")
            reset = client.post(
                "/api/v1/auth/password-reset/request",
                json={"email": EMAIL},
            )
            if reset.status_code != 202 or len(mailer.messages) != 2:
                raise RuntimeError("Synthetic reset request failed")
            reset_token = _mail_token(mailer.messages[-1])
    finally:
        database.dispose()
    return SeedState(
        authenticated_token=authenticated_token,
        verification_token=verification_token,
        reset_token=reset_token,
        analysis_id=analysis_id,
    )


def _evidence(values: dict[str, str], database_name: str) -> DatabaseEvidence:
    with psycopg.connect(
        host="127.0.0.1",
        port=int(values["POSTGRES_PORT"]),
        user=values["POSTGRES_USER"],
        password=values["POSTGRES_PASSWORD"],
        dbname=database_name,
        connect_timeout=5,
    ) as connection:
        revision_row = connection.execute(
            "SELECT version_num FROM alembic_version"
        ).fetchone()
        if revision_row is None:
            raise RuntimeError("Migration revision is missing")
        constraints = frozenset(
            str(row[0])
            for row in connection.execute(
                "SELECT conname FROM pg_constraint "
                "WHERE connamespace = 'public'::regnamespace"
            ).fetchall()
        )
        if not EXPECTED_CONSTRAINTS.issubset(constraints):
            raise RuntimeError("Expected database constraints are missing")
        row_counts: dict[str, int] = {}
        for table in TABLES:
            row = connection.execute(
                sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table))
            ).fetchone()
            if row is None:
                raise RuntimeError("Synthetic row count query failed")
            row_counts[table] = int(row[0])
        if row_counts["users"] != 1 or row_counts["analyses"] != 1:
            raise RuntimeError("Synthetic source contains unexpected account data")
        orphan_row = connection.execute(
            "SELECT count(*) FROM analyses WHERE "
            "num_nonnulls(anonymous_session_id, authenticated_session_id, "
            "saved_user_id) <> 1"
        ).fetchone()
        if orphan_row is None:
            raise RuntimeError("Synthetic ownership query failed")
        orphan_count = int(orphan_row[0])
        if orphan_count != 0:
            raise RuntimeError("Analysis ownership invariant failed")
        digest_row = connection.execute(
            "SELECT (SELECT count(*) FROM sessions "
            "WHERE octet_length(credential_digest) <> 32) + "
            "(SELECT count(*) FROM account_tokens "
            "WHERE octet_length(token_digest) <> 32)"
        ).fetchone()
        if digest_row is None:
            raise RuntimeError("Synthetic credential query failed")
        unsafe_digest_count = int(digest_row[0])
        if unsafe_digest_count != 0:
            raise RuntimeError("Credential digest invariant failed")
        snapshots = " ".join(
            str(row[0])
            for row in connection.execute("SELECT snapshot::text FROM analyses")
        ).casefold()
        for forbidden in (EMAIL, "backup-demonstration", "https://"):
            if forbidden.casefold() in snapshots:
                raise RuntimeError("Raw synthetic input entered minimized metadata")
    return DatabaseEvidence(
        revision=str(revision_row[0]),
        constraints=constraints,
        row_counts=row_counts,
    )


def _docker_executable() -> Path:
    configured = os.environ.get("DOCKER_EXECUTABLE")
    candidate = (
        Path(configured)
        if configured
        else Path(os.environ["LOCALAPPDATA"])
        / "Programs"
        / "DockerDesktop"
        / "resources"
        / "bin"
        / "docker.exe"
    )
    if not candidate.is_file():
        raise RuntimeError("Docker CLI was not found")
    return candidate


def _dump_and_restore(
    values: dict[str, str],
    source_name: str,
    restore_name: str,
    dump_path: Path,
) -> None:
    docker = str(_docker_executable())
    with dump_path.open("wb") as stream:
        dumped = subprocess.run(  # nosec B603
            [
                docker,
                "exec",
                CONTAINER_NAME,
                "pg_dump",
                "--format=custom",
                "--no-owner",
                "--no-acl",
                "--username",
                values["POSTGRES_USER"],
                "--dbname",
                source_name,
            ],
            stdout=stream,
            check=False,
        )
    if dumped.returncode != 0 or dump_path.stat().st_size == 0:
        raise RuntimeError("Synthetic database dump failed")
    with dump_path.open("rb") as stream:
        restored = subprocess.run(  # nosec B603
            [
                docker,
                "exec",
                "--interactive",
                CONTAINER_NAME,
                "pg_restore",
                "--exit-on-error",
                "--no-owner",
                "--no-acl",
                "--username",
                values["POSTGRES_USER"],
                "--dbname",
                restore_name,
            ],
            stdin=stream,
            check=False,
        )
    if restored.returncode != 0:
        raise RuntimeError("Synthetic database restore failed")


def _verify_restored_access(
    database_url: str,
    state: SeedState,
    credentials: SyntheticCredentials,
) -> None:
    database = Database(database_url)
    try:
        with TestClient(
            create_app(
                settings=_settings(database_url, credentials),
                database=database,
                mail_provider=RecordingMailProvider(),
            )
        ) as client:
            headers = {"Authorization": f"Bearer {state.authenticated_token}"}
            current = client.get("/api/v1/auth/native/me", headers=headers)
            history = client.get("/api/v1/history", headers=headers)
            progress = client.get("/api/v1/progress", headers=headers)
            if current.status_code != 200 or history.status_code != 200:
                raise RuntimeError("Restored session or ownership access failed")
            if history.json()["analyses"][0]["analysis_id"] != state.analysis_id:
                raise RuntimeError("Restored analysis ownership mismatch")
            if progress.status_code != 200 or progress.json()["total_attempts"] != 1:
                raise RuntimeError("Restored learning progress mismatch")
            verification = client.post(
                "/api/v1/auth/email-verification/complete",
                json={"token": state.verification_token},
            )
            if verification.status_code != 200:
                raise RuntimeError("Restored verification token failed")
            reset = client.post(
                "/api/v1/auth/password-reset/complete",
                json={
                    "token": state.reset_token,
                    "new_password": credentials.new_password,
                },
            )
            if reset.status_code != 200:
                raise RuntimeError("Restored password-reset token failed")
            if client.get("/api/v1/auth/native/me", headers=headers).status_code != 401:
                raise RuntimeError("Restored reset did not revoke the prior session")
            login = client.post(
                "/api/v1/auth/native/login",
                json={"email": EMAIL, "password": credentials.new_password},
            )
            if login.status_code != 200 or not login.json()["user"]["email_verified"]:
                raise RuntimeError("Restored account lifecycle verification failed")
    finally:
        database.dispose()


def main() -> int:
    values = _read_environment()
    credentials = SyntheticCredentials(
        auth_secret=secrets.token_urlsafe(32),
        rate_secret=secrets.token_urlsafe(32),
        password=f"backup-{secrets.token_urlsafe(24)}",
        new_password=f"restored-{secrets.token_urlsafe(24)}",
    )
    suffix = uuid4().hex[:8]
    source_name = f"quishguard_backup_source_{suffix}"
    restore_name = f"quishguard_backup_restore_{suffix}"
    TEMP_ROOT.mkdir(exist_ok=True)
    dump_deleted = False
    source_created = False
    restore_created = False
    dump_path: Path | None = None
    try:
        _create_database(values, source_name)
        source_created = True
        source_url = _database_url(values, source_name)
        _migrate(source_url)
        state = _seed(source_url, credentials)
        source_evidence = _evidence(values, source_name)

        _create_database(values, restore_name)
        restore_created = True
        with tempfile.TemporaryDirectory(
            prefix="backup-restore-",
            dir=TEMP_ROOT,
        ) as temporary_directory:
            dump_path = Path(temporary_directory) / "synthetic.dump"
            _dump_and_restore(
                values,
                source_name,
                restore_name,
                dump_path,
            )
            restored_evidence = _evidence(values, restore_name)
            if source_evidence != restored_evidence:
                raise RuntimeError("Restored revision, constraints, or rows differ")
            _verify_restored_access(
                _database_url(values, restore_name),
                state,
                credentials,
            )
        dump_deleted = dump_path is not None and not dump_path.exists()
        if not dump_deleted:
            raise RuntimeError("Synthetic dump cleanup failed")
        print(f"revision={source_evidence.revision}")
        print(
            "row_counts="
            + ",".join(f"{name}:{source_evidence.row_counts[name]}" for name in TABLES)
        )
        print(f"constraints_verified={len(EXPECTED_CONSTRAINTS)}")
        print("ownership_and_access=verified")
        print("sessions_and_tokens=verified")
        print("minimized_metadata=verified")
        print("dump_deleted=true")
        return 0
    finally:
        if restore_created:
            _drop_database(values, restore_name)
        if source_created:
            _drop_database(values, source_name)
        if dump_path is not None and dump_path.exists():
            dump_path.unlink()


if __name__ == "__main__":
    raise SystemExit(main())
