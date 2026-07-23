"""
Permission service.

Traces to: Phase 4 Section 23.4. Same orchestration pattern as
AppUserService/RoleService.
"""

import uuid

from app.models.permission import Permission
from app.repositories.permission import PermissionRepository
from app.schemas.permission import PermissionCreate


class DuplicatePermissionNameError(Exception):
    """Application-level check only — unlike `RoleService.DuplicateRoleNameError`
    (backed by a real constraint as of CR-005), no database-level unique
    constraint exists for `permission.name`. CR-006 (Canonical Edition
    v1.2) clarified this entity's column list only; a uniqueness rule for
    `permission.name` was never proposed or approved and remains an open
    question if one is ever needed."""


class PermissionService:
    def __init__(self, repository: PermissionRepository) -> None:
        self.repository = repository

    def create_permission(self, data: PermissionCreate) -> Permission:
        existing = self.repository.get_by_name(data.name)
        if existing is not None:
            raise DuplicatePermissionNameError(f"A permission named {data.name!r} already exists.")
        permission = Permission(name=data.name)
        return self.repository.add(permission)

    def get_permission(self, permission_id: uuid.UUID) -> Permission | None:
        return self.repository.get_by_id(permission_id)

    def get_permission_by_name(self, name: str) -> Permission | None:
        return self.repository.get_by_name(name)

    def list_permissions(self, limit: int = 100, offset: int = 0) -> list[Permission]:
        return self.repository.list_all(limit=limit, offset=offset)
