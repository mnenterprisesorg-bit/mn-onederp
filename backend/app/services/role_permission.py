"""
RolePermission service.

Traces to: Phase 4 Section 23.4. Grants/revokes a `Permission` to/from a
`Role` — data lifecycle only. Evaluating whether a given user's role
grants them a specific permission for a specific action is an RBAC
concern, explicitly OUT OF SCOPE for this milestone.
"""

import uuid

from app.models.role_permission import RolePermission
from app.repositories.role_permission import RolePermissionRepository
from app.schemas.role_permission import RolePermissionCreate


class DuplicateGrantError(Exception):
    """Raised when granting a permission to a role that already has it —
    enforced both here and by the database's own unique index on
    (role_id, permission_id) (Phase 4 Section 23.4's inferred shape,
    see app/models/role_permission.py)."""


class RolePermissionService:
    def __init__(self, repository: RolePermissionRepository) -> None:
        self.repository = repository

    def grant(self, data: RolePermissionCreate) -> RolePermission:
        existing = self.repository.get_by_role_and_permission(data.role_id, data.permission_id)
        if existing is not None:
            raise DuplicateGrantError(
                f"Role {data.role_id} already has permission {data.permission_id}."
            )
        grant = RolePermission(role_id=data.role_id, permission_id=data.permission_id)
        return self.repository.add(grant)

    def list_permissions_for_role(self, role_id: uuid.UUID) -> list[RolePermission]:
        return self.repository.list_by_role(role_id)

    def revoke(self, grant: RolePermission, deleted_by: uuid.UUID | None = None) -> RolePermission:
        return self.repository.soft_delete(grant, deleted_by=deleted_by)
