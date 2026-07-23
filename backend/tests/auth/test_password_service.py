"""
PasswordService tests.

Traces to: Milestone M1B security requirements — Argon2id preferred,
bcrypt fallback, never plain SHA. Genuine, running tests — pure hashing
logic needs no database.
"""

from app.services.password import PasswordService


def test_hash_and_verify_roundtrip() -> None:
    hashed = PasswordService.hash_password("correct horse battery staple")
    assert PasswordService.verify_password("correct horse battery staple", hashed) is True


def test_verify_rejects_wrong_password() -> None:
    hashed = PasswordService.hash_password("correct horse battery staple")
    assert PasswordService.verify_password("wrong password", hashed) is False


def test_hash_uses_argon2_by_default() -> None:
    """Confirms the milestone's 'Argon2id preferred' requirement is
    actually what gets used, not just configured — passlib encodes the
    scheme name in the hash string itself."""
    hashed = PasswordService.hash_password("correct horse battery staple")
    assert hashed.startswith("$argon2")


def test_bcrypt_hash_still_verifies_and_flags_for_rehash() -> None:
    """A pre-existing bcrypt hash (e.g., from before an Argon2id
    migration) must still verify correctly, and PasswordService must
    recognize it as due for an upgrade — this is what makes the
    'Argon2id preferred, bcrypt fallback' requirement compatible with
    installations that already have bcrypt hashes on file."""
    from passlib.context import CryptContext

    bcrypt_only_context = CryptContext(schemes=["bcrypt"])
    bcrypt_hash = bcrypt_only_context.hash("correct horse battery staple")

    assert PasswordService.verify_password("correct horse battery staple", bcrypt_hash) is True
    assert PasswordService.needs_rehash(bcrypt_hash) is True


def test_fresh_argon2_hash_does_not_need_rehash() -> None:
    hashed = PasswordService.hash_password("correct horse battery staple")
    assert PasswordService.needs_rehash(hashed) is False
