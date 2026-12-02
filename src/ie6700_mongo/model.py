"""The shape of the course database: its name, its 14 collections and the enums of the model.

Everything else that needs the collection names imports them from here, so the
loader, the checks, the CLI and the tests cannot disagree.
"""

from __future__ import annotations

DEFAULT_DATABASE = "seattle_marketplace"

COLLECTIONS: tuple[str, ...] = (
    "campuses",
    "roles",
    "users",
    "categories",
    "items",
    "saved_items",
    "addresses",
    "pickup_points",
    "purchase_requests",
    "orders",
    "conversations",
    "messages",
    "reviews",
    "reports",
)

ACCOUNT_STATUSES = ("ACTIVE", "SUSPENDED")
ITEM_STATUSES = ("AVAILABLE", "RESERVED", "SOLD", "REMOVED")
ITEM_CONDITIONS = ("NEW", "LIKE_NEW", "GOOD", "FAIR", "POOR")
REQUEST_STATUSES = ("PENDING", "ACCEPTED", "REJECTED")
ORDER_STATUSES = ("PENDING", "COMPLETED", "CANCELLED")
REVIEW_STATUSES = ("PUBLISHED", "FLAGGED", "REMOVED")
REVIEW_KINDS = ("BUYER", "SELLER")
REPORT_KINDS = ("ITEM", "ORDER")
REPORT_REASONS = (
    "SCAM",
    "SPAM",
    "INAPPROPRIATE_CONTENT",
    "HARASSMENT",
    "WRONG_DESCRIPTION",
    "COUNTERFEIT",
    "OTHER",
)
REPORT_STATUSES = ("RECEIVED", "UNDER_REVIEW", "RESOLVED", "DISMISSED")
