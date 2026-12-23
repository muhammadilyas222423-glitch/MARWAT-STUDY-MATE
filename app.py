"""MARWAT STUDY MATE — Phase 1 entry point.

This shell verifies project configuration, theme, assets, and installed
dependencies. Full multipage navigation, authentication, and AI features are
introduced in Phases 2–9 according to the approved implementation plan.
"""

from __future__ import annotations

import html
import sys

import streamlit as st

from src.config import (
    APP_NAME,
    APP_PHASE,
    APP_TAGLINE,
    DEFAULT_TEXT_MODEL,
    EMBEDDING_DIM,
    EMBEDDING_MODEL,
    FAST_TEXT_MODEL,
    LOGO_PATH,
    OWNER_NAME,
    OWNER_PHOTO_PATH,
)
from src.ui.theme import image_to_data_uri, load_css, render_owner_card

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_TAGLINE}",
    page_icon=str(LOGO_PATH) if LOGO_PATH.is_file() else None,
    layout="wide",
    initial_sidebar_state="auto",
)

load_css()


def main() -> None:
    """Render the Phase 1 setup verification shell."""
    logo_html = ""
    if LOGO_PATH.is_file():
        logo_uri = image_to_data_uri(LOGO_PATH, "image/svg+xml")
        logo_html = f'<img src="{logo_uri}" alt="{html.escape(APP_NAME)} logo" />'

    st.markdown(
        f"""
        <div class="msm-hero">
          <div class="msm-brand-row">
            {logo_html}
            <div>
              <div class="msm-brand-name">{html.escape(APP_NAME)}</div>
              <div class="msm-brand-sub">{html.escape(APP_PHASE)}</div>
            </div>
          </div>
          <span class="msm-hero-eyebrow">Environment Ready</span>
          <h1>{html.escape(APP_NAME)}</h1>
          <p>{html.escape(APP_TAGLINE)}. Project structure, theme tokens, Python virtual environment, and verified dependencies are configured and ready for Phase 2 (Database, Authentication &amp; Navigation).</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Setup Verification")
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    photo_status = (
        "owner.jpg detected"
        if OWNER_PHOTO_PATH.is_file()
        else "Using MIM initials placeholder (add assets/owner.jpg anytime)"
    )

    st.markdown(
        f"""
        <div class="msm-card">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
            <h3 style="margin:0;">Active Configuration</h3>
            <span class="msm-badge msm-badge-ok">Phase 1 Complete</span>
          </div>
          <div class="msm-kv-grid">
            <div class="msm-kv-item">
              <div class="msm-kv-label">Python Runtime</div>
              <div class="msm-kv-value">{html.escape(py_version)}</div>
            </div>
            <div class="msm-kv-item">
              <div class="msm-kv-label">Default Text Model</div>
              <div class="msm-kv-value">{html.escape(DEFAULT_TEXT_MODEL)}</div>
            </div>
            <div class="msm-kv-item">
              <div class="msm-kv-label">Fast Text Model</div>
              <div class="msm-kv-value">{html.escape(FAST_TEXT_MODEL)}</div>
            </div>
            <div class="msm-kv-item">
              <div class="msm-kv-label">Embedding Model</div>
              <div class="msm-kv-value">{html.escape(EMBEDDING_MODEL)} ({EMBEDDING_DIM}d)</div>
            </div>
            <div class="msm-kv-item">
              <div class="msm-kv-label">Owner Photo</div>
              <div class="msm-kv-value">{html.escape(photo_status)}</div>
            </div>
            <div class="msm-kv-item">
              <div class="msm-kv-label">Next Milestone</div>
              <div class="msm-kv-value">Phase 2: Database, Auth &amp; Navigation</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Project Owner")
    render_owner_card()

    st.markdown(
        f"""
        <div class="msm-footer">
          {html.escape(APP_NAME)} &bull; Built by {html.escape(OWNER_NAME)} &bull; IMSciences, Peshawar, Pakistan
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
