"""
Authentication API router.

Traces to: Milestone M1B — Login API, Logout API, refresh, Current User
endpoint. Milestone M1C — tenant resolution updated to use verified JWT
claims (via the session providers this router depends on) rather than
any client-supplied header. Every handler here does exactly one thing:
translate an HTTP request into a call on `AuthenticationService` (or the
`get_current_user` dependency) and translate the result back into an
HTTP response — no handler contains business logic, password
verification, token mechanics, or tenant-resolution logic directly.

Secure cookie support: the refresh token is returned BOTH in the JSON
response body AND as an httpOnly, secure, `SameSite=Lax` cookie —
unchanged from Milestone M1B.
"""

from fastapi import APIRouter, Body, Cookie, Depends, HTTPException, Response, status

from app.core.config import get_settings
from app.db.tenant_context import TenantContext, get_tenant_context_from_refresh_token
from app.dependencies.authentication import (
    get_authentication_service,
    get_authentication_service_for_login,
    get_authentication_service_for_refresh,
    get_current_user,
    try_logout,
)
from app.models.app_user import AppUser
from app.schemas.auth import (
    ChangePasswordRequest,
    CurrentUserResponse,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    TokenResponse,
)
from app.services.authentication import (
    AuthenticationService,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)
from app.services.password_policy import PasswordPolicyViolationError

router = APIRouter(prefix="/auth", tags=["authentication"])

_REFRESH_COOKIE_NAME = "refresh_token"


def _set_refresh_cookie(response: Response, refresh_token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=_REFRESH_COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=settings.environment != "local",
        samesite="lax",
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
    )


@router.post("/login", response_model=TokenResponse)
def login(
    body: LoginRequest,
    response: Response,
    auth_service: AuthenticationService = Depends(get_authentication_service_for_login),
) -> TokenResponse:
    """
    `body.tenant_id` is used directly — no separate tenant-context
    dependency needed here, since the route already has the parsed body
    (Milestone M1C: login resolves tenant from this explicit field, not
    a header — see app/db/tenant_context.py's module docstring).
    """
    try:
        tokens = auth_service.login(body.email, body.password, body.tenant_id)
    except InvalidCredentialsError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    _set_refresh_cookie(response, tokens.refresh_token)
    return TokenResponse(access_token=tokens.access_token, refresh_token=tokens.refresh_token)


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    response: Response,
    body: RefreshRequest | None = Body(default=None),
    refresh_token_cookie: str | None = Cookie(default=None, alias=_REFRESH_COOKIE_NAME),
    tenant_context: TenantContext = Depends(get_tenant_context_from_refresh_token),
    auth_service: AuthenticationService = Depends(get_authentication_service_for_refresh),
) -> TokenResponse:
    """
    Tenant identity (`tenant_context.tenant_id`) is resolved from the
    refresh token's own verified claim (Milestone M1C) — the same token
    the request already supplies, decoded once for tenant resolution
    (this dependency) and once more inside `AuthenticationService.refresh`
    for the fuller revocation check (an accepted, documented redundancy —
    see app/db/tenant_context.py's own docstring).
    """
    token = (body.refresh_token if body else None) or refresh_token_cookie
    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="No refresh token provided."
        )

    try:
        tokens = auth_service.refresh(token, tenant_context.tenant_id)
    except InvalidRefreshTokenError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    _set_refresh_cookie(response, tokens.refresh_token)
    return TokenResponse(access_token=tokens.access_token, refresh_token=tokens.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    response: Response,
    body: LogoutRequest | None = Body(default=None),
    refresh_token_cookie: str | None = Cookie(default=None, alias=_REFRESH_COOKIE_NAME),
) -> None:
    """
    Idempotent, per `AuthenticationService.logout`'s own docstring —
    always returns 204, whether or not the token was still valid.
    Deliberately does NOT depend on `get_authentication_service_for_refresh`
    (that provider requires a fully valid token and would turn an
    already-expired/malformed logout token into a 401 — see
    `try_logout`'s own docstring for the full reasoning). Calls
    `try_logout` directly instead, which owns its own tenant resolution
    and silently no-ops on any decode failure.
    """
    token = (body.refresh_token if body else None) or refresh_token_cookie
    if token is not None:
        try_logout(token)
    response.delete_cookie(_REFRESH_COOKIE_NAME)


@router.get("/me", response_model=CurrentUserResponse)
def get_me(current_user: AppUser = Depends(get_current_user)) -> AppUser:
    """The "Current User endpoint" — identity only, no role/permission
    data (that's Milestone M1C's `app/dependencies/authorization.py`)."""
    return current_user


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    body: ChangePasswordRequest,
    current_user: AppUser = Depends(get_current_user),
    auth_service: AuthenticationService = Depends(get_authentication_service),
) -> None:
    """
    CR-008 — self-service password change. Requires authentication
    (`get_current_user`) and the current password (re-verified inside
    `AuthenticationService.change_password`). A policy violation on the
    new password maps to 400 (input validation — the request was
    well-formed but the value itself doesn't meet a stated rule),
    distinct from the 401 a wrong `old_password` produces (that's a
    credentials failure, not a validation one) — API Design's error-
    category discipline, applied here for the first time to a
    validation failure that isn't a login attempt.
    """
    try:
        auth_service.change_password(str(current_user.id), body.old_password, body.new_password)
    except InvalidCredentialsError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    except PasswordPolicyViolationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="; ".join(exc.violations)
        ) from exc
