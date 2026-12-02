"""P5 conversation and message activity: docs/problems/P5-messaging-activity.md."""

import pytest

from problem_report import line_with

pytestmark = [pytest.mark.problems, pytest.mark.usefixtures("loaded_settings")]


def test_conversations_and_messages(run_problem):
    _, out = run_problem("p5_messaging_activity", [])
    assert line_with(out, "59")
    assert line_with(out, "326")
    assert line_with(out, "5.53")


def test_no_unanswered_conversations(run_problem):
    _, out = run_problem("p5_messaging_activity", [])
    assert line_with(out, "unanswered", "0")


def test_reply_time_uses_56_conversations(run_problem):
    _, out = run_problem("p5_messaging_activity", [])
    assert line_with(out, "56")
    assert line_with(out, "189.0")
