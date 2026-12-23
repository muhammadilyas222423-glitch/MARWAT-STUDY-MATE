"""Input validation and sanitization helpers."""

from __future__ import annotations

import re
from pathlib import Path

from src.config import MIN_PASSWORD_LENGTH

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._ -]+")


def normalize_email(email: str) -> str:
    """Trim and lowercase an email address for consistent storage and lookup."""
    return email.strip().lower()


def validate_name(name: str) -> tuple[bool, str]:
    """Validate a student's display name."""
    cleaned = name.strip()
    if len(cleaned) < 2:
        return False, "Please enter your name (at least 2 characters)."
    if len(cleaned) > 100:
        return False, "Name must be 100 characters or fewer."
    return True, cleaned


def validate_email(email: str) -> tuple[bool, str]:
    """Validate and normalize an email address."""
    cleaned = normalize_email(email)
    if not cleaned or len(cleaned) > 254 or not _EMAIL_RE.match(cleaned):
        return False, "Please enter a valid email address."
    return True, cleaned


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password length constraints."""
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters long."
    if len(password) > 256:
        return False, "Password must be 256 characters or fewer."
    return True, ""


def sanitize_filename(filename: str) -> str:
    """Strip directory paths and unsafe characters from a display filename."""
    base = Path(filename.replace("\\", "/")).name.strip()
    cleaned = _SAFE_FILENAME_RE.sub("_", base).strip(". ")
    if not cleaned:
        return "document.pdf"
    return cleaned[:150]
