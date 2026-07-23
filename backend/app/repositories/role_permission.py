"""
RolePermission repository.

Traces to: Phase 4 Section 23.4. Data access only.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.role_permission import RolePermission
from app.repositories.base import BaseRepository


class RolePermissionRepository(BaseRepository[RolePermission]):
    """Data access for `RolePermission`."""

    model = RolePermission

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def list_by_role(self, role_id: uuid.UUID) -> list[RolePermission]:
        """Every permission grant currently active for one role."""
        stmt = select(RolePermission).where(
            RolePermission.role_id == role_id, RolePermission.is_deleted.is_(False)
        )
        return list(self.session.execute(stmt).scalars().all())

    def get_by_role_and_permission(
        self, role_id: uuid.UUID, permission_id: uuid.UUID
    ) -> RolePermission | None:
        """Matches the database's own unique index on (role_id,
        permission_id) — used to check for an existing grant before
        creating a duplicate one."""
        stmt = select(RolePermission).where(
            RolePermission.role_id == role_id,
            RolePermission.permission_id == permission_id,
            RolePermission.is_deleted.is_(False),
        )
        return self.session.execute(stmt).scalar_one_or_none()
