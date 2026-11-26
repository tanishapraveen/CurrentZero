"""Synchronous PostgreSQL engine and transaction lifecycle."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


class Database:
    """Own an SQLAlchemy engine without ever rendering its credential URL."""

    def __init__(self, database_url: str) -> None:
        if not database_url.startswith(("postgresql+psycopg://", "postgresql://")):
            raise ValueError("Sprint 5 requires a PostgreSQL database URL")
        self.engine: Engine = create_engine(
            database_url,
            pool_pre_ping=True,
            hide_parameters=True,
        )
        self._sessions = sessionmaker(
            bind=self.engine,
            autoflush=False,
            expire_on_commit=False,
        )

    @contextmanager
    def session(self) -> Iterator[Session]:
        session = self._sessions()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    def dispose(self) -> None:
        self.engine.dispose()
