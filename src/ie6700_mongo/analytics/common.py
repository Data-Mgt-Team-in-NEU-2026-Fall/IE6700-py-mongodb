"""Helpers shared by the analytics modules: connection handling, output and exit statuses.

Exit statuses for the problem modules:
    0  success
    1  a database or server failure (the password is never printed)
    2  a bad argument or configuration
    3  the problem is not implemented yet (the stub modules exit with this)
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Callable, Sequence
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any

from pymongo.database import Database
from pymongo.errors import PyMongoError
from tabulate import tabulate

from .. import db
from ..config import ConfigError, load_settings

EXIT_OK = 0
EXIT_FAILURE = 1
EXIT_USAGE = 2
EXIT_NOT_IMPLEMENTED = 3

_CENT = Decimal("0.01")
_TENTH = Decimal("0.1")
_MONTH_RE = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")


class InvalidInput(ValueError):
    """A user argument that the problem cannot honour (for example a minimum price above the maximum)."""


class NotImplementedProblem(Exception):
    """The problem has no solution in this repository yet. The stub modules raise this."""

    def __init__(self, problem_id: str, brief: str) -> None:
        super().__init__(f"{problem_id} is not implemented yet. Start from {brief}.")


def money(value: Decimal | None) -> str:
    """Format a price with two decimals, or ``-`` when there is no value."""
    if value is None:
        return "-"
    return str(Decimal(value).quantize(_CENT, rounding=ROUND_HALF_UP))


def percent(part: int, whole: int) -> str:
    """Format ``part / whole`` as a percentage with one decimal, or ``-`` when ``whole`` is 0."""
    if whole == 0:
        return "-"
    share = (Decimal(part) * 100 / Decimal(whole)).quantize(_TENTH, rounding=ROUND_HALF_UP)
    return f"{share}%"


def average(total: Decimal | int, count: int, places: int = 2) -> str:
    """Format ``total / count`` with ``places`` decimals, or ``-`` when ``count`` is 0."""
    if count == 0:
        return "-"
    value = Decimal(total) / Decimal(count)
    return str(value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def print_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> None:
    # disable_numparse keeps pre-formatted values such as "0.00" exactly as written.
    print(tabulate(rows, headers=list(headers), tablefmt="simple", disable_numparse=True))
    print()


def positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"expected a whole number, got {text!r}") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"expected a number of at least 1, got {value}")
    return value


def month(text: str) -> str:
    """Accept ``YYYY-MM`` only (argparse reports anything else as a usage error, exit 2)."""
    if not _MONTH_RE.match(text):
        raise argparse.ArgumentTypeError(f"expected a month as YYYY-MM, got {text!r}")
    return text


def price(text: str) -> Decimal:
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"expected a price such as 25.00, got {text!r}") from None
    if value < 0:
        raise argparse.ArgumentTypeError(f"a price cannot be negative: {text}")
    return value


def run_with_connection(action: Callable[[Database], int]) -> int:
    """Open the course database, run ``action`` and turn failures into exit statuses.

    The password is never printed: every message uses the redacted ``safe_uri``.
    """
    try:
        settings = load_settings()
    except ConfigError as exc:
        return _fail(str(exc), EXIT_USAGE)
    client = db.connect(settings)
    try:
        db.check_server_version(db.server_version(client))
        return action(db.course_database(client, settings))
    except InvalidInput as exc:
        return _fail(str(exc), EXIT_USAGE)
    except NotImplementedProblem as exc:
        return _fail(str(exc), EXIT_NOT_IMPLEMENTED)
    except db.UnsupportedServerError as exc:
        return _fail(str(exc), EXIT_FAILURE)
    except PyMongoError as exc:
        return _fail(f"MongoDB error at {settings.safe_uri}: {_first_line(exc)}", EXIT_FAILURE)
    finally:
        client.close()


def _first_line(exc: Exception) -> str:
    text = str(exc).strip()
    return text.splitlines()[0] if text else exc.__class__.__name__


def _fail(message: str, status: int) -> int:
    first = message.strip().splitlines()[0] if message.strip() else "failed"
    print(f"error: {first}", file=sys.stderr)
    return status
