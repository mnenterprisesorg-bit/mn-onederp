"""
Authentication — dependency injection registration.

Traces to: Coding Standards Section 13, Milestone M1B ("Authentication
dependency injection"), Milestone M1C ("Replace client-supplied tenant
header with verified JWT tenant claim wherever production logic
applies").

`get_current_user` is the dependency `app/core/security.py`'s
`get_current_principal` TODO anticipated since Milestone M0 — it layers
a real `AppUser` lookup on top of the verified-token identity.

RESOLVED (Milestone M1C): `AuthenticationService`'s session can no
longer come from one shared `get_tenant_session` dependency — login,
refresh, and logout each legitimately resolve tenant identity a
different way (login: explicit body field, no token exists yet;
refresh: the refresh token's own claim; logout: the same, but
leniently — see `try_logout`). Two `Depends()`-based provider functions
plus one standalone function reflect that, sharing the actual
`AuthenticationService` construction logic (`_build_authentication_service`)
so the difference is only in *which session* gets passed in, not
duplicated wiring (Coding Standards Section 1). No general-purpose
"standard" provider exists — every current caller (login, refresh,
logout) has its own specific tenant-resolution need; a generic one
would have had zero callers (removed during M1C's own final review,
per "no dead code").
"""

from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import AuthenticatedPrincipal, decode_token, get_current_principal
from app.db.tenant_context import (
    get_tenant_session,
    get_tenant_session_for_login,
    get_tenant_session_from_refresh_token,
    open_session_for_tenant,
)
from app.models.app_user import AppUser
from app.repositories.app_user import AppUserRepository
from app.repositories.auth_credential import AuthCredentialRepository
from app.repositories.user_session import UserSessionRepository
from app.services.authentication import AuthenticationService


def _build_authentication_service(session: Session) -> AuthenticationService:
    """The one place `AuthenticationService` is actually constructed —
    every provider below calls this with a differently-sourced session,
    never rebuilding the repository wiring itself (Coding Standards
    Section 1)."""
    return AuthenticationService(
        app_user_repository=AppUserRepository(session),
        auth_credential_repository=AuthCredentialRepository(session),
        user_session_repository=UserSessionRepository(session),
    )


def get_authentication_service_for_login(
    session: Session = Depends(get_tenant_session_for_login),
) -> AuthenticationService:
    """
    Login-specific provider: no access or refresh token exists yet, so
    tenant identity comes from the request body's `tenant_id` field, via
    `get_tenant_session_for_login` — an explicit credential-like input,
    not a trusted-by-default header (see app/db/tenant_context.py's
    module docstring for why this is a different, acceptable trust
    model). Using `Depends()` here (rather than manually driving the
    session generator) lets FastAPI manage the session's lifecycle
    correctly, same as every other session dependency in this codebase.
    """
    return _build_authentication_service(session)


def get_authentication_service_for_refresh(
    session: Session = Depends(get_tenant_session_from_refresh_token),
) -> AuthenticationService:
    """Used by `/auth/refresh`, which legitimately requires a fully
    valid (unexpired, correctly signed) refresh token — an invalid token
    should fail loudly here, unlike logout (see `try_logout` below)."""
    return _build_authentication_service(session)


def get_authentication_service(
    session: Session = Depends(get_tenant_session),
) -> AuthenticationService:
    """
    The standard, access-token-authenticated provider. Removed as
    unused dead code during RC-1's own final review (zero callers at
    the time); re-added here for CR-008's `/auth/change-password`
    endpoint, its first genuine caller — the removal was correct when
    made (Coding Standards' "no dead code" applied to a function with
    no plan, not this one, which now has a concrete need).
    """
    return _build_authentication_service(session)


def try_logout(token: str) -> None:
    """
    DECISION: NOT a FastAPI dependency — called directly by the logout
    route handler, deliberately, because
    `get_authentication_service_for_refresh`'s dependency chain requires
    a fully valid token and would make logout with an already-expired or
    malformed token return 401 instead of the idempotent 204
    `AuthenticationService.logout()` is designed to provide (its own
    docstring: "succeeds silently rather than erroring"). Any decode
    failure here (expired, malformed, wrong signature) means there is
    nothing meaningful to revoke either way — silently returns rather
    than raising (Coding Standards Section 7: "meaningfully handled"
    here means logout's own success criteria don't require this token to
    have been valid in the first place).

    Owns its session's full lifecycle within this one function — not
    wired into FastAPI's `Depends()` generator cleanup, so the session
    generator is driven manually and explicitly closed (`gen.close()`
    triggers `open_session_for_tenant`'s own `finally: session.close()`
    block, the same cleanup `Depends()` would have triggered).
    """
    try:
        payload = decode_token(token, expected_type="refresh")
    except HTTPException:
        return

    session_gen = open_session_for_tenant(payload["tenant_id"])
    session = next(session_gen)
    try:
        service = _build_authentication_service(session)
        service.logout(token)
    finally:
        session_gen.close()


# --- Current-user dependency -------------------------------------------
def get_current_user(
    principal: AuthenticatedPrincipal = Depends(get_current_principal),
    session: Session = Depends(get_tenant_session),
) -> AppUser:
    """
    Resolves the verified token's subject claim to a real, active
    `AppUser` row, in the SAME tenant the token itself claims (Milestone
    M1C — `get_tenant_session` is now sourced from this same verified
    principal, closing the header/JWT tenant-mismatch gap that existed
    through Milestone M1B). RBAC/permission-based authorization on top
    of this identity is a separate concern — see
    `app/dependencies/authorization.py`.
    """
    repository = AppUserRepository(session)
    try:
        user_id = UUID(principal.subject)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject."
        ) from exc

    user = repository.get_by_id(user_id)
    if user is None or user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive."
        )
    return user
