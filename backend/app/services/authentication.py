"""
AuthenticationService.

Traces to: Milestone M1B ("All authentication flows must pass through
Authentication Services. No business module may directly verify JWT.").
This is that single choke point — login, refresh, logout, and (CR-008)
password creation/change all live here, and nowhere else in the
codebase constructs or verifies a token, hashes a password, or checks
lockout state outside this service.

DECISION: refresh tokens are hashed with SHA-256 before persistence, NOT
with PasswordService's Argon2id/bcrypt. This is a deliberate, different
choice from password hashing, not an inconsistency: a JWT refresh token
already carries far more entropy than a human-chosen password, so it
isn't vulnerable to the offline brute-force attack that slow, memory-hard
password hashing defends against. A fast hash is the right tool here —
this lookup runs on every refresh request, and using a deliberately slow
algorithm would only cost latency without adding real security for a
high-entropy secret.

CR-008 (RC-1 remediation, SEC-002): `login()` now checks `locked_until`
before attempting password verification, tracks `failed_login_count`,
locks the credential for a configurable duration once a configurable
threshold is reached, and resets the counter on the next successful
login. Every failed attempt, lockout, and lockout-expiry is logged via
the existing structured logging framework (app/core/logging.py) at
WARNING level — audit visibility without a new database table, since
CR-008 asked for logging, not a new audit-log entity.
"""

import hashlib
from datetime import UTC, datetime, timedelta

from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models.app_user import AppUser
from app.models.auth_credential import AuthCredential
from app.models.user_session import UserSession
from app.repositories.app_user import AppUserRepository
from app.repositories.auth_credential import AuthCredentialRepository
from app.repositories.user_session import UserSessionRepository
from app.services.password import PasswordService
from app.services.password_policy import PasswordPolicyService

logger = get_logger(__name__)


class InvalidCredentialsError(Exception):
    """Raised for any login failure — wrong email, wrong password, no
    password credential on file, an inactive account, or an account
    currently locked out (CR-008). Deliberately undifferentiated: the
    API layer returns the same generic message for all of these, so a
    caller can't use error specifics to enumerate valid email addresses
    or discover lockout state (a standard authentication security
    practice, not an oversight in error handling)."""


class InvalidRefreshTokenError(Exception):
    """Raised when a refresh token is expired, revoked, malformed, or
    simply doesn't match any persisted session."""


class TokenPair:
    """The two tokens issued together at login or refresh."""

    def __init__(self, access_token: str, refresh_token: str) -> None:
        self.access_token = access_token
        self.refresh_token = refresh_token


def _hash_token(raw_token: str) -> str:
    """See module docstring DECISION — SHA-256, not PasswordService,
    and deliberately so."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


class AuthenticationService:
    """
    Depends on injected repositories only (Coding Standards Section 13)
    — every dependency arrives via the constructor, nothing is
    self-instantiated or reached from global state.
    """

    def __init__(
        self,
        app_user_repository: AppUserRepository,
        auth_credential_repository: AuthCredentialRepository,
        user_session_repository: UserSessionRepository,
    ) -> None:
        self.app_user_repository = app_user_repository
        self.auth_credential_repository = auth_credential_repository
        self.user_session_repository = user_session_repository

    def login(self, email: str, password: str, tenant_id: str) -> TokenPair:
        """
        Validates credentials and issues a token pair. Every failure
        path raises the same `InvalidCredentialsError` — see that
        exception's own docstring for why. CR-008: checks lockout state
        first, tracks failed attempts, locks after a configurable
        threshold, resets on success.
        """
        user = self.app_user_repository.get_by_email(email)
        if user is None or user.status != "active":
            raise InvalidCredentialsError("Invalid email or password.")

        credential = self.auth_credential_repository.get_by_user_and_provider(
            user.id, auth_provider="password"
        )
        if credential is None or credential.credential_secret is None:
            raise InvalidCredentialsError("Invalid email or password.")

        self._check_and_clear_expired_lock(credential, email, tenant_id)
        if credential.locked_until is not None:
            raise InvalidCredentialsError("Invalid email or password.")

        if not PasswordService.verify_password(password, credential.credential_secret):
            self._record_failed_attempt(credential, email, tenant_id)
            raise InvalidCredentialsError("Invalid email or password.")

        if PasswordService.needs_rehash(credential.credential_secret):
            credential.credential_secret = PasswordService.hash_password(password)

        credential.failed_login_count = 0

        return self._issue_token_pair(user, tenant_id)

    def set_password(self, user_id: str, plain_password: str) -> None:
        """
        Validates `plain_password` against the configured policy
        (CR-008), then creates or updates the user's password
        `AuthCredential` — the single path both initial password
        creation and password change go through, so policy enforcement
        can never be bypassed by one caller and not another.
        """
        PasswordPolicyService.validate(plain_password)
        hashed = PasswordService.hash_password(plain_password)

        existing = self.auth_credential_repository.get_by_user_and_provider(
            user_id, auth_provider="password"
        )
        if existing is not None:
            existing.credential_secret = hashed
            existing.failed_login_count = 0
            existing.locked_until = None
        else:
            self.auth_credential_repository.add(
                AuthCredential(user_id=user_id, auth_provider="password", credential_secret=hashed)
            )

    def change_password(self, user_id: str, old_password: str, new_password: str) -> None:
        """
        Self-service password change: requires the current password
        (standard re-authentication practice for a sensitive operation),
        then delegates to `set_password` for the actual policy
        validation and hash update — no duplicated logic between
        "set for the first time" and "change an existing one," since
        they're the same operation once the old-password check passes.
        """
        credential = self.auth_credential_repository.get_by_user_and_provider(
            user_id, auth_provider="password"
        )
        if credential is None or credential.credential_secret is None:
            raise InvalidCredentialsError("Invalid email or password.")
        if not PasswordService.verify_password(old_password, credential.credential_secret):
            raise InvalidCredentialsError("Invalid email or password.")

        self.set_password(user_id, new_password)

    def refresh(self, refresh_token: str, tenant_id: str) -> TokenPair:
        """
        Verifies a refresh token's signature/expiry/type, then checks it
        against the persisted, revocable `UserSession` record — the one
        point revocation is actually enforceable (app/models/user_session.py's
        own DECISION on why). On success, rotates the refresh token:
        the old session is revoked, a new one issued — never returned
        for reuse, per standard refresh-token-rotation practice.
        """
        payload = decode_token(refresh_token, expected_type="refresh")
        token_hash = _hash_token(refresh_token)
        session = self.user_session_repository.get_valid_by_token_hash(token_hash)
        if session is None:
            raise InvalidRefreshTokenError("Refresh token is invalid, expired, or revoked.")

        user = self.app_user_repository.get_by_id(session.user_id)
        if user is None or user.status != "active":
            raise InvalidRefreshTokenError("Associated user is no longer active.")

        self.user_session_repository.revoke(session)
        return self._issue_token_pair(user, tenant_id)

    def logout(self, refresh_token: str) -> None:
        """
        Revokes the session backing this refresh token. Idempotent —
        logging out an already-invalid or already-revoked token succeeds
        silently rather than erroring, standard logout-endpoint practice.
        """
        token_hash = _hash_token(refresh_token)
        session = self.user_session_repository.get_valid_by_token_hash(token_hash)
        if session is not None:
            self.user_session_repository.revoke(session)

    def _issue_token_pair(self, user: AppUser, tenant_id: str) -> TokenPair:
        """Shared by login and refresh — the one place a token pair is
        actually constructed and persisted (Coding Standards Section 1,
        no duplicated logic)."""
        settings = get_settings()
        access_token = create_access_token(subject=str(user.id), tenant_id=tenant_id)
        refresh_token = create_refresh_token(subject=str(user.id), tenant_id=tenant_id)

        session = UserSession(
            user_id=user.id,
            token_hash=_hash_token(refresh_token),
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days),
        )
        self.user_session_repository.add(session)

        return TokenPair(access_token=access_token, refresh_token=refresh_token)

    def _check_and_clear_expired_lock(
        self, credential: AuthCredential, email: str, tenant_id: str
    ) -> None:
        """
        CR-008: if `locked_until` has passed, clears it and logs the
        auto-unlock — the configurable lockout *duration* is the unlock
        mechanism itself (no manual admin-unlock endpoint was requested
        or built; time-based expiry is the only unlock path in this
        CR's scope).
        """
        if credential.locked_until is not None and credential.locked_until <= datetime.now(UTC):
            credential.locked_until = None
            credential.failed_login_count = 0
            logger.warning(
                "account lockout expired, auto-unlocked",
                extra={"extra_fields": {"email": email, "tenant_id": tenant_id}},
            )

    def _record_failed_attempt(
        self, credential: AuthCredential, email: str, tenant_id: str
    ) -> None:
        """CR-008: increments the failed-attempt counter and locks the
        credential once the configurable threshold is reached. Both the
        attempt and (if it happens) the lockout are logged."""
        settings = get_settings()
        credential.failed_login_count += 1
        logger.warning(
            "failed login attempt",
            extra={
                "extra_fields": {
                    "email": email,
                    "tenant_id": tenant_id,
                    "failed_login_count": credential.failed_login_count,
                }
            },
        )
        if credential.failed_login_count >= settings.failed_login_lockout_threshold:
            credential.locked_until = datetime.now(UTC) + timedelta(
                minutes=settings.failed_login_lockout_duration_minutes
            )
            logger.warning(
                "account locked after repeated failed login attempts",
                extra={
                    "extra_fields": {
                        "email": email,
                        "tenant_id": tenant_id,
                        "locked_until": credential.locked_until.isoformat(),
                    }
                },
            )
