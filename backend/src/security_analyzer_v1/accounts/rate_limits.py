"""PostgreSQL fixed-window limits using purpose-separated HMAC subjects."""

from __future__ import annotations

import hashlib
import hmac
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from security_analyzer_v1.persistence.models import RateLimitWindowRecord


class RateLimitExceeded(RuntimeError):
    def __init__(self, *, retry_after_seconds: int = 60) -> None:
        super().__init__("Request limit reached")
        self.retry_after_seconds = retry_after_seconds


_LIMITS: dict[str, tuple[int, int]] = {
    "anonymous_bootstrap": (30, 300),
    "registration": (5, 900),
    "login_ip": (10, 300),
    "login_account": (10, 300),
    "password_reset": (5, 900),
    "verification_message": (5, 900),
    "investigator_analysis_minute": (6, 60),
    "investigator_analysis_window": (30, 900),
    "investigator_owner_window": (60, 900),
    "investigator_custom_daily": (10, 86_400),
}


class RateLimiter:
    def __init__(
        self,
        *,
        current_secret: str,
        previous_secret: str | None = None,
        retention_seconds: int = 86_400,
    ) -> None:
        self._current_secret = self._validate_secret(current_secret)
        self._previous_secret = (
            self._validate_secret(previous_secret) if previous_secret else None
        )
        self._retention_seconds = retention_seconds

    @staticmethod
    def _validate_secret(value: str) -> bytes:
        encoded = value.encode("utf-8")
        if len(encoded) < 32:
            raise ValueError("Rate-limit secret must contain at least 32 UTF-8 bytes")
        return encoded

    @staticmethod
    def _digest(key: bytes, purpose: str, subject: str) -> bytes:
        return hmac.new(
            key,
            f"rate-limit:{purpose}:{subject}".encode(),
            hashlib.sha256,
        ).digest()

    def check(
        self,
        session: Session,
        *,
        purpose: str,
        subject: str,
        now: datetime | None = None,
    ) -> None:
        limit, window_seconds = _LIMITS[purpose]
        current = now or datetime.now(UTC)
        epoch = int(current.timestamp())
        window_epoch = epoch - (epoch % window_seconds)
        window_start = datetime.fromtimestamp(window_epoch, UTC)
        expires_at = current + timedelta(seconds=self._retention_seconds)
        current_digest = self._digest(self._current_secret, purpose, subject)
        statement = insert(RateLimitWindowRecord).values(
            purpose=purpose,
            subject_digest=current_digest,
            window_started_at=window_start,
            request_count=1,
            expires_at=expires_at,
        )
        count = session.scalar(
            statement.on_conflict_do_update(
                index_elements=["purpose", "subject_digest", "window_started_at"],
                set_={
                    "request_count": RateLimitWindowRecord.request_count + 1,
                    "expires_at": expires_at,
                },
            ).returning(RateLimitWindowRecord.request_count)
        )
        previous_count = 0
        if self._previous_secret is not None:
            previous_digest = self._digest(self._previous_secret, purpose, subject)
            previous_count = (
                session.scalar(
                    select(func.coalesce(RateLimitWindowRecord.request_count, 0)).where(
                        RateLimitWindowRecord.purpose == purpose,
                        RateLimitWindowRecord.subject_digest == previous_digest,
                        RateLimitWindowRecord.window_started_at == window_start,
                    )
                )
                or 0
            )
        if (count or 0) + previous_count > limit:
            raise RateLimitExceeded(
                retry_after_seconds=max(1, window_epoch + window_seconds - epoch)
            )
