"""
UserRole model.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Section 23.5. Tenant scope.

TODO (forward reference, mirroring Phase 4's own Database Dependency
Register pattern for exactly this situation): `branch_id` is specified in
Section 23.5 as `FK → branch(id)`, but `branch` (Module 1, Organization
Management) is explicitly OUT OF SCOPE for this milestone (Identity
Foundation only). `branch_id` is implemented below as a plain nullable
UUID column with NO enforced foreign key constraint — the constraint is
added in a subsequent migration once Module 1's `branch` model exists,
exactly as Phase 4 itself deferred FK constraints to not-yet-designed
tables via its own Dependency Register. This is a data-layer gap, not a
business-logic one: nothing in this milestone's scope depends on the
constraint being enforced yet.
"""

import uuid

from sqlalchemy import ForeignKey, Index, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import TenantBase
from app.models.mixins import Tier1AuditMixin


class UserRole(Tier1AuditMixin, TenantBase):
    """
    Which role(s) a specific `AppUser` holds, optionally scoped to one
    branch (Phase 4 Section 23.5). `branch_id IS NULL` means tenant-wide.
    """

    __tablename__ = "user_role"
    __table_args__ = (
        Index(
            "ix_user_role_triplet_unique",
            "user_id",
            "role_id",
            "branch_id",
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
    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("role.id"), nullable=False
    )
    # See module docstring TODO: no FK constraint until Module 1's `branch` exists.
    branch_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)

    def __repr__(self) -> str:
        return f"<UserRole user_id={self.user_id} role_id={self.role_id} branch_id={self.branch_id}>"
