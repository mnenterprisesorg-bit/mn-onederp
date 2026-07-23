"""
UserRole repository.

Traces to: Phase 4 Section 23.5. Data access only.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user_role import UserRole
from app.repositories.base import BaseRepository


class UserRoleRepository(BaseRepository[UserRole]):
    """Data access for `UserRole`."""

    model = UserRole

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def list_by_user(self, user_id: uuid.UUID) -> list[UserRole]:
        """Every role assignment currently active for one user — this is
        what a future RBAC dependency (explicitly OUT OF SCOPE for this
        milestone) will eventually query."""
        stmt = select(UserRole).where(
            UserRole.user_id == user_id, UserRole.is_deleted.is_(False)
        )
        return list(self.session.execute(stmt).scalars().all())

    def get_by_triplet(
        self, user_id: uuid.UUID, role_id: uuid.UUID, branch_id: uuid.UUID | None
    ) -> UserRole | None:
        """Matches the database's own unique index on (user_id, role_id,
        branch_id) — used to check for an existing assignment before
        creating a duplicate one."""
        stmt = select(UserRole).where(
            UserRole.user_id == user_id,
            UserRole.role_id == role_id,
            UserRole.branch_id == branch_id,
            UserRole.is_deleted.is_(False),
        )
        return self.session.execute(stmt).scalar_one_or_none()
