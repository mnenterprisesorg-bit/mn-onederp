"""
Role model.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Section 23.3. Platform-authored, tenant-replicated.

DECISION: Section 23.3 describes TWO physical copies of this table — one
authored in the platform database, one read-only replicated copy per
tenant database. This model represents the TENANT-side replicated copy
only, since that's what tenant-scoped RBAC checks actually query against
day to day. The platform-authored master copy and the replication
mechanism itself are a distinct concern, out of scope for this milestone
(Identity Foundation) — TODO: implement `app/platform/models/role.py` as
the platform-scope authoring table, and the replication job that keeps
tenant copies in sync, in a subsequent, explicitly-scoped pass.

RESOLVED (CR-005, Canonical Edition v1.2): Section 23.3 now explicitly
states `Unique: lower(name) where is_deleted=false`. Previously flagged
as a gap in Milestone M1A's Validation Report; now formally clarified and
implemented below as a real database constraint, not just an
application-level check.
"""

import uuid

from sqlalchemy import Index, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import TenantBase
from app.models.mixins import Tier1AuditMixin


class Role(Tier1AuditMixin, TenantBase):
    """
    A named role from BRS's Permission Matrix (Section 9) and every
    module's own Permission Matrix (SRS Part 10) — Company Admin, Branch
    Manager, Purchase Officer, etc. (Phase 4 Section 23.3).

    Represents the tenant-side replicated copy — see module docstring.
    """

    __tablename__ = "role"
    __table_args__ = (
        Index(
            "ix_role_name_unique",
            func.lower(text("name")),
            unique=True,
            postgresql_where=text("is_deleted = false"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    def __repr__(self) -> str:
        return f"<Role id={self.id} name={self.name!r}>"
