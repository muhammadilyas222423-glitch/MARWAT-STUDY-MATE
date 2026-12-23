"""History page (implemented in Phase 8)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="History",
    phase="Phase 8 — Dashboard & History",
    description="Filter, reopen, and manage your saved chats, study generations, and quiz attempts.",
)
