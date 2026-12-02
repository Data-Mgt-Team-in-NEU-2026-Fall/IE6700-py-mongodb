"""Create the 14 collections, their validators and indexes, and insert the seed documents.

``load`` refuses to run when any course collection already holds documents, so
a second run changes nothing. The sandbox is reset with ``mongo/reset.sh --load``.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from bson import json_util
from pymongo import ASCENDING
from pymongo.database import Database

from .model import (
    ACCOUNT_STATUSES,
    COLLECTIONS,
    ITEM_CONDITIONS,
    ITEM_STATUSES,
    ORDER_STATUSES,
    REPORT_KINDS,
    REPORT_REASONS,
    REPORT_STATUSES,
    REQUEST_STATUSES,
    REVIEW_KINDS,
    REVIEW_STATUSES,
)
from .paths import seed_file_name

RESET_HINT = (
    "Reset the sandbox first with mongo/reset.sh --load (or drop the course database), "
    "then run ie6700-mongo load again."
)


class NotEmptyDatabaseError(Exception):
    """The course database already holds documents, so nothing is loaded."""


def _enum(values: tuple[str, ...]) -> dict[str, Any]:
    return {"enum": list(values)}


def _object(required: tuple[str, ...], **properties: dict[str, Any]) -> dict[str, Any]:
    return {
        "$jsonSchema": {
            "bsonType": "object",
            "required": list(required),
            "properties": properties,
        }
    }


# One validator per collection: the required fields and the enumerations of the model.
VALIDATORS: dict[str, dict[str, Any]] = {
    "campuses": _object(("_id", "campusName", "emailDomain")),
    "roles": _object(("_id", "roleName")),
    "users": _object(
        ("_id", "email", "campusId", "primaryRoleId", "accountStatus", "roles"),
        accountStatus=_enum(ACCOUNT_STATUSES),
        email={"bsonType": "string"},
        roles={"bsonType": "array"},
    ),
    "categories": _object(("_id", "categoryName", "activeStatus")),
    "items": _object(
        ("_id", "title", "status", "categoryId", "sellerId", "photos", "tags"),
        status=_enum(ITEM_STATUSES),
        condition={"enum": [*ITEM_CONDITIONS, None]},
        askingPrice={"bsonType": ["decimal", "null"]},
    ),
    "saved_items": _object(("userId", "itemId", "dateSaved")),
    "addresses": _object(("_id", "streetAddress", "city", "state", "zipCode")),
    "pickup_points": _object(("_id", "pickupPointName", "addressId", "activeStatus", "ownerId")),
    "purchase_requests": _object(
        ("_id", "buyerId", "itemId", "status"),
        status=_enum(REQUEST_STATUSES),
    ),
    "orders": _object(
        ("_id", "status", "itemId", "buyerId", "sellerId", "pickupPointId"),
        status=_enum(ORDER_STATUSES),
    ),
    "conversations": _object(("_id", "itemId", "creatorId", "participants")),
    "messages": _object(("_id", "conversationId", "authorId", "sentAt")),
    "reviews": _object(
        ("_id", "kind", "orderId", "authorId", "recipientId", "rating", "reviewStatus"),
        kind=_enum(REVIEW_KINDS),
        reviewStatus=_enum(REVIEW_STATUSES),
        rating={"bsonType": "int", "minimum": 1, "maximum": 5},
    ),
    "reports": _object(
        ("_id", "kind", "reporterId", "reason", "status"),
        kind=_enum(REPORT_KINDS),
        reason=_enum(REPORT_REASONS),
        status=_enum(REPORT_STATUSES),
    ),
}

# Unique and lookup indexes: (fields, unique). The _id index is created by MongoDB itself.
INDEXES: dict[str, list[tuple[list[tuple[str, int]], bool]]] = {
    "roles": [([("roleName", ASCENDING)], True)],
    "users": [([("email", ASCENDING)], True), ([("campusId", ASCENDING)], False)],
    "items": [
        ([("sellerId", ASCENDING)], False),
        ([("categoryId", ASCENDING)], False),
        ([("status", ASCENDING)], False),
    ],
    "saved_items": [([("userId", ASCENDING), ("itemId", ASCENDING)], True)],
    "pickup_points": [([("ownerId", ASCENDING)], False)],
    "purchase_requests": [([("itemId", ASCENDING)], False), ([("buyerId", ASCENDING)], False)],
    "orders": [
        ([("itemId", ASCENDING)], False),
        ([("buyerId", ASCENDING)], False),
        ([("sellerId", ASCENDING)], False),
        ([("pickupPointId", ASCENDING)], False),
    ],
    "conversations": [([("itemId", ASCENDING)], False)],
    "messages": [([("conversationId", ASCENDING), ("sentAt", ASCENDING)], False)],
    "reviews": [([("orderId", ASCENDING), ("kind", ASCENDING)], True)],
    "reports": [
        ([("reporterId", ASCENDING)], False),
        ([("itemId", ASCENDING)], False),
        ([("orderId", ASCENDING)], False),
    ],
}


def read_seed_file(folder: Path, collection: str) -> list[dict[str, Any]]:
    """Read one collection's seed file. Extended JSON ($date, $numberDecimal) is decoded."""
    text = (folder / seed_file_name(collection)).read_text(encoding="utf-8")
    documents = json_util.loads(text)
    if not isinstance(documents, list):
        raise ValueError(f"{seed_file_name(collection)} must hold a JSON array")
    return documents


def existing_documents(database: Database) -> dict[str, int]:
    """Document count of each course collection that already holds documents."""
    found: dict[str, int] = {}
    for name in COLLECTIONS:
        count = database[name].count_documents({})
        if count:
            found[name] = int(count)
    return found


def load(
    database: Database,
    folder: Path,
    progress: Callable[[str], None] | None = None,
) -> dict[str, int]:
    """Create the collections and insert the seed. Returns the inserted count per collection.

    Raises :class:`NotEmptyDatabaseError` before changing anything when the
    database already holds documents.
    """
    say = progress or (lambda _message: None)
    found = existing_documents(database)
    if found:
        listing = ", ".join(f"{name} {count}" for name, count in found.items())
        raise NotEmptyDatabaseError(
            f"The course database {database.name} already holds documents ({listing}). {RESET_HINT}"
        )

    present = set(database.list_collection_names())
    inserted: dict[str, int] = {}
    for name in COLLECTIONS:
        documents = read_seed_file(folder, name)
        if name in present:
            database[name].drop()  # an empty leftover; recreated below with its validator
        database.create_collection(name, validator=VALIDATORS[name])
        for fields, unique in INDEXES.get(name, []):
            database[name].create_index(fields, unique=unique)
        if documents:
            database[name].insert_many(documents, ordered=True)
        inserted[name] = len(documents)
        say(f"{name}: {len(documents)} documents")
    return inserted
