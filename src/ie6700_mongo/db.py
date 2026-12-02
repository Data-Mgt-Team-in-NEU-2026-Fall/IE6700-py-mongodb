"""MongoDB connection, server version gate and collection counts."""

from __future__ import annotations

import re

from pymongo import MongoClient
from pymongo.database import Database

from .config import Settings
from .model import COLLECTIONS

MIN_SERVER_MAJOR = 6
SERVER_TIMEOUT_MS = 5000

_VERSION_RE = re.compile(r"^\s*(\d+)\.(\d+)")


class UnsupportedServerError(Exception):
    """The server is older than MongoDB 6.0, or its version cannot be read."""


def check_server_version(version: str) -> None:
    """Raise :class:`UnsupportedServerError` unless ``version`` is MongoDB 6.0 or newer."""
    match = _VERSION_RE.match(version or "")
    if match is None:
        raise UnsupportedServerError(
            f"Cannot read the server version ({version!r}). This project needs MongoDB "
            f"{MIN_SERVER_MAJOR}.0 or newer; the Docker sandbox runs MongoDB 8.0."
        )
    if int(match.group(1)) < MIN_SERVER_MAJOR:
        raise UnsupportedServerError(
            f"The server is MongoDB {version}. This project needs MongoDB "
            f"{MIN_SERVER_MAJOR}.0 or newer. Run the supported version with the Docker "
            "sandbox (MongoDB 8.0): docker compose up -d --wait."
        )


def connect(settings: Settings) -> MongoClient:
    """Open a client. Nothing is sent to the server until the first command."""
    return MongoClient(
        settings.uri,
        serverSelectionTimeoutMS=SERVER_TIMEOUT_MS,
        connectTimeoutMS=SERVER_TIMEOUT_MS,
        appname="ie6700-mongo",
    )


def server_version(client: MongoClient) -> str:
    return str(client.admin.command("buildInfo")["version"])


def course_database(client: MongoClient, settings: Settings) -> Database:
    return client[settings.database]


def collection_counts(database: Database) -> list[tuple[str, int]]:
    """Exact document count of each of the 14 course collections, in model order.

    Counting does not create a collection, so a missing one counts as 0.
    """
    return [(name, int(database[name].count_documents({}))) for name in COLLECTIONS]


def is_empty(counts: list[tuple[str, int]]) -> bool:
    return all(count == 0 for _, count in counts)
