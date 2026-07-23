"""
AuthorizationService tests.

Traces to: Milestone M1C validation requirements — "Authorization
tests," "Permission tests," "Branch validation tests." Real, running
tests via fake repositories, same pattern established since Milestone
M1A/M1B — no live database needed.
"""

import uuid

import pytest

from app.models.role_permission import RolePermission
from app.models.user_role import UserRole
from app.services.authorization import AuthorizationService


class FakeUserRoleRepository:
    def __init__(self) -> None:
        self.assignments: list[UserRole] = []

    def list_by_user(self, user_id: uuid.UUID) -> list[UserRole]:
        return [a for a in self.assignments if a.user_id == user_id]


class FakeRolePermissionRepository:
    def __init__(self) -> None:
        self.grants: list[RolePermission] = []

    def list_by_role(self, role_id: uuid.UUID) -> list[RolePermission]:
        return [g for g in self.grants if g.role_id == role_id]


@pytest.fixture
def user_role_repo() -> FakeUserRoleRepository:
    return FakeUserRoleRepository()


@pytest.fixture
def role_permission_repo() -> FakeRolePermissionRepository:
    return FakeRolePermissionRepository()


@pytest.fixture
def service(
    user_role_repo: FakeUserRoleRepository, role_permission_repo: FakeRolePermissionRepository
) -> AuthorizationService:
    return AuthorizationService(user_role_repo, role_permission_repo)  # type: ignore[arg-type]


def test_user_with_tenant_wide_role_has_it_regardless_of_branch(
    service: AuthorizationService, user_role_repo: FakeUserRoleRepository
) -> None:
    user_id, role_id = uuid.uuid4(), uuid.uuid4()
    user_role_repo.assignments.append(UserRole(user_id=user_id, role_id=role_id, branch_id=None))

    assert service.has_role(user_id, role_id) is True
    assert service.has_role(user_id, role_id, branch_id=uuid.uuid4()) is True


def test_user_with_branch_scoped_role_only_has_it_at_that_branch(
    service: AuthorizationService, user_role_repo: FakeUserRoleRepository
) -> None:
    user_id, role_id, branch_id = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    user_role_repo.assignments.append(
        UserRole(user_id=user_id, role_id=role_id, branch_id=branch_id)
    )

    assert service.has_role(user_id, role_id, branch_id=branch_id) is True
    assert service.has_role(user_id, role_id, branch_id=uuid.uuid4()) is False
    assert service.has_role(user_id, role_id) is False  # no branch_id given at all


def test_user_with_no_roles_has_no_permissions(service: AuthorizationService) -> None:
    assert service.get_effective_permission_ids(uuid.uuid4()) == set()


def test_permission_granted_via_role_is_effective(
    service: AuthorizationService,
    user_role_repo: FakeUserRoleRepository,
    role_permission_repo: FakeRolePermissionRepository,
) -> None:
    user_id, role_id, permission_id = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    user_role_repo.assignments.append(UserRole(user_id=user_id, role_id=role_id, branch_id=None))
    role_permission_repo.grants.append(
        RolePermission(role_id=role_id, permission_id=permission_id)
    )

    assert service.has_permission(user_id, permission_id) is True


def test_permission_not_granted_via_any_role_is_not_effective(
    service: AuthorizationService, user_role_repo: FakeUserRoleRepository
) -> None:
    user_id, role_id = uuid.uuid4(), uuid.uuid4()
    user_role_repo.assignments.append(UserRole(user_id=user_id, role_id=role_id, branch_id=None))
    # No RolePermission grant added at all.

    assert service.has_permission(user_id, uuid.uuid4()) is False


def test_permissions_from_multiple_roles_are_unioned(
    service: AuthorizationService,
    user_role_repo: FakeUserRoleRepository,
    role_permission_repo: FakeRolePermissionRepository,
) -> None:
    """A user with two roles gets the union of both roles' grants, not
    just one — the core RBAC evaluation guarantee."""
    user_id = uuid.uuid4()
    role_a, role_b = uuid.uuid4(), uuid.uuid4()
    permission_a, permission_b = uuid.uuid4(), uuid.uuid4()

    user_role_repo.assignments.append(UserRole(user_id=user_id, role_id=role_a, branch_id=None))
    user_role_repo.assignments.append(UserRole(user_id=user_id, role_id=role_b, branch_id=None))
    role_permission_repo.grants.append(RolePermission(role_id=role_a, permission_id=permission_a))
    role_permission_repo.grants.append(RolePermission(role_id=role_b, permission_id=permission_b))

    effective = service.get_effective_permission_ids(user_id)
    assert effective == {permission_a, permission_b}


def test_another_users_roles_never_leak_into_this_users_evaluation(
    service: AuthorizationService,
    user_role_repo: FakeUserRoleRepository,
    role_permission_repo: FakeRolePermissionRepository,
) -> None:
    """A sibling test to cross-tenant isolation, at the user level: user
    A's permissions must never be visible when evaluating user B."""
    user_a, user_b = uuid.uuid4(), uuid.uuid4()
    role_id, permission_id = uuid.uuid4(), uuid.uuid4()
    user_role_repo.assignments.append(UserRole(user_id=user_a, role_id=role_id, branch_id=None))
    role_permission_repo.grants.append(RolePermission(role_id=role_id, permission_id=permission_id))

    assert service.has_permission(user_a, permission_id) is True
    assert service.has_permission(user_b, permission_id) is False
