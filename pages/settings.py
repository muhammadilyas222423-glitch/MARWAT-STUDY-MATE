"""Settings & BYOK page (implemented in Phase 3)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="Settings & API Key",
    phase="Phase 3 — Settings & BYOK",
    description="Manage your profile, password, Gemini API key, model choice, language, and account deletion.",
)
