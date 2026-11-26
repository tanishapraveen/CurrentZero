"""Database configuration stays PostgreSQL-only and hides credentials."""

import pytest

from security_analyzer_v1.persistence.database import Database


def test_database_rejects_sqlite_fallback() -> None:
    with pytest.raises(ValueError, match="PostgreSQL"):
        Database("sqlite:///not-approved.db")


def test_database_engine_hides_parameters() -> None:
    database = Database("postgresql+psycopg://student:private@localhost/example")
    try:
        assert database.engine.hide_parameters is True
        assert "private" not in repr(database.engine)
    finally:
        database.dispose()
