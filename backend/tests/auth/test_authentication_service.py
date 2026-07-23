"""
AuthenticationService tests.

Traces to: Milestone M1B validation requirements — login flow
verification, logout verification, refresh flow verification. Same
fake-repository pattern established in Milestone M1A's service tests —
dependency injection means a fake is all that's needed, no live database.
"""

import uuid
from datetime import UTC, datetime, timedelta

import pytest

from app.core.security import create_refresh_token, decode_token
from app.models.app_user import AppUser
from app.models.auth_credential import AuthCredential
from app.models.user_session import UserSession
from app.services.authentication import (
    AuthenticationService,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)
from app.services.password import PasswordService


class FakeAppUserRepository:
    def __init__(self) -> None:
        self.users: dict[uuid.UUID, AppUser] = {}

    def get_by_email(self, email: str) -> AppUser | None:
        return next((u for u in self.users.values() if u.email.lower() == email.lower()), None)

    def get_by_id(self, entity_id: uuid.UUID) -> AppUser | None:
        return self.users.get(entity_id)

    def add(self, entity: AppUser) -> AppUser:
        entity.id = uuid.uuid4()
        self.users[entity.id] = entity
        return entity


class FakeAuthCredentialRepository:
    def __init__(self) -> None:
        self.credentials: dict[uuid.UUID, AuthCredential] = {}

    def get_by_user_and_provider(
        self, user_id: uuid.UUID, auth_provider: str
    ) -> AuthCredential | None:
        return next(
            (
                c
                for c in self.credentials.values()
                if c.user_id == user_id and c.auth_provider == auth_provider
            ),
            None,
        )

    def add(self, entity: AuthCredential) -> AuthCredential:
        entity.id = uuid.uuid4()
        self.credentials[entity.id] = entity
        return entity


class FakeUserSessionRepository:
    def __init__(self) -> None:
        self.sessions: dict[uuid.UUID, UserSession] = {}

    def add(self, entity: UserSession) -> UserSession:
        entity.id = uuid.uuid4()
        self.sessions[entity.id] = entity
        return entity

    def get_valid_by_token_hash(self, token_hash: str) -> UserSession | None:
        now = datetime.now(UTC)
        return next(
            (
                s
                for s in self.sessions.values()
                if s.token_hash == token_hash and s.revoked_at is None and s.expires_at > now
            ),
            None,
        )

    def revoke(self, entity: UserSession) -> UserSession:
        entity.revoked_at = datetime.now(UTC)
        return entity


@pytest.fixture
def app_user_repo() -> FakeAppUserRepository:
    return FakeAppUserRepository()


@pytest.fixture
def credential_repo() -> FakeAuthCredentialRepository:
    return FakeAuthCredentialRepository()


@pytest.fixture
def session_repo() -> FakeUserSessionRepository:
    return FakeUserSessionRepository()


@pytest.fixture
def service(
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
    session_repo: FakeUserSessionRepository,
) -> AuthenticationService:
    return AuthenticationService(app_user_repo, credential_repo, session_repo)  # type: ignore[arg-type]


def _make_user_with_password(
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
    password: str = "correct horse battery staple",
) -> AppUser:
    user = app_user_repo.add(AppUser(name="Ada Lovelace", email="ada@example.com", status="active"))
    credential_repo.add(
        AuthCredential(
            user_id=user.id, auth_provider="password", credential_secret=PasswordService.hash_password(password)
        )
    )
    return user


def test_login_succeeds_with_correct_credentials(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    _make_user_with_password(app_user_repo, credential_repo)
    tokens = service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")
    assert tokens.access_token
    assert tokens.refresh_token


def test_login_rejects_wrong_password(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    _make_user_with_password(app_user_repo, credential_repo)
    with pytest.raises(InvalidCredentialsError):
        service.login("ada@example.com", "wrong password", tenant_id="tenant-1")


def test_login_rejects_unknown_email(service: AuthenticationService) -> None:
    with pytest.raises(InvalidCredentialsError):
        service.login("nobody@example.com", "anything", tenant_id="tenant-1")


def test_login_rejects_inactive_user(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    user = _make_user_with_password(app_user_repo, credential_repo)
    user.status = "inactive"
    with pytest.raises(InvalidCredentialsError):
        service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")


def test_login_rejects_user_with_no_password_credential(
    service: AuthenticationService, app_user_repo: FakeAppUserRepository
) -> None:
    app_user_repo.add(AppUser(name="SSO Only User", email="sso@example.com", status="active"))
    with pytest.raises(InvalidCredentialsError):
        service.login("sso@example.com", "anything", tenant_id="tenant-1")


def test_refresh_succeeds_with_valid_token(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    _make_user_with_password(app_user_repo, credential_repo)
    login_tokens = service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")
    refreshed = service.refresh(login_tokens.refresh_token, tenant_id="tenant-1")
    assert refreshed.access_token
    assert refreshed.refresh_token != login_tokens.refresh_token  # rotation


def test_refresh_rejects_revoked_token(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    """The core 'reject revoked tokens' security requirement."""
    _make_user_with_password(app_user_repo, credential_repo)
    login_tokens = service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")
    service.logout(login_tokens.refresh_token)
    with pytest.raises(InvalidRefreshTokenError):
        service.refresh(login_tokens.refresh_token, tenant_id="tenant-1")


def test_refresh_token_cannot_be_reused_after_rotation(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    """Refresh-token rotation: once used, the OLD refresh token is
    revoked, even though it was valid moments ago."""
    _make_user_with_password(app_user_repo, credential_repo)
    login_tokens = service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")
    service.refresh(login_tokens.refresh_token, tenant_id="tenant-1")
    with pytest.raises(InvalidRefreshTokenError):
        service.refresh(login_tokens.refresh_token, tenant_id="tenant-1")


def test_refresh_rejects_unknown_token(service: AuthenticationService) -> None:
    fake_token = create_refresh_token(subject=str(uuid.uuid4()), tenant_id="tenant-1")
    with pytest.raises(InvalidRefreshTokenError):
        service.refresh(fake_token, tenant_id="tenant-1")


def test_logout_is_idempotent(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    _make_user_with_password(app_user_repo, credential_repo)
    login_tokens = service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")
    service.logout(login_tokens.refresh_token)
    service.logout(login_tokens.refresh_token)  # second call must not raise


# --- CR-008: failed-login lockout tests ---------------------------------


def test_failed_login_increments_counter(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    user = _make_user_with_password(app_user_repo, credential_repo)
    credential = credential_repo.get_by_user_and_provider(user.id, "password")
    assert credential.failed_login_count == 0

    with pytest.raises(InvalidCredentialsError):
        service.login("ada@example.com", "wrong password", tenant_id="tenant-1")

    assert credential.failed_login_count == 1


def test_successful_login_resets_counter(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    user = _make_user_with_password(app_user_repo, credential_repo)
    credential = credential_repo.get_by_user_and_provider(user.id, "password")
    credential.failed_login_count = 3

    service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")

    assert credential.failed_login_count == 0


def test_account_locked_after_threshold_reached(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    """Default threshold is 5 (Settings.failed_login_lockout_threshold)."""
    _make_user_with_password(app_user_repo, credential_repo)

    for _ in range(5):
        with pytest.raises(InvalidCredentialsError):
            service.login("ada@example.com", "wrong password", tenant_id="tenant-1")

    user = app_user_repo.get_by_email("ada@example.com")
    credential = credential_repo.get_by_user_and_provider(user.id, "password")
    assert credential.locked_until is not None


def test_locked_account_rejects_even_correct_password(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    """The core lockout guarantee: once locked, even the RIGHT password
    is rejected until the lockout duration expires."""
    user = _make_user_with_password(app_user_repo, credential_repo)
    credential = credential_repo.get_by_user_and_provider(user.id, "password")
    credential.locked_until = datetime.now(UTC) + timedelta(minutes=15)

    with pytest.raises(InvalidCredentialsError):
        service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")


def test_lockout_auto_expires_and_allows_login_again(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    """A lockout whose duration has already passed must not block a
    correct-password login — the configurable duration IS the unlock
    mechanism (no manual unlock exists in this CR's scope)."""
    user = _make_user_with_password(app_user_repo, credential_repo)
    credential = credential_repo.get_by_user_and_provider(user.id, "password")
    credential.locked_until = datetime.now(UTC) - timedelta(minutes=1)  # already expired
    credential.failed_login_count = 5

    tokens = service.login("ada@example.com", "correct horse battery staple", tenant_id="tenant-1")

    assert tokens.access_token
    assert credential.locked_until is None
    assert credential.failed_login_count == 0


# --- CR-008: set_password / change_password tests ------------------------


def test_set_password_creates_credential_for_new_user(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    user = app_user_repo.add(AppUser(name="New User", email="new@example.com", status="active"))

    service.set_password(str(user.id), "Valid-Pass1!")

    credential = credential_repo.get_by_user_and_provider(user.id, "password")
    assert credential is not None
    assert PasswordService.verify_password("Valid-Pass1!", credential.credential_secret)


def test_set_password_rejects_weak_password() -> None:
    from app.services.password_policy import PasswordPolicyViolationError

    app_user_repo = FakeAppUserRepository()
    credential_repo = FakeAuthCredentialRepository()
    session_repo = FakeUserSessionRepository()
    service = AuthenticationService(app_user_repo, credential_repo, session_repo)  # type: ignore[arg-type]
    user = app_user_repo.add(AppUser(name="New User", email="new@example.com", status="active"))

    with pytest.raises(PasswordPolicyViolationError):
        service.set_password(str(user.id), "weak")


def test_change_password_requires_correct_old_password(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    user = _make_user_with_password(app_user_repo, credential_repo)

    with pytest.raises(InvalidCredentialsError):
        service.change_password(str(user.id), "wrong old password", "New-Valid-Pass1!")


def test_change_password_succeeds_and_new_password_works(
    service: AuthenticationService,
    app_user_repo: FakeAppUserRepository,
    credential_repo: FakeAuthCredentialRepository,
) -> None:
    user = _make_user_with_password(app_user_repo, credential_repo)

    service.change_password(str(user.id), "correct horse battery staple", "New-Valid-Pass1!")

    tokens = service.login("ada@example.com", "New-Valid-Pass1!", tenant_id="tenant-1")
    assert tokens.access_token
