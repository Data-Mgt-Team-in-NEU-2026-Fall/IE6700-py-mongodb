"""Query files without a database: loading, comparing values and the read-only rule."""

from decimal import Decimal

import pytest
from bson.decimal128 import Decimal128

from ie6700_mongo import cli
from ie6700_mongo.queries import QueryFileError, check_results, column_order, find_query_files, load_query_file, same
from ie6700_mongo.paths import REPO_ROOT

QUERIES = REPO_ROOT / "queries"

GOOD = """
id: T1
title: test
collection: items
pipeline:
  - $match: {status: AVAILABLE}
expect:
  count: 1
"""


def write(tmp_path, text, name="q.yaml"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_every_committed_query_file_loads():
    files = find_query_files(QUERIES)
    assert len(files) == 5  # E0, P1, P2, P4 and P5 (P3 and P6 are open)
    for file in files:
        query = load_query_file(file)
        assert query["pipeline"] and query["expect"]


def test_each_problem_reads_one_or_two_collections():
    for file in find_query_files(QUERIES):
        query = load_query_file(file)
        if query["id"].startswith("P"):
            assert len(query["uses"]) == (1 if query["id"] in ("P1", "P2", "P3") else 2), query["id"]


def test_valid_file_loads(tmp_path):
    assert load_query_file(write(tmp_path, GOOD))["id"] == "T1"


@pytest.mark.parametrize(
    "text, message",
    [
        ("- just a list\n", "mapping"),
        (GOOD.replace("title: test\n", ""), "missing 'title'"),
        (GOOD.replace("collection: items", "collection: nope"), "unknown collection"),
        (GOOD.replace("{status: AVAILABLE}", "{status: AVAILABLE}\n  - $out: copy"), "$out is not allowed"),
        (GOOD.replace("$match: {status: AVAILABLE}", "$match: {status: AVAILABLE}\n    $sort: {_id: 1}"), "one operator each"),
        (GOOD.replace("expect:\n  count: 1", "expect: {}"), "at least one check"),
        ("id: [unclosed\n", "not valid YAML"),
    ],
)
def test_bad_files_are_refused_with_a_clear_message(tmp_path, text, message):
    with pytest.raises(QueryFileError) as info:
        load_query_file(write(tmp_path, text))
    assert message in str(info.value)


def test_missing_path_and_empty_folder(tmp_path):
    with pytest.raises(QueryFileError):
        find_query_files(tmp_path / "nope.yaml")
    with pytest.raises(QueryFileError):
        find_query_files(tmp_path)


def test_numbers_compare_by_value_not_by_text():
    assert same(Decimal128("25.00"), "25.00")
    assert same(Decimal128("25.00"), 25)
    assert same(Decimal("0"), "0")
    assert same(5, "5.0")
    assert not same(Decimal128("25.00"), "25.01")
    assert same("ACTIVE", "ACTIVE") and not same("ACTIVE", "SUSPENDED")
    assert same(["a", "b"], ["a", "b"]) and not same(["a"], ["a", "b"])
    assert same(None, None)


def test_check_results_pass_and_fail():
    rows = [{"name": "Leo", "price": Decimal128("18.00")}, {"name": "Ivy", "price": Decimal128("50.00")}]
    ok = check_results(rows, {"count": 2, "rows": [{"name": "Leo", "price": "18.00"}], "sums": {"price": "68.00"}})
    assert all(passed for passed, _ in ok)
    bad = check_results(rows, {"count": 3, "rows": [{"name": "Max"}, {}, {"name": "x"}], "sums": {"price": "1"}})
    assert [passed for passed, _ in bad] == [False, False, True, False, False]
    assert "expected Max, got Leo" in bad[1][1]
    assert "row 3: missing" in bad[3][1]


def test_run_command_with_a_bad_file_exits_2_before_any_connection(tmp_path, capsys, monkeypatch):
    from ie6700_mongo import db

    monkeypatch.setattr(db, "connect", lambda *_a, **_k: (_ for _ in ()).throw(AssertionError("no connection")))
    path = write(tmp_path, GOOD.replace("collection: items", "collection: nope"))
    assert cli.main(["run", str(path)]) == 2
    assert "unknown collection" in capsys.readouterr().err


def test_columns_follow_the_last_project_stage():
    query = {"pipeline": [{"$match": {}}, {"$project": {"_id": 0, "b": 1, "a": "$x"}}]}
    assert column_order(query, [{"a": 1, "b": 2}]) == ["b", "a"]
    assert column_order({"pipeline": [{"$match": {}}]}, [{"z": 1, "y": 2}]) == ["z", "y"]
    assert column_order(query, []) == []
