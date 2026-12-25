import streamlit as st

from src.auth.session import require_auth
from src.db import repositories as repo
from src.db.connection import db_session

user = require_auth()
uid = int(user["id"])
st.markdown(f"## Welcome, {user['name']}")
with db_session() as conn:
    stats = repo.get_dashboard_stats(conn, user_id=uid)
    recent = repo.list_recent_activity(conn, user_id=uid)

average = stats["avg_quiz_score"]
for column, (label, value) in zip(st.columns(4), (
        ("Lectures", stats["documents"]), ("Quizzes taken", stats["quizzes_taken"]),
        ("Flashcard sets", stats["flashcard_sets"]),
        ("Average score", "—" if average is None else f"{average}%"))):
    column.metric(label, value, border=True)
st.caption(f"Gemini: {stats['api_status']}")

st.markdown("### Quick Actions")
for column, (label, page) in zip(st.columns(4), (
        ("My Lectures", "my_lectures"), ("Chat with Lectures", "chat"),
        ("Quizzes", "quizzes"), ("Settings", "settings"))):
    if column.button(label, use_container_width=True):
        st.switch_page(f"pages/{page}.py")

st.subheader("Recent account activity")
for a in recent:
    st.text(f"{a['created_at'][:16]}  {a['action']}")
