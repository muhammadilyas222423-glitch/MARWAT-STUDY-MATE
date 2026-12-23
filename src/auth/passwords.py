"""Argon2 password hashing and verification utilities."""

from __future__ import annotations

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

_hasher = PasswordHasher()

# Precomputed dummy hash used to equalize login timing when an email is not found.
_DUMMY_HASH: str = _hasher.hash("marwat-study-mate-dummy-timing-shield")


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Verify a plaintext password against an Argon2 hash."""
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def dummy_verify(password: str) -> None:
    """Run a constant-work Argon2 check when the account does not exist."""
    verify_password(_DUMMY_HASH, password)


def needs_rehash(password_hash: str) -> bool:
    """Return True if the stored hash should be upgraded to current Argon2 params."""
    try:
        return _hasher.check_needs_rehash(password_hash)
    except InvalidHashError:
        return False
