"""MARWAT STUDY MATE — Main entry point and role-based multipage navigation."""

from __future__ import annotations

import streamlit as st

from src.auth.session import get_current_user, init_session_state, logout_user
from src.config import APP_NAME, APP_TAGLINE, LOGO_PATH
from src.db.connection import db_session, init_db
from src.db.repositories import get_api_credential_meta
from src.ui.components import render_sidebar_brand
from src.ui.theme import load_css

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_TAGLINE}",
    page_icon=str(LOGO_PATH) if LOGO_PATH.is_file() else None,
    layout="wide",
    initial_sidebar_state="auto",
)

# Ensure SQLite schema exists on startup (idempotent).
init_db()
init_session_state()
load_css()


def _build_logged_out_navigation():
    """Visitors who are not logged in see ONLY Landing, Sign up, Log in, About."""
    return st.navigation(
        {
            "Explore": [
                st.Page("pages/landing.py", title="Landing", icon=":material/home:", default=True),
                st.Page("pages/about.py", title="About", icon=":material/info:"),
            ],
            "Account": [
                st.Page("pages/login.py", title="Log in", icon=":material/login:"),
                st.Page("pages/signup.py", title="Sign up", icon=":material/person_add:"),
            ],
        }
    )


def _build_logged_in_navigation():
    """Authenticated students see the full study workspace navigation."""
    return st.navigation(
        {
            "Workspace": [
                st.Page("pages/dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
                st.Page("pages/my_lectures.py", title="My Lectures", icon=":material/menu_book:"),
                st.Page("pages/chat.py", title="Chat with Lectures", icon=":material/chat:"),
            ],
            "Study Tools": [
                st.Page("pages/summaries.py", title="Summaries", icon=":material/summarize:"),
                st.Page("pages/mcqs.py", title="MCQs", icon=":material/quiz:"),
                st.Page("pages/quizzes.py", title="Quizzes", icon=":material/assignment:"),
                st.Page("pages/questions.py", title="Questions", icon=":material/help:"),
                st.Page("pages/flashcards.py", title="Flashcards", icon=":material/style:"),
            ],
            "Account": [
                st.Page("pages/history.py", title="History", icon=":material/history:"),
                st.Page("pages/settings.py", title="Settings", icon=":material/settings:"),
            ],
        }
    )


def main() -> None:
    user = get_current_user()
    if user is None:
        render_sidebar_brand()
        pg = _build_logged_out_navigation()
    else:
        api_status = "Not connected"
        if st.session_state.get("session_api_key"):
            api_status = "Connected"
        else:
            with db_session() as conn:
                meta = get_api_credential_meta(conn, user_id=int(user["id"]))
                if meta:
                    api_status = str(meta["status"])

        render_sidebar_brand(user=user, api_status=api_status)
        pg = _build_logged_in_navigation()

        st.sidebar.divider()
        st.sidebar.button(
            "Log out",
            key="logout_btn",
            icon=":material/logout:",
            use_container_width=True,
            on_click=logout_user,
        )

    pg.run()


if __name__ == "__main__":
    main()
