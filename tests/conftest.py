"""Shared fixtures.

Integration tests need a MongoDB 6.0+ server named by MONGODB_URI (in the
environment or in a .env file). Without one they are skipped, not failed.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from pymongo.database import Database

from ie6700_mongo import db
from ie6700_mongo.config import ConfigError, Settings, load_settings
from ie6700_mongo.loader import load
from ie6700_mongo.paths import seed_dir

EXPECTED_DIR = Path(__file__).resolve().parent / "expected"


@pytest.fixture(scope="session")
def expected() -> dict:
    """The committed counts: ``collections``, ``embedded`` and the database name."""
    return json.loads((EXPECTED_DIR / "row_counts.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def db_settings() -> Settings:
    try:
        return load_settings()
    except ConfigError as exc:
        pytest.skip(f"no database configured: {exc}")


@pytest.fixture(scope="session")
def loaded_settings(db_settings: Settings, expected: dict) -> Settings:
    """Make sure the course database is loaded once for the session.

    An empty database is loaded from the seed. A database that already has the
    expected counts is used as it is. Any other state fails the run.
    """
    client = db.connect(db_settings)
    try:
        db.check_server_version(db.server_version(client))
        database = db.course_database(client, db_settings)
        if db.is_empty(db.collection_counts(database)):
            load(database, seed_dir())
        counts = dict(db.collection_counts(database))
    finally:
        client.close()
    if counts != expected["collections"]:
        pytest.fail(
            f"{db_settings.database} does not hold the expected seed counts: {counts}. "
            "Reset the sandbox with mongo/reset.sh --load and run the tests again."
        )
    return db_settings


@pytest.fixture
def database(loaded_settings: Settings) -> Iterator[Database]:
    client = db.connect(loaded_settings)
    try:
        yield db.course_database(client, loaded_settings)
    finally:
        client.close()
