"""E0 - Items per campus: the worked example (solved).

The brief is docs/problems/EXAMPLE.md. It shows the module pattern that the six
problems follow: one pipeline constant, one fetch function, pure analysis
functions, and main() with the exit statuses from common.py.

Run it with: python -m ie6700_mongo.analytics.example_campus_items
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from typing import Any

from pymongo.database import Database

from .common import EXIT_OK, print_table, run_with_connection

# One row per campus: the number of items whose seller is on that campus.
PIPELINE: list[dict[str, Any]] = [
    {"$lookup": {"from": "users", "localField": "sellerId", "foreignField": "_id", "as": "seller"}},
    {"$unwind": "$seller"},
    {"$group": {"_id": "$seller.campusId", "items": {"$sum": 1}}},
    {"$lookup": {"from": "campuses", "localField": "_id", "foreignField": "_id", "as": "campus"}},
    {"$unwind": "$campus"},
    {"$project": {"_id": 0, "campus": "$campus.campusName", "items": 1}},
    {"$sort": {"items": -1, "campus": 1}},
]


def fetch_items_per_campus(database: Database) -> list[dict[str, Any]]:
    """Run the pipeline. It only reads, so the collections are unchanged afterwards."""
    return list(database.items.aggregate(PIPELINE))


def total_items(rows: Sequence[dict[str, Any]]) -> int:
    return sum(int(row["items"]) for row in rows)


def report(rows: Sequence[dict[str, Any]]) -> None:
    print_table(("campus", "items"), [(row["campus"], row["items"]) for row in rows])
    print(f"Total items: {total_items(rows)}")


def main(argv: Sequence[str] | None = None) -> int:
    if argv:
        print("error: this example takes no arguments", file=sys.stderr)
        return 2
    return run_with_connection(lambda database: _run(database))


def _run(database: Database) -> int:
    report(fetch_items_per_campus(database))
    return EXIT_OK


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
