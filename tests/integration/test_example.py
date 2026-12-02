"""The worked example E0 against the loaded sandbox: sums to 40, exit 0, read-only."""

from __future__ import annotations

import pytest

from ie6700_mongo import db
from ie6700_mongo.analytics import example_campus_items as e0

pytestmark = pytest.mark.usefixtures("loaded_settings")


def test_items_per_campus_sum_to_forty_and_exit_zero(capsys):
    assert e0.main([]) == 0
    out = capsys.readouterr().out
    assert "Total items: 40" in out
    assert "Main Campus" in out


def test_fetch_returns_one_row_per_campus(database):
    rows = e0.fetch_items_per_campus(database)
    assert e0.total_items(rows) == 40
    assert len(rows) == 5


def test_example_leaves_every_count_unchanged(database, capsys):
    before = dict(db.collection_counts(database))
    assert e0.main([]) == 0
    capsys.readouterr()
    assert dict(db.collection_counts(database)) == before
