"""
UserRole service.

Traces to: Phase 4 Section 23.5. Assigns/removes a `Role` to/from an
`AppUser`, optionally branch-scoped — data lifecycle only. This is what a
future RBAC dependency (explicitly OUT OF SCOPE for this milestone) will
eventually query to evaluate a user's effective permissions.
"""

import uuid

from app.models.user_role import UserRole
from app.repositories.user_role import UserRoleRepository
from app.schemas.user_role import UserRoleCreate


class DuplicateAssignmentError(Exception):
    """Raised when assigning a role the user already holds at the same
    branch scope — enforced both here and by the database's own unique
    index on (user_id, role_id, branch_id) (Phase 4 Section 23.5)."""


class UserRoleService:
    def __init__(self, repository: UserRoleRepository) -> None:
        self.repository = repository

    def assign(self, data: UserRoleCreate) -> UserRole:
        existing = self.repository.get_by_triplet(data.user_id, data.role_id, data.branch_id)
        if existing is not None:
            raise DuplicateAssignmentError(
                f"User {data.user_id} already has role {data.role_id} "
                f"at branch scope {data.branch_id}."
            )
        assignment = UserRole(user_id=data.user_id, role_id=data.role_id, branch_id=data.branch_id)
        return self.repository.add(assignment)

    def list_roles_for_user(self, user_id: uuid.UUID) -> list[UserRole]:
        return self.repository.list_by_user(user_id)

    def remove(self, assignment: UserRole, deleted_by: uuid.UUID | None = None) -> UserRole:
        return self.repository.soft_delete(assignment, deleted_by=deleted_by)
