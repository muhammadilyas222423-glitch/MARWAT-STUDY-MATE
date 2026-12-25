# PROGRESS — MARWAT STUDY MATE

Last updated: 2026-12-24 (Phase 2 — Database, Authentication & Navigation complete)

## Current Status
- **Completed Phases:**
  - Phase 1 — Project Setup (`f869d64`)
  - Phase 2 — Database, Authentication & Navigation (committed next)
- **Next Phase:** Phase 3 — Settings & BYOK (waiting for owner approval)

## Done in Phase 2
- **SQLite database (`src/db/schema.sql`, `src/db/connection.py`, `src/db/repositories.py`):**
  - Enabled `PRAGMA foreign_keys = ON`, `PRAGMA journal_mode = WAL`, and `busy_timeout = 5000`.
  - Created all 11 schema tables (`users`, `api_credentials`, `settings`, `documents`, `chunks`, `chats`, `chat_documents`, `messages`, `generations`, `quiz_attempts`, `activity`) with indexes and cascading deletes.
  - Parameterised SQL queries only; UTC ISO-8601 timestamps.
  - Every student-data repository function requires `user_id` and filters by it in SQL.
- **Validation & Security (`src/security/validation.py`):**
  - Name, email normalization/format, password length (`8+`), and filename sanitization helpers.
- **Authentication & Lockout (`src/auth/passwords.py`, `src/auth/service.py`, `src/auth/session.py`):**
  - Argon2id password hashing via `argon2-cffi` with timing-safe dummy verify on unknown emails and transparent rehash check.
  - Registration creates user + default `settings` + `api_credentials` atomically in one transaction.
  - Login returns generic `"Invalid email or password."` error on failure and temporarily locks the account for 15 minutes after 5 consecutive failures.
  - Session state held strictly in Streamlit `st.session_state` (no cookies or URL tokens); logout uses `on_click=logout_user` and clears all session keys; `require_auth()` protects every authenticated page.
- **UI Components & Navigation (`src/ui/components.py`, `assets/styles.css`, `app.py`, `pages/`):**
  - HTML-escaped reusable components: hero, stat card, feature card, empty state, status badge, sidebar brand/user badge, footer.
  - `st.navigation` / `st.Page` separates logged-out visitors (`Landing`, `About`, `Log in`, `Sign up`) from authenticated students (`Dashboard`, `My Lectures`, `Chat with Lectures`, `Summaries`, `MCQs`, `Quizzes`, `Questions`, `Flashcards`, `History`, `Settings`).
  - Real **Dashboard** displays SQLite stats, API connection status, recent activity, quick actions, and helpful empty states.
  - Unbuilt Phase 3–8 pages display honest scheduled-phase cards with a working `Back to Dashboard` button (no fake data or dead buttons).
- **Bug Caught & Fixed During Testing:**
  - Replaced `st.switch_page("pages/dashboard.py")` after login/signup with `st.rerun()` so `app.py` cleanly switches navigation trees.
  - Changed sidebar `Log out` button to `on_click=logout_user` after `AppTest` caught that the inline `if st.sidebar.button(...)` branch was bypassed during logout reruns.
- **Tests (`tests/test_db_auth.py` + `tests/test_setup.py`):**
  - Re-ran `pytest -v --tb=short` (after upgrading Privacy & Version 1 Limitations on `pages/about.py`).
  - Compiled all **32** Python files across `app.py`, `pages/`, and `src/` with `py_compile`: **0 errors**.
  - Verified live local database `data/marwat_study_mate.db`: all **11 tables** exist, `journal_mode = wal`, `foreign_keys = 1`, `0` stray test users.
  - Checked `app.py` diagnostics in detail (lines 10, 72, 131): confirmed the single `app.py` on disk is **98 lines** (`3,468 bytes`, balanced parentheses depth = `0`), with `from __future__ import annotations` already on line 3, line 72 = `else:`, and no line 131. Pyright diagnostics in the IDE come from a different/unsaved Hot-Exit buffer (cursor on line 198).
- **Privacy & Version 1 Limitations (`pages/about.py`, `assets/styles.css`):**
  - Redesigned into a structured, student-friendly layout covering Gemini data transmission notice, BYOK API key handling (never exposed in UI/logs/plaintext DB), v1 limitations, planned future features (scanned PDF OCR, email verification, password reset), and honest security disclaimers (no claim of complete privacy or guaranteed security).

## Untested in Phase 2
- **Live visual browser inspection (desktop & mobile widths):** Chrome DevTools remote debugging was not enabled in Phase 1; verify visually at `http://localhost:8501` (or enable remote debugging at `chrome://inspect/#remote-debugging` for automated checks).
- **Live Gemini API calls:** Scheduled for Phase 3.

## Next
- Await owner approval to begin **Phase 3: Settings & BYOK**.

## Known Issues / Notes
- `assets/owner.jpg` has not been added yet (`MIM` placeholder renders cleanly).
- Full browser refresh may log out a student because auth is held in Streamlit server `session_state` (by design for v1 security).
- Email verification and password reset are not included in v1 (noted in UI and README).
- `st.testing.v1.AppTest` retains its subpage script target after `st.switch_page`; our automated test covers each transition cleanly, and real Streamlit browsers re-enter `app.py` on every rerun.

## Batch: Settings and encryption
Done: encryption.py, encryption tests, Settings page (key, preferences, name, password, account deletion).

## Batch: lectures, chat, study tools
Done: PDF upload/delete, RAG, chat with page references, summaries, MCQs, questions, flashcards (generate and download).
Not done: interactive quizzes, flashcard review, dashboard, history, landing/UI, README, live Gemini test.

## Batch: remaining screens
Done: flashcard review with saved sets, interactive quizzes, dashboard statistics, History, landing additions, small style changes.
Tested only with a simulated Gemini. Not done: README, full UI redesign, security review, live end-to-end test.

## Final QA
Done: README, focused security review and fixes, landing additions, simulated journey test. 27 passed, 1 skipped.
Not done: live Gemini test, Chrome/Windows check, independent security audit.

## Fix: chat and generation
Cause: genai.Client was garbage-collected before the request was sent. Added sanitized error logging and tests/test_gemini.py. Live Gemini test still pending.
