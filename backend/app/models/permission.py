"""
Permission model.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Section 23.4. Platform-authored, tenant-replicated.

RESOLVED (CR-006, Canonical Edition v1.2): Section 23.4 now explicitly
states `permission`'s column list — `id UUID PK, name VARCHAR(100) NOT
NULL, Tier 1` — exactly matching what this model already implemented as
an inference during Milestone M1A. No code change was required; the
shape inferred at implementation time turned out to be correct once
formally clarified. Previously flagged in the M1A Validation Report as
needing ratification via a Change Request — now ratified.

Same tenant-side-replicated-copy scoping as `role` — see role.py's
module docstring for the platform/tenant split, identical reasoning here.
"""

import uuid

from sqlalchemy import String, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import TenantBase
from app.models.mixins import Tier1AuditMixin


class Permission(Tier1AuditMixin, TenantBase):
    """
    A discrete grantable action (e.g., "create_purchase_order,"
    "approve_refund," "view_financial_reports") — one row per action
    named across every module's own Permission Matrix (Phase 4 Section
    23.4). Column shape confirmed by CR-006 — see module docstring.
    """

    __tablename__ = "permission"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    def __repr__(self) -> str:
        return f"<Permission id={self.id} name={self.name!r}>"
