"""
PasswordPolicyService tests.

Traces to: CR-008, "Password Strength Validation... Configurable
password policy." Genuine, running tests — pure validation logic needs
no database.
"""

import pytest

from app.services.password_policy import PasswordPolicyService, PasswordPolicyViolationError


def test_strong_password_passes() -> None:
    PasswordPolicyService.validate("Correct-Horse-9-Battery")  # must not raise


def test_too_short_password_rejected() -> None:
    with pytest.raises(PasswordPolicyViolationError) as exc_info:
        PasswordPolicyService.validate("Sh0rt!")
    assert any("characters long" in v for v in exc_info.value.violations)


def test_missing_uppercase_rejected() -> None:
    with pytest.raises(PasswordPolicyViolationError) as exc_info:
        PasswordPolicyService.validate("all-lowercase-123!")
    assert any("uppercase" in v for v in exc_info.value.violations)


def test_missing_lowercase_rejected() -> None:
    with pytest.raises(PasswordPolicyViolationError) as exc_info:
        PasswordPolicyService.validate("ALL-UPPERCASE-123!")
    assert any("lowercase" in v for v in exc_info.value.violations)


def test_missing_digit_rejected() -> None:
    with pytest.raises(PasswordPolicyViolationError) as exc_info:
        PasswordPolicyService.validate("NoDigitsHere!")
    assert any("digit" in v for v in exc_info.value.violations)


def test_missing_special_char_rejected() -> None:
    with pytest.raises(PasswordPolicyViolationError) as exc_info:
        PasswordPolicyService.validate("NoSpecialChar123")
    assert any("special character" in v for v in exc_info.value.violations)


def test_multiple_violations_all_reported_together() -> None:
    """A caller should see everything wrong in one pass, not one
    rejection at a time (this service's own documented design)."""
    with pytest.raises(PasswordPolicyViolationError) as exc_info:
        PasswordPolicyService.validate("weak")
    violations = exc_info.value.violations
    assert len(violations) >= 3  # too short, no uppercase, no digit, no special char


def test_policy_is_configurable() -> None:
    """The policy reads from Settings on every call — changing settings
    changes behavior without a code change, per CR-008's own
    'Configurable password policy' requirement."""
    from app.core.config import get_settings

    get_settings.cache_clear()
    import os

    os.environ["PASSWORD_MIN_LENGTH"] = "20"
    try:
        get_settings.cache_clear()
        with pytest.raises(PasswordPolicyViolationError) as exc_info:
            # 19 chars, satisfies every rule except the new 20-char minimum
            PasswordPolicyService.validate("Short-Pass1-Valid!")
        assert any("20 characters" in v for v in exc_info.value.violations)
    finally:
        del os.environ["PASSWORD_MIN_LENGTH"]
        get_settings.cache_clear()
