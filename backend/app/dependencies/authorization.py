"""
Authorization dependencies.

Traces to: Milestone M1C ("Permission dependency decorators," "Role
validation," "Permission validation," "Branch validation," "Cross-tenant
protection," "Permission checks execute before business logic").

FastAPI's idiomatic equivalent of a "permission decorator" is a
dependency FACTORY — a function that takes a permission/role name and
RETURNS a dependency, used as `Depends(require_permission("some_name"))`
on a route. That's the pattern below, not a literal Python `@decorator`
— functionally equivalent (runs before the route handler body, can
reject the request outright), just expressed the way this framework
expresses it (Coding Standards Section 12 doesn't require imitating a
different framework's idiom).

Every dependency here depends (directly or transitively) on
`get_current_user` — meaning permission/role checks always run AFTER
identity is established but BEFORE any route handler's own body
executes, satisfying "permission checks execute before business logic"
structurally, not just by convention.
"""

import uuid
from collections.abc import Callable

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.tenant_context import get_tenant_session
from app.dependencies.authentication import get_current_user
from app.dependencies.identity import get_permission_repository, get_role_repository
from app.models.app_user import AppUser
from app.repositories.permission import PermissionRepository
from app.repositories.role import RoleRepository
from app.repositories.role_permission import RolePermissionRepository
from app.repositories.user_role import UserRoleRepository
from app.services.authorization import AuthorizationService


def get_authorization_service(
    session: Session = Depends(get_tenant_session),
) -> AuthorizationService:
    """Standard provider, mirroring `app/dependencies/identity.py`'s
    pattern — constructed from the same verified-tenant session every
    other authenticated dependency in this codebase uses."""
    return AuthorizationService(
        user_role_repository=UserRoleRepository(session),
        role_permission_repository=RolePermissionRepository(session),
    )


def require_permission(permission_name: str) -> Callable[..., AppUser]:
    """
    Dependency factory: `Depends(require_permission("approve_refund"))`.
    Returns the current user if they hold the named permission (via any
    role, tenant-wide or branch-scoped); raises 403 otherwise. A
    permission name that doesn't exist in this tenant's `permission`
    table is treated as "nobody has it" (403), not a 500/404 — an
    unrecognized permission name is a caller/configuration error, not
    grounds to reveal anything about what permissions *do* exist.
    """

    def _dependency(
        current_user: AppUser = Depends(get_current_user),
        authorization_service: AuthorizationService = Depends(get_authorization_service),
        permission_repository: PermissionRepository = Depends(get_permission_repository),
    ) -> AppUser:
        permission = permission_repository.get_by_name(permission_name)
        if permission is None or not authorization_service.has_permission(
            current_user.id, permission.id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permission: {permission_name!r}.",
            )
        return current_user

    return _dependency


def require_role(role_name: str) -> Callable[..., AppUser]:
    """Dependency factory: `Depends(require_role("Company Admin"))`.
    Same shape and reasoning as `require_permission` — see its
    docstring."""

    def _dependency(
        current_user: AppUser = Depends(get_current_user),
        authorization_service: AuthorizationService = Depends(get_authorization_service),
        role_repository: RoleRepository = Depends(get_role_repository),
    ) -> AppUser:
        role = role_repository.get_by_name(role_name)
        if role is None or not authorization_service.has_role(current_user.id, role.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required role: {role_name!r}.",
            )
        return current_user

    return _dependency


def require_branch_access(branch_id: uuid.UUID) -> Callable[..., AppUser]:
    """
    Dependency factory validating that the current user has SOME role
    assignment scoped to `branch_id` (or a tenant-wide role, which
    implicitly covers every branch — Phase 4 Section 23.5's "null means
    tenant-wide" design).

    DECISION, stated plainly (Milestone M1C's own scope boundary):
    this validates CONSISTENCY with the user's own `user_role` data —
    it does NOT validate that `branch_id` corresponds to a real,
    existing branch, because no `branch` table exists in this codebase
    yet (Organization Management is explicitly out of scope for this
    milestone). "Branch always belongs to authenticated tenant" is
    satisfied at the data-isolation level (branch_id values only ever
    come from `user_role` rows already scoped to the current tenant's
    own database — there is no code path that could read a branch_id
    belonging to a different tenant, since tenant isolation is
    structural, not a value comparison). Full branch *existence*
    validation is deferred to whenever Module 1 introduces `branch`.
    """

    def _dependency(
        current_user: AppUser = Depends(get_current_user),
        authorization_service: AuthorizationService = Depends(get_authorization_service),
    ) -> AppUser:
        effective_roles = authorization_service.get_effective_role_ids(
            current_user.id, branch_id=branch_id
        )
        if not effective_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No role grants access to this branch.",
            )
        return current_user

    return _dependency
