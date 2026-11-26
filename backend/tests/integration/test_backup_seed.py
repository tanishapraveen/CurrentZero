"""Backup validation follows the current explicit verification-mail flow."""

import os

import pytest
from fastapi.testclient import TestClient
from scripts.verify_backup_restore import (
    SyntheticCredentials,
    _mail_token,
    _seed,
    _verify_restored_access,
)

from security_analyzer_v1.accounts.mailer import AccountMail
from security_analyzer_v1.persistence.database import Database

from .conftest import RecordingMailProvider


@pytest.mark.parametrize("token", ["-" + "a" * 42, "a" * 42 + "-", "a" * 43])
def test_backup_mail_parser_accepts_the_full_urlsafe_alphabet(token: str) -> None:
    assert (
        _mail_token(AccountMail("test@example.test", "Test", f"Code: {token}")) == token
    )


def test_backup_mail_parser_does_not_truncate_a_longer_value() -> None:
    with pytest.raises(RuntimeError, match="Expected a synthetic one-time code"):
        _mail_token(AccountMail("test@example.test", "Test", "Code: " + "a" * 44))


@pytest.mark.postgres
def test_backup_seed_and_reopened_account_lifecycle(
    account_client: tuple[TestClient, RecordingMailProvider, Database],
) -> None:
    # The fixture supplies isolated database cleanup, never a product database.
    assert account_client[2] is not None
    database_url = os.environ["TEST_DATABASE_URL"]
    credentials = SyntheticCredentials(
        auth_secret="backup-test-auth-000000000000000000000000",
        rate_secret="backup-test-rate-000000000000000000000000",
        password="synthetic backup password",
        new_password="synthetic restored password",
    )
    state = _seed(database_url, credentials)
    assert state.analysis_id
    assert len(state.verification_token) == len(state.reset_token) == 43
    assert state.verification_token != state.reset_token
    # Opens a fresh app/database connection and verifies the saved analysis,
    # verification code, password reset, and prior-session revocation.
    _verify_restored_access(database_url, state, credentials)
