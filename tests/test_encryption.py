import pytest
from cryptography.fernet import Fernet

from src import config
from src.security.encryption import EncryptionError, decrypt_api_key, encrypt_api_key


@pytest.fixture(autouse=True)
def test_key(monkeypatch):
    monkeypatch.setattr(config, "APP_ENCRYPTION_KEY", Fernet.generate_key().decode())


def test_round_trip_and_unique_tokens():
    first, second = encrypt_api_key("fake-key"), encrypt_api_key("fake-key")
    assert "fake-key" not in first and first != second
    assert decrypt_api_key(first) == decrypt_api_key(second) == "fake-key"


@pytest.mark.parametrize("bad", ["", "   ", None])
def test_empty_rejected(bad):
    with pytest.raises(EncryptionError):
        encrypt_api_key(bad)


@pytest.mark.parametrize("key", ["", "not-a-key"])
def test_missing_or_invalid_key(monkeypatch, key):
    monkeypatch.setattr(config, "APP_ENCRYPTION_KEY", key)
    with pytest.raises(EncryptionError):
        encrypt_api_key("fake-key")


def test_bad_token():
    with pytest.raises(EncryptionError):
        decrypt_api_key("garbage")
