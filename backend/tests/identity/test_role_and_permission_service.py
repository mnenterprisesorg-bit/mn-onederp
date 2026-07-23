"""
RoleService and PermissionService tests.

Traces to: Phase 4 Sections 23.3-23.4. Same fake-repository pattern as
test_app_user_service.py — see that file's module docstring.
"""

import uuid

import pytest

from app.models.permission import Permission
from app.models.role import Role
from app.schemas.permission import PermissionCreate
from app.schemas.role import RoleCreate
from app.services.permission import DuplicatePermissionNameError, PermissionService
from app.services.role import DuplicateRoleNameError, RoleService


class FakeRoleRepository:
    def __init__(self) -> None:
        self._roles: dict[uuid.UUID, Role] = {}

    def get_by_name(self, name: str) -> Role | None:
        return next((r for r in self._roles.values() if r.name.lower() == name.lower()), None)

    def get_by_id(self, entity_id: uuid.UUID) -> Role | None:
        return self._roles.get(entity_id)

    def add(self, entity: Role) -> Role:
        entity.id = uuid.uuid4()
        self._roles[entity.id] = entity
        return entity

    def list_all(self, limit: int = 100, offset: int = 0) -> list[Role]:
        return list(self._roles.values())[offset : offset + limit]


class FakePermissionRepository:
    def __init__(self) -> None:
        self._permissions: dict[uuid.UUID, Permission] = {}

    def get_by_name(self, name: str) -> Permission | None:
        return next(
            (p for p in self._permissions.values() if p.name.lower() == name.lower()), None
        )

    def get_by_id(self, entity_id: uuid.UUID) -> Permission | None:
        return self._permissions.get(entity_id)

    def add(self, entity: Permission) -> Permission:
        entity.id = uuid.uuid4()
        self._permissions[entity.id] = entity
        return entity

    def list_all(self, limit: int = 100, offset: int = 0) -> list[Permission]:
        return list(self._permissions.values())[offset : offset + limit]


def test_create_role_succeeds_with_unique_name() -> None:
    service = RoleService(repository=FakeRoleRepository())  # type: ignore[arg-type]
    role = service.create_role(RoleCreate(name="Branch Manager"))
    assert role.name == "Branch Manager"


def test_create_role_rejects_duplicate_name() -> None:
    service = RoleService(repository=FakeRoleRepository())  # type: ignore[arg-type]
    service.create_role(RoleCreate(name="Branch Manager"))
    with pytest.raises(DuplicateRoleNameError):
        service.create_role(RoleCreate(name="branch manager"))


def test_create_permission_succeeds_with_unique_name() -> None:
    service = PermissionService(repository=FakePermissionRepository())  # type: ignore[arg-type]
    permission = service.create_permission(PermissionCreate(name="approve_refund"))
    assert permission.name == "approve_refund"


def test_create_permission_rejects_duplicate_name() -> None:
    service = PermissionService(repository=FakePermissionRepository())  # type: ignore[arg-type]
    service.create_permission(PermissionCreate(name="approve_refund"))
    with pytest.raises(DuplicatePermissionNameError):
        service.create_permission(PermissionCreate(name="APPROVE_REFUND"))
