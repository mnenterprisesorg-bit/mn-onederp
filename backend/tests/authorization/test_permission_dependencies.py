"""
Permission/role dependency factory tests.

Traces to: Milestone M1C validation requirements — "Permission tests,"
security requirement "Unauthorized requests return correct HTTP status
codes." Calls the dependency functions `require_permission`/`require_role`
return directly with hand-built fakes — a legitimate way to unit-test a
FastAPI dependency's own logic without needing a running application or
database (Coding Standards Section 13's testability payoff, applied to
the dependency layer specifically, not just services).
"""

import uuid

import pytest
from fastapi import HTTPException

from app.dependencies.authorization import require_permission, require_role
from app.models.app_user import AppUser
from app.models.permission import Permission
from app.models.role import Role


class FakeAuthorizationService:
    def __init__(self, granted_permission_ids: set[uuid.UUID], granted_role_ids: set[uuid.UUID]) -> None:
        self._permission_ids = granted_permission_ids
        self._role_ids = granted_role_ids

    def has_permission(self, user_id: uuid.UUID, permission_id: uuid.UUID, branch_id=None) -> bool:  # noqa: ANN001
        return permission_id in self._permission_ids

    def has_role(self, user_id: uuid.UUID, role_id: uuid.UUID, branch_id=None) -> bool:  # noqa: ANN001
        return role_id in self._role_ids


class FakePermissionRepository:
    def __init__(self, permission: Permission | None) -> None:
        self._permission = permission

    def get_by_name(self, name: str) -> Permission | None:
        return self._permission


class FakeRoleRepository:
    def __init__(self, role: Role | None) -> None:
        self._role = role

    def get_by_name(self, name: str) -> Role | None:
        return self._role


def _make_user() -> AppUser:
    user = AppUser(name="Test User", email="test@example.com", status="active")
    user.id = uuid.uuid4()
    return user


def test_require_permission_allows_user_with_the_permission() -> None:
    user = _make_user()
    permission = Permission(name="approve_refund")
    permission.id = uuid.uuid4()

    dependency = require_permission("approve_refund")
    result = dependency(
        current_user=user,
        authorization_service=FakeAuthorizationService({permission.id}, set()),
        permission_repository=FakePermissionRepository(permission),
    )
    assert result is user


def test_require_permission_rejects_user_without_the_permission() -> None:
    user = _make_user()
    permission = Permission(name="approve_refund")
    permission.id = uuid.uuid4()

    dependency = require_permission("approve_refund")
    with pytest.raises(HTTPException) as exc_info:
        dependency(
            current_user=user,
            authorization_service=FakeAuthorizationService(set(), set()),  # no grants at all
            permission_repository=FakePermissionRepository(permission),
        )
    assert exc_info.value.status_code == 403


def test_require_permission_rejects_when_permission_name_does_not_exist() -> None:
    """An unrecognized permission name is a 403, not a 404/500 — see
    require_permission's own docstring on why."""
    user = _make_user()
    dependency = require_permission("nonexistent_permission")
    with pytest.raises(HTTPException) as exc_info:
        dependency(
            current_user=user,
            authorization_service=FakeAuthorizationService(set(), set()),
            permission_repository=FakePermissionRepository(None),
        )
    assert exc_info.value.status_code == 403


def test_require_role_allows_user_with_the_role() -> None:
    user = _make_user()
    role = Role(name="Company Admin")
    role.id = uuid.uuid4()

    dependency = require_role("Company Admin")
    result = dependency(
        current_user=user,
        authorization_service=FakeAuthorizationService(set(), {role.id}),
        role_repository=FakeRoleRepository(role),
    )
    assert result is user


def test_require_role_rejects_user_without_the_role() -> None:
    user = _make_user()
    role = Role(name="Company Admin")
    role.id = uuid.uuid4()

    dependency = require_role("Company Admin")
    with pytest.raises(HTTPException) as exc_info:
        dependency(
            current_user=user,
            authorization_service=FakeAuthorizationService(set(), set()),
            role_repository=FakeRoleRepository(role),
        )
    assert exc_info.value.status_code == 403
