"""
AppUser repository.

Traces to: Phase 4 Section 23.2. Data access only — no business logic
(e.g., no email-format validation, no duplicate-checking beyond what the
database's own unique index enforces at the SQL level).
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.app_user import AppUser
from app.repositories.base import BaseRepository


class AppUserRepository(BaseRepository[AppUser]):
    """Data access for `AppUser`."""

    model = AppUser

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def get_by_email(self, email: str) -> AppUser | None:
        """Case-insensitive lookup, matching the database's own
        `lower(email)` unique index (Phase 4 Section 23.2)."""
        stmt = select(AppUser).where(
            func.lower(AppUser.email) == email.lower(), AppUser.is_deleted.is_(False)
        )
        return self.session.execute(stmt).scalar_one_or_none()
