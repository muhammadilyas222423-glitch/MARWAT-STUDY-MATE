"""Phase 1 smoke tests: project layout, dependencies, config hygiene, and app shell."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import config


def test_required_structure_exists() -> None:
    root = config.BASE_DIR
    required_paths = [
        root / "app.py",
        root / "requirements.txt",
        root / ".env.example",
        root / ".gitignore",
        root / "README.md",
        root / "PROGRESS.md",
        root / ".streamlit" / "config.toml",
        root / "assets" / "logo.svg",
        root / "assets" / "styles.css",
        root / "pages",
        root / "src" / "config.py",
        root / "src" / "auth",
        root / "src" / "db",
        root / "src" / "llm",
        root / "src" / "rag",
        root / "src" / "services",
        root / "src" / "security",
        root / "src" / "ui" / "theme.py",
        root / "data",
        root / "tests",
        root / "docs",
    ]
    missing = [str(p) for p in required_paths if not p.exists()]
    assert not missing, f"Missing required project paths: {missing}"


def test_core_dependencies_importable() -> None:
    from google import genai  # noqa: F401
    import argon2  # noqa: F401
    import cryptography.fernet  # noqa: F401
    import dotenv  # noqa: F401
    import faiss  # noqa: F401
    import numpy  # noqa: F401
    import pydantic  # noqa: F401
    import pymupdf  # noqa: F401
    import streamlit  # noqa: F401


def test_model_and_limit_constants() -> None:
    assert config.DEFAULT_TEXT_MODEL == "gemini-helium"
    assert config.FAST_TEXT_MODEL == "gemini-3.5-flash-lite"
    assert config.EMBEDDING_MODEL == "gemini-embedding-2"
    assert config.EMBEDDING_DIM == 768
    assert config.MAX_UPLOAD_MB == 20
    assert config.MAX_PDF_PAGES == 200
    assert config.MIN_PASSWORD_LENGTH == 8


def test_config_does_not_read_gemini_env_keys() -> None:
    """Ensure config.py never calls os.getenv/os.environ for Gemini API keys."""
    source = (config.BASE_DIR / "src" / "config.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    forbidden = {"GEMINI_API_KEY", "GOOGLE_API_KEY"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and node.func.attr == "getenv":
                if node.args and isinstance(node.args[0], ast.Constant):
                    assert node.args[0].value not in forbidden
        if isinstance(node, ast.Subscript):
            if isinstance(node.slice, ast.Constant):
                assert node.slice.value not in forbidden


def test_gitignore_protects_secrets_and_data() -> None:
    gitignore = (config.BASE_DIR / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".env", "secrets.toml", "data/", ".venv/"):
        assert pattern in gitignore, f"Missing gitignore entry: {pattern}"


def test_env_file_has_valid_fernet_key() -> None:
    from cryptography.fernet import Fernet

    env_path = config.BASE_DIR / ".env"
    if not env_path.exists():
        pytest.skip(".env not present in this environment")
    content = env_path.read_text(encoding="utf-8")
    key_line = next(
        (line for line in content.splitlines() if line.startswith("APP_ENCRYPTION_KEY=")),
        None,
    )
    assert key_line is not None, "APP_ENCRYPTION_KEY missing from .env"
    key_value = key_line.split("=", 1)[1].strip()
    # Must be a valid Fernet key (32 url-safe base64-encoded bytes)
    Fernet(key_value.encode("ascii"))


def test_app_shell_renders_without_exception() -> None:
    at = AppTest.from_file(str(config.BASE_DIR / "app.py"), default_timeout=15)
    at.run()
    assert not at.exception, f"App raised exceptions: {at.exception}"


def test_owner_card_placeholder_and_photo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from src.ui import theme

    captured: list[str] = []
    monkeypatch.setattr(theme.st, "markdown", lambda body, **_: captured.append(body))

    # Missing photo -> circular MIM placeholder
    theme.render_owner_card(photo_path=tmp_path / "missing.jpg")
    assert "MIM" in captured[-1]
    assert "data:image/jpeg;base64," not in captured[-1]

    # Present photo -> base64 image tag
    fake_jpg = tmp_path / "owner.jpg"
    fake_jpg.write_bytes(b"\xff\xd8\xff\xe0TEST")
    theme.render_owner_card(photo_path=fake_jpg)
    assert "data:image/jpeg;base64," in captured[-1]
    assert "msm-owner-avatar-img" in captured[-1]
