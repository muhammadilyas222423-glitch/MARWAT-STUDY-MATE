"""Streamlit session management.

Authentication state lives strictly in Streamlit's server-side session_state.
No insecure cookies or URL tokens are used (a full browser refresh may log the
student out, which is documented honestly as a v1 limitation).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import streamlit as st

from src.db.connection import db_session
from src.db.repositories import log_activity

AUTH_USER_KEY = "auth_user"
SESSION_API_KEY = "session_api_key"


def init_session_state() -> None:
    """Ensure core session keys exist without overwriting active values."""
    if AUTH_USER_KEY not in st.session_state:
        st.session_state[AUTH_USER_KEY] = None
    if SESSION_API_KEY not in st.session_state:
        st.session_state[SESSION_API_KEY] = None


def get_current_user() -> dict[str, Any] | None:
    """Return the currently authenticated user dict, or None if logged out."""
    init_session_state()
    user = st.session_state.get(AUTH_USER_KEY)
    return dict(user) if isinstance(user, dict) and "id" in user else None


def is_authenticated() -> bool:
    """Return True when a student is logged in."""
    return get_current_user() is not None


def login_user(user: dict[str, Any]) -> None:
    """Store only safe user fields in session state and clear any prior session data."""
    st.session_state.clear()
    st.session_state[AUTH_USER_KEY] = {
        "id": int(user["id"]),
        "name": str(user["name"]),
        "email": str(user["email"]),
        "created_at": str(user.get("created_at", "")),
    }
    st.session_state[SESSION_API_KEY] = None


def logout_user(db_path: Path | None = None) -> None:
    """Log activity (if possible) and clear all session state on logout."""
    user = get_current_user()
    if user is not None:
        try:
            with db_session(db_path) as conn:
                log_activity(
                    conn,
                    user_id=int(user["id"]),
                    action="logout",
                    object_type="user",
                    object_id=int(user["id"]),
                )
        except Exception:
            # Logout must always clear the session even if activity logging fails.
            pass
    st.session_state.clear()
    st.session_state[AUTH_USER_KEY] = None
    st.session_state[SESSION_API_KEY] = None


def require_auth() -> dict[str, Any]:
    """Guard a protected page; halt rendering if the visitor is not logged in."""
    user = get_current_user()
    if user is None:
        st.warning("Please log in to access this page.")
        st.stop()
    return user
