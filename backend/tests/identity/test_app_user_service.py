"""
AppUserService tests.

Traces to: Master Implementation Roadmap Section 7 (Definition of Done —
unit tests, one per rule, passing before merge). These are genuine,
runnable tests, not stubs — the service layer's dependency injection
(Coding Standards Section 13) means a fake repository is all that's
needed; no live database required for this layer.
"""

import uuid

import pytest

from app.models.app_user import AppUser
from app.schemas.app_user import AppUserCreate
from app.services.app_user import AppUserService, DuplicateEmailError


class FakeAppUserRepository:
    """A minimal in-memory stand-in for AppUserRepository — implements
    only the methods AppUserService actually calls, per Coding Standards
    Section 4 (single responsibility: this fake's one job is being a
    test double, not a full repository reimplementation)."""

    def __init__(self) -> None:
        self._users: dict[uuid.UUID, AppUser] = {}

    def get_by_email(self, email: str) -> AppUser | None:
        return next((u for u in self._users.values() if u.email.lower() == email.lower()), None)

    def get_by_id(self, entity_id: uuid.UUID) -> AppUser | None:
        return self._users.get(entity_id)

    def add(self, entity: AppUser) -> AppUser:
        entity.id = uuid.uuid4()
        self._users[entity.id] = entity
        return entity

    def list_all(self, limit: int = 100, offset: int = 0) -> list[AppUser]:
        return list(self._users.values())[offset : offset + limit]

    def soft_delete(self, entity: AppUser, deleted_by: uuid.UUID | None = None) -> AppUser:
        entity.is_deleted = True
        entity.deleted_by = deleted_by
        return entity


@pytest.fixture
def service() -> AppUserService:
    return AppUserService(repository=FakeAppUserRepository())  # type: ignore[arg-type]


def test_create_user_succeeds_with_unique_email(service: AppUserService) -> None:
    user = service.create_user(AppUserCreate(name="Ada Lovelace", email="ada@example.com"))
    assert user.email == "ada@example.com"
    assert user.status == "active"


def test_create_user_rejects_duplicate_email(service: AppUserService) -> None:
    service.create_user(AppUserCreate(name="Ada Lovelace", email="ada@example.com"))
    with pytest.raises(DuplicateEmailError):
        service.create_user(AppUserCreate(name="Different Name", email="ADA@EXAMPLE.COM"))


def test_deactivate_user_soft_deletes(service: AppUserService) -> None:
    user = service.create_user(AppUserCreate(name="Ada Lovelace", email="ada@example.com"))
    deactivated = service.deactivate_user(user.id)
    assert deactivated is not None
    assert deactivated.is_deleted is True


def test_deactivate_nonexistent_user_returns_none(service: AppUserService) -> None:
    assert service.deactivate_user(uuid.uuid4()) is None
