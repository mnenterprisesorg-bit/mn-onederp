"""
Role service.

Traces to: Phase 4 Section 23.3. Same orchestration pattern as
AppUserService — see that file's docstring for the general approach.
"""

import uuid

from app.models.role import Role
from app.repositories.role import RoleRepository
from app.schemas.role import RoleCreate


class DuplicateRoleNameError(Exception):
    """Raised when creating a `Role` with a name already in use.

    As of CR-005 (Canonical Edition v1.2), the database itself now also
    enforces this via `ix_role_name_unique` (see app/models/role.py) —
    this application-level check gives a cleaner error message ahead of
    that constraint, it's no longer the only guarantee.
    """


class RoleService:
    def __init__(self, repository: RoleRepository) -> None:
        self.repository = repository

    def create_role(self, data: RoleCreate) -> Role:
        existing = self.repository.get_by_name(data.name)
        if existing is not None:
            raise DuplicateRoleNameError(f"A role named {data.name!r} already exists.")
        role = Role(name=data.name)
        return self.repository.add(role)

    def get_role(self, role_id: uuid.UUID) -> Role | None:
        return self.repository.get_by_id(role_id)

    def get_role_by_name(self, name: str) -> Role | None:
        return self.repository.get_by_name(name)

    def list_roles(self, limit: int = 100, offset: int = 0) -> list[Role]:
        return self.repository.list_all(limit=limit, offset=offset)
