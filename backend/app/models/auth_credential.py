"""
AuthCredential model.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.3)
Section 23.6. Tenant scope. Frozen as "Conceptual Only" — Phase 4's own
text states: "actual password hashing, JWT issuance, and SSO protocol
details are Phase 6 (API) / Phase 8 (Development) concerns; this table
only establishes that the concept exists and where it attaches." This
milestone (Authentication Foundation, M1B) and CR-008 (RC-1 remediation)
are the explicitly-anticipated completion points — not a silent
deviation from frozen scope, but the fulfillment Phase 4 itself named
in advance.

DECISION (M1B): the frozen column list (`id`, `user_id`, `auth_provider`,
`provider_ref`, Tier 1) has no column for a password hash, because Phase
4 deliberately left that detail open. Added `credential_secret VARCHAR(255)
NULL` — nullable because it's only populated when `auth_provider =
'password'`; an SSO-authenticated credential (`auth_provider = 'sso'`)
has no local secret to store, using `provider_ref` instead.

RESOLVED (CR-008, Canonical Edition v1.3): implements BRS SEC-002's
"failed-login lockout after a configurable threshold," the one
HIGH-severity gap RC-1's audit found against an explicit frozen security
requirement. Added `failed_login_count INTEGER NOT NULL DEFAULT 0`
(both a Python-level `default=0` and a database-level `server_default`
— the former so an in-memory-constructed instance has a usable integer
immediately, without requiring a database round-trip first; the latter
so a row inserted by any other means, e.g. Alembic itself, still gets
the correct default)
(incremented on each wrong-password attempt, reset to 0 on the next
successful login — see `AuthenticationService`) and `locked_until
TIMESTAMPTZ NULL` (NULL means not locked; a future timestamp means
locked until then, per the configurable
`Settings.failed_login_lockout_duration_minutes`).
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import TenantBase
from app.models.mixins import Tier1AuditMixin


class AuthCredential(Tier1AuditMixin, TenantBase):
    """
    Records how a given `AppUser` authenticates (Phase 4 Section 23.6).
    One-to-one in the common case (a user with a single password
    credential); the schema permits one-to-many if a user is ever
    granted a second auth method (e.g., SSO added alongside password).
    """

    __tablename__ = "auth_credential"
    __table_args__ = (
        Index(
            "ix_auth_credential_user_provider_unique",
            "user_id",
            "auth_provider",
            unique=True,
            postgresql_where=text("is_deleted = false"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("app_user.id"), nullable=False
    )
    auth_provider: Mapped[str] = mapped_column(String(30), nullable=False)
    provider_ref: Mapped[str | None] = mapped_column(String(255), nullable=True)
    credential_secret: Mapped[str | None] = mapped_column(String(255), nullable=True)
    failed_login_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<AuthCredential user_id={self.user_id} auth_provider={self.auth_provider!r}>"
