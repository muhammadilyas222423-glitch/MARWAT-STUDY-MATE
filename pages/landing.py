"""Landing page for logged-out visitors (full visual polish in Phase 9)."""

from __future__ import annotations

import streamlit as st

from src.config import APP_NAME, APP_TAGLINE
from src.ui.components import render_feature_card, render_footer, render_hero
from src.ui.theme import render_owner_card

render_hero(
    title=APP_NAME,
    subtitle=(
        f"{APP_TAGLINE}. Upload your university PDF lectures, chat with page-level "
        "citations, generate summaries, MCQs, quizzes, and flashcards using your own Gemini API key."
    ),
    eyebrow="IMSciences • AI Learning Companion",
)

cta_col1, cta_col2, _ = st.columns([1.1, 1.1, 3.8])
with cta_col1:
    if st.button("Sign up", type="primary", use_container_width=True):
        st.switch_page("pages/signup.py")
with cta_col2:
    if st.button("Log in", use_container_width=True):
        st.switch_page("pages/login.py")

st.markdown("### Core Features")
f1, f2, f3 = st.columns(3)
with f1:
    render_feature_card(
        title="Cited Lecture Chat",
        description="Ask questions across one or more PDF lectures and see exact file and page citations.",
        badge="RAG + Citations",
    )
with f2:
    render_feature_card(
        title="Smart Study Generators",
        description="Create summaries, structured MCQs, short & long exam questions, and flashcards.",
        badge="Structured AI",
    )
with f3:
    render_feature_card(
        title="Bring Your Own Key",
        description="Your Gemini API key stays yours — session-only or Fernet-encrypted with full control.",
        badge="Private & Isolated",
    )

st.markdown("### How It Works")
s1, s2, s3 = st.columns(3)
with s1:
    render_feature_card(
        title="1. Create Account & Connect Key",
        description="Sign up with your email and connect your free or paid Google AI Studio Gemini API key.",
    )
with s2:
    render_feature_card(
        title="2. Upload PDF Lectures",
        description="Upload text-based PDFs up to 20 MB / 200 pages. They are indexed privately for your account.",
    )
with s3:
    render_feature_card(
        title="3. Study & Test Yourself",
        description="Chat with citations, generate notes, take Python-scored quizzes, and review flashcards.",
    )

st.markdown("### Meet the Creator")
render_owner_card()
render_footer()

st.divider()
st.subheader("Study smarter from your own lectures")
for column, (title, text) in zip(st.columns(3), (
        ("Ask", "Chat with a PDF lecture and see which pages were used."),
        ("Revise", "Create summaries, questions and flashcards."),
        ("Practise", "Take quizzes and track your scores."))):
    with column.container(border=True):
        st.markdown(f"**{title}**")
        st.write(text)

st.subheader("How it works")
for column, step in zip(st.columns(4), (
        "1. Create an account", "2. Connect your Gemini key",
        "3. Upload a lecture PDF", "4. Study and take quizzes")):
    column.info(step)
