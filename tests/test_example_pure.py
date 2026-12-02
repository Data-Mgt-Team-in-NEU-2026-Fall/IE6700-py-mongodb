"""The worked example's pure parts: the total of its rows and its fixed pipeline shape."""

from __future__ import annotations

import pytest

from ie6700_mongo.analytics import example_campus_items as e0


def test_total_is_the_sum_of_campus_rows():
    rows = [{"campus": "Main Campus", "items": 13}, {"campus": "North Campus", "items": 2}]
    assert e0.total_items(rows) == 15


def test_pipeline_reads_items_and_groups_by_seller_campus():
    stages = [next(iter(stage)) for stage in e0.PIPELINE]
    assert stages[0] == "$lookup" and "$group" in stages and stages[-1] == "$sort"


def test_example_takes_no_arguments(capsys):
    assert e0.main(["extra"]) == 2
    assert "takes no arguments" in capsys.readouterr().err
