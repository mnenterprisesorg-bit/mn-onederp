"""
Permission schemas.

Traces to: Phase 4 Section 23.4. Column shape (including this schema's
`name` max_length) is inferred, not explicitly frozen — see
app/models/permission.py's DECISION comment.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PermissionBase(BaseModel):
    name: str = Field(max_length=100)


class PermissionCreate(PermissionBase):
    """Request shape for creating a `Permission`."""


class PermissionRead(PermissionBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    is_deleted: bool
