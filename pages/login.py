"""Student login page with generic errors and temporary failure lockout."""

from __future__ import annotations

import streamlit as st

from src.auth.service import authenticate_student
from src.auth.session import login_user
from src.ui.components import render_footer, render_hero

render_hero(
    title="Welcome Back",
    subtitle="Log in to access your private lecture library, study history, and quizzes.",
    eyebrow="Student Login",
    show_logo=False,
)

with st.form("login_form", clear_on_submit=False):
    email = st.text_input("Email address", max_chars=254, placeholder="student@example.com")
    password = st.text_input("Password", type="password", max_chars=256)
    submitted = st.form_submit_button("Log in", type="primary", use_container_width=True)

if submitted:
    result = authenticate_student(email=email, password=password)
    if result.ok and result.user is not None:
        login_user(result.user)
        st.rerun()
    else:
        st.error(result.message)

st.caption("For security, repeated failed attempts temporarily lock the account.")
if st.button("New here? Create an account"):
    st.switch_page("pages/signup.py")

render_footer()
