# CR-008 — SEC-002 Remediation: Password Strength Policy and Failed-Login Lockout

**Status:** Approved and Applied (Canonical Edition v1.3)
**Origin:** RC-1 Foundation Readiness Review's Lead Finding — BRS SEC-002 ("Password policy enforces a minimum length/complexity, with failed-login lockout after a configurable threshold") was found unimplemented anywhere in the codebase, traced back through a pre-existing gap in SRS (which BRS explicitly deferred the "exact thresholds" to, but never received them) and Development Blueprint Section 9 (also silent on it).

## 1. Current Documentation

Phase 4 Section 23.6 (`auth_credential`, Canonical Edition v1.2) listed only `id`, `user_id`, `auth_provider`, `provider_ref`, and Tier 1 — no column supported tracking failed attempts or a lockout state. BRS Section 13's SEC-002 stated the requirement but left "exact thresholds" to SRS, which never specified them.

## 2. Gap

No password strength validation existed anywhere (passwords of any content, including empty-adjacent trivial strings, would hash and store successfully). No failed-login tracking existed — `AuthenticationService.login()` rejected a wrong password with a generic error but recorded nothing and imposed no consequence for repeated attempts, leaving the live `/auth/login` endpoint with no defense against online brute-force guessing.

## 3. Resolution Applied

- **Password Strength Validation:** `PasswordPolicyService`, configurable via `Settings` (minimum length, uppercase/lowercase/digit/special-character requirements, each independently toggleable). Enforced at the one place a password is ever set — `AuthenticationService.set_password()` — used by both initial credential creation and the new `/auth/change-password` endpoint.
- **Failed Login Protection:** `auth_credential` gains `failed_login_count` and `locked_until` (this CR's schema change). `AuthenticationService.login()` checks `locked_until` before attempting password verification; increments the counter on failure; locks the account once a configurable threshold is reached, for a configurable duration; resets the counter to zero on the next successful login.
- **Audit Logging:** Failed login attempts, lockout events, and lockout-expiry ("unlock") events are logged via the existing structured logging framework (`app/core/logging.py`, unchanged since Milestone M0) at WARNING level, with `extra_fields` carrying enough context (email, tenant_id, reason) to investigate without ever logging the password itself.
- **Explicitly excluded, per this CR's own scope:** MFA, CAPTCHA, OTP, rate limiting (IP-based or otherwise) — none of these were requested and none were implemented.

## 4. Documentation Sections Affected

Phase 4 Database Architecture, Section 23.6 only (Canonical Edition v1.3). Alongside this CR's own addition, the same edit retroactively documents `credential_secret` — implemented in code at Milestone M1B but never previously added to this document's own column list, a housekeeping correction rather than a new decision.

## 5. Implementation Changes Required

Yes — this CR is implementation-first, unlike CR-005 through CR-007 (which were documentation clarifications of already-correct code). See `app/models/auth_credential.py`, `app/services/password_policy.py`, `app/services/authentication.py`, `app/core/config.py`, `alembic_tenant/versions/0004_*.py`, and `app/api/auth/router.py` for the full implementation.

## 6. Verification

RC-1's Security Audit is re-run after implementation — see `docs/development-guides/CR-008-implementation-and-rc1-reaudit.md` for the full validation, including the specific SEC-002 checklist re-confirmed item by item.
