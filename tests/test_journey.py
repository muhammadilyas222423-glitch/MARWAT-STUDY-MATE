"""Signup to logout with a simulated Gemini (no network)."""
import json
from types import SimpleNamespace as NS

import pymupdf
from streamlit.testing.v1 import AppTest

import src.db.connection as connection
from src import config
from src.auth.service import authenticate_student, register_student
from src.services import study


def test_student_journey(tmp_path, monkeypatch):
    monkeypatch.setattr(connection, "DB_PATH", tmp_path / "t.db")
    monkeypatch.setattr(config, "UPLOADS_DIR", tmp_path)
    connection.init_db()
    register_student(name="Test User", email="t@example.com",
                     password="Passw0rd!23", confirm_password="Passw0rd!23")
    user = authenticate_student(email="t@example.com", password="Passw0rd!23").user
    items = json.dumps([{"question": "q", "options": list("abcd"), "answer": "a",
                         "front": "f", "back": "b"}])
    models = NS(embed_content=lambda **k: NS(embeddings=[NS(values=[1.0] * 768)]),
                generate_content=lambda **k: NS(text=items))
    monkeypatch.setattr(study, "client_for", lambda uid: NS(models=models))
    doc = pymupdf.open()
    doc.new_page().insert_text((50, 50), "hello")
    study.ingest(user["id"], "a.pdf", doc.tobytes())

    def page(name):
        app = AppTest.from_file(str(config.BASE_DIR / f"pages/{name}.py"))
        app.session_state["auth_user"] = user
        app.run(timeout=30)
        assert not app.exception, name
        return app

    def click(app, label):
        next(b for b in app.button if b.label == label).click()
        app.run(timeout=30)
        assert not app.exception and not app.error

    for name in ("my_lectures", "settings", "summaries", "mcqs", "questions"):
        page(name)
    page("chat").chat_input[0].set_value("hi").run(timeout=30)
    click(page("flashcards"), "Generate new set")
    quiz = page("quizzes")
    click(quiz, "Generate new quiz")
    quiz.radio[0].set_value("a")
    click(quiz, "Submit answers")
    assert [m.value for m in page("dashboard").metric] == ["1", "1", "1", "100.0%"]
    assert len(page("history").expander) == 3

    app = AppTest.from_file(str(config.BASE_DIR / "app.py"))
    app.session_state["auth_user"] = user
    app.run(timeout=30)
    next(b for b in app.sidebar.button if b.label == "Log out").click()
    app.run(timeout=30)
    assert app.session_state["auth_user"] is None
