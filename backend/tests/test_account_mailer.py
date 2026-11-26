"""The SMTP adapter sends bounded messages without alternate persistence."""

from email.message import EmailMessage
from typing import Self

from pytest import MonkeyPatch

from security_analyzer_v1.accounts.mailer import AccountMail, SmtpMailProvider


class RecordingSmtp:
    created: "RecordingSmtp | None" = None

    def __init__(self, host: str, port: int, *, timeout: int) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout
        self.payload: EmailMessage | None = None
        RecordingSmtp.created = self

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def send_message(self, payload: EmailMessage) -> None:
        self.payload = payload


def test_smtp_provider_places_one_time_content_only_in_message_body(
    monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setattr("smtplib.SMTP", RecordingSmtp)
    provider = SmtpMailProvider(
        host="127.0.0.1",
        port=41025,
        sender="no-reply@quishguard.invalid",
    )
    provider.send(
        AccountMail(
            recipient="student@example.test",
            subject="One-time code",
            body="AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
        )
    )

    client = RecordingSmtp.created
    assert client is not None
    assert client.host == "127.0.0.1"
    assert client.port == 41025
    assert client.timeout == 5
    assert client.payload is not None
    assert client.payload["To"] == "student@example.test"
    assert "AAAAAAAA" in client.payload.get_content()
