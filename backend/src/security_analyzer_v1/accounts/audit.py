"""Minimal allowlisted security audit events with keyed pseudonyms only."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.security import TokenSecurity
from security_analyzer_v1.persistence.models import SecurityAuditEventRecord


class SecurityAuditService:
    def __init__(self, *, security: TokenSecurity, retention_seconds: int) -> None:
        self._security = security
        self._retention_seconds = retention_seconds

    def record(
        self,
        session: Session,
        *,
        category: str,
        outcome: str,
        subject: str | None = None,
        now: datetime | None = None,
    ) -> None:
        current = now or datetime.now(UTC)
        session.add(
            SecurityAuditEventRecord(
                category=category,
                outcome=outcome,
                subject_pseudonym=(
                    self._security.pseudonym("audit", subject)
                    if subject is not None
                    else None
                ),
                expires_at=current + timedelta(seconds=self._retention_seconds),
            )
        )
