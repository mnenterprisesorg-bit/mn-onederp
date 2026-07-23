"""
AuthorizationService.

Traces to: Milestone M1C ("RBAC authorization," "Permission evaluation,"
"Role validation," "Permission validation"). Reads the identity data
Milestone M1A already built (`user_role`, `role_permission`) — this
milestone adds the evaluation logic on top, not new schema.

Explicitly OUT OF SCOPE per this milestone's own instruction, even
though it sits adjacent to what's built here: no business module's
Permission Matrix is seeded or evaluated against (that requires
`permission` rows named per BRS Section 9 / SRS Part 10, which don't
exist as data yet — only the mechanism to evaluate them does).
"""

import uuid

from app.repositories.role_permission import RolePermissionRepository
from app.repositories.user_role import UserRoleRepository


class AuthorizationService:
    """
    Depends on injected repositories only (Coding Standards Section 13).
    Every method here answers a yes/no or set-valued question about a
    user's roles/permissions — it never raises an HTTP-layer exception
    itself (that's `app/dependencies/authorization.py`'s job, translating
    a `False` result into a 403); this service is framework-agnostic,
    consistent with the service/API separation established since M1A.
    """

    def __init__(
        self,
        user_role_repository: UserRoleRepository,
        role_permission_repository: RolePermissionRepository,
    ) -> None:
        self.user_role_repository = user_role_repository
        self.role_permission_repository = role_permission_repository

    def get_effective_role_ids(
        self, user_id: uuid.UUID, branch_id: uuid.UUID | None = None
    ) -> set[uuid.UUID]:
        """
        Every role a user holds — tenant-wide assignments (`branch_id
        IS NULL`) always count; branch-scoped assignments only count if
        they match the requested `branch_id` (Phase 4 Section 23.5's own
        "null means tenant-wide" design). Passing no `branch_id` returns
        only the user's tenant-wide roles.
        """
        assignments = self.user_role_repository.list_by_user(user_id)
        return {
            a.role_id
            for a in assignments
            if a.branch_id is None or (branch_id is not None and a.branch_id == branch_id)
        }

    def get_effective_permission_ids(
        self, user_id: uuid.UUID, branch_id: uuid.UUID | None = None
    ) -> set[uuid.UUID]:
        """The union of every permission granted by every role the user
        effectively holds (via `get_effective_role_ids`) — a user with
        two roles gets the union of both roles' grants, never just one."""
        role_ids = self.get_effective_role_ids(user_id, branch_id)
        permission_ids: set[uuid.UUID] = set()
        for role_id in role_ids:
            grants = self.role_permission_repository.list_by_role(role_id)
            permission_ids.update(g.permission_id for g in grants)
        return permission_ids

    def has_role(self, user_id: uuid.UUID, role_id: uuid.UUID, branch_id: uuid.UUID | None = None) -> bool:
        """True if `role_id` is among the user's effective roles at the
        given scope — see `get_effective_role_ids` for the tenant-wide
        vs. branch-scoped resolution this delegates to."""
        return role_id in self.get_effective_role_ids(user_id, branch_id)

    def has_permission(
        self, user_id: uuid.UUID, permission_id: uuid.UUID, branch_id: uuid.UUID | None = None
    ) -> bool:
        """True if `permission_id` is granted by any of the user's
        effective roles at the given scope — see
        `get_effective_permission_ids` for the union-across-roles
        resolution this delegates to."""
        return permission_id in self.get_effective_permission_ids(user_id, branch_id)
