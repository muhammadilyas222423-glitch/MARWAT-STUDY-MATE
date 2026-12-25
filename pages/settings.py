"""Settings: Gemini key, preferences, profile, password, account deletion."""
from __future__ import annotations

import shutil
from datetime import datetime, timezone

import streamlit as st
from google import genai

from src import config
from src.auth.passwords import verify_password
from src.auth.service import change_password
from src.auth.session import SESSION_API_KEY, logout_user, require_auth
from src.db import repositories as repo
from src.db.connection import db_session
from src.security.encryption import EncryptionError, encrypt_api_key
from src.services.study import log_failure
from src.security.validation import validate_name

user = require_auth()
uid = int(user["id"])
st.title("Settings")
with db_session() as conn:
    prefs = repo.get_settings(conn, user_id=uid)
    meta = repo.get_api_credential_meta(conn, user_id=uid)


def store(token, last4, status, when):
    with db_session() as conn:
        repo.save_api_credential(conn, user_id=uid, encrypted_key=token,
                                 key_last4=last4, status=status, validated_at=when)


st.subheader("Gemini API key")
st.caption(f"Status: {meta['status']}" + (f" (ends in {meta['key_last4']})" if meta["key_last4"] else ""))
with st.form("key_form", clear_on_submit=True):
    key = st.text_input("API key", type="password").strip()
    remember = st.checkbox("Remember my key (stored encrypted)")
    if st.form_submit_button("Test and connect") and key:
        try:
            with st.spinner("Checking key..."):
                client = genai.Client(api_key=key)
                next(iter(client.models.list()), None)
        except Exception as exc:  # log_failure sanitizes SDK error text.
            st.error(log_failure(exc))
        else:
            try:
                token = encrypt_api_key(key) if remember else None
            except EncryptionError as exc:
                st.error(str(exc))
            else:
                st.session_state[SESSION_API_KEY] = key
                store(token, key[-4:], "Connected", datetime.now(timezone.utc).isoformat())
                st.success("Gemini key connected.")
if st.button("Remove key"):
    st.session_state[SESSION_API_KEY] = None
    store(None, None, "Not connected", None)
    st.rerun()

st.subheader("Study preferences")
models = [m for m, _ in config.AVAILABLE_TEXT_MODELS]


def pick(label, options, current):
    options = list(options)
    return st.selectbox(label, options, index=options.index(current) if current in options else 0)


with st.form("prefs"):
    model = pick("Model", models, prefs["model"])
    difficulty = pick("Difficulty", config.DIFFICULTY_LEVELS, prefs["difficulty"])
    language = pick("Language", config.ANSWER_LANGUAGES, prefs["language"])
    if st.form_submit_button("Save preferences"):
        with db_session() as conn:
            repo.update_settings(conn, user_id=uid, model=model,
                                 difficulty=difficulty, language=language)
        st.success("Saved.")

st.subheader("Profile")
with st.form("profile"):
    name = st.text_input("Name", value=user["name"])
    if st.form_submit_button("Update name"):
        ok, message = validate_name(name)
        if ok:
            with db_session() as conn:
                repo.update_user_profile(conn, user_id=uid, name=name.strip())
            st.session_state["auth_user"]["name"] = name.strip()
            st.success("Name updated.")
        else:
            st.error(message)

st.subheader("Change password")
with st.form("password", clear_on_submit=True):
    current = st.text_input("Current password", type="password")
    new = st.text_input("New password", type="password")
    confirm = st.text_input("Confirm new password", type="password")
    if st.form_submit_button("Change password"):
        result = change_password(user_id=uid, current_password=current,
                                 new_password=new, confirm_password=confirm)
        (st.success if result.ok else st.error)(result.message)

st.subheader("Delete account")
sure = st.checkbox("I understand this permanently deletes my account and data")
confirm_pw = st.text_input("Enter your password to delete", type="password")
if st.button("Delete my account", disabled=not sure):
    with db_session() as conn:
        if not verify_password(repo.get_user_password_hash(conn, user_id=uid), confirm_pw):
            st.error("Wrong password.")
            st.stop()
        repo.delete_user_account(conn, user_id=uid)
    shutil.rmtree(config.UPLOADS_DIR / str(uid), ignore_errors=True)
    logout_user()
    st.rerun()

if st.button("Back to Dashboard"):
    st.switch_page("pages/dashboard.py")
