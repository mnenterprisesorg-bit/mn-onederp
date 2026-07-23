"""
Password hashing service.

Traces to: Milestone M1B security requirements — "Argon2id preferred. If
unavailable: bcrypt. Never plain SHA."

Uses passlib's CryptContext with `schemes=["argon2", "bcrypt"]` — this is
the standard library-level mechanism for exactly this preference-with-
fallback requirement: `CryptContext` hashes new passwords with the first
scheme in the list (argon2id, passlib's default argon2 variant) while
still correctly verifying against either scheme, so a hash produced
under either algorithm remains checkable without a migration step. No
raw SHA anywhere in this file or reachable from it.

Pure utility — no database access, no business logic beyond hashing
mechanics. Depended on by AuthenticationService, never called directly
by a router.
"""

from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["argon2", "bcrypt"], deprecated="auto")


class PasswordService:
    """Stateless password hashing/verification. No constructor
    dependencies — nothing here needs injection, since it holds no state
    and touches no database (Coding Standards Section 13 — dependency
    injection applies to what actually varies or needs a test double;
    a stateless utility doesn't)."""

    @staticmethod
    def hash_password(plain_password: str) -> str:
        """Hashes a plaintext password. The resulting string encodes
        which algorithm was used, so verification never needs to be told
        which scheme applies — passlib reads it from the hash itself."""
        return _pwd_context.hash(plain_password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verifies a plaintext password against a stored hash. Returns
        False on any mismatch or malformed hash — never raises for a
        wrong password, only for a genuinely broken input."""
        return _pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def needs_rehash(hashed_password: str) -> bool:
        """True if the stored hash was made with a deprecated scheme
        (e.g., a bcrypt hash predating an Argon2id migration) — callers
        (AuthenticationService.login) can use this to transparently
        re-hash on next successful login, never forcing a password reset
        just to move algorithms."""
        return _pwd_context.needs_update(hashed_password)
