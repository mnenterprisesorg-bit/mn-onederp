"""
Authentication schemas.

Traces to: Milestone M1B — Login API, Logout API, refresh, current-user
endpoint. One file for all of them, deliberately — these are small,
tightly related request/response shapes for a single cohesive concern
(the auth API's contract), not five unrelated entities (Coding Standards
Section 4's single-responsibility test: this file's one responsibility
is "the auth API's request/response contract").
"""

import uuid

from pydantic import BaseModel, ConfigDict, EmailStr


class LoginRequest(BaseModel):
    """
    `tenant_id` is required as of Milestone M1C — see
    app/db/tenant_context.py's module docstring for why an explicit
    login-time field is the correct trust model here, unlike the header
    it replaces for every other (authenticated) endpoint: a wrong
    `tenant_id` simply fails to find the user, the same generic outcome
    as a wrong password, with no session or identity yet to leak.
    """

    tenant_id: str
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Returned by both login and refresh — the same shape, since both
    issue a fresh token pair (Coding Standards Section 1: one response
    shape for one kind of outcome, not duplicated per endpoint)."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


class CurrentUserResponse(BaseModel):
    """The "Current User endpoint" response — deliberately just identity
    fields, no role/permission data (RBAC/permission evaluation is
    explicitly out of scope for this milestone)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: str
    status: str


class ChangePasswordRequest(BaseModel):
    """CR-008 — self-service password change. Requires the current
    password (standard re-authentication for a sensitive operation);
    `new_password` is validated against the configured policy by
    `AuthenticationService.set_password`, not here — this schema only
    enforces structural shape (both fields present, both strings), never
    business rules like minimum length (Coding Standards Section 1: the
    service layer owns policy, not the request schema)."""

    old_password: str
    new_password: str
