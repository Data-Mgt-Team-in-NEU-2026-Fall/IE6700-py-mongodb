"""status and check are read-only, and status reports an empty database with exit 1."""

from __future__ import annotations

import json
import uuid

import pytest

from ie6700_mongo import db
from ie6700_mongo.cli import main

pytestmark = pytest.mark.usefixtures("loaded_settings")


def test_status_and_check_leave_every_count_unchanged(database, loaded_settings, capsys):
    before = dict(db.collection_counts(database))
    environ = {"MONGODB_URI": loaded_settings.uri, "MONGODB_DATABASE": loaded_settings.database}
    assert main(["status"], environ=environ) == 0
    assert main(["check"], environ=environ) == 0
    capsys.readouterr()
    assert dict(db.collection_counts(database)) == before


def test_status_json_is_one_valid_document(loaded_settings, capsys):
    environ = {"MONGODB_URI": loaded_settings.uri, "MONGODB_DATABASE": loaded_settings.database}
    assert main(["status", "--format", "json"], environ=environ) == 0
    captured = capsys.readouterr()
    document = json.loads(captured.out)
    collections = document[1]
    assert collections["heading"].startswith("Collections in")
    assert len(collections["rows"]) == 14
    assert "rows" not in captured.err and "{" not in captured.err


def test_check_json_reports_fourteen_passing_checks(loaded_settings, capsys):
    environ = {"MONGODB_URI": loaded_settings.uri, "MONGODB_DATABASE": loaded_settings.database}
    assert main(["check", "--format", "json"], environ=environ) == 0
    document = json.loads(capsys.readouterr().out)
    assert [row[2] for row in document[0]["rows"]] == ["PASS"] * 14


def test_status_on_an_empty_database_exits_1_and_names_load(loaded_settings, capsys):
    client = db.connect(loaded_settings)
    name = f"ie6700_empty_{uuid.uuid4().hex[:8]}"
    try:
        environ = {"MONGODB_URI": loaded_settings.uri, "MONGODB_DATABASE": name}
        assert main(["status"], environ=environ) == 1
        assert "load" in capsys.readouterr().err
        assert main(["check"], environ=environ) == 1
    finally:
        client.drop_database(name)
        client.close()
