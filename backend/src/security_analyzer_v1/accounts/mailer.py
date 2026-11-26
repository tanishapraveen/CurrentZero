"""Development SMTP mail boundary; tokens are sent only in message bodies."""

from __future__ import annotations

import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from typing import Protocol


@dataclass(frozen=True, slots=True)
class AccountMail:
    recipient: str
    subject: str
    body: str


class MailProvider(Protocol):
    def send(self, message: AccountMail) -> None:
        """Deliver one bounded account message without logging its body."""


class SmtpMailProvider:
    def __init__(self, *, host: str, port: int, sender: str) -> None:
        self._host = host
        self._port = port
        self._sender = sender

    def send(self, message: AccountMail) -> None:
        payload = EmailMessage()
        payload["From"] = self._sender
        payload["To"] = message.recipient
        payload["Subject"] = message.subject
        payload.set_content(message.body)
        with smtplib.SMTP(self._host, self._port, timeout=5) as client:
            client.send_message(payload)
