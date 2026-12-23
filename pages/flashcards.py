"""Flashcards page (implemented in Phase 7)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="Flashcards",
    phase="Phase 7 — Quizzes & Flashcards",
    description="Generate, flip, navigate, and mark study flashcards as known or review again.",
)
