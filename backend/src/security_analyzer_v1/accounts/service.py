"""Account workflows over exact-input security and transaction repositories."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from security_analyzer_v1.accounts.audit import SecurityAuditService
from security_analyzer_v1.accounts.mailer import AccountMail, MailProvider
from security_analyzer_v1.accounts.schemas import UserSummary
from security_analyzer_v1.accounts.security import (
    EmailNormalizationError,
    PasswordService,
    TokenSecurity,
    normalize_email,
)
from security_analyzer_v1.persistence.models import (
    AccountTokenRecord,
    SessionRecord,
    UserRecord,
)
from security_analyzer_v1.persistence.repositories import (
    AccountTokenRepository,
    SessionRepository,
    UserRepository,
)
from security_analyzer_v1.product_identity import PRODUCT_DISPLAY_NAME


class AuthenticationFailed(RuntimeError):
    pass


class ActionTokenInvalid(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class SessionGrant:
    record: SessionRecord
    credential: str
    csrf_token: str | None


class AccountService:
    def __init__(
        self,
        *,
        passwords: PasswordService,
        tokens: TokenSecurity,
        mailer: MailProvider,
        audit: SecurityAuditService,
        anonymous_ttl_seconds: int,
        authenticated_ttl_seconds: int,
        verification_ttl_seconds: int,
        reset_ttl_seconds: int,
    ) -> None:
        self._passwords = passwords
        self._tokens = tokens
        self._mailer = mailer
        self._audit = audit
        self._anonymous_ttl_seconds = anonymous_ttl_seconds
        self._authenticated_ttl_seconds = authenticated_ttl_seconds
        self._verification_ttl_seconds = verification_ttl_seconds
        self._reset_ttl_seconds = reset_ttl_seconds

    def create_anonymous_session(
        self,
        session: Session,
        *,
        transport: str,
        now: datetime | None = None,
    ) -> SessionGrant:
        return self._create_session(
            session,
            transport=transport,
            user_id=None,
            ttl_seconds=self._anonymous_ttl_seconds,
            now=now,
        )

    def register(
        self,
        session: Session,
        *,
        email: str,
        password: str,
        now: datetime | None = None,
    ) -> None:
        normalized = normalize_email(email)
        password_hash = self._passwords.hash(password)
        users = UserRepository(session)
        if users.by_normalized_email(normalized.comparison) is not None:
            return
        user = UserRecord(
            email_display=normalized.display,
            email_normalized=normalized.comparison,
            password_hash=password_hash,
        )
        users.add(user)
        session.flush()

    def request_verification_message(
        self,
        session: Session,
        *,
        email: str,
        now: datetime | None = None,
    ) -> None:
        current = now or datetime.now(UTC)
        try:
            normalized = normalize_email(email)
        except EmailNormalizationError:
            return
        user = UserRepository(session).by_normalized_email(normalized.comparison)
        if user is None or user.email_verified_at is not None:
            return
        token = self._issue_account_token(
            session,
            user=user,
            purpose="email_verification",
            ttl_seconds=self._verification_ttl_seconds,
            now=current,
        )
        self._mailer.send(
            self._verification_mail(recipient=user.email_display, token=token)
        )

    @staticmethod
    def _verification_mail(*, recipient: str, token: str) -> AccountMail:
        return AccountMail(
            recipient=recipient,
            subject=f"{PRODUCT_DISPLAY_NAME} verification code",
            body=(
                f"Enter this one-time verification code in {PRODUCT_DISPLAY_NAME}. "
                "Do not share it with anyone:\n\n"
                f"{token}\n\n"
                "If you did not request this, you can ignore this message."
            ),
        )

    def login(
        self,
        session: Session,
        *,
        email: str,
        password: str,
        transport: str,
        sessions_to_revoke: tuple[SessionRecord, ...] = (),
        now: datetime | None = None,
    ) -> tuple[SessionGrant, UserRecord]:
        current = now or datetime.now(UTC)
        try:
            normalized = normalize_email(email)
        except EmailNormalizationError:
            normalized = None
        user = (
            UserRepository(session).by_normalized_email(normalized.comparison)
            if normalized is not None
            else None
        )
        if not self._passwords.verify(
            user.password_hash if user is not None else None,
            password,
        ):
            self._audit.record(
                session,
                category="login_failure",
                outcome="generic_failure",
                subject=normalized.comparison if normalized is not None else None,
                now=current,
            )
            raise AuthenticationFailed
        if user is None:  # pragma: no cover - verification invariant
            raise AuthenticationFailed
        if self._passwords.needs_rehash(user.password_hash):
            user.password_hash = self._passwords.hash(password)
        session_repository = SessionRepository(session)
        for prior in sessions_to_revoke:
            session_repository.revoke(prior, now=current)
        grant = self._create_session(
            session,
            transport=transport,
            user_id=user.id,
            ttl_seconds=self._authenticated_ttl_seconds,
            now=current,
        )
        self._audit.record(
            session,
            category="login_success",
            outcome="success",
            subject=str(user.id),
            now=current,
        )
        return grant, user

    def resolve_session(
        self,
        session: Session,
        *,
        credential: str | None,
        transport: str,
        required_kind: str | None = None,
        now: datetime | None = None,
    ) -> SessionRecord | None:
        if credential is None:
            return None
        record = SessionRepository(session).active_by_digest(
            self._tokens.digest("session", credential),
            transport=transport,
            now=now,
        )
        if record is None or (
            required_kind is not None and record.session_kind != required_kind
        ):
            return None
        return record

    def validate_csrf(self, record: SessionRecord, token: str | None) -> bool:
        return bool(
            token
            and record.transport == "web"
            and record.csrf_digest is not None
            and self._tokens.matches("csrf", token, record.csrf_digest)
        )

    def refresh_csrf(self, record: SessionRecord) -> str:
        if record.transport != "web":
            raise ValueError("CSRF tokens belong only to Web sessions")
        token = self._tokens.new_token()
        record.csrf_digest = self._tokens.digest("csrf", token)
        return token

    def logout(
        self,
        session: Session,
        *,
        record: SessionRecord,
        now: datetime | None = None,
    ) -> None:
        current = now or datetime.now(UTC)
        SessionRepository(session).revoke(record, now=current)
        self._audit.record(
            session,
            category="logout",
            outcome="success",
            subject=str(record.user_id) if record.user_id is not None else None,
            now=current,
        )

    def request_password_reset(
        self,
        session: Session,
        *,
        email: str,
        now: datetime | None = None,
    ) -> None:
        current = now or datetime.now(UTC)
        try:
            normalized = normalize_email(email)
        except EmailNormalizationError:
            return
        user = UserRepository(session).by_normalized_email(normalized.comparison)
        if user is None:
            return
        token = self._issue_account_token(
            session,
            user=user,
            purpose="password_reset",
            ttl_seconds=self._reset_ttl_seconds,
            now=current,
        )
        self._mailer.send(
            AccountMail(
                recipient=user.email_display,
                subject=f"{PRODUCT_DISPLAY_NAME} password reset code",
                body=(
                    "Enter this one-time password reset code in "
                    f"{PRODUCT_DISPLAY_NAME}. "
                    "Do not share it with anyone:\n\n"
                    f"{token}\n\n"
                    "If you did not request this, you can ignore this message."
                ),
            )
        )

    def complete_password_reset(
        self,
        session: Session,
        *,
        raw_token: str,
        new_password: str,
        now: datetime | None = None,
    ) -> None:
        current = now or datetime.now(UTC)
        token = AccountTokenRepository(session).consume_active(
            self._tokens.digest("password_reset", raw_token),
            purpose="password_reset",
            now=current,
        )
        if token is None:
            raise ActionTokenInvalid
        user = UserRepository(session).by_id(token.user_id)
        if user is None:  # pragma: no cover - foreign key invariant
            raise ActionTokenInvalid
        user.password_hash = self._passwords.hash(new_password)
        SessionRepository(session).revoke_user_sessions(user.id, now=current)
        self._audit.record(
            session,
            category="password_reset_completion",
            outcome="success",
            subject=str(user.id),
            now=current,
        )

    def complete_verification(
        self,
        session: Session,
        *,
        raw_token: str,
        now: datetime | None = None,
    ) -> None:
        current = now or datetime.now(UTC)
        token = AccountTokenRepository(session).consume_active(
            self._tokens.digest("email_verification", raw_token),
            purpose="email_verification",
            now=current,
        )
        if token is None:
            raise ActionTokenInvalid
        user = UserRepository(session).by_id(token.user_id)
        if user is None:  # pragma: no cover - foreign key invariant
            raise ActionTokenInvalid
        user.email_verified_at = current
        self._audit.record(
            session,
            category="verification_completion",
            outcome="success",
            subject=str(user.id),
            now=current,
        )

    def delete_account(
        self,
        session: Session,
        *,
        user: UserRecord,
        password: str,
        now: datetime | None = None,
    ) -> None:
        current = now or datetime.now(UTC)
        if not self._passwords.verify(user.password_hash, password):
            raise AuthenticationFailed
        subject = str(user.id)
        UserRepository(session).delete_by_id(user.id)
        self._audit.record(
            session,
            category="account_deletion",
            outcome="success",
            subject=subject,
            now=current,
        )

    @staticmethod
    def user_summary(user: UserRecord) -> UserSummary:
        return UserSummary(
            user_id=user.id,
            email=user.email_display,
            email_verified=user.email_verified_at is not None,
            created_at=user.created_at,
        )

    def _create_session(
        self,
        session: Session,
        *,
        transport: str,
        user_id: UUID | None,
        ttl_seconds: int,
        now: datetime | None,
    ) -> SessionGrant:
        current = now or datetime.now(UTC)
        credential = self._tokens.new_token()
        csrf_token = self._tokens.new_token() if transport == "web" else None
        record = SessionRecord(
            user_id=user_id,
            session_kind="authenticated" if user_id is not None else "anonymous",
            transport=transport,
            credential_digest=self._tokens.digest("session", credential),
            csrf_digest=(
                self._tokens.digest("csrf", csrf_token)
                if csrf_token is not None
                else None
            ),
            expires_at=current + timedelta(seconds=ttl_seconds),
        )
        SessionRepository(session).add(record)
        session.flush()
        return SessionGrant(
            record=record,
            credential=credential,
            csrf_token=csrf_token,
        )

    def _issue_account_token(
        self,
        session: Session,
        *,
        user: UserRecord,
        purpose: str,
        ttl_seconds: int,
        now: datetime,
    ) -> str:
        tokens = AccountTokenRepository(session)
        tokens.invalidate_for_user(user.id, purpose=purpose, now=now)
        raw_token = self._tokens.new_token()
        tokens.add(
            AccountTokenRecord(
                user_id=user.id,
                purpose=purpose,
                token_digest=self._tokens.digest(purpose, raw_token),
                expires_at=now + timedelta(seconds=ttl_seconds),
            )
        )
        return raw_token
