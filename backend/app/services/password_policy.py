"""
Password policy service.

Traces to: CR-008 (RC-1 remediation), implementing BRS SEC-002's
"password policy enforces a minimum length/complexity." Configurable via
`Settings` (`app/core/config.py`) — every rule can be independently
toggled/adjusted without a code change, per CR-008's own "Configurable
password policy" requirement.

Pure validation logic — no hashing, no database access, no HTTP
concerns. Depended on by `AuthenticationService.set_password`, the one
place a password is ever set (Coding Standards Section 1: single
responsibility, no duplicated validation).
"""

import re

from app.core.config import get_settings


class PasswordPolicyViolationError(Exception):
    """Raised when a candidate password fails one or more configured
    policy rules. `violations` lists every rule that failed, not just
    the first — so a caller can show the user everything that needs
    fixing in one pass rather than one rejection at a time."""

    def __init__(self, violations: list[str]) -> None:
        self.violations = violations
        super().__init__("; ".join(violations))


class PasswordPolicyService:
    """Stateless password-strength validation. No constructor
    dependencies — reads configuration fresh on each call via
    `get_settings()`, consistent with every other settings-dependent
    module in this codebase."""

    @staticmethod
    def validate(password: str) -> None:
        """
        Raises `PasswordPolicyViolationError` if `password` fails any
        configured rule. Returns normally (no value) if the password is
        acceptable — the absence of an exception is the success signal,
        matching this codebase's existing exception-per-failure-mode
        pattern (`InvalidCredentialsError`, `DuplicateEmailError`, etc.).
        """
        settings = get_settings()
        violations: list[str] = []

        if len(password) < settings.password_min_length:
            violations.append(
                f"Password must be at least {settings.password_min_length} characters long."
            )
        if settings.password_require_uppercase and not re.search(r"[A-Z]", password):
            violations.append("Password must contain at least one uppercase letter.")
        if settings.password_require_lowercase and not re.search(r"[a-z]", password):
            violations.append("Password must contain at least one lowercase letter.")
        if settings.password_require_digit and not re.search(r"[0-9]", password):
            violations.append("Password must contain at least one digit.")
        if settings.password_require_special_char and not re.search(
            r"[^A-Za-z0-9]", password
        ):
            violations.append("Password must contain at least one special character.")

        if violations:
            raise PasswordPolicyViolationError(violations)
