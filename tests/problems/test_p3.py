"""P3 purchase request conversion funnel: the expected numbers of docs/problems/P3-request-funnel.md."""

import pytest

from problem_report import line_with

pytestmark = [pytest.mark.problems, pytest.mark.usefixtures("loaded_settings")]


def test_funnel_counts_and_rates(run_problem):
    _, out = run_problem("p3_request_funnel", [])
    assert line_with(out, "43")
    assert line_with(out, "67.4%")
    assert line_with(out, "79.3%")
    assert line_with(out, "10.3%")


def test_average_days_and_discount(run_problem):
    _, out = run_problem("p3_request_funnel", [])
    assert line_with(out, "1.00")
    assert line_with(out, "8.75%")


def test_eleven_months_from_2025_12_to_2026_10(run_problem):
    _, out = run_problem("p3_request_funnel", [])
    assert line_with(out, "2025-12")
    assert line_with(out, "2026-10")


def test_month_2026_02_is_fully_completed(run_problem):
    _, out = run_problem("p3_request_funnel", ["--month", "2026-02"])
    assert line_with(out, "2026-02", "6", "6", "6")


def test_month_without_completed_orders_prints_a_dash(run_problem):
    code, out = run_problem("p3_request_funnel", ["--month", "2026-09"])
    assert code == 0
    assert line_with(out, "2026-09", "-")


def test_invalid_month_exits_2(run_problem):
    code, _ = run_problem("p3_request_funnel", ["--month", "2026-13"])
    assert code == 2
