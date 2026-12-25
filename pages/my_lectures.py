import streamlit as st

from src import config
from src.auth.session import require_auth
from src.db import repositories as repo
from src.db.connection import db_session
from src.services.study import ingest, show_error

uid = int(require_auth()["id"])
st.title("My Lectures")
file = st.file_uploader("Lecture PDF", type="pdf")
st.caption("The text is sent to Google's Gemini API for indexing.")
if file and st.button("Upload", type="primary"):
    try:
        ingest(uid, file.name, file.getvalue(), st.progress(0.0))
        st.success("Lecture ready.")
    except Exception as exc:
        show_error(exc)

with db_session() as conn:
    docs = repo.list_documents(conn, user_id=uid)
for d in docs:
    left, right = st.columns([4, 1])
    left.text(f"{d['filename']} ({d['pages']} pages)")
    if right.button("Delete", key=f"del{d['id']}"):
        with db_session() as conn:
            if repo.delete_document(conn, user_id=uid, document_id=d["id"]):
                (config.UPLOADS_DIR / str(uid) / d["stored_name"]).unlink(missing_ok=True)
        st.rerun()
