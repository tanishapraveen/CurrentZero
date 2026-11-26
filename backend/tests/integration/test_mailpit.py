"""Optional localhost-only Mailpit delivery integration test."""

from __future__ import annotations

import json
import os
from urllib.request import urlopen
from uuid import uuid4

import pytest

from security_analyzer_v1.accounts.mailer import AccountMail, SmtpMailProvider


@pytest.mark.local_services
def test_smtp_delivery_reaches_local_mailpit() -> None:
    if os.environ.get("RUN_LOCAL_SERVICE_TESTS") != "1":
        pytest.skip("local service acceptance was not requested")
    subject = f"QuishGuard acceptance {uuid4().hex}"
    SmtpMailProvider(
        host="127.0.0.1",
        port=41025,
        sender="no-reply@quishguard.invalid",
    ).send(
        AccountMail(
            recipient="student@example.test",
            subject=subject,
            body="Local test delivery with no private user content.",
        )
    )
    with urlopen("http://127.0.0.1:48025/api/v1/messages", timeout=5) as response:
        payload = json.load(response)
    messages = payload.get("messages", [])
    assert any(message.get("Subject") == subject for message in messages)
