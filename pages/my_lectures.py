"""My Lectures page (implemented in Phase 4)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="My Lectures",
    phase="Phase 4 — PDF Upload & Processing",
    description="Upload, validate, index, rename, re-process, and manage your PDF lectures.",
)
