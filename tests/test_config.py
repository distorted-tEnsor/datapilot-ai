import pytest

from utils.config import get_db_config


def test_reads_original_lowercase_keys(monkeypatch):
    for k in ("POSTGRES_HOST", "POSTGRES_PORT", "POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("host", "db.local")
    monkeypatch.setenv("port", "6543")
    monkeypatch.setenv("user", "alice")
    monkeypatch.setenv("password", "secret")
    monkeypatch.setenv("database", "rides")
    assert get_db_config() == {
        "host": "db.local", "port": 6543, "user": "alice",
        "password": "secret", "dbname": "rides",
    }


def test_postgres_keys_take_priority(monkeypatch):
    monkeypatch.setenv("POSTGRES_DB", "warehouse")
    monkeypatch.setenv("database", "rides")
    assert get_db_config()["dbname"] == "warehouse"


def test_missing_required_value_raises(monkeypatch):
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    monkeypatch.delenv("password", raising=False)
    with pytest.raises(KeyError):
        get_db_config()
