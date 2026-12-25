import json

import streamlit as st

from src.auth.session import require_auth
from src.db import repositories as repo
from src.db.connection import db_session

uid = int(require_auth()["id"])
st.title("History")
kinds = {"Chats": None, "Summaries": "summary", "MCQs": "mcqs", "Questions": "questions",
         "Flashcards": "flashcards", "Quiz sets": "quiz", "Quiz results": None}
for tab, (label, kind) in zip(st.tabs(list(kinds)), kinds.items()):
    with tab, db_session() as conn:
        if label == "Chats":
            for chat in repo.list_chats(conn, user_id=uid):
                with st.expander(f"#{chat['id']} {chat['title']}"):
                    for m in repo.list_messages(conn, user_id=uid, chat_id=chat["id"]):
                        st.chat_message(m["role"]).markdown(m["content"])
        elif label == "Quiz results":
            for r in repo.list_quiz_attempts(conn, user_id=uid):
                st.text(f"{r['created_at'][:16]}  Score {r['score']}/{r['total']}")
        else:
            for g in repo.list_generations(conn, user_id=uid, gen_type=kind):
                content = json.loads(g["content_json"])
                with st.expander(f"#{g['id']} {g['created_at'][:16]}"):
                    if "text" in content:
                        st.markdown(content["text"])
                    for item in content.get("items", []):
                        st.text(item.get("question") or item.get("front"))
                        st.text(f"Answer: {item.get('answer') or item.get('back')}")
