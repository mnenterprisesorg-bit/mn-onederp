"""
RolePermissionService and UserRoleService tests.

Traces to: Phase 4 Sections 23.4-23.5. Same fake-repository pattern as
test_app_user_service.py.
"""

import uuid

import pytest

from app.models.role_permission import RolePermission
from app.models.user_role import UserRole
from app.schemas.role_permission import RolePermissionCreate
from app.schemas.user_role import UserRoleCreate
from app.services.role_permission import DuplicateGrantError, RolePermissionService
from app.services.user_role import DuplicateAssignmentError, UserRoleService


class FakeRolePermissionRepository:
    def __init__(self) -> None:
        self._grants: dict[uuid.UUID, RolePermission] = {}

    def get_by_role_and_permission(
        self, role_id: uuid.UUID, permission_id: uuid.UUID
    ) -> RolePermission | None:
        return next(
            (
                g
                for g in self._grants.values()
                if g.role_id == role_id and g.permission_id == permission_id
            ),
            None,
        )

    def add(self, entity: RolePermission) -> RolePermission:
        entity.id = uuid.uuid4()
        self._grants[entity.id] = entity
        return entity

    def list_by_role(self, role_id: uuid.UUID) -> list[RolePermission]:
        return [g for g in self._grants.values() if g.role_id == role_id]

    def soft_delete(
        self, entity: RolePermission, deleted_by: uuid.UUID | None = None
    ) -> RolePermission:
        entity.is_deleted = True
        return entity


class FakeUserRoleRepository:
    def __init__(self) -> None:
        self._assignments: dict[uuid.UUID, UserRole] = {}

    def get_by_triplet(
        self, user_id: uuid.UUID, role_id: uuid.UUID, branch_id: uuid.UUID | None
    ) -> UserRole | None:
        return next(
            (
                a
                for a in self._assignments.values()
                if a.user_id == user_id and a.role_id == role_id and a.branch_id == branch_id
            ),
            None,
        )

    def add(self, entity: UserRole) -> UserRole:
        entity.id = uuid.uuid4()
        self._assignments[entity.id] = entity
        return entity

    def list_by_user(self, user_id: uuid.UUID) -> list[UserRole]:
        return [a for a in self._assignments.values() if a.user_id == user_id]


def test_grant_permission_to_role_succeeds() -> None:
    service = RolePermissionService(repository=FakeRolePermissionRepository())  # type: ignore[arg-type]
    role_id, permission_id = uuid.uuid4(), uuid.uuid4()
    grant = service.grant(RolePermissionCreate(role_id=role_id, permission_id=permission_id))
    assert grant.role_id == role_id
    assert grant.permission_id == permission_id


def test_grant_rejects_duplicate() -> None:
    service = RolePermissionService(repository=FakeRolePermissionRepository())  # type: ignore[arg-type]
    role_id, permission_id = uuid.uuid4(), uuid.uuid4()
    service.grant(RolePermissionCreate(role_id=role_id, permission_id=permission_id))
    with pytest.raises(DuplicateGrantError):
        service.grant(RolePermissionCreate(role_id=role_id, permission_id=permission_id))


def test_assign_role_to_user_succeeds() -> None:
    service = UserRoleService(repository=FakeUserRoleRepository())  # type: ignore[arg-type]
    user_id, role_id = uuid.uuid4(), uuid.uuid4()
    assignment = service.assign(UserRoleCreate(user_id=user_id, role_id=role_id))
    assert assignment.user_id == user_id
    assert assignment.branch_id is None


def test_assign_rejects_duplicate_at_same_branch_scope() -> None:
    service = UserRoleService(repository=FakeUserRoleRepository())  # type: ignore[arg-type]
    user_id, role_id, branch_id = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    service.assign(UserRoleCreate(user_id=user_id, role_id=role_id, branch_id=branch_id))
    with pytest.raises(DuplicateAssignmentError):
        service.assign(UserRoleCreate(user_id=user_id, role_id=role_id, branch_id=branch_id))


def test_assign_same_role_different_branch_scope_succeeds() -> None:
    """A user can hold the same role at two different branches — the
    unique constraint is on the (user, role, branch) triplet, not
    (user, role) alone (Phase 4 Section 23.5)."""
    service = UserRoleService(repository=FakeUserRoleRepository())  # type: ignore[arg-type]
    user_id, role_id = uuid.uuid4(), uuid.uuid4()
    service.assign(UserRoleCreate(user_id=user_id, role_id=role_id, branch_id=uuid.uuid4()))
    second = service.assign(UserRoleCreate(user_id=user_id, role_id=role_id, branch_id=uuid.uuid4()))
    assert second is not None
