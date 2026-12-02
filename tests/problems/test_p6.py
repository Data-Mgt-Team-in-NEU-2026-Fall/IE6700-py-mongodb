"""P6 trust analysis of reviews and reports: docs/problems/P6-trust-and-safety.md."""

import pytest

from problem_report import line_with

pytestmark = [pytest.mark.problems, pytest.mark.usefixtures("loaded_settings")]


def test_reports_and_suspended_users(run_problem):
    _, out = run_problem("p6_trust_and_safety", [])
    assert line_with(out, "30")
    assert line_with(out, "SUSPENDED", "2")


def test_published_reviews_and_average_rating(run_problem):
    _, out = run_problem("p6_trust_and_safety", [])
    assert line_with(out, "27", "99", "3.67")


def test_flagged_reviews(run_problem):
    _, out = run_problem("p6_trust_and_safety", [])
    assert line_with(out, "flagged", "6")


def test_handling_days(run_problem):
    _, out = run_problem("p6_trust_and_safety", [])
    assert line_with(out, "17", "79")
    assert line_with(out, "4.65")


def test_top_five_most_reported_users(run_problem):
    _, out = run_problem("p6_trust_and_safety", ["--top", "5"])
    for user in ("18", "22", "23", "26", "27"):
        assert line_with(out, user, "3"), user
    assert line_with(out, "26", "SUSPENDED")
