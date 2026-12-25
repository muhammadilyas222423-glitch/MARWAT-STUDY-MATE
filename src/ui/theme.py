"""Theme loader and safe asset helpers for Streamlit UI."""

from __future__ import annotations

import base64
import html
from pathlib import Path

import streamlit as st

from src.config import (
    OWNER_INITIALS,
    OWNER_INSTITUTE,
    OWNER_NAME,
    OWNER_PHOTO_PATH,
    OWNER_PROGRAMME,
    STYLES_PATH,
)


def load_css(css_path: Path = STYLES_PATH) -> None:
    """Inject the application's single stylesheet into the Streamlit page."""
    if not css_path.exists():
        return
    css_text = css_path.read_text(encoding="utf-8")
    st.markdown(f"<style>{css_text}</style>", unsafe_allow_html=True)


def image_to_data_uri(path: Path, mime_type: str) -> str:
    """Encode a local image file as a base64 data URI for inline HTML display."""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def render_owner_card(photo_path: Path = OWNER_PHOTO_PATH) -> None:
    """Render the owner introduction card.

    Displays assets/owner.webp when provided by the owner, cropped cleanly as a
    circle without distortion. Otherwise shows a neat circular "MIM" placeholder.
    """
    safe_name = html.escape(OWNER_NAME)
    safe_programme = html.escape(OWNER_PROGRAMME)
    safe_institute = html.escape(OWNER_INSTITUTE)
    safe_initials = html.escape(OWNER_INITIALS)

    if photo_path.is_file():
        data_uri = image_to_data_uri(photo_path, "image/webp")
        avatar_html = (
            f'<img class="msm-owner-avatar-img" src="{data_uri}" '
            f'alt="{safe_name}" />'
        )
    else:
        avatar_html = (
            f'<div class="msm-owner-avatar-initials" aria-label="{safe_name}">'
            f"{safe_initials}</div>"
        )

    st.markdown(
        f"""
        <div class="msm-owner-card">
          {avatar_html}
          <div class="msm-owner-meta">
            <h3>{safe_name}</h3>
            <p>{safe_programme}</p>
            <p>{safe_institute}</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
