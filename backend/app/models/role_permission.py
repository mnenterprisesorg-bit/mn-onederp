"""
RolePermission model.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Section 23.4. Platform-authored, tenant-replicated join table.

RESOLVED (CR-007, Canonical Edition v1.2): Section 23.4 now explicitly
states `role_permission`'s `id UUID PK` (citing Phase 4 Methodology
Section 1.2's platform-wide "every table carries id" convention — this
was already unambiguous, not a new decision) and its
`Unique: (role_id, permission_id) where is_deleted=false` constraint —
exactly matching what this model already implemented as an inference
during Milestone M1A, following the pattern set by every other join
table in Phase 4. No code change was required. Previously flagged in the
M1A Validation Report as needing ratification — now ratified.
"""

import uuid

from sqlalchemy import ForeignKey, Index, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import TenantBase
from app.models.mixins import Tier1AuditMixin


class RolePermission(Tier1AuditMixin, TenantBase):
    """Maps a `Role` to a `Permission` it grants (Phase 4 Section 23.4).
    Column shape confirmed by CR-007 — see module docstring."""

    __tablename__ = "role_permission"
    __table_args__ = (
        Index(
            "ix_role_permission_pair_unique",
            "role_id",
            "permission_id",
            unique=True,
            postgresql_where=text("is_deleted = false"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")
    )
    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("role.id"), nullable=False
    )
    permission_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("permission.id"), nullable=False
    )

    def __repr__(self) -> str:
        return f"<RolePermission role_id={self.role_id} permission_id={self.permission_id}>"
