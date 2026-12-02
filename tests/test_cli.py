"""Command surface, exit statuses and redaction, checked without a database server."""

from __future__ import annotations

import pytest

from ie6700_mongo import cli, db


def run(capsys, argv, environ=None, tmp=None, monkeypatch=None):
    code = cli.main(argv, environ=environ or {}, cwd=tmp, repo_root=tmp)
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_help_lists_the_commands(capsys):
    assert cli.main(["--help"]) == 0
    text = capsys.readouterr().out
    for command in ("load", "status", "check"):
        assert command in text


def test_version_flag(capsys):
    assert cli.main(["--version"]) == 0
    assert "0.1.0" in capsys.readouterr().out


def test_unknown_command_exits_2(capsys):
    assert cli.main(["frobnicate"]) == 2
    assert "usage" in capsys.readouterr().err


def test_unknown_format_exits_2(capsys):
    assert cli.main(["status", "--format", "xml"]) == 2


def test_missing_configuration_exits_2_before_any_connection(capsys, tmp_path):
    code, _, err = run(capsys, ["status"], tmp=tmp_path)
    assert code == 2
    assert "MONGODB_URI is missing" in err
    assert ".env.example" in err


def test_unreachable_server_exits_1_and_hides_the_password(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr(db, "SERVER_TIMEOUT_MS", 300)
    environ = {"MONGODB_URI": "mongodb://root:topsecret@127.0.0.1:1/?authSource=admin"}
    code, out, err = run(capsys, ["status"], environ=environ, tmp=tmp_path)
    assert code == 1
    assert "127.0.0.1" in err
    assert "***" in err
    assert "topsecret" not in err + out


def test_old_server_exits_1_and_names_the_requirement(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr(db, "server_version", lambda client: "4.4.29")
    environ = {"MONGODB_URI": "mongodb://root:pw@127.0.0.1:27018/?authSource=admin"}
    code, _, err = run(capsys, ["check"], environ=environ, tmp=tmp_path)
    assert code == 1
    assert "4.4.29" in err
    assert "6.0" in err
