"""
Permission repository.

Traces to: Phase 4 Section 23.4. Data access only.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.permission import Permission
from app.repositories.base import BaseRepository


class PermissionRepository(BaseRepository[Permission]):
    """Data access for `Permission`."""

    model = Permission

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def get_by_name(self, name: str) -> Permission | None:
        """Case-insensitive lookup by name. Unlike `RoleRepository.get_by_name`
        (which gained a real unique index under CR-005), no database-level
        unique constraint exists for `permission.name` — CR-006 clarified
        this entity's column list only, not a uniqueness rule; see
        app/models/permission.py."""
        stmt = select(Permission).where(
            func.lower(Permission.name) == name.lower(), Permission.is_deleted.is_(False)
        )
        return self.session.execute(stmt).scalar_one_or_none()
