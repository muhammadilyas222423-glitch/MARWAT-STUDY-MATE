"""Central configuration constants for MARWAT STUDY MATE.

NOTE: This module intentionally NEVER reads GEMINI_API_KEY or GOOGLE_API_KEY
from the environment. Each student connects their own Gemini key via Settings.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Project root directory (parent of src/)
BASE_DIR: Path = Path(__file__).resolve().parent.parent

# Load local .env if present (used ONLY for app-level settings such as APP_ENCRYPTION_KEY).
load_dotenv(BASE_DIR / ".env", override=False)

# Application identity
APP_NAME: str = "MARWAT STUDY MATE"
APP_TAGLINE: str = "Your AI-Powered Smart Learning Companion"
APP_PHASE: str = "Phase 1 — Project Setup"

OWNER_NAME: str = "Muhammad Ilyas Marwat"
OWNER_INITIALS: str = "MIM"
OWNER_PROGRAMME: str = "BS Artificial Intelligence, 5th Semester"
OWNER_INSTITUTE: str = "Institute of Management Sciences (IMSciences), Peshawar, Pakistan"

# Paths
ASSETS_DIR: Path = BASE_DIR / "assets"
LOGO_PATH: Path = ASSETS_DIR / "logo.svg"
STYLES_PATH: Path = ASSETS_DIR / "styles.css"
OWNER_PHOTO_PATH: Path = ASSETS_DIR / "owner.webp"

DATA_DIR: Path = BASE_DIR / "data"
DB_PATH: Path = DATA_DIR / "marwat_study_mate.db"
UPLOADS_DIR: Path = DATA_DIR / "uploads"

# App-level environment configuration (never Gemini API keys)
APP_ENCRYPTION_KEY: str = os.getenv("APP_ENCRYPTION_KEY", "")
DEPLOYMENT_MODE: str = os.getenv("APP_DEPLOYMENT_MODE", "local").strip().lower()
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").strip().upper()

# Gemini model configuration (verified in official Google Gen AI docs, December 2026)
DEFAULT_TEXT_MODEL: str = "gemini-helium"
FAST_TEXT_MODEL: str = "gemini-3.5-flash-lite"
AVAILABLE_TEXT_MODELS: tuple[tuple[str, str], ...] = (
    (DEFAULT_TEXT_MODEL, "Gemini Helium (Recommended, balanced reasoning)"),
    (FAST_TEXT_MODEL, "Gemini 3.5 Flash-Lite (Faster, lower cost)"),
)
EMBEDDING_MODEL: str = "gemini-embedding-2"
EMBEDDING_DIM: int = 768

# Upload & RAG limits
MAX_UPLOAD_MB: int = 20
MAX_UPLOAD_BYTES: int = MAX_UPLOAD_MB * 1024 * 1024
MAX_PDF_PAGES: int = 200
CHUNK_TARGET_TOKENS: int = 650
CHUNK_OVERLAP_TOKENS: int = 100
RETRIEVAL_TOP_K: int = 6
MIN_SCANNED_TEXT_CHARS_PER_PAGE: int = 40

# Study defaults
DIFFICULTY_LEVELS: tuple[str, ...] = ("Easy", "Medium", "Hard")
DEFAULT_DIFFICULTY: str = "Medium"
ANSWER_LANGUAGES: tuple[str, ...] = ("English", "Urdu")
DEFAULT_LANGUAGE: str = "English"

# Security / Auth defaults
MIN_PASSWORD_LENGTH: int = 8
MAX_FAILED_LOGIN_ATTEMPTS: int = 5
LOCKOUT_MINUTES: int = 15

# LLM retry / timeout limits
LLM_TIMEOUT_MS: int = 60_000
LLM_MAX_RETRIES: int = 3
