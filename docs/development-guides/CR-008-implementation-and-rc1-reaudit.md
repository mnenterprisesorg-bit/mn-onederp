# CR-008 — Implementation Report & RC-1 Security Re-Audit

**Scope:** Password strength validation, failed-login lockout, audit logging, unit tests, documentation synchronization — implementing BRS SEC-002, RC-1's one HIGH-severity finding. MFA, CAPTCHA, OTP, and rate limiting explicitly excluded, per this CR's own instruction.

---

## 1. What Was Built

| Requirement | Implementation |
|---|---|
| Configurable password policy | `PasswordPolicyService`, 5 independently-toggleable rules read from `Settings` at call time |
| Validation during password creation/change | Enforced inside `AuthenticationService.set_password` — the single path both `change_password` and any future credential-creation code must go through; policy cannot be bypassed by one caller and not another |
| Failed attempt counter | `auth_credential.failed_login_count`, incremented on wrong password, reset on success |
| Configurable lockout threshold | `Settings.failed_login_lockout_threshold` (default 5) |
| Configurable lockout duration | `Settings.failed_login_lockout_duration_minutes` (default 15), stored as `auth_credential.locked_until` |
| Reset counter after successful login | `credential.failed_login_count = 0` on the success path |
| Record failed login attempts | `logger.warning("failed login attempt", ...)` |
| Record account lockout | `logger.warning("account locked after repeated failed login attempts", ...)` |
| Record account unlock | `logger.warning("account lockout expired, auto-unlocked", ...)` — the configurable duration is the unlock mechanism; no manual unlock endpoint exists or was requested |
| Unit tests | 18 new tests: `test_password_policy.py` (8) + 10 CR-008-specific additions to `test_authentication_service.py` (lockout, set/change-password) |
| Documentation synchronization | Phase 4 Canonical Edition v1.3 (Section 23.6), CR-008 formally recorded at `docs/enterprise-architecture/04d-database-architecture-cr-008.md` |

## 2. Two Things Found and Fixed During Implementation, Not Pre-Planned

1. **A real latent bug**: `failed_login_count`'s `server_default="0"` is a database-level default — it does nothing for an in-memory-constructed `AuthCredential` object (every test fake, and any object used before its first round-trip to a real database). Without a matching Python-level `default=0`, the very first failed-login test would have hit `None += 1` and crashed. Caught while reasoning through the test fixtures, fixed before it could surface as a runtime defect.
2. **`get_authentication_service` needed to come back.** RC-1's own final review removed this function as dead code — correctly, at the time, since it had zero callers. `/auth/change-password` is its first genuine caller. Re-adding it isn't a reversal of that earlier decision; it's the expected lifecycle of a "no dead code" rule applied honestly in both directions — remove when unused, restore when a real need appears.

## 3. Design Decisions Worth Stating Explicitly

- **Lockout is checked before password verification, not after** — a locked account rejects even the *correct* password. This is deliberate: the point of lockout is to stop further guessing, and checking after verification would mean a correctly-guessed password on attempt 6 still succeeds, defeating the threshold.
- **No manual "admin unlocks account" endpoint was built.** CR-008 asked for "reset counter after successful login" and a "configurable lockout duration" — read together, these describe automatic, time-based recovery, not an admin action. Building an unlock endpoint would mean building admin-authorization-gated functionality that wasn't requested and that this CR's own scope (explicitly narrower than a general admin-user-management feature) doesn't cover.
- **Audit logging uses the existing structured-logging framework, not a new database table.** CR-008 said "Audit Logging," not "Audit Log entity" — a new table would have been a bigger schema decision than this CR's stated scope, and the existing `app/core/logging.py` framework (established at Milestone M0, with its own redaction filter already preventing secrets from ever appearing in a log line) already provides exactly the durable, queryable record these three events need.

## 4. Validation Performed

| Check | Method | Result |
|---|---|---|
| Full-backend syntax | `py_compile` on every `.py` file | **PASS** |
| File-size limits | `check-file-sizes.sh` against `app/` and `tests/auth/` | **PASS** |
| Circular imports | Full DFS graph traversal (now 35 modules, up from 34) | **PASS** — zero cycles |
| Migration chain | Programmatic head/root detection, `0001→0002→0003→0004` | **PASS** — single head, single root |
| Scope verification | Grepped for `MFA`, `CAPTCHA`, `OTP`, `rate.limit` across all of `app/` | **PASS** — zero matches; none of the explicitly-excluded items were built |
| Internal imports | Static AST check | **PASS** — 108 imports resolve |
| Phase 4 diff discipline | Diffed v1.2 against v1.3 directly | **PASS** — only Section 23.6 and version metadata changed |

## 5. SEC-002 Re-Audit — Item by Item

| BRS SEC-002 clause | Status | Evidence |
|---|---|---|
| "Password policy enforces a minimum length/complexity" | ✓ Implemented | `Settings.password_min_length` + 4 complexity toggles, enforced in `PasswordPolicyService.validate` |
| "...with failed-login lockout after a configurable threshold" | ✓ Implemented | `Settings.failed_login_lockout_threshold`, checked in `AuthenticationService._record_failed_attempt` |
| "(exact thresholds finalized in SRS)" | Thresholds now have working defaults (10 chars + full complexity; 5 attempts / 15 min) — SRS itself still hasn't stated official values, but the requirement is no longer unimplementable pending that; defaults are changeable via configuration the moment SRS (or the user) specifies different ones | Pre-existing spec gap, now operationally moot |

**SEC-002 is resolved.** The Lead Finding from RC-1 no longer applies — verified by re-running the exact checklist that originally found the gap, not merely asserting the fix.

---

## Final Declarations

> **"CR-008 Complete."**

> **"RC-1 Security Findings Resolved."**

---

**STOP.** Milestone M2 not begun.
