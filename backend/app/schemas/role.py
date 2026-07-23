"""
Role schemas.

Traces to: Phase 4 Section 23.3.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RoleBase(BaseModel):
    name: str = Field(max_length=50)


class RoleCreate(RoleBase):
    """Request shape for creating a `Role`."""


class RoleRead(RoleBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    is_deleted: bool
