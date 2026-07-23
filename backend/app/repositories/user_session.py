"""
UserSession repository.

Traces to: Phase 4 Section 23.7. Data access only.

DECISION: does NOT extend `BaseRepository` — that base class's
`get_by_id`/`list_all`/`soft_delete` all assume an `is_deleted` column
(Tier 1's standard set), which `UserSession` deliberately doesn't have
(see app/models/user_session.py's own docstring). Reusing the base class
here would silently break at runtime on the first call. A standalone
repository with its own `revoked_at`-based "is this session still valid"
logic is the correct fit, not a forced reuse of a pattern that doesn't
apply.
"""

import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user_session import UserSession


class UserSessionRepository:
    """Data access for `UserSession` — persisted refresh tokens."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, entity: UserSession) -> UserSession:
        self.session.add(entity)
        self.session.flush()
        return entity

    def get_by_id(self, session_id: uuid.UUID) -> UserSession | None:
        return self.session.get(UserSession, session_id)

    def get_valid_by_token_hash(self, token_hash: str) -> UserSession | None:
        """
        Returns the session only if it's neither expired nor revoked —
        this single query is what enforces "reject revoked tokens"
        (milestone security requirement) at the one point a refresh
        token's validity is actually checked, per
        app/models/user_session.py's DECISION on why this happens at
        refresh time, not on every access-token request.
        """
        now = datetime.now(UTC)
        stmt = select(UserSession).where(
            UserSession.token_hash == token_hash,
            UserSession.revoked_at.is_(None),
            UserSession.expires_at > now,
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def list_active_by_user(self, user_id: uuid.UUID) -> list[UserSession]:
        now = datetime.now(UTC)
        stmt = select(UserSession).where(
            UserSession.user_id == user_id,
            UserSession.revoked_at.is_(None),
            UserSession.expires_at > now,
        )
        return list(self.session.execute(stmt).scalars().all())

    def revoke(self, entity: UserSession) -> UserSession:
        """Marks a session revoked — the logout mechanism. Never a
        physical delete, consistent with this codebase's soft-delete-only
        discipline even though this table uses `revoked_at` rather than
        `is_deleted` to express it."""
        entity.revoked_at = datetime.now(UTC)
        self.session.flush()
        return entity
