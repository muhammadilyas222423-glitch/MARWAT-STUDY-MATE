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
  - Ran `pytest -v`: **15 passed in 17.43s** (schema/pragmas, Argon2 hashing, signup validation & duplicates, generic login error & lockout/unlock, password change, strict user-A vs user-B isolation & cascading deletes, and Streamlit `AppTest` flows for landing/signup/dashboard/quick-actions/logout/login).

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
