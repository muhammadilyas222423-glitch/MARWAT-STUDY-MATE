"""Data access layer (repositories) for SQLite.

Rules enforced here:
- Parameterised SQL queries only (zero string formatting with user data).
- Every function that reads or writes student-owned records REQUIRES `user_id`
  and filters by it in SQL.
- Auth entry lookups (`get_user_by_email`, `create_user`) exist solely for
  registration/login before a user session is established.
"""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from src.config import DEFAULT_DIFFICULTY, DEFAULT_LANGUAGE, DEFAULT_TEXT_MODEL
from src.db.connection import utc_now_iso


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


# ---------------------------------------------------------------------------
# Users & Auth Entry
# ---------------------------------------------------------------------------

def get_user_by_email(conn: sqlite3.Connection, email: str) -> dict[str, Any] | None:
    """Look up a user record by normalized email (used only during auth)."""
    row = conn.execute(
        "SELECT id, name, email, password_hash, failed_attempts, locked_until, created_at "
        "FROM users WHERE email = ?",
        (email,),
    ).fetchone()
    return _row_to_dict(row)


def get_user_by_id(conn: sqlite3.Connection, user_id: int) -> dict[str, Any] | None:
    """Fetch a safe user profile (without password_hash) scoped to user_id."""
    row = conn.execute(
        "SELECT id, name, email, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return _row_to_dict(row)


def get_user_password_hash(conn: sqlite3.Connection, user_id: int) -> str | None:
    """Fetch only the stored Argon2 password hash for password verification."""
    row = conn.execute(
        "SELECT password_hash FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return str(row["password_hash"]) if row is not None else None


def create_user(
    conn: sqlite3.Connection,
    *,
    name: str,
    email: str,
    password_hash: str,
) -> dict[str, Any]:
    """Create a user along with default settings and api_credentials rows."""
    now = utc_now_iso()
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash, failed_attempts, locked_until, created_at) "
        "VALUES (?, ?, ?, 0, NULL, ?)",
        (name, email, password_hash, now),
    )
    user_id = int(cursor.lastrowid)

    conn.execute(
        "INSERT INTO settings (user_id, model, difficulty, language) VALUES (?, ?, ?, ?)",
        (user_id, DEFAULT_TEXT_MODEL, DEFAULT_DIFFICULTY, DEFAULT_LANGUAGE),
    )
    conn.execute(
        "INSERT INTO api_credentials (user_id, encrypted_key, key_last4, status, validated_at) "
        "VALUES (?, NULL, NULL, 'Not connected', NULL)",
        (user_id,),
    )
    log_activity(conn, user_id=user_id, action="account_created", object_type="user", object_id=user_id)
    return {"id": user_id, "name": name, "email": email, "created_at": now}


def record_failed_login(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    failed_attempts: int,
    locked_until: str | None,
) -> None:
    """Update failed attempt count and optional lockout timestamp."""
    conn.execute(
        "UPDATE users SET failed_attempts = ?, locked_until = ? WHERE id = ?",
        (failed_attempts, locked_until, user_id),
    )


def reset_login_failures(conn: sqlite3.Connection, *, user_id: int) -> None:
    """Clear failed login counter and lockout after successful login."""
    conn.execute(
        "UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = ?",
        (user_id,),
    )


def update_user_profile(conn: sqlite3.Connection, *, user_id: int, name: str) -> None:
    """Update display name for user_id."""
    conn.execute("UPDATE users SET name = ? WHERE id = ?", (name, user_id))


def update_user_password(conn: sqlite3.Connection, *, user_id: int, password_hash: str) -> None:
    """Replace Argon2 password hash for user_id."""
    conn.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (password_hash, user_id),
    )


def delete_user_account(conn: sqlite3.Connection, *, user_id: int) -> bool:
    """Delete a user account; foreign-key cascades remove all owned records."""
    cursor = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Settings & API Credentials (strictly scoped by user_id)
# ---------------------------------------------------------------------------

def get_settings(conn: sqlite3.Connection, *, user_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT user_id, model, difficulty, language FROM settings WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    return _row_to_dict(row)


def update_settings(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    model: str,
    difficulty: str,
    language: str,
) -> None:
    conn.execute(
        "UPDATE settings SET model = ?, difficulty = ?, language = ? WHERE user_id = ?",
        (model, difficulty, language, user_id),
    )


def get_api_credential_meta(conn: sqlite3.Connection, *, user_id: int) -> dict[str, Any] | None:
    """Return non-secret API credential metadata for display."""
    row = conn.execute(
        "SELECT user_id, key_last4, status, validated_at FROM api_credentials WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    return _row_to_dict(row)


def get_encrypted_api_key(conn: sqlite3.Connection, *, user_id: int) -> str | None:
    row = conn.execute(
        "SELECT encrypted_key FROM api_credentials WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    if row is None or row["encrypted_key"] is None:
        return None
    return str(row["encrypted_key"])


def save_api_credential(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    encrypted_key: str | None,
    key_last4: str | None,
    status: str,
    validated_at: str | None,
) -> None:
    conn.execute(
        "UPDATE api_credentials "
        "SET encrypted_key = ?, key_last4 = ?, status = ?, validated_at = ? "
        "WHERE user_id = ?",
        (encrypted_key, key_last4, status, validated_at, user_id),
    )


# ---------------------------------------------------------------------------
# Documents & Chunks (strictly scoped by user_id)
# ---------------------------------------------------------------------------

def create_document(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    filename: str,
    stored_name: str,
    sha256: str,
    pages: int = 0,
    status: str = "pending",
    error_message: str | None = None,
    embedding_model: str | None = None,
    embedding_dim: int | None = None,
) -> int:
    now = utc_now_iso()
    cursor = conn.execute(
        "INSERT INTO documents "
        "(user_id, filename, stored_name, sha256, pages, status, error_message, "
        " embedding_model, embedding_dim, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            user_id,
            filename,
            stored_name,
            sha256,
            pages,
            status,
            error_message,
            embedding_model,
            embedding_dim,
            now,
        ),
    )
    return int(cursor.lastrowid)


def list_documents(conn: sqlite3.Connection, *, user_id: int) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id, user_id, filename, stored_name, sha256, pages, status, error_message, "
        "embedding_model, embedding_dim, created_at "
        "FROM documents WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (user_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_document(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_id: int,
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT id, user_id, filename, stored_name, sha256, pages, status, error_message, "
        "embedding_model, embedding_dim, created_at "
        "FROM documents WHERE id = ? AND user_id = ?",
        (document_id, user_id),
    ).fetchone()
    return _row_to_dict(row)


def find_document_by_sha256(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    sha256: str,
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT id, filename, status FROM documents WHERE user_id = ? AND sha256 = ?",
        (user_id, sha256),
    ).fetchone()
    return _row_to_dict(row)


def rename_document(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_id: int,
    new_filename: str,
) -> bool:
    cursor = conn.execute(
        "UPDATE documents SET filename = ? WHERE id = ? AND user_id = ?",
        (new_filename, document_id, user_id),
    )
    return cursor.rowcount > 0


def update_document_status(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_id: int,
    status: str,
    pages: int | None = None,
    error_message: str | None = None,
    embedding_model: str | None = None,
    embedding_dim: int | None = None,
) -> bool:
    cursor = conn.execute(
        "UPDATE documents "
        "SET status = ?, "
        "    pages = COALESCE(?, pages), "
        "    error_message = ?, "
        "    embedding_model = COALESCE(?, embedding_model), "
        "    embedding_dim = COALESCE(?, embedding_dim) "
        "WHERE id = ? AND user_id = ?",
        (status, pages, error_message, embedding_model, embedding_dim, document_id, user_id),
    )
    return cursor.rowcount > 0


def delete_document(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_id: int,
) -> bool:
    cursor = conn.execute(
        "DELETE FROM documents WHERE id = ? AND user_id = ?",
        (document_id, user_id),
    )
    return cursor.rowcount > 0


def insert_chunk(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_id: int,
    chunk_index: int,
    page_start: int,
    page_end: int,
    text: str,
    embedding: bytes | None = None,
) -> int:
    # Verify document ownership before inserting a chunk
    if get_document(conn, user_id=user_id, document_id=document_id) is None:
        raise ValueError("Document not found for this user.")
    cursor = conn.execute(
        "INSERT INTO chunks "
        "(document_id, user_id, chunk_index, page_start, page_end, text, embedding) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (document_id, user_id, chunk_index, page_start, page_end, text, embedding),
    )
    return int(cursor.lastrowid)


def list_chunks_for_documents(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_ids: list[int],
) -> list[dict[str, Any]]:
    if not document_ids:
        return []
    placeholders = ",".join("?" for _ in document_ids)
    params: list[Any] = [user_id, *document_ids]
    rows = conn.execute(
        f"SELECT c.id, c.document_id, d.filename, c.chunk_index, c.page_start, c.page_end, "
        f"       c.text, c.embedding "
        f"FROM chunks c "
        f"JOIN documents d ON d.id = c.document_id AND d.user_id = c.user_id "
        f"WHERE c.user_id = ? AND c.document_id IN ({placeholders}) "
        f"ORDER BY c.document_id, c.chunk_index",
        params,
    ).fetchall()
    return [dict(r) for r in rows]


def delete_chunks_for_document(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_id: int,
) -> int:
    cursor = conn.execute(
        "DELETE FROM chunks WHERE document_id = ? AND user_id = ?",
        (document_id, user_id),
    )
    return cursor.rowcount


# ---------------------------------------------------------------------------
# Chats & Messages (strictly scoped by user_id)
# ---------------------------------------------------------------------------

def create_chat(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    title: str,
    document_ids: list[int] | None = None,
) -> int:
    now = utc_now_iso()
    cursor = conn.execute(
        "INSERT INTO chats (user_id, title, created_at) VALUES (?, ?, ?)",
        (user_id, title, now),
    )
    chat_id = int(cursor.lastrowid)
    for doc_id in document_ids or []:
        # Only link documents owned by this exact user
        if get_document(conn, user_id=user_id, document_id=doc_id) is not None:
            conn.execute(
                "INSERT OR IGNORE INTO chat_documents (chat_id, document_id) VALUES (?, ?)",
                (chat_id, doc_id),
            )
    return chat_id


def list_chats(conn: sqlite3.Connection, *, user_id: int) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id, user_id, title, created_at FROM chats "
        "WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (user_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_chat(conn: sqlite3.Connection, *, user_id: int, chat_id: int) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT id, user_id, title, created_at FROM chats WHERE id = ? AND user_id = ?",
        (chat_id, user_id),
    ).fetchone()
    return _row_to_dict(row)


def get_chat_document_ids(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    chat_id: int,
) -> list[int]:
    rows = conn.execute(
        "SELECT cd.document_id FROM chat_documents cd "
        "JOIN chats c ON c.id = cd.chat_id "
        "JOIN documents d ON d.id = cd.document_id "
        "WHERE c.id = ? AND c.user_id = ? AND d.user_id = ?",
        (chat_id, user_id, user_id),
    ).fetchall()
    return [int(r["document_id"]) for r in rows]


def delete_chat(conn: sqlite3.Connection, *, user_id: int, chat_id: int) -> bool:
    cursor = conn.execute(
        "DELETE FROM chats WHERE id = ? AND user_id = ?",
        (chat_id, user_id),
    )
    return cursor.rowcount > 0


def add_message(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    chat_id: int,
    role: str,
    content: str,
    citations: list[dict[str, Any]] | None = None,
) -> int:
    if get_chat(conn, user_id=user_id, chat_id=chat_id) is None:
        raise ValueError("Chat not found for this user.")
    now = utc_now_iso()
    citations_json = json.dumps(citations) if citations is not None else None
    cursor = conn.execute(
        "INSERT INTO messages (chat_id, user_id, role, content, citations_json, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (chat_id, user_id, role, content, citations_json, now),
    )
    return int(cursor.lastrowid)


def list_messages(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    chat_id: int,
) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id, chat_id, user_id, role, content, citations_json, created_at "
        "FROM messages WHERE chat_id = ? AND user_id = ? ORDER BY id ASC",
        (chat_id, user_id),
    ).fetchall()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Generations & Quiz Attempts (strictly scoped by user_id)
# ---------------------------------------------------------------------------

def create_generation(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    document_id: int | None,
    gen_type: str,
    params: dict[str, Any] | None,
    content: dict[str, Any] | list[Any],
) -> int:
    if document_id is not None and get_document(conn, user_id=user_id, document_id=document_id) is None:
        raise ValueError("Document not found for this user.")
    now = utc_now_iso()
    cursor = conn.execute(
        "INSERT INTO generations (user_id, document_id, type, params_json, content_json, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (
            user_id,
            document_id,
            gen_type,
            json.dumps(params) if params is not None else None,
            json.dumps(content),
            now,
        ),
    )
    return int(cursor.lastrowid)


def list_generations(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    gen_type: str | None = None,
) -> list[dict[str, Any]]:
    if gen_type:
        rows = conn.execute(
            "SELECT id, user_id, document_id, type, params_json, content_json, created_at "
            "FROM generations WHERE user_id = ? AND type = ? ORDER BY created_at DESC, id DESC",
            (user_id, gen_type),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT id, user_id, document_id, type, params_json, content_json, created_at "
            "FROM generations WHERE user_id = ? ORDER BY created_at DESC, id DESC",
            (user_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_generation(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    generation_id: int,
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT id, user_id, document_id, type, params_json, content_json, created_at "
        "FROM generations WHERE id = ? AND user_id = ?",
        (generation_id, user_id),
    ).fetchone()
    return _row_to_dict(row)


def delete_generation(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    generation_id: int,
) -> bool:
    cursor = conn.execute(
        "DELETE FROM generations WHERE id = ? AND user_id = ?",
        (generation_id, user_id),
    )
    return cursor.rowcount > 0


def create_quiz_attempt(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    generation_id: int,
    answers: dict[str, Any],
    score: int,
    total: int,
) -> int:
    if get_generation(conn, user_id=user_id, generation_id=generation_id) is None:
        raise ValueError("Generation not found for this user.")
    now = utc_now_iso()
    cursor = conn.execute(
        "INSERT INTO quiz_attempts (user_id, generation_id, answers_json, score, total, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, generation_id, json.dumps(answers), score, total, now),
    )
    return int(cursor.lastrowid)


def list_quiz_attempts(
    conn: sqlite3.Connection,
    *,
    user_id: int,
) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id, user_id, generation_id, answers_json, score, total, created_at "
        "FROM quiz_attempts WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (user_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def delete_quiz_attempt(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    attempt_id: int,
) -> bool:
    cursor = conn.execute(
        "DELETE FROM quiz_attempts WHERE id = ? AND user_id = ?",
        (attempt_id, user_id),
    )
    return cursor.rowcount > 0


# ---------------------------------------------------------------------------
# Activity & Dashboard Stats (strictly scoped by user_id)
# ---------------------------------------------------------------------------

def log_activity(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    action: str,
    object_type: str | None = None,
    object_id: int | None = None,
) -> int:
    now = utc_now_iso()
    cursor = conn.execute(
        "INSERT INTO activity (user_id, action, object_type, object_id, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, action, object_type, object_id, now),
    )
    return int(cursor.lastrowid)


def list_recent_activity(
    conn: sqlite3.Connection,
    *,
    user_id: int,
    limit: int = 10,
) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT id, user_id, action, object_type, object_id, created_at "
        "FROM activity WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    return [dict(r) for r in rows]


def get_dashboard_stats(conn: sqlite3.Connection, *, user_id: int) -> dict[str, Any]:
    """Return real counts and average quiz score strictly scoped to user_id."""
    doc_count = conn.execute(
        "SELECT COUNT(*) AS cnt FROM documents WHERE user_id = ?", (user_id,)
    ).fetchone()["cnt"]
    quiz_count = conn.execute(
        "SELECT COUNT(*) AS cnt FROM quiz_attempts WHERE user_id = ?", (user_id,)
    ).fetchone()["cnt"]
    flashcard_count = conn.execute(
        "SELECT COUNT(*) AS cnt FROM generations WHERE user_id = ? AND type = 'flashcards'",
        (user_id,),
    ).fetchone()["cnt"]
    avg_row = conn.execute(
        "SELECT AVG(CASE WHEN total > 0 THEN (CAST(score AS REAL) / total) * 100.0 END) AS avg_pct "
        "FROM quiz_attempts WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    avg_score = round(float(avg_row["avg_pct"]), 1) if avg_row["avg_pct"] is not None else None
    cred = get_api_credential_meta(conn, user_id=user_id)
    return {
        "documents": int(doc_count),
        "quizzes_taken": int(quiz_count),
        "flashcard_sets": int(flashcard_count),
        "avg_quiz_score": avg_score,
        "api_status": cred["status"] if cred else "Not connected",
    }


def delete_all_student_data(conn: sqlite3.Connection, *, user_id: int) -> None:
    """Remove all study data for user_id while keeping the user account intact."""
    conn.execute("DELETE FROM quiz_attempts WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM generations WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM chats WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM chunks WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM documents WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM activity WHERE user_id = ?", (user_id,))
