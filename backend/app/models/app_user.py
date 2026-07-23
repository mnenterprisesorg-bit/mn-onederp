"""
AppUser model.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Section 23.2. Tenant scope — one full set per tenant database.

OUT OF SCOPE for this milestone (Identity Foundation only): no
authentication, no password/credential storage (that's `auth_credential`,
a separate, not-yet-built entity per Section 23.6), no login logic. This
model represents identity, not authentication.
"""

import uuid

from sqlalchemy import CheckConstraint, Index, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import TenantBase
from app.models.mixins import Tier1AuditMixin


class AppUser(Tier1AuditMixin, TenantBase):
    """
    Any internal staff member who logs into a tenant's instance — Company
    Admin, Branch Manager, Purchase Officer, Store Officer, Sales
    Executive, CRM Coordinator, Service Coordinator, Field Engineer,
    IT Head/Approver, Accounts, Auditor (Phase 4 Section 23.2).

    This is the substrate every module's `actor_id`/`created_by`/
    `assigned_engineer_id`/`owner_id` column resolves to (Section 23.9).
    """

    __tablename__ = "app_user"
    __table_args__ = (
        CheckConstraint("status IN ('active', 'inactive')", name="ck_app_user_status"),
        Index(
            "ix_app_user_email_unique",
            func.lower(text("email")),
            unique=True,
            postgresql_where=text("is_deleted = false"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, server_default="active")

    def __repr__(self) -> str:
        return f"<AppUser id={self.id} email={self.email!r} status={self.status!r}>"
