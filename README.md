# MARWAT STUDY MATE
AI study companion built with Streamlit, SQLite, FAISS and Gemini.
Developer: Muhammad Ilyas Marwat, BS Artificial Intelligence, IMSciences Peshawar.

## Features
Accounts, lecture PDF upload, chat with page references, summaries, MCQs, questions,
flashcards, quizzes, dashboard, history and settings.

## Install (Windows 10/11, Python 3.14)
In PowerShell, inside the project folder:

    py -3.14 -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
    if (!(Test-Path .env)) { Copy-Item .env.example .env }
    .\.venv\Scripts\python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

If APP_ENCRYPTION_KEY in `.env` is still the placeholder, replace it with the printed key.
Keep an existing real key: changing it makes saved Gemini keys unreadable.

    .\.venv\Scripts\python -m streamlit run app.py
    .\.venv\Scripts\python -m pytest -v

## Test with your own Gemini key
1. Create a key in Google AI Studio.
2. Sign up, then connect the key in Settings. Never paste it into code or chat.
3. Upload a 2-3 page text PDF.
4. Ask a question and check the answer against the listed pages.
5. Generate a summary, flashcards and a quiz; check History and Dashboard; log out.

## Security and privacy
- Passwords are hashed with Argon2; repeated failed logins lock the account temporarily.
- A Gemini key is saved only if you tick "Remember my key", encrypted with Fernet.
- Lecture text is sent to Google's Gemini API.
- Uploaded PDFs and the database in `data/` are NOT encrypted. Do not share that folder.

## Limits
PDFs up to 20 MB and 200 pages; no scanned PDFs. One embedding request per chunk,
so large files may hit quota. A browser refresh may log you out. Intended for local use;
public hosting needs further security work.

## Troubleshooting
- Gemini request failed: check key, quota and internet, or pick Flash-Lite in Settings.
- Encryption key error: check APP_ENCRYPTION_KEY in `.env`, then restart.
