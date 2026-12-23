"""Authentication business logic: registration, login, lockout, and password change."""

from __future__ import annotations

import math
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.auth.passwords import dummy_verify, hash_password, needs_rehash, verify_password
from src.config import LOCKOUT_MINUTES, MAX_FAILED_LOGIN_ATTEMPTS
from src.db.connection import db_session
from src.db.repositories import (
    create_user,
    get_user_by_email,
    get_user_password_hash,
    log_activity,
    record_failed_login,
    reset_login_failures,
    update_user_password,
)
from src.security.validation import (
    normalize_email,
    validate_email,
    validate_name,
    validate_password,
)

GENERIC_LOGIN_ERROR = "Invalid email or password."


@dataclass(frozen=True)
class AuthResult:
    ok: bool
    message: str
    user: dict[str, Any] | None = None


def _parse_utc(iso_str: str | None) -> datetime | None:
    if not iso_str:
        return None
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _lockout_minutes_remaining(locked_until: str | None, now: datetime) -> int:
    unlock_dt = _parse_utc(locked_until)
    if unlock_dt is None or unlock_dt <= now:
        return 0
    remaining_seconds = (unlock_dt - now).total_seconds()
    return max(1, math.ceil(remaining_seconds / 60.0))


def register_student(
    *,
    name: str,
    email: str,
    password: str,
    confirm_password: str,
    db_path: Path | None = None,
) -> AuthResult:
    """Validate inputs, hash password with Argon2, and register a new student."""
    ok_name, name_or_err = validate_name(name)
    if not ok_name:
        return AuthResult(ok=False, message=name_or_err)

    ok_email, email_or_err = validate_email(email)
    if not ok_email:
        return AuthResult(ok=False, message=email_or_err)

    ok_pw, pw_err = validate_password(password)
    if not ok_pw:
        return AuthResult(ok=False, message=pw_err)

    if password != confirm_password:
        return AuthResult(ok=False, message="Passwords do not match.")

    pw_hash = hash_password(password)

    try:
        with db_session(db_path) as conn:
            if get_user_by_email(conn, email_or_err) is not None:
                return AuthResult(
                    ok=False,
                    message="An account with this email already exists. Please log in instead.",
                )
            user = create_user(
                conn,
                name=name_or_err,
                email=email_or_err,
                password_hash=pw_hash,
            )
    except sqlite3.IntegrityError:
        return AuthResult(
            ok=False,
            message="An account with this email already exists. Please log in instead.",
        )

    return AuthResult(ok=True, message="Account created successfully.", user=user)


def authenticate_student(
    *,
    email: str,
    password: str,
    db_path: Path | None = None,
) -> AuthResult:
    """Authenticate a student with generic errors and temporary failure lockout."""
    clean_email = normalize_email(email)
    if not clean_email or not password:
        return AuthResult(ok=False, message=GENERIC_LOGIN_ERROR)

    now = datetime.now(timezone.utc)

    with db_session(db_path) as conn:
        record = get_user_by_email(conn, clean_email)
        if record is None:
            dummy_verify(password)
            return AuthResult(ok=False, message=GENERIC_LOGIN_ERROR)

        user_id = int(record["id"])
        remaining = _lockout_minutes_remaining(record["locked_until"], now)
        if remaining > 0:
            return AuthResult(
                ok=False,
                message=(
                    f"Account temporarily locked after repeated failed attempts. "
                    f"Please try again in {remaining} minute(s)."
                ),
            )

        if not verify_password(record["password_hash"], password):
            # If a previous lockout expired, restart the counter at 1.
            previous_failures = (
                0 if record["locked_until"] is not None else int(record["failed_attempts"])
            )
            attempts = previous_failures + 1
            locked_until: str | None = None
            if attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
                locked_until = (now + timedelta(minutes=LOCKOUT_MINUTES)).isoformat(
                    timespec="seconds"
                )
                record_failed_login(
                    conn,
                    user_id=user_id,
                    failed_attempts=attempts,
                    locked_until=locked_until,
                )
                return AuthResult(
                    ok=False,
                    message=(
                        f"Too many failed login attempts. Your account is temporarily "
                        f"locked for {LOCKOUT_MINUTES} minutes."
                    ),
                )

            record_failed_login(
                conn,
                user_id=user_id,
                failed_attempts=attempts,
                locked_until=None,
            )
            return AuthResult(ok=False, message=GENERIC_LOGIN_ERROR)

        # Success: clear lockout/failures and transparently upgrade hash if needed.
        reset_login_failures(conn, user_id=user_id)
        if needs_rehash(record["password_hash"]):
            update_user_password(conn, user_id=user_id, password_hash=hash_password(password))

        log_activity(conn, user_id=user_id, action="login", object_type="user", object_id=user_id)
        safe_user = {
            "id": user_id,
            "name": record["name"],
            "email": record["email"],
            "created_at": record["created_at"],
        }
        return AuthResult(ok=True, message="Welcome back!", user=safe_user)


def change_password(
    *,
    user_id: int,
    current_password: str,
    new_password: str,
    confirm_password: str,
    db_path: Path | None = None,
) -> AuthResult:
    """Change a logged-in student's password after verifying the current one."""
    ok_pw, pw_err = validate_password(new_password)
    if not ok_pw:
        return AuthResult(ok=False, message=pw_err)
    if new_password != confirm_password:
        return AuthResult(ok=False, message="New passwords do not match.")

    with db_session(db_path) as conn:
        current_hash = get_user_password_hash(conn, user_id)
        if current_hash is None or not verify_password(current_hash, current_password):
            return AuthResult(ok=False, message="Current password is incorrect.")
        update_user_password(conn, user_id=user_id, password_hash=hash_password(new_password))
        log_activity(
            conn,
            user_id=user_id,
            action="password_changed",
            object_type="user",
            object_id=user_id,
        )
    return AuthResult(ok=True, message="Password updated successfully.")
