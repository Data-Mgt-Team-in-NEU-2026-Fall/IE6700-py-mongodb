"""Loader without a server: the refusal logic."""

import pytest

from ie6700_mongo import loader
from ie6700_mongo.model import COLLECTIONS
from ie6700_mongo.paths import REPO_ROOT


class _FakeCollection:
    def __init__(self, documents):
        self.documents = documents
        self.inserted = False

    def count_documents(self, _filter):
        return self.documents

    def insert_many(self, _documents):
        self.inserted = True


class _FakeDatabase:
    """Just enough of a Database to see whether load() touches anything."""

    name = "fake"

    def __init__(self, counts):
        self.collections = {name: _FakeCollection(counts.get(name, 0)) for name in COLLECTIONS}

    def __getitem__(self, name):
        return self.collections[name]


def test_load_refuses_a_non_empty_database_before_changing_anything():
    database = _FakeDatabase({"users": 9})
    with pytest.raises(loader.NotEmptyDatabaseError) as info:
        loader.load(database, REPO_ROOT / "mongo" / "seed")
    assert "mongo/reset.sh --load" in str(info.value)
    assert not any(c.inserted for c in database.collections.values())


def test_load_inserts_every_seed_file_into_an_empty_database():
    database = _FakeDatabase({})
    inserted = loader.load(database, REPO_ROOT / "mongo" / "seed")
    assert inserted == {"users": 9, "items": 10, "purchase_requests": 10, "orders": 7, "reviews": 7}


def test_existing_documents_lists_only_populated_collections():
    database = _FakeDatabase({"orders": 7, "reviews": 3})
    assert loader.existing_documents(database) == {"orders": 7, "reviews": 3}
