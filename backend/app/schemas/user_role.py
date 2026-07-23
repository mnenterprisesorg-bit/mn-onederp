"""
UserRole schemas.

Traces to: Phase 4 Section 23.5. `branch_id` has no referential
enforcement yet — see app/models/user_role.py's TODO (Module 1's
`branch` doesn't exist in this codebase yet).
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserRoleBase(BaseModel):
    user_id: uuid.UUID
    role_id: uuid.UUID
    branch_id: uuid.UUID | None = None


class UserRoleCreate(UserRoleBase):
    """Request shape for assigning a `Role` to an `AppUser`."""


class UserRoleRead(UserRoleBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    is_deleted: bool
