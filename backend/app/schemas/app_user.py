"""
AppUser schemas.

Traces to: Phase 4 Section 23.2. Request/response shapes only — no
validation beyond structural/type correctness belongs here; business
validation (e.g., email uniqueness) is a service-layer concern (Coding
Standards Section 1).
"""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr


class AppUserBase(BaseModel):
    """Fields common to create and read — not used directly as a request/response model."""

    name: str
    email: EmailStr
    status: Literal["active", "inactive"] = "active"


class AppUserCreate(AppUserBase):
    """Request shape for creating an `AppUser`. No password/credential
    field — that's `auth_credential`, explicitly out of scope for this
    milestone (Phase 4 Section 23.6)."""


class AppUserRead(AppUserBase):
    """Response shape for a persisted `AppUser`."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    is_deleted: bool
