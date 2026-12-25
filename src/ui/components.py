"""Reusable, HTML-safe UI components for MARWAT STUDY MATE."""

from __future__ import annotations

import html
import textwrap
from typing import Any

import streamlit as st

from src.config import APP_NAME, LOGO_PATH, OWNER_NAME, OWNER_PHOTO_PATH
from src.ui.theme import image_to_data_uri


def render_hero(
    *,
    title: str,
    subtitle: str,
    eyebrow: str = "",
    show_logo: bool = True,
) -> None:
    """Render the branded hero banner with a large owner portrait."""

    logo_html = ""
    if show_logo and LOGO_PATH.is_file():
        logo_uri = image_to_data_uri(LOGO_PATH, "image/svg+xml")
        logo_html = (
            f'<div class="msm-brand-row">'
            f'<img src="{logo_uri}" alt="{html.escape(APP_NAME)} logo" />'
            f'<div><div class="msm-brand-name">{html.escape(APP_NAME)}</div></div>'
            f"</div>"
        )

    photo_html = ""
    if OWNER_PHOTO_PATH.is_file():
        photo_uri = image_to_data_uri(OWNER_PHOTO_PATH, "image/webp")
        photo_html = (
            f'<div class="msm-hero-photo-wrap">'
            f'<img class="msm-hero-photo" src="{photo_uri}" '
            f'alt="{html.escape(OWNER_NAME)}" />'
            f'</div>'
        )

    eyebrow_html = (
        f'<span class="msm-hero-eyebrow">{html.escape(eyebrow)}</span>'
        if eyebrow else ""
    )

    hero_html = textwrap.dedent(f"""
    <div class="msm-hero">
      <div class="msm-hero-content">
        {logo_html}
        {eyebrow_html}
        <h1>{html.escape(title)}</h1>
        <p>{html.escape(subtitle)}</p>
      </div>
      {photo_html}
    </div>
    """)

    st.html(hero_html)


def render_status_badge(label: str, variant: str = "info") -> str:
    """Return an HTML-escaped status badge span."""
    allowed = {"ok": "msm-badge-ok", "warn": "msm-badge-warn", "error": "msm-badge-error", "info": "msm-badge-info"}
    css_class = allowed.get(variant, "msm-badge-info")
    return f'<span class="msm-badge {css_class}">{html.escape(label)}</span>'


def render_stat_card(*, label: str, value: str, subtitle: str = "") -> None:
    """Render a dashboard metric card with safe HTML escaping."""
    sub_html = f'<div class="msm-stat-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="msm-stat-card">
          <div class="msm-stat-label">{html.escape(label)}</div>
          <div class="msm-stat-value">{html.escape(value)}</div>
          {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_feature_card(*, title: str, description: str, badge: str = "") -> None:
    """Render a feature highlight card."""
    badge_html = f'<div style="margin-bottom:0.55rem;">{render_status_badge(badge, "info")}</div>' if badge else ""
    st.markdown(
        f"""
        <div class="msm-card msm-feature-card">
          {badge_html}
          <h3>{html.escape(title)}</h3>
          <p>{html.escape(description)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(*, title: str, message: str) -> None:
    """Render a friendly empty-state panel."""
    st.markdown(
        f"""
        <div class="msm-empty-state">
          <h3>{html.escape(title)}</h3>
          <p>{html.escape(message)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the consistent page footer."""
    st.markdown(
        f"""
        <div class="msm-footer">
          {html.escape(APP_NAME)} &bull; Built by {html.escape(OWNER_NAME)} &bull; IMSciences, Peshawar, Pakistan
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand(*, user: dict[str, Any] | None = None, api_status: str | None = None) -> None:
    """Render compact brand identity and optional student status inside the sidebar."""
    logo_html = ""
    if LOGO_PATH.is_file():
        logo_uri = image_to_data_uri(LOGO_PATH, "image/svg+xml")
        logo_html = f'<img src="{logo_uri}" alt="{html.escape(APP_NAME)} logo" class="msm-sb-logo" />'

    st.sidebar.markdown(
        f"""
        <div class="msm-sb-brand">
          {logo_html}
          <div>
            <div class="msm-sb-title">{html.escape(APP_NAME)}</div>
            <div class="msm-sb-sub">Smart Learning Companion</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if user is not None:
        safe_name = html.escape(str(user.get("name", "Student")))
        status_label = api_status or "Not connected"
        variant = "ok" if status_label == "Connected" else ("error" if status_label == "Invalid" else "warn")
        st.sidebar.markdown(
            f"""
            <div class="msm-sb-user">
              <div class="msm-sb-user-name">{safe_name}</div>
              <div class="msm-sb-status">{render_status_badge(f"Gemini: {status_label}", variant)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_upcoming_module(*, title: str, phase: str, description: str) -> None:
    """Show an honest status card for modules scheduled in later phases."""
    render_hero(title=title, subtitle=description, eyebrow=phase, show_logo=False)
    st.markdown(
        f"""
        <div class="msm-card">
          <div style="margin-bottom:0.5rem;">{render_status_badge(f"Scheduled — {phase}", "info")}</div>
          <h3>Not built yet</h3>
          <p>{html.escape(title)} is wired into navigation and will be implemented in {html.escape(phase)} with real SQLite storage and your connected Gemini API key. No placeholder or fake data is displayed here.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Back to Dashboard", type="primary"):
        st.switch_page("pages/dashboard.py")
    render_footer()
