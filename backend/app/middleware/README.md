# Middleware

`authentication.py` (M1B) — verifies bearer tokens request-wide.
`tenant_validation.py` (M1C) — a defense-in-depth sanity check on
already-decoded tenant claims; explicitly documented as NOT the primary
cross-tenant protection mechanism (that's structural, at the dependency
layer — see `app/db/tenant_context.py`). Runs after
`authentication.py` in the middleware stack — order matters, see
`app/main.py`.
