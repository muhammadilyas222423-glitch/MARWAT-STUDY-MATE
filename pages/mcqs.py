"""MCQs page (implemented in Phase 6)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="MCQs",
    phase="Phase 6 — Study Generators",
    description="Generate 5–20 validated multiple-choice questions with explanations and source pages.",
)
