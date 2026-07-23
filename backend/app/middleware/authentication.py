"""
Authentication middleware.

Traces to: Milestone M1B ("Authentication middleware must reject revoked
tokens").

DECISION, stated plainly rather than implied: this middleware verifies
every request's bearer token (signature, expiry, `token_type = access`)
if one is present, attaching the result to `request.state` — but it does
NOT perform a per-request database check against a revocation list for
ACCESS tokens. That is a deliberate architectural choice, not a gap:
access tokens are short-lived (default 60 minutes, `Settings.
access_token_expire_minutes`) and stateless by design (Development
Blueprint Section 9); checking every single request against a database
would eliminate the performance benefit of using stateless JWTs at all,
for a revocation window already bounded by the token's own short expiry.

REFRESH tokens are the actually-revocable artifact in this design
(`UserSession`, persisted, checked at the one point revocation matters —
`AuthenticationService.refresh()`/`.logout()`) — "reject revoked tokens"
is enforced there, not here, because that is the layer where a database
check costs nothing extra (refreshing already requires a server
round-trip) rather than costing one on every request. This middleware's
role in the overall guarantee is verifying token integrity and type on
every request; the revocation guarantee itself lives at the refresh/
logout layer. Documented explicitly so this isn't discovered as a
surprise later — the architecture is sound, but only if this scoping is
understood, not assumed away.

No business logic here — verification only. Malformed/expired/wrong-type
tokens are marked as such on `request.state`; whether a given route
*requires* a valid token is still decided by that route's own
`Depends(get_current_principal)` (or `get_current_user`), not by this
middleware, since many routes (login, health check) are intentionally
unauthenticated.
"""

from collections.abc import Awaitable, Callable

from fastapi import HTTPException, Request, Response
from jose import JWTError

from app.core.security import decode_token


class AuthenticationMiddleware:
    """
    ASGI middleware (Starlette-style) that attempts token verification
    on every request carrying a bearer token, attaching the outcome to
    `request.state.auth_claims` (the verified payload) or
    `request.state.auth_error` (a string reason, if verification
    failed) — never raising itself, since it runs before route matching
    and doesn't know whether the target route even requires auth.
    """

    def __init__(self, app: Callable) -> None:  # noqa: ANN401
        self.app = app

    async def __call__(self, scope: dict, receive: Callable, send: Callable) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive=receive)
        auth_header = request.headers.get("authorization", "")

        if auth_header.lower().startswith("bearer "):
            token = auth_header[7:]
            try:
                claims = decode_token(token, expected_type="access")
                scope["state"] = {**scope.get("state", {}), "auth_claims": claims}
            except (HTTPException, JWTError):
                # decode_token itself only ever raises HTTPException (it wraps
                # JWTError internally) — JWTError is caught here too as a
                # defensive second layer, not because decode_token is
                # expected to let one through; both outcomes mean the same
                # thing to this middleware: not authenticated, not a reason
                # to fail the request outright, since the target route may
                # not require auth at all.
                scope["state"] = {
                    **scope.get("state", {}),
                    "auth_error": "invalid_or_expired_token",
                }

        await self.app(scope, receive, send)
