"""About page for logged-out visitors."""

from __future__ import annotations

import streamlit as st

from src.config import (
    APP_NAME,
    DEFAULT_TEXT_MODEL,
    EMBEDDING_DIM,
    EMBEDDING_MODEL,
    FAST_TEXT_MODEL,
)
from src.ui.components import render_footer, render_hero, render_status_badge
from src.ui.theme import render_owner_card

render_hero(
    title=f"About {APP_NAME}",
    subtitle=(
        "Helping university students understand lectures, prepare for exams, "
        "and learn smarter using Retrieval-Augmented Generation (RAG)."
    ),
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
    f"""
    <div class="msm-card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.35rem;">
        <h3 style="margin:0;">Privacy &amp; Version 1 Limitations</h3>
        {render_status_badge("Transparent by Design", "info")}
      </div>
      <p>
        We want every student to understand clearly how data and API keys are handled in version 1,
        including what this app can and cannot guarantee.
      </p>

      <div class="msm-notice-box">
        <strong>Notice on AI Processing:</strong> When you use AI features (such as chat, summaries,
        MCQs, exam questions, flashcards, or lecture indexing), relevant text extracted from your
        uploaded PDF lectures is sent to <strong>Google's Gemini API</strong> using your connected key.
        On Google's free tier, submitted content may be used by Google to improve its products.
        <strong>Do not upload confidential, private, or sensitive documents.</strong>
      </div>

      <div class="msm-info-grid">
        <div class="msm-info-panel">
          <h4>API Key Protection (BYOK)</h4>
          <ul>
            <li>Each student connects their own Google AI Studio Gemini API key.</li>
            <li>API keys are designed never to be displayed again in full in the interface, written to application logs, or stored in plaintext in the database.</li>
            <li>You choose either <em>session-only</em> storage (cleared when your session ends) or <em>remembered</em> storage (encrypted with Fernet before saving).</li>
          </ul>
        </div>

        <div class="msm-info-panel">
          <h4>Current Version 1 Limitations</h4>
          <ul>
            <li><strong>Session refresh:</strong> Login state is kept in Streamlit's server session, so a full browser refresh may log you out.</li>
            <li><strong>No password reset:</strong> Password recovery is not available in version 1.</li>
            <li><strong>Text PDFs only:</strong> Image-only or scanned PDFs with little selectable text cannot be indexed yet.</li>
            <li><strong>Student project:</strong> This application is not independently security-audited enterprise software.</li>
          </ul>
        </div>

        <div class="msm-info-panel">
          <h4>Planned Future Features</h4>
          <ul>
            <li><strong>Scanned PDF OCR:</strong> Optical character recognition for handwritten or image-based lecture slides.</li>
            <li><strong>Email verification:</strong> Confirming student email addresses during account registration.</li>
            <li><strong>Password reset:</strong> Self-service account recovery flow.</li>
          </ul>
        </div>
      </div>

      <div class="msm-caution-box">
        <strong>Important Security Note:</strong> While we apply sensible safeguards such as Argon2 password
        hashing, per-user database isolation, and Fernet encryption for remembered API keys, no student
        project can claim complete privacy or guarantee full security. Encryption reduces risk if a database
        file is exposed on its own, but it does not protect against a compromised host or a lost
        <code>APP_ENCRYPTION_KEY</code>.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Project Owner")
render_owner_card()
render_footer()
