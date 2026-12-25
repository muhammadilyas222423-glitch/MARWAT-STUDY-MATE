import streamlit as st

from src.auth.session import require_auth
from src.db import repositories as repo
from src.db.connection import db_session
from src.services.study import choose_lecture, choose_set, make_set, show_error

uid = int(require_auth()["id"])
st.title("Quizzes")
doc_id, rows = choose_lecture(uid)
if st.button("Generate new quiz", type="primary"):
    try:
        make_set(uid, doc_id, rows, "quiz")
    except Exception as exc:
        show_error(exc)

set_id, items = choose_set(uid, "quiz")
with st.form(f"quiz{set_id}"):
    answers = [st.radio(f"{n}. {q['question']}", q["options"], index=None, key=f"q{set_id}_{n}")
               for n, q in enumerate(items, 1)]
    submitted = st.form_submit_button("Submit answers")

if submitted:
    if None in answers:
        st.warning("Answer every question first.")
    else:
        score = sum(a == q["answer"] for a, q in zip(answers, items))
        with db_session() as conn:
            repo.create_quiz_attempt(conn, user_id=uid, generation_id=set_id,
                                     answers={str(i): a for i, a in enumerate(answers)},
                                     score=score, total=len(items))
        st.success(f"Score: {score}/{len(items)} ({score / len(items):.0%})")
        for n, (a, q) in enumerate(zip(answers, items), 1):
            st.text(f"{n}. {'Correct' if a == q['answer'] else 'Wrong'}. Answer: {q['answer']}")
