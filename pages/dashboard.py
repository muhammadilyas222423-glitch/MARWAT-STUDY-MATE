"""Student Dashboard — real database metrics, recent activity, and quick actions."""

from __future__ import annotations

import html

import streamlit as st

from src.auth.session import require_auth
from src.db.connection import db_session
from src.db.repositories import get_dashboard_stats, list_recent_activity
from src.ui.components import (
    render_empty_state,
    render_footer,
    render_hero,
    render_stat_card,
    render_status_badge,
)

user = require_auth()
user_id = int(user["id"])

with db_session() as conn:
    stats = get_dashboard_stats(conn, user_id=user_id)
    recent_activity = list_recent_activity(conn, user_id=user_id, limit=8)

# Session-only key counts as Connected without persisting to disk.
api_status = "Connected" if st.session_state.get("session_api_key") else stats["api_status"]
badge_variant = "ok" if api_status == "Connected" else ("error" if api_status == "Invalid" else "warn")

render_hero(
    title=f"Welcome, {user['name']}",
    subtitle="Here is your personal study overview. Everything shown here belongs strictly to your account.",
    eyebrow="Student Dashboard",
    show_logo=False,
)

st.markdown(
    f"**Gemini Connection Status:** {render_status_badge(api_status, badge_variant)}",
    unsafe_allow_html=True,
)

if api_status != "Connected":
    st.info(
        "Your Gemini API key is not connected yet. Key setup and encryption are coming in **Phase 3 (Settings & BYOK)**."
    )

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_stat_card(
        label="Documents",
        value=str(stats["documents"]),
        subtitle="Uploaded lectures",
    )
with c2:
    render_stat_card(
        label="Quizzes Taken",
        value=str(stats["quizzes_taken"]),
        subtitle="Completed attempts",
    )
with c3:
    render_stat_card(
        label="Flashcard Sets",
        value=str(stats["flashcard_sets"]),
        subtitle="Saved study decks",
    )
with c4:
    avg_val = f"{stats['avg_quiz_score']}%" if stats["avg_quiz_score"] is not None else "—"
    render_stat_card(
        label="Avg Quiz Score",
        value=avg_val,
        subtitle="Across all attempts" if stats["avg_quiz_score"] is not None else "No attempts yet",
    )

st.markdown("### Quick Actions")
q1, q2, q3, q4 = st.columns(4)
with q1:
    if st.button("My Lectures", use_container_width=True):
        st.switch_page("pages/my_lectures.py")
with q2:
    if st.button("Chat with Lectures", use_container_width=True):
        st.switch_page("pages/chat.py")
with q3:
    if st.button("Quizzes", use_container_width=True):
        st.switch_page("pages/quizzes.py")
with q4:
    if st.button("Settings", type="primary", use_container_width=True):
        st.switch_page("pages/settings.py")

st.markdown("### Recent Activity")
if not recent_activity:
    render_empty_state(
        title="No activity yet",
        message="Your account actions, lecture uploads, chats, and quiz attempts will appear here automatically.",
    )
else:
    action_labels = {
        "account_created": "Account created",
        "login": "Logged in",
        "logout": "Logged out",
        "password_changed": "Password updated",
        "document_uploaded": "Uploaded lecture",
        "document_deleted": "Deleted lecture",
        "quiz_completed": "Completed quiz",
    }
    rows_html = []
    for item in recent_activity:
        label = action_labels.get(item["action"], item["action"].replace("_", " ").title())
        ts = str(item["created_at"]).replace("T", " ").replace("+00:00", " UTC")
        rows_html.append(
            f'<div style="display:flex;justify-content:space-between;gap:1rem;'
            f'padding:0.55rem 0;border-bottom:1px solid #E2E8F0;font-size:0.93rem;">'
            f'<span><strong>{html.escape(label)}</strong></span>'
            f'<span style="color:#64748B;">{html.escape(ts)}</span>'
            f'</div>'
        )
    st.markdown(f'<div class="msm-card">{"".join(rows_html)}</div>', unsafe_allow_html=True)

render_footer()
