"""The course database: its name and its 5 collections.

Everything else that needs the collection names imports them from here, so the
loader, the CLI and the tests cannot disagree.
"""

DEFAULT_DATABASE = "seattle_marketplace"

COLLECTIONS = ("users", "items", "purchase_requests", "orders", "reviews")
