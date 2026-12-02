"""P4 pickup points and cross-campus transactions: docs/problems/P4-pickup-and-cross-campus.md."""

import pytest

from problem_report import line_with

pytestmark = [pytest.mark.problems, pytest.mark.usefixtures("loaded_settings")]


def test_cross_campus_share(run_problem):
    _, out = run_problem("p4_pickup_and_cross_campus", [])
    assert line_with(out, "22")
    assert line_with(out, "75.9%")


def test_matrix_totals_are_29(run_problem):
    _, out = run_problem("p4_pickup_and_cross_campus", [])
    assert "29" in out


def test_top_five_pickup_points_keep_same_named_points_apart(run_problem):
    _, out = run_problem("p4_pickup_and_cross_campus", ["--top", "5"])
    assert line_with(out, "Library entrance", "Ethan", "3")
    assert line_with(out, "Student Union lobby", "Sophia", "3")
    assert line_with(out, "Library entrance", "Leo", "2")
    assert line_with(out, "Library entrance", "Max", "2")
    assert line_with(out, "Library entrance", "Noah", "2")


def test_every_order_uses_an_owned_active_pickup_point(run_problem):
    _, out = run_problem("p4_pickup_and_cross_campus", [])
    assert line_with(out, "29", "29")
