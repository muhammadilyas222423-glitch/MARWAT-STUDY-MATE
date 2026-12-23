"""Quizzes page (implemented in Phase 7)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="Quizzes",
    phase="Phase 7 — Quizzes & Flashcards",
    description="Take interactive quizzes scored in plain Python, review answers, and retake anytime.",
)
