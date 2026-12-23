"""Chat with Lectures page (implemented in Phase 5)."""

from __future__ import annotations

from src.auth.session import require_auth
from src.ui.components import render_upcoming_module

require_auth()
render_upcoming_module(
    title="Chat with Lectures",
    phase="Phase 5 — RAG Chat with Citations",
    description="Ask questions across one or more lectures with verifiable file and page citations.",
)
