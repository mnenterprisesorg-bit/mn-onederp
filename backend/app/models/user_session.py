"""
UserSession model.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Section 23.7. Tenant scope. Frozen as "Conceptual Only... likely
superseded by an actual auth/session-management layer at Phase 8" — this
milestone is that Phase 8, and this model is that superseding layer,
per Phase 4's own explicit anticipation.

DECISION: this table represents a persisted REFRESH token specifically,
not an access token. Access tokens are short-lived, stateless JWTs
(Development Blueprint Section 9) verified by signature and expiry alone
— checking every access-token-bearing request against a database table
would defeat the purpose of a stateless token and cost a DB round-trip
on every single request. Refresh tokens are different: obtaining a new
access token already requires a request to the server, so checking
persistence and revocation status at that one point costs nothing extra
and is exactly where BR/SRS's "reject revoked tokens" requirement is
actually enforceable without undermining JWT statelessness.

DECISION: the frozen column list (`id`, `user_id`, `token_hash`,
`expires_at`, `created_at` — no `updated_at`, no `is_deleted`, per Phase
4's own "minimal column set" framing) has no revocation column. Added
`revoked_at TIMESTAMPTZ NULL` — the minimal addition needed for the
milestone's explicit "Token revocation mechanism" requirement. No other
column added. `token_hash` stores a hash of the refresh token, never the
raw token itself (Coding Standards Section 9 — no secret in a
recoverable form at rest).
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import TenantBase


class UserSession(TenantBase):
    """
    A persisted refresh token for an internal user (Phase 4 Section
    23.7) — same conceptual role as `portal_session` (Module 16) but for
    staff. Deliberately NOT using `Tier1AuditMixin` — this table's
    minimal column set is Phase 4's own explicit design, not an
    oversight (see module docstring).
    """

    __tablename__ = "user_session"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("app_user.id"), nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<UserSession id={self.id} user_id={self.user_id} revoked={self.revoked_at is not None}>"
