"""Connection settings: .env lookup, environment precedence, parsing, redaction."""

from __future__ import annotations

import pytest

from ie6700_mongo.config import ConfigError, load_settings, parse_mongodb_uri

URI = "mongodb://root:secret@127.0.0.1:27018/?authSource=admin"


def _load(tmp_path, environ=None):
    return load_settings(environ=environ or {}, cwd=tmp_path, repo_root=tmp_path)


def test_missing_uri_points_to_the_example_file(tmp_path):
    with pytest.raises(ConfigError) as info:
        _load(tmp_path)
    message = str(info.value)
    assert "missing" in message
    assert ".env.example" in message


def test_values_are_read_from_dotenv(tmp_path):
    (tmp_path / ".env").write_text(f"MONGODB_URI={URI}\nMONGODB_DATABASE=practice_db\n", encoding="utf-8")
    settings = _load(tmp_path)
    assert (settings.host, settings.port, settings.username) == ("127.0.0.1", 27018, "root")
    assert settings.password == "secret"
    assert settings.database == "practice_db"


def test_database_defaults_to_seattle_marketplace(tmp_path):
    settings = _load(tmp_path, {"MONGODB_URI": URI})
    assert settings.database == "seattle_marketplace"


def test_environment_overrides_the_file(tmp_path):
    (tmp_path / ".env").write_text(f"MONGODB_URI={URI}\n", encoding="utf-8")
    settings = _load(tmp_path, {"MONGODB_URI": "mongodb://root:secret@db.ci.example:27017/"})
    assert settings.host == "db.ci.example"
    assert settings.port == 27017


def test_database_name_override_from_environment(tmp_path):
    settings = _load(tmp_path, {"MONGODB_URI": URI, "MONGODB_DATABASE": "practice_db"})
    assert settings.database == "practice_db"


@pytest.mark.parametrize(
    "raw, reason",
    [
        ("mongodb://[bad", "cannot be parsed"),
        ("mongodb://127.0.0.1:notaport/", "cannot be parsed"),
        ("mongodb:///no-host", "no host"),
    ],
)
def test_malformed_uri_is_rejected_without_echoing_it(raw, reason):
    with pytest.raises(ConfigError) as info:
        parse_mongodb_uri(raw, "seattle_marketplace")
    assert "malformed" in str(info.value)
    assert reason in str(info.value)
    assert "secret" not in str(info.value)


def test_unsupported_scheme_is_named(tmp_path):
    with pytest.raises(ConfigError) as info:
        _load(tmp_path, {"MONGODB_URI": "mysql://root:secret@127.0.0.1:3307/seattle_marketplace"})
    assert "Only mongodb:// is supported" in str(info.value)


def test_percent_encoded_password_is_decoded():
    settings = parse_mongodb_uri("mongodb://root:p%40ss@127.0.0.1:27018/", "seattle_marketplace")
    assert settings.password == "p@ss"


def test_password_is_redacted_everywhere():
    settings = parse_mongodb_uri(URI, "seattle_marketplace")
    assert settings.safe_uri == "mongodb://root:***@127.0.0.1:27018/seattle_marketplace"
    assert "secret" not in repr(settings)
    assert settings.redact("auth failed for secret") == "auth failed for ***"


def test_invalid_database_name_is_rejected():
    with pytest.raises(ConfigError):
        parse_mongodb_uri(URI, "bad/name")
