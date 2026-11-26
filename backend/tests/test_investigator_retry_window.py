"""Retry metadata describes the existing fixed window; no limits are relaxed."""

from datetime import UTC, datetime
from types import SimpleNamespace
from typing import cast

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.rate_limits import RateLimiter, RateLimitExceeded


@pytest.mark.parametrize(
    ("purpose", "count", "epoch", "remaining"),
    [
        ("investigator_analysis_minute", 7, 125, 55),
        ("investigator_analysis_minute", 7, 179, 1),
        ("investigator_analysis_window", 31, 125, 775),
        ("investigator_owner_window", 61, 899, 1),
        ("investigator_custom_daily", 11, 125, 86_275),
    ],
)
def test_retry_after_matches_rejected_window(
    purpose: str, count: int, epoch: int, remaining: int
) -> None:
    limiter = RateLimiter(current_secret="synthetic-unit-test-key-not-a-real-secret")
    session = cast(Session, SimpleNamespace(scalar=lambda _query: count))
    with pytest.raises(RateLimitExceeded) as captured:
        limiter.check(
            session,
            purpose=purpose,
            subject="synthetic-owner",
            now=datetime.fromtimestamp(epoch, UTC),
        )
    assert captured.value.retry_after_seconds == remaining
    assert str(captured.value) == "Request limit reached"


def test_retry_header_is_browser_readable_without_wildcard_cors(
    client: TestClient,
) -> None:
    response = client.get("/api/v1/health", headers={"Origin": "http://localhost:7357"})
    assert response.status_code == 200
    assert "Retry-After" in response.headers["access-control-expose-headers"]
    assert response.headers["access-control-allow-origin"] == "http://localhost:7357"
