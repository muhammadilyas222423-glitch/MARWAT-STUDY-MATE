"""Phase 2 tests: SQLite schema, Argon2 auth, lockout, isolation, and UI navigation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.auth.passwords import hash_password, verify_password
from src.auth.service import (
    GENERIC_LOGIN_ERROR,
    authenticate_student,
    change_password,
    register_student,
)
from src.config import BASE_DIR, MAX_FAILED_LOGIN_ATTEMPTS
from src.db import connection, repositories as repo


@pytest.fixture()
def temp_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "test_study_mate.db"
    connection.init_db(db_file)
    return db_file


def test_schema_pragmas_and_tables(temp_db: Path) -> None:
    with connection.db_session(temp_db) as conn:
        fk = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        jm = conn.execute("PRAGMA journal_mode;").fetchone()[0]
        assert fk == 1
        assert str(jm).lower() == "wal"

        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }
        expected = {
            "users",
            "api_credentials",
            "settings",
            "documents",
            "chunks",
            "chats",
            "chat_documents",
            "messages",
            "generations",
            "quiz_attempts",
            "activity",
        }
        assert expected.issubset(tables)


def test_argon2_password_hashing() -> None:
    pw = "StrongPass!2026"
    pw_hash = hash_password(pw)
    assert pw_hash != pw
    assert pw_hash.startswith("$argon2")
    assert verify_password(pw_hash, pw) is True
    assert verify_password(pw_hash, "WrongPass!2026") is False
    assert verify_password("not-a-valid-hash", pw) is False


def test_registration_validation_and_duplicates(temp_db: Path) -> None:
    assert not register_student(
        name="A", email="a@example.com", password="Password123", confirm_password="Password123", db_path=temp_db
    ).ok
    assert not register_student(
        name="Ali Khan", email="bad-email", password="Password123", confirm_password="Password123", db_path=temp_db
    ).ok
    assert not register_student(
        name="Ali Khan", email="ali@example.com", password="short", confirm_password="short", db_path=temp_db
    ).ok
    assert not register_student(
        name="Ali Khan", email="ali@example.com", password="Password123", confirm_password="Different123", db_path=temp_db
    ).ok

    ok_res = register_student(
        name="Ali Khan",
        email="  ALI@Example.com ",
        password="Password123",
        confirm_password="Password123",
        db_path=temp_db,
    )
    assert ok_res.ok and ok_res.user is not None
    assert ok_res.user["email"] == "ali@example.com"
    assert "password_hash" not in ok_res.user

    # Duplicate email (case-insensitive)
    dup_res = register_student(
        name="Ali Two",
        email="ali@example.com",
        password="Password456",
        confirm_password="Password456",
        db_path=temp_db,
    )
    assert not dup_res.ok

    # Defaults provisioned in settings & api_credentials
    with connection.db_session(temp_db) as conn:
        uid = int(ok_res.user["id"])
        assert repo.get_settings(conn, user_id=uid) is not None
        cred = repo.get_api_credential_meta(conn, user_id=uid)
        assert cred is not None and cred["status"] == "Not connected"


def test_login_generic_errors_and_lockout(temp_db: Path) -> None:
    register_student(
        name="Sara",
        email="sara@example.com",
        password="CorrectPassword9",
        confirm_password="CorrectPassword9",
        db_path=temp_db,
    )

    # Unknown email returns generic error
    missing = authenticate_student(email="nobody@example.com", password="AnyPassword9", db_path=temp_db)
    assert not missing.ok
    assert missing.message == GENERIC_LOGIN_ERROR

    # Repeated failures trigger lockout on attempt MAX_FAILED_LOGIN_ATTEMPTS
    for i in range(MAX_FAILED_LOGIN_ATTEMPTS - 1):
        res = authenticate_student(email="sara@example.com", password="WrongPassword", db_path=temp_db)
        assert not res.ok
        assert res.message == GENERIC_LOGIN_ERROR

    lock_res = authenticate_student(email="sara@example.com", password="WrongPassword", db_path=temp_db)
    assert not lock_res.ok
    assert "locked" in lock_res.message.lower()

    # Even the correct password is blocked while locked
    blocked = authenticate_student(email="sara@example.com", password="CorrectPassword9", db_path=temp_db)
    assert not blocked.ok
    assert "locked" in blocked.message.lower()

    # Once lockout expires, valid login succeeds and resets failed_attempts
    expired = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat(timespec="seconds")
    with connection.db_session(temp_db) as conn:
        u = repo.get_user_by_email(conn, "sara@example.com")
        assert u is not None
        repo.record_failed_login(
            conn,
            user_id=int(u["id"]),
            failed_attempts=MAX_FAILED_LOGIN_ATTEMPTS,
            locked_until=expired,
        )

    ok = authenticate_student(email="sara@example.com", password="CorrectPassword9", db_path=temp_db)
    assert ok.ok and ok.user is not None
    with connection.db_session(temp_db) as conn:
        refreshed = repo.get_user_by_email(conn, "sara@example.com")
        assert refreshed is not None
        assert refreshed["failed_attempts"] == 0
        assert refreshed["locked_until"] is None


def test_change_password(temp_db: Path) -> None:
    reg = register_student(
        name="Hamza",
        email="hamza@example.com",
        password="OldPassword1",
        confirm_password="OldPassword1",
        db_path=temp_db,
    )
    assert reg.user is not None
    uid = int(reg.user["id"])

    assert not change_password(
        user_id=uid,
        current_password="WrongCurrent",
        new_password="NewPassword2",
        confirm_password="NewPassword2",
        db_path=temp_db,
    ).ok
    assert change_password(
        user_id=uid,
        current_password="OldPassword1",
        new_password="NewPassword2",
        confirm_password="NewPassword2",
        db_path=temp_db,
    ).ok
    assert not authenticate_student(email="hamza@example.com", password="OldPassword1", db_path=temp_db).ok
    assert authenticate_student(email="hamza@example.com", password="NewPassword2", db_path=temp_db).ok


def test_strict_user_isolation_and_cascades(temp_db: Path) -> None:
    user_a = register_student(
        name="User A", email="a@example.com", password="Password123", confirm_password="Password123", db_path=temp_db
    ).user
    user_b = register_student(
        name="User B", email="b@example.com", password="Password123", confirm_password="Password123", db_path=temp_db
    ).user
    assert user_a is not None and user_b is not None
    a_id, b_id = int(user_a["id"]), int(user_b["id"])

    with connection.db_session(temp_db) as conn:
        doc_a = repo.create_document(
            conn,
            user_id=a_id,
            filename="lecture1.pdf",
            stored_name="rand_a.pdf",
            sha256="abc123",
            pages=10,
            status="ready",
        )
        repo.insert_chunk(
            conn,
            user_id=a_id,
            document_id=doc_a,
            chunk_index=0,
            page_start=1,
            page_end=2,
            text="Secret lecture content of A",
            embedding=b"\x00" * 16,
        )
        chat_a = repo.create_chat(conn, user_id=a_id, title="Chat A", document_ids=[doc_a])
        repo.add_message(conn, user_id=a_id, chat_id=chat_a, role="user", content="Hi from A")
        gen_a = repo.create_generation(
            conn,
            user_id=a_id,
            document_id=doc_a,
            gen_type="mcq",
            params={"count": 5},
            content={"items": []},
        )
        attempt_a = repo.create_quiz_attempt(
            conn,
            user_id=a_id,
            generation_id=gen_a,
            answers={"0": 1},
            score=4,
            total=5,
        )
        repo.create_generation(
            conn,
            user_id=a_id,
            document_id=doc_a,
            gen_type="flashcards",
            params={"count": 5},
            content={"cards": []},
        )

        # User B MUST NOT read, modify, link, or delete anything belonging to User A
        assert repo.list_documents(conn, user_id=b_id) == []
        assert repo.get_document(conn, user_id=b_id, document_id=doc_a) is None
        assert repo.rename_document(conn, user_id=b_id, document_id=doc_a, new_filename="hack.pdf") is False
        assert repo.delete_document(conn, user_id=b_id, document_id=doc_a) is False
        assert repo.list_chunks_for_documents(conn, user_id=b_id, document_ids=[doc_a]) == []
        with pytest.raises(ValueError):
            repo.insert_chunk(
                conn, user_id=b_id, document_id=doc_a, chunk_index=1, page_start=1, page_end=1, text="evil"
            )

        assert repo.list_chats(conn, user_id=b_id) == []
        assert repo.get_chat(conn, user_id=b_id, chat_id=chat_a) is None
        assert repo.delete_chat(conn, user_id=b_id, chat_id=chat_a) is False
        assert repo.list_messages(conn, user_id=b_id, chat_id=chat_a) == []
        with pytest.raises(ValueError):
            repo.add_message(conn, user_id=b_id, chat_id=chat_a, role="user", content="hijack")

        # Linking User A's document into User B's chat is silently ignored
        chat_b = repo.create_chat(conn, user_id=b_id, title="Chat B", document_ids=[doc_a])
        assert repo.get_chat_document_ids(conn, user_id=b_id, chat_id=chat_b) == []

        assert repo.get_generation(conn, user_id=b_id, generation_id=gen_a) is None
        assert repo.delete_generation(conn, user_id=b_id, generation_id=gen_a) is False
        assert repo.delete_quiz_attempt(conn, user_id=b_id, attempt_id=attempt_a) is False

        # Stats are strictly isolated
        stats_a = repo.get_dashboard_stats(conn, user_id=a_id)
        stats_b = repo.get_dashboard_stats(conn, user_id=b_id)
        assert stats_a["documents"] == 1
        assert stats_a["quizzes_taken"] == 1
        assert stats_a["flashcard_sets"] == 1
        assert stats_a["avg_quiz_score"] == 80.0
        assert stats_b["documents"] == 0
        assert stats_b["quizzes_taken"] == 0
        assert stats_b["avg_quiz_score"] is None

        # Cascade delete on User A account leaves User B intact
        assert repo.delete_user_account(conn, user_id=a_id) is True
        assert repo.get_user_by_id(conn, a_id) is None
        assert repo.get_document(conn, user_id=a_id, document_id=doc_a) is None
        assert repo.list_chunks_for_documents(conn, user_id=a_id, document_ids=[doc_a]) == []
        assert repo.get_user_by_id(conn, b_id) is not None
        assert repo.get_chat(conn, user_id=b_id, chat_id=chat_b) is not None


def test_app_navigation_signup_dashboard_logout_login(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_file = tmp_path / "ui_test.db"
    connection.init_db(db_file)
    monkeypatch.setattr(connection, "DB_PATH", db_file)

    # 1. Logged-out landing shows Sign up and Log in buttons (not Dashboard/Log out)
    at = AppTest.from_file(str(BASE_DIR / "app.py"), default_timeout=15)
    at.run()
    assert not at.exception
    button_labels = [b.label for b in at.button]
    assert "Sign up" in button_labels
    assert "Log in" in button_labels
    assert "Log out" not in button_labels

    # 2. Navigate to Sign up page and create an account
    next(b for b in at.button if b.label == "Sign up").click()
    at.run()
    assert not at.exception
    assert len(at.text_input) == 4  # name, email, password, confirm

    at.text_input[0].input("Ayesha Khan")
    at.text_input[1].input("ayesha@example.com")
    at.text_input[2].input("StrongPass123")
    at.text_input[3].input("StrongPass123")
    next(b for b in at.button if b.label == "Create account").click()
    at.run()
    assert not at.exception
    created_user = at.session_state["auth_user"]
    assert created_user is not None
    assert created_user["email"] == "ayesha@example.com"

    # 3. Authenticated app.py lands on Dashboard with real stats, quick actions & Log out
    at_dash = AppTest.from_file(str(BASE_DIR / "app.py"), default_timeout=15)
    at_dash.session_state["auth_user"] = dict(created_user)
    at_dash.run()
    assert not at_dash.exception
    assert any(b.label == "Log out" for b in at_dash.sidebar.button)
    assert any("Quick Actions" in m.value for m in at_dash.markdown)
    assert any("Welcome, Ayesha Khan" in m.value for m in at_dash.markdown)

    # 4. Log out clears session state
    next(b for b in at_dash.sidebar.button if b.label == "Log out").click()
    at_dash.run()
    assert not at_dash.exception
    assert at_dash.session_state["auth_user"] is None

    # 4b. Quick action button navigates to Settings module cleanly
    at_nav = AppTest.from_file(str(BASE_DIR / "app.py"), default_timeout=15)
    at_nav.session_state["auth_user"] = dict(created_user)
    at_nav.run()
    next(b for b in at_nav.button if b.label == "Settings").click()
    at_nav.run()
    assert not at_nav.exception
    assert any(b.label == "Back to Dashboard" for b in at_nav.button)

    # 5. Log in rejects wrong password with generic error and accepts valid password
    at_login = AppTest.from_file(str(BASE_DIR / "app.py"), default_timeout=15)
    at_login.run()
    next(b for b in at_login.button if b.label == "Log in").click()
    at_login.run()
    assert not at_login.exception
    at_login.text_input[0].input("ayesha@example.com")
    at_login.text_input[1].input("WrongPassword!")
    next(b for b in at_login.button if b.label == "Log in").click()
    at_login.run()
    assert not at_login.exception
    assert len(at_login.error) == 1
    assert at_login.error[0].value == GENERIC_LOGIN_ERROR

    at_login.text_input[1].input("StrongPass123")
    next(b for b in at_login.button if b.label == "Log in").click()
    at_login.run()
    assert not at_login.exception
    assert at_login.session_state["auth_user"]["email"] == "ayesha@example.com"


def test_about_page_privacy_and_limitations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_file = tmp_path / "about_test.db"
    connection.init_db(db_file)
    monkeypatch.setattr(connection, "DB_PATH", db_file)

    at = AppTest.from_file(str(BASE_DIR / "pages" / "about.py"), default_timeout=15)
    at.run()
    assert not at.exception
    combined = "\n".join(m.value for m in at.markdown)
    assert "Google's Gemini API" in combined
    assert "Do not upload confidential" in combined
    assert "never to be displayed again in full" in combined
    assert "Scanned PDF OCR" in combined
    assert "Email verification" in combined
    assert "no student project can claim complete privacy or guarantee full security" in " ".join(combined.split())
