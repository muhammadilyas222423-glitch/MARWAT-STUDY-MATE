"""Real SDK with a fake transport: no network and no real key."""
import sys

import pytest
from google import genai
from google.genai import errors

from src.services import study

probe = genai.Client(api_key="fake-key")
http = sys.modules[type(probe._api_client._httpx_client).__mro__[1].__module__.split(".")[0]]
ROWS = [{"filename": "a.pdf", "page_start": 1, "text": "hello"}]


@pytest.fixture
def reply(monkeypatch):
    seen = {}

    def set_reply(status, body):
        def fake(self, request):
            seen["key"] = request.headers["x-goog-api-key"]
            seen["url"] = str(request.url)
            return http.Response(status, json=body, request=request)
        monkeypatch.setattr(http.HTTPTransport, "handle_request", fake)
        return seen

    # A new, otherwise unreferenced client per call, exactly like client_for.
    monkeypatch.setattr(study, "client_for",
                        lambda uid: genai.Client(api_key=f"fake-key-{uid}"))
    monkeypatch.setattr(study.repo, "get_settings", lambda conn, user_id: {
        "model": "gemini-3.5-flash-lite", "language": "English", "difficulty": "Easy"})
    return set_reply


def test_generation_succeeds_with_own_key(reply):
    seen = reply(200, {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]})
    for uid in (1, 2):
        assert study.generate(uid, "question", ROWS) == "ok"
        assert seen["key"] == f"fake-key-{uid}"
    assert "gemini-3.5-flash-lite:generateContent" in seen["url"]


@pytest.mark.parametrize("code", [400, 403, 404, 429])
def test_api_errors_are_logged_safely(reply, caplog, code):
    secret = "AIzaSECRET123"
    reply(code, {"error": {"code": code, "status": "TEST",
                           "message": f"bad {secret} 'private notes' a@b.com"}})
    with pytest.raises(errors.APIError) as caught:
        study.generate(1, "question", ROWS)
    shown = study.log_failure(caught.value)
    assert f"HTTP {code}" in shown and f"HTTP {code}" in caplog.text
    for private in (secret, "private notes", "a@b.com"):
        assert private not in shown + caplog.text


def test_other_errors_hide_details(caplog):
    shown = study.log_failure(RuntimeError("AIzaSECRET123"))
    assert "RuntimeError" in shown and "SECRET" not in shown + caplog.text
