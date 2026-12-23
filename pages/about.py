"""About page for logged-out visitors."""

from __future__ import annotations

import streamlit as st

from src.config import APP_NAME, DEFAULT_TEXT_MODEL, EMBEDDING_DIM, EMBEDDING_MODEL, FAST_TEXT_MODEL
from src.ui.components import render_footer, render_hero
from src.ui.theme import render_owner_card

render_hero(
    title=f"About {APP_NAME}",
    subtitle="Helping university students understand lectures, prepare for exams, and learn smarter using Retrieval-Augmented Generation (RAG).",
    eyebrow="Project Overview",
    show_logo=False,
)

st.markdown(
    f"""
    <div class="msm-card">
      <h3>Technology Stack</h3>
      <p>
        Built with Python, Streamlit, SQLite, PyMuPDF, FAISS, NumPy, Pydantic, Argon2 password hashing,
        Fernet encryption, and the official Google Gen AI SDK (<code>{DEFAULT_TEXT_MODEL}</code>,
        <code>{FAST_TEXT_MODEL}</code>, and <code>{EMBEDDING_MODEL}</code> at {EMBEDDING_DIM} dimensions).
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="msm-card">
      <h3>Privacy &amp; Version 1 Limitations</h3>
      <p>
        Every student account uses its own Gemini API key (Bring Your Own Key). Uploaded lecture text is
        sent to Google's Gemini API only when you run AI features; free-tier content may be used by Google
        to improve its products, so avoid uploading confidential files. In version 1, email verification,
        password reset, and OCR for scanned PDFs are not supported. Because login state is held in
        Streamlit's server session, a full browser refresh may log you out.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Project Owner")
render_owner_card()
render_footer()
