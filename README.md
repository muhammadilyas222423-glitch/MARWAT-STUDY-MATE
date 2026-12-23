# MARWAT STUDY MATE

**Your AI-Powered Smart Learning Companion**

Built by **Muhammad Ilyas Marwat** (BS Artificial Intelligence, 5th Semester) at the Institute of Management Sciences (IMSciences), Peshawar, Pakistan.

> Status: **Phase 1 — Project Setup complete.** Full authentication, database, BYOK Gemini settings, RAG pipeline, study tools, and documentation are being built phase by phase.

## Quick Start (Windows PowerShell)

```powershell
# 1. Create and activate the virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install pinned dependencies
pip install -r requirements.txt

# 3. Copy environment template and generate APP_ENCRYPTION_KEY
Copy-Item .env.example .env
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Paste the printed value into .env as APP_ENCRYPTION_KEY=<value>

# 4. Run the application
streamlit run app.py
```

## Quick Start (macOS / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Paste the printed value into .env as APP_ENCRYPTION_KEY=<value>
streamlit run app.py
```

## Important Notes
- **Bring Your Own Key (BYOK):** Do **not** set `GEMINI_API_KEY` or `GOOGLE_API_KEY` in `.env`. Students will connect their own Google AI Studio key directly inside the app's Settings page (starting in Phase 3).
- **Encryption key:** `APP_ENCRYPTION_KEY` is required to encrypt remembered API keys. If it is lost or rotated, students will need to reconnect their keys. Never commit `.env`.
- **Owner photo:** Add your photo as `assets/owner.jpg` at any time. Until then, the app displays a circular `MIM` initials placeholder.
- **Version 1 limitations:** Email verification and password reset are not included in v1.
