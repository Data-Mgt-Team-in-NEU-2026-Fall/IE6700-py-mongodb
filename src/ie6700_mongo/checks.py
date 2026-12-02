"""The 14 data-health checks, translated from the MySQL variant to aggregations.

Each check is one read-only aggregation that counts the documents breaking a
rule. A check passes when its count is 0. The names are the same as in the
MySQL project so the two variants can be compared line by line.

Where the MySQL check joined purchase requests to orders, the document model
keeps ``itemId``, ``buyerId`` and ``sellerId`` on each order, so the checks read
the order itself and look up the item only where its status or seller is needed.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from pymongo.database import Database


@dataclass(frozen=True)
class CheckResult:
    name: str
    violations: int

    @property
    def passed(self) -> bool:
        return self.violations == 0


def _lookup(local: str, collection: str, as_name: str) -> dict[str, Any]:
    return {"$lookup": {"from": collection, "localField": local, "foreignField": "_id", "as": as_name}}


def _unwind(path: str) -> dict[str, Any]:
    return {"$unwind": path}


def _match_expr(expression: dict[str, Any]) -> dict[str, Any]:
    return {"$match": {"$expr": expression}}


def _ne(left: str, right: str) -> dict[str, Any]:
    return {"$ne": [left, right]}


_COUNT = {"$count": "violations"}

# Reusable stages: an order with its item, and a review with its order (and the order's item).
ORDER_ITEM = [_lookup("itemId", "items", "item"), _unwind("$item")]
REVIEW_ORDER = [_lookup("orderId", "orders", "order"), _unwind("$order")]
REVIEW_ORDER_ITEM = [*REVIEW_ORDER, _lookup("order.itemId", "items", "item"), _unwind("$item")]


# (check name, collection the aggregation starts from, pipeline).
CHECKS: tuple[tuple[str, str, list[dict[str, Any]]], ...] = (
    (
        "order status does not match item status",
        "orders",
        [
            *ORDER_ITEM,
            _match_expr(
                {
                    "$or": [
                        {"$and": [{"$eq": ["$status", "COMPLETED"]}, _ne("$item.status", "SOLD")]},
                        {"$and": [{"$eq": ["$status", "PENDING"]}, _ne("$item.status", "RESERVED")]},
                        {"$and": [{"$eq": ["$status", "CANCELLED"]}, _ne("$item.status", "AVAILABLE")]},
                    ]
                }
            ),
            _COUNT,
        ],
    ),
    (
        "buyer is also the seller",
        "orders",
        [*ORDER_ITEM, _match_expr({"$eq": ["$buyerId", "$item.sellerId"]}), _COUNT],
    ),
    (
        "item with more than one active order",
        "orders",
        [
            {"$match": {"status": {"$ne": "CANCELLED"}}},
            {"$group": {"_id": "$itemId", "orders": {"$sum": 1}}},
            {"$match": {"orders": {"$gt": 1}}},
            _COUNT,
        ],
    ),
    (
        "pending request on an item that is not available",
        "purchase_requests",
        [
            {"$match": {"status": "PENDING"}},
            _lookup("itemId", "items", "item"),
            _unwind("$item"),
            {"$match": {"item.status": {"$in": ["SOLD", "REMOVED"]}}},
            _COUNT,
        ],
    ),
    (
        "review on an order that is not completed",
        "reviews",
        [*REVIEW_ORDER, _match_expr(_ne("$order.status", "COMPLETED")), _COUNT],
    ),
    (
        "buyer review not written by the seller about the buyer",
        "reviews",
        [
            {"$match": {"kind": "BUYER"}},
            *REVIEW_ORDER_ITEM,
            _match_expr({"$or": [_ne("$authorId", "$item.sellerId"), _ne("$recipientId", "$order.buyerId")]}),
            _COUNT,
        ],
    ),
    (
        "seller review not written by the buyer about the seller",
        "reviews",
        [
            {"$match": {"kind": "SELLER"}},
            *REVIEW_ORDER_ITEM,
            _match_expr({"$or": [_ne("$authorId", "$order.buyerId"), _ne("$recipientId", "$item.sellerId")]}),
            _COUNT,
        ],
    ),
    (
        "review that is neither buyer nor seller review",
        "reviews",
        [{"$match": {"kind": {"$nin": ["BUYER", "SELLER"]}}}, _COUNT],
    ),
    (
        "report that is neither item nor order report",
        "reports",
        [
            {
                "$match": {
                    "$nor": [
                        {"kind": "ITEM", "itemId": {"$exists": True}},
                        {"kind": "ORDER", "orderId": {"$exists": True}},
                    ]
                }
            },
            _COUNT,
        ],
    ),
    (
        "handled report without handler or note, or open report with note",
        "reports",
        [
            {
                "$match": {
                    "$or": [
                        {
                            "status": {"$in": ["RESOLVED", "DISMISSED"]},
                            "$or": [
                                {"handledById": None},
                                {"handledAt": None},
                                {"resolutionNote": None},
                            ],
                        },
                        {
                            "status": "RECEIVED",
                            "$or": [
                                {"handledById": {"$ne": None}},
                                {"handledAt": {"$ne": None}},
                                {"resolutionNote": {"$ne": None}},
                            ],
                        },
                    ]
                }
            },
            _COUNT,
        ],
    ),
    (
        "message written by a non-participant",
        "messages",
        [
            _lookup("conversationId", "conversations", "conversation"),
            _unwind("$conversation"),
            _match_expr({"$not": [{"$in": ["$authorId", "$conversation.participants.userId"]}]}),
            _COUNT,
        ],
    ),
    (
        "conversation without the item seller as participant",
        "conversations",
        [
            _lookup("itemId", "items", "item"),
            _unwind("$item"),
            _match_expr({"$not": [{"$in": ["$item.sellerId", "$participants.userId"]}]}),
            _COUNT,
        ],
    ),
    (
        "order pickup point is not owned by the order seller",
        "orders",
        [
            *ORDER_ITEM,
            _lookup("pickupPointId", "pickup_points", "pickupPoint"),
            _unwind("$pickupPoint"),
            _match_expr(_ne("$pickupPoint.ownerId", "$item.sellerId")),
            _COUNT,
        ],
    ),
    (
        "user e-mail domain differs from the campus domain",
        "users",
        [
            _lookup("campusId", "campuses", "campus"),
            _unwind("$campus"),
            {"$addFields": {"emailDomain": {"$arrayElemAt": [{"$split": ["$email", "@"]}, -1]}}},
            _match_expr(_ne("$emailDomain", "$campus.emailDomain")),
            _COUNT,
        ],
    ),
)


def check_names() -> tuple[str, ...]:
    return tuple(name for name, _, _ in CHECKS)


def run_checks(database: Database) -> list[CheckResult]:
    """Run every check and return the results in their fixed order. Nothing is written."""
    results: list[CheckResult] = []
    for name, start, pipeline in CHECKS:
        rows = list(database[start].aggregate(pipeline))
        violations = int(rows[0]["violations"]) if rows else 0
        results.append(CheckResult(name=name, violations=violations))
    return results


def failing(results: Sequence[CheckResult]) -> list[CheckResult]:
    return [result for result in results if not result.passed]
