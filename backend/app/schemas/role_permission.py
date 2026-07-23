"""
RolePermission schemas.

Traces to: Phase 4 Section 23.4.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RolePermissionBase(BaseModel):
    role_id: uuid.UUID
    permission_id: uuid.UUID


class RolePermissionCreate(RolePermissionBase):
    """Request shape for granting a `Permission` to a `Role`."""


class RolePermissionRead(RolePermissionBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    is_deleted: bool
