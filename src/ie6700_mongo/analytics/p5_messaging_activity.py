"""P5 - Conversation and message activity. UNSOLVED: this module is a stub.

The brief is docs/problems/P5-messaging-activity.md. Read section 2 (data needed) and section 3
(Python analysis) before you start, and keep to the rules in docs/problems/GUIDE.md.

What is already here: the command-line arguments and their validation (exit
status 2 on bad input), the exit statuses, and the call sequence
main -> run -> fetch -> analyse -> report. What you still have to write: every
TODO below. Until you do, running this module prints one error line and exits
with status 3.

The fixed interface that the tests use: main(argv) returns the exit status and
prints the report to standard output; fetch(database, args) returns the rows.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from typing import Any

from pymongo.database import Database

from .common import (
    EXIT_OK,
    EXIT_USAGE,
    InvalidInput,
    NotImplementedProblem,
    positive_int,
    run_with_connection,
)

PROBLEM_ID = "P5"
BRIEF = "docs/problems/P5-messaging-activity.md"

# TODO: write the aggregation pipeline for one row per conversation (brief section 2). Filter values must be passed as
# bound values (never built into the pipeline text), and the result must end in a
# deterministic order with a tie-breaker. Replace the empty list with your pipeline.
PIPELINE: list[dict[str, Any]] = []


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="p5_messaging_activity", description="P5: Conversation and message activity.")
    parser.add_argument("--item", type=positive_int, help="one item's id; all conversations when omitted")
    return parser


def validate(args: argparse.Namespace) -> None:
    """Reject input the query cannot honour. Runs before any connection is opened."""
    return None


def fetch(database: Database, args: argparse.Namespace) -> list[dict[str, Any]]:
    """TODO: run PIPELINE on the collections the brief names and return the rows as a list of dicts."""
    raise NotImplementedProblem(PROBLEM_ID, BRIEF)


def analyse(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """TODO: compute the metrics of brief section 3 from the rows (use Decimal for money)."""
    raise NotImplementedProblem(PROBLEM_ID, BRIEF)


def report(rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    """TODO: print the tables and figures of brief section 3. A zero denominator prints '-'."""
    raise NotImplementedProblem(PROBLEM_ID, BRIEF)


def run(database: Database, args: argparse.Namespace) -> int:
    rows = fetch(database, args)
    summary = analyse(rows)
    report(rows, summary)
    return EXIT_OK


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as exc:  # --help (0) or a bad argument (2): argparse has printed the message
        return int(exc.code or 0)
    try:
        validate(args)
    except InvalidInput as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    return run_with_connection(lambda database: run(database, args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
