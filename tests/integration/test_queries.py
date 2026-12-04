"""Query files against the loaded database: they pass, a wrong expectation fails, nothing is written."""

import pytest

from ie6700_mongo import db
from ie6700_mongo.cli import main
from ie6700_mongo.paths import REPO_ROOT

pytestmark = pytest.mark.usefixtures("loaded_settings")

QUERIES = REPO_ROOT / "queries"


def environ(settings):
    return {"MONGODB_URI": settings.uri, "MONGODB_DATABASE": settings.database}


def test_every_query_file_passes(loaded_settings, capsys):
    assert main(["run", str(QUERIES)], environ=environ(loaded_settings)) == 0
    out = capsys.readouterr().out
    assert "Queries: 7 passed, 0 failed." in out
    assert "FAIL" not in out


@pytest.mark.parametrize("name", ["e0_items_per_campus", "p1_search_and_price", "p2_seller_report", "p3_request_status", "p4_order_prices", "p5_seller_items", "p6_review_ratings"])
def test_single_file_passes(name, loaded_settings, capsys):
    assert main(["run", str(QUERIES / f"{name}.yaml")], environ=environ(loaded_settings)) == 0
    assert "1 passed, 0 failed" in capsys.readouterr().out


def test_a_wrong_expectation_fails_and_exits_1(tmp_path, loaded_settings, capsys):
    text = (QUERIES / "p1_search_and_price.yaml").read_text(encoding="utf-8").replace('price: "18.00"', 'price: "19.00"')
    wrong = tmp_path / "wrong.yaml"
    wrong.write_text(text, encoding="utf-8")
    assert main(["run", str(wrong)], environ=environ(loaded_settings)) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out and "expected 19.00, got 18.00" in out
    assert "0 passed, 1 failed" in out


def test_running_queries_changes_no_collection(database, loaded_settings, capsys):
    before = dict(db.collection_counts(database))
    assert main(["run", str(QUERIES)], environ=environ(loaded_settings)) == 0
    capsys.readouterr()
    assert dict(db.collection_counts(database)) == before
