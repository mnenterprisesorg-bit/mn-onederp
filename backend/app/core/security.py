"""
JWT token mechanics.

Traces to: Development Blueprint Section 9 (Authentication &
Authorization Flow — JWT-based, per Phase 1's fixed choice), Coding
Standards Section 9 (Security Rules), Milestone M1B security
requirements ("Separate Access Token / Separate Refresh Token,
Configurable expiration, Secret management through configuration, No
hardcoded secrets").

This module holds pure token mechanics only — encode, decode, verify.
It does NOT decide whether a login attempt succeeds (that's
AuthenticationService), does NOT query the database, and does NOT
implement the current-user lookup (that's the `get_current_user`
dependency in app/dependencies/authentication.py, layered on top of the
`get_current_principal` dependency defined here — the split matters:
this file verifies a token's own validity; the dependency module resolves
that verified token to a real user, per Coding Standards Section 1's
service/data-access separation applied to authentication specifically).

Access and refresh tokens are distinguished by a `token_type` claim
embedded in the JWT itself — this prevents a caller from presenting a
refresh token where an access token is expected (or vice versa) even if
both are technically valid, signed JWTs; the type claim is checked
explicitly wherever it matters.
"""

from datetime import UTC, datetime, timedelta
from typing import Any, Literal

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.config import get_settings

_bearer_scheme = HTTPBearer(auto_error=True)

TokenType = Literal["access", "refresh"]


def _create_token(
    subject: str, tenant_id: str, token_type: TokenType, expires_delta: timedelta
) -> str:
    """Shared encoding logic for both token types — Coding Standards
    Section 1 (no duplicated logic) applied to the one thing access and
    refresh tokens genuinely share: JWT construction. Everything that
    differs (expiry length, the type claim) is passed in, not
    duplicated per caller."""
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "tenant_id": tenant_id,
        "token_type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(subject: str, tenant_id: str) -> str:
    """Issues a short-lived access token. `subject` is the authenticated
    `app_user.id`; `tenant_id` is carried as a claim so tenant scoping
    (Coding Standards Section 9) can eventually be verified from the
    token itself rather than a client-supplied header (see
    app/db/tenant_context.py's own still-open TODO on that transition)."""
    settings = get_settings()
    return _create_token(
        subject, tenant_id, "access", timedelta(minutes=settings.access_token_expire_minutes)
    )


def create_refresh_token(subject: str, tenant_id: str) -> str:
    """Issues a long-lived refresh token. Unlike the access token, this
    one's validity is ALSO checked against `UserSession`'s persisted,
    revocable record (app/repositories/user_session.py) — the JWT's own
    expiry is the first check, not the only one, which is what makes
    revocation possible at all for an otherwise-stateless token format."""
    settings = get_settings()
    return _create_token(
        subject, tenant_id, "refresh", timedelta(days=settings.refresh_token_expire_days)
    )


def decode_token(token: str, expected_type: TokenType) -> dict[str, Any]:
    """
    Verifies and decodes a JWT, additionally checking its `token_type`
    claim matches what the caller expects — a refresh token presented
    where an access token belongs (or vice versa) is rejected here, not
    silently accepted just because the signature happens to be valid.
    """
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    if payload.get("token_type") != expected_type:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Expected a {expected_type} token.",
        )
    return payload


class AuthenticatedPrincipal:
    """
    The verified identity of the caller, as decoded from their access
    token — NOT yet the full `app_user` row (role/permission claims,
    profile fields). `get_current_user` (app/dependencies/authentication.py)
    layers on top of this to resolve the real row.
    """

    def __init__(self, subject: str, tenant_id: str, claims: dict[str, Any]) -> None:
        self.subject = subject
        self.tenant_id = tenant_id
        self.claims = claims


def get_current_principal(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> AuthenticatedPrincipal:
    """
    FastAPI dependency: verifies the bearer token is a valid, unexpired
    ACCESS token and returns the caller's basic identity. Every
    protected router depends on this (directly, or via
    `get_current_user`, which layers a real `app_user` lookup on top) —
    per Coding Standards Section 9, the authorization check runs before
    any business logic, never after.
    """
    payload = decode_token(credentials.credentials, expected_type="access")
    subject = payload.get("sub")
    tenant_id = payload.get("tenant_id")
    if not subject or not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is missing required claims.",
        )
    return AuthenticatedPrincipal(subject=subject, tenant_id=tenant_id, claims=payload)
