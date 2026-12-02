"""P1 item search and price overview: the expected numbers of docs/problems/P1-search-and-price.md."""

import pytest

from problem_report import line_with

pytestmark = [pytest.mark.problems, pytest.mark.usefixtures("loaded_settings")]


def test_available_items_without_filters(run_problem):
    code, out = run_problem("p1_search_and_price", [])
    assert code == 0
    assert "13" in out


def test_electronics_benchmark(run_problem):
    _, out = run_problem("p1_search_and_price", [])
    assert line_with(out, "Electronics", "4", "33.25", "0.00", "95.00")


def test_other_and_sports_benchmarks(run_problem):
    _, out = run_problem("p1_search_and_price", [])
    assert line_with(out, "Other", "2", "58.50", "22.00", "95.00")
    assert line_with(out, "Sports", "2", "112.50", "65.00", "160.00")


def test_furniture_and_single_item_categories(run_problem):
    _, out = run_problem("p1_search_and_price", [])
    assert line_with(out, "Furniture", "2", "44.00", "18.00", "70.00")
    assert line_with(out, "Clothing", "8.00")
    assert line_with(out, "Kitchen", "40.00")
    assert line_with(out, "Textbooks", "50.00")


def test_campus_counts(run_problem):
    _, out = run_problem("p1_search_and_price", [])
    assert line_with(out, "Main", "7")
    assert line_with(out, "West", "2")
    assert line_with(out, "South", "2")
    assert line_with(out, "East", "1")
    assert line_with(out, "North", "1")


def test_top_tags(run_problem):
    _, out = run_problem("p1_search_and_price", [])
    assert line_with(out, "Like new", "5")
    assert line_with(out, "Negotiable", "4")
    assert line_with(out, "Free campus pickup", "3")
    assert line_with(out, "Student deal", "3")
    assert line_with(out, "Needs repair", "1")


def test_item_38_price_rank_and_difference(run_problem):
    _, out = run_problem("p1_search_and_price", [])
    assert line_with(out, "38", "95.00", "4", "61.75")


def test_minimum_above_maximum_exits_2(run_problem):
    code, _ = run_problem("p1_search_and_price", ["--min-price", "50", "--max-price", "10"])
    assert code == 2
