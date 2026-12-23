"""SQLite connection management and schema initialization.

NOTE: Never cache database connections or query results with Streamlit's
st.cache_resource or st.cache_data because caches are shared across users.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from src.config import BASE_DIR, DB_PATH

SCHEMA_PATH: Path = BASE_DIR / "src" / "db" / "schema.sql"


def utc_now_iso() -> str:
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    """Open a configured SQLite connection with foreign keys and WAL mode enabled."""
    target = Path(db_path) if db_path is not None else DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


@contextmanager
def db_session(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Context manager yielding a transactional SQLite connection."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> Path:
    """Initialize the SQLite database schema idempotently."""
    target = Path(db_path) if db_path is not None else DB_PATH
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with db_session(target) as conn:
        conn.executescript(schema_sql)
    return target
