"""Summaries page (implemented in Phase 6)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="Summaries",
    phase="Phase 6 — Study Generators",
    description="Generate short, detailed, or key-point summaries for an entire lecture or page range.",
)
