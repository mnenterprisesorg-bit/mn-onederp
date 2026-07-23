"""
Branch validation and cross-tenant isolation tests.

Traces to: Milestone M1C validation requirements — "Cross-tenant tests,"
"Branch validation tests," security requirements "Cross-tenant access is
impossible" and "Branch always belongs to authenticated tenant."
"""

import uuid

import pytest
from fastapi import HTTPException

from app.dependencies.authorization import require_branch_access
from app.models.app_user import AppUser


class FakeAuthorizationServiceForBranch:
    def __init__(self, roles_by_branch: dict[uuid.UUID | None, set[uuid.UUID]]) -> None:
        self._roles_by_branch = roles_by_branch

    def get_effective_role_ids(self, user_id: uuid.UUID, branch_id=None) -> set[uuid.UUID]:  # noqa: ANN001
        return self._roles_by_branch.get(branch_id, set())


def _make_user() -> AppUser:
    user = AppUser(name="Branch Manager", email="bm@example.com", status="active")
    user.id = uuid.uuid4()
    return user


def test_require_branch_access_allows_user_assigned_to_that_branch() -> None:
    user = _make_user()
    branch_id, role_id = uuid.uuid4(), uuid.uuid4()

    dependency = require_branch_access(branch_id)
    result = dependency(
        current_user=user,
        authorization_service=FakeAuthorizationServiceForBranch({branch_id: {role_id}}),
    )
    assert result is user


def test_require_branch_access_rejects_user_with_no_role_at_that_branch() -> None:
    """The core branch-scoping guarantee: a role at Branch A does not
    grant access to Branch B."""
    user = _make_user()
    branch_a, branch_b = uuid.uuid4(), uuid.uuid4()
    role_id = uuid.uuid4()

    dependency = require_branch_access(branch_b)
    with pytest.raises(HTTPException) as exc_info:
        dependency(
            current_user=user,
            authorization_service=FakeAuthorizationServiceForBranch({branch_a: {role_id}}),
        )
    assert exc_info.value.status_code == 403


def test_require_branch_access_rejects_user_with_no_roles_at_all() -> None:
    user = _make_user()
    dependency = require_branch_access(uuid.uuid4())
    with pytest.raises(HTTPException) as exc_info:
        dependency(current_user=user, authorization_service=FakeAuthorizationServiceForBranch({}))
    assert exc_info.value.status_code == 403


class TestCrossTenantIsolation:
    """
    Traces to: security requirement "Cross-tenant access is impossible."
    The structural guarantee (Coding Standards Section 9, unchanged
    since Milestone M0) is that a tenant-scoped database session can
    ONLY be constructed from a verified JWT's own tenant_id claim
    (app/db/tenant_context.py) — there is no code path, anywhere in this
    codebase, that accepts a tenant identifier from request input
    (header, query param, or body) for an already-authenticated request.
    These tests verify that guarantee at the unit level; a full
    integration test (two real tenant databases, one token, attempted
    cross-access) requires a live database — see
    tests/authorization/test_models_and_repositories_integration.py's
    sibling skip-marked file for that category of test.
    """

    def test_tenant_context_never_accepts_an_explicit_tenant_id_parameter_for_authenticated_paths(
        self,
    ) -> None:
        """
        Static signature check: `get_verified_tenant_context` (the
        dependency every authenticated business operation will use) has
        exactly one parameter, and it's the already-verified principal —
        there is no second parameter through which a caller could supply
        an alternate tenant_id to override it.
        """
        import inspect

        from app.db.tenant_context import get_verified_tenant_context

        signature = inspect.signature(get_verified_tenant_context)
        assert list(signature.parameters.keys()) == ["principal"]

    def test_two_principals_with_different_tenants_yield_different_contexts(self) -> None:
        from app.core.security import AuthenticatedPrincipal
        from app.db.tenant_context import get_verified_tenant_context

        principal_a = AuthenticatedPrincipal(subject="user-1", tenant_id="tenant-a", claims={})
        principal_b = AuthenticatedPrincipal(subject="user-2", tenant_id="tenant-b", claims={})

        context_a = get_verified_tenant_context(principal_a)
        context_b = get_verified_tenant_context(principal_b)

        assert context_a.tenant_id == "tenant-a"
        assert context_b.tenant_id == "tenant-b"
        assert context_a.tenant_id != context_b.tenant_id
