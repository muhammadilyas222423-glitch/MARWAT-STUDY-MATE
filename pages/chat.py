import streamlit as st

from src.auth.session import require_auth
from src.db import repositories as repo
from src.db.connection import db_session
from src.services.study import choose_lecture, client_for, embed, generate, search, show_error

uid = int(require_auth()["id"])
st.title("Chat with Lectures")
doc_id, rows = choose_lecture(uid)
chats = st.session_state.setdefault("chats", {})
if doc_id in chats:
    with db_session() as conn:
        for m in repo.list_messages(conn, user_id=uid, chat_id=chats[doc_id]):
            st.chat_message(m["role"]).markdown(m["content"])

if question := st.chat_input("Ask about this lecture"):
    st.chat_message("user").markdown(question)
    try:
        with st.spinner("Searching the lecture..."):
            found = search(rows, embed(client_for(uid), f"task: question answering | query: {question}"))
            answer = generate(uid, f"QUESTION: {question}", found)
        answer += "\n\n**Pages searched:** " + ", ".join(
            str(p) for p in sorted({r["page_start"] for r in found}))
        with db_session() as conn:
            if doc_id not in chats:
                chats[doc_id] = repo.create_chat(conn, user_id=uid, title=question[:60],
                                                 document_ids=[doc_id])
            for role, text in (("user", question), ("assistant", answer)):
                repo.add_message(conn, user_id=uid, chat_id=chats[doc_id], role=role, content=text)
        st.chat_message("assistant").markdown(answer)
    except Exception as exc:
        show_error(exc)
