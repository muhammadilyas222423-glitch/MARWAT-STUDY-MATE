"""Fernet encryption for students' Gemini API keys."""
from __future__ import annotations

from cryptography.fernet import Fernet, InvalidToken

from src import config


class EncryptionError(Exception):
    """Safe-to-display error that never contains a secret."""


def _cipher() -> Fernet:
    key = config.APP_ENCRYPTION_KEY.strip()
    if not key:
        raise EncryptionError("APP_ENCRYPTION_KEY is not set in your .env file.")
    try:
        return Fernet(key.encode("ascii"))
    except ValueError:
        raise EncryptionError("APP_ENCRYPTION_KEY is not a valid Fernet key.") from None


def encrypt_api_key(api_key: str) -> str:
    """Return the encrypted form of a non-empty API key."""
    if not isinstance(api_key, str) or not api_key.strip():
        raise EncryptionError("The API key is empty.")
    return _cipher().encrypt(api_key.strip().encode("utf-8")).decode("ascii")


def decrypt_api_key(encrypted_key: str) -> str:
    """Return the API key stored in an encrypted token."""
    if not isinstance(encrypted_key, str) or not encrypted_key.strip():
        raise EncryptionError("No saved API key was found.")
    try:
        return _cipher().decrypt(encrypted_key.encode("ascii")).decode("utf-8")
    except (InvalidToken, UnicodeError):
        raise EncryptionError("The saved key cannot be decrypted. Please reconnect it.") from None
