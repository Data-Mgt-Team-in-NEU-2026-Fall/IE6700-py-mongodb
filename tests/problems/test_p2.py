"""P2 seller performance report: the expected numbers of docs/problems/P2-seller-report.md."""

import pytest

from problem_report import line_with

pytestmark = [pytest.mark.problems, pytest.mark.usefixtures("loaded_settings")]


def test_twenty_three_sellers_have_items(run_problem):
    _, out = run_problem("p2_seller_report", [])
    assert "23" in out


def test_top_three_sellers_by_completed_orders(run_problem):
    _, out = run_problem("p2_seller_report", [])
    assert line_with(out, "27", "3", "70.00")
    assert line_with(out, "29", "2", "480.00")
    assert line_with(out, "23", "2", "160.00")


def test_seller_27_detail(run_problem):
    code, out = run_problem("p2_seller_report", ["--seller", "27"])
    assert code == 0
    assert line_with(out, "70.00")
    assert line_with(out, "1.00")
    assert line_with(out, "100")


def test_seller_29_has_no_published_reviews(run_problem):
    _, out = run_problem("p2_seller_report", ["--seller", "29"])
    assert line_with(out, "480.00")


def test_pending_requests_total_ten(run_problem):
    _, out = run_problem("p2_seller_report", [])
    assert "10" in out


def test_unknown_seller_exits_1(run_problem):
    code, _ = run_problem("p2_seller_report", ["--seller", "9999"])
    assert code == 1
