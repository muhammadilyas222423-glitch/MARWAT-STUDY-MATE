"""Student registration (Sign up) page."""

from __future__ import annotations

import streamlit as st

from src.auth.service import register_student
from src.auth.session import login_user
from src.config import MIN_PASSWORD_LENGTH
from src.ui.components import render_footer, render_hero

render_hero(
    title="Create Your Account",
    subtitle="Sign up to keep your uploaded lectures, chats, quizzes, and study history strictly private.",
    eyebrow="Student Registration",
    show_logo=False,
)

with st.form("signup_form", clear_on_submit=False):
    name = st.text_input("Full name", max_chars=100, placeholder="e.g. Ayesha Khan")
    email = st.text_input("Email address", max_chars=254, placeholder="student@example.com")
    password = st.text_input(
        "Password",
        type="password",
        max_chars=256,
        help=f"Minimum {MIN_PASSWORD_LENGTH} characters.",
    )
    confirm_password = st.text_input("Confirm password", type="password", max_chars=256)
    submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)

if submitted:
    result = register_student(
        name=name,
        email=email,
        password=password,
        confirm_password=confirm_password,
    )
    if result.ok and result.user is not None:
        login_user(result.user)
        st.rerun()
    else:
        st.error(result.message)

st.caption("Version 1 note: Email verification and password reset are not included.")
if st.button("Already have an account? Log in"):
    st.switch_page("pages/login.py")

render_footer()
