"""
Role repository.

Traces to: Phase 4 Section 23.3. Data access only.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.role import Role
from app.repositories.base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    """Data access for `Role`."""

    model = Role

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def get_by_name(self, name: str) -> Role | None:
        """Case-insensitive lookup by name. As of CR-005 (Canonical
        Edition v1.2), this now DOES correspond to a real database-level
        unique index (`ix_role_name_unique`, app/models/role.py) —
        unlike when this method was first written at Milestone M1A."""
        stmt = select(Role).where(func.lower(Role.name) == name.lower(), Role.is_deleted.is_(False))
        return self.session.execute(stmt).scalar_one_or_none()
