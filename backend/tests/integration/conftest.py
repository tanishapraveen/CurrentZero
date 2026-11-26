"""Real PostgreSQL fixtures; the runner supplies an isolated database URL."""

from __future__ import annotations

import os
from collections.abc import Iterator
from dataclasses import dataclass, field

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.mailer import AccountMail
from security_analyzer_v1.config import AppEnvironment, Settings
from security_analyzer_v1.main import create_app
from security_analyzer_v1.persistence.database import Database


@dataclass
class RecordingMailProvider:
    messages: list[AccountMail] = field(default_factory=list)

    def send(self, message: AccountMail) -> None:
        self.messages.append(message)


@pytest.fixture(scope="session")
def postgres_engine() -> Iterator[Engine]:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("isolated PostgreSQL runner was not used")
    engine = create_engine(database_url, hide_parameters=True)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def postgres_session(postgres_engine: Engine) -> Iterator[Session]:
    connection = postgres_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, expire_on_commit=False)
    try:
        yield session
    finally:
        session.close()
        if transaction.is_active:
            transaction.rollback()
        connection.close()


@pytest.fixture
def account_client() -> Iterator[tuple[TestClient, RecordingMailProvider, Database]]:
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("isolated PostgreSQL runner was not used")
    database = Database(database_url)
    mailer = RecordingMailProvider()
    settings = Settings.model_validate(
        {
            "app_environment": AppEnvironment.TESTING,
            "cors_allowed_origins": ["http://localhost:7357"],
            "enable_account_system": True,
            "enable_v2_learning_studio": True,
            "database_url": database_url,
            "auth_session_secret": "account-test-secret-000000000000000000000000",
            "rate_limit_secret": "limiter-test-secret-000000000000000000000000",
        }
    )
    with TestClient(
        create_app(settings=settings, database=database, mail_provider=mailer)
    ) as client:
        yield client, mailer, database
    with database.engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE TABLE security_audit_events, rate_limit_windows, "
                "learning_concept_evidence, learning_activity_progress, "
                "knowledge_check_attempts, analyses, transfer_operations, "
                "topic_progress, account_tokens, sessions, users CASCADE"
            )
        )
    database.dispose()
