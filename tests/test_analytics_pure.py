"""Analytics helpers and stub modules, without a database.

The stubs must exit 2 on bad input (checked before any connection), exit 3 with a
single error line when run before they are solved, and contain no pipeline.
"""

from __future__ import annotations

import importlib
from decimal import Decimal
from pathlib import Path

import pytest

from ie6700_mongo import db
from ie6700_mongo.analytics import common

ANALYTICS = Path(__file__).resolve().parents[1] / "src" / "ie6700_mongo" / "analytics"
STUBS = [
    "p1_search_and_price",
    "p2_seller_report",
    "p3_request_funnel",
    "p4_pickup_and_cross_campus",
    "p5_messaging_activity",
    "p6_trust_and_safety",
]
FORBIDDEN = ("$group", "$lookup", "$match")


def test_zero_denominators_print_a_dash():
    assert common.money(None) == "-"
    assert common.percent(3, 0) == "-"
    assert common.average(Decimal(10), 0) == "-"


def test_money_percent_and_average_round_half_up():
    assert common.money(Decimal("33.245")) == "33.25"
    assert common.percent(29, 43) == "67.4%"
    assert common.average(Decimal(99), 27) == "3.67"


@pytest.mark.parametrize("module", STUBS)
def test_stub_has_no_pipeline_or_metric_code(module):
    text = (ANALYTICS / f"{module}.py").read_text(encoding="utf-8")
    for token in FORBIDDEN:
        assert token not in text, f"{module} contains {token}"
    assert "TODO" in text
    assert "PIPELINE: list[dict[str, Any]] = []" in text


@pytest.mark.parametrize("module", STUBS)
def test_bad_argument_exits_2_before_any_connection(module, monkeypatch, capsys):
    def no_connection(*_args, **_kwargs):
        raise AssertionError("a bad argument must not open a connection")

    monkeypatch.setattr(db, "connect", no_connection)
    mod = importlib.import_module(f"ie6700_mongo.analytics.{module}")
    assert mod.main(["--definitely-not-an-option"]) == 2


def test_p1_minimum_price_above_maximum_exits_2(monkeypatch):
    monkeypatch.setattr(db, "connect", lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("no connection")))
    p1 = importlib.import_module("ie6700_mongo.analytics.p1_search_and_price")
    assert p1.main(["--min-price", "50", "--max-price", "10"]) == 2


@pytest.mark.parametrize(
    "module, argv",
    [
        ("p2_seller_report", ["--seller", "0"]),
        ("p3_request_funnel", ["--month", "2026-13"]),
        ("p4_pickup_and_cross_campus", ["--top", "-1"]),
        ("p5_messaging_activity", ["--item", "abc"]),
        ("p6_trust_and_safety", ["--top", "0"]),
    ],
)
def test_invalid_values_exit_2(module, argv, monkeypatch):
    monkeypatch.setattr(db, "connect", lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("no connection")))
    mod = importlib.import_module(f"ie6700_mongo.analytics.{module}")
    assert mod.main(argv) == 2


@pytest.mark.parametrize("module", STUBS)
def test_unsolved_stub_exits_3_with_one_error_line_and_no_traceback(module, monkeypatch, capsys):
    class FakeClient:
        def close(self):
            pass

    monkeypatch.setenv("MONGODB_URI", "mongodb://root:pw@127.0.0.1:27018/?authSource=admin")
    monkeypatch.setattr(db, "connect", lambda settings: FakeClient())
    monkeypatch.setattr(db, "server_version", lambda client: "8.0.38")
    monkeypatch.setattr(db, "course_database", lambda client, settings: object())
    mod = importlib.import_module(f"ie6700_mongo.analytics.{module}")
    assert mod.main([]) == 3
    err = capsys.readouterr().err.strip().splitlines()
    assert len(err) == 1
    assert err[0].startswith("error:") and "not implemented yet" in err[0]
    assert "Traceback" not in capsys.readouterr().err


def test_missing_configuration_exits_2(monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("MONGODB_URI", raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(common, "load_settings", lambda: (_ for _ in ()).throw(common.ConfigError("missing")))
    assert common.run_with_connection(lambda database: 0) == 2
