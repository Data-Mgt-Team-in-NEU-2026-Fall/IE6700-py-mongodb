"""Loader and checks without a server: validators, indexes, check list, refusal logic."""

from __future__ import annotations

import json

import pytest

from ie6700_mongo import checks, loader
from ie6700_mongo.model import COLLECTIONS
from ie6700_mongo.paths import REPO_ROOT


class _FakeCollection:
    def __init__(self, documents):
        self.documents = documents
        self.dropped = False

    def count_documents(self, _filter):
        return self.documents


class _FakeDatabase:
    """Just enough of a Database to see whether load() touches anything."""

    name = "fake"

    def __init__(self, counts):
        self.collections = {name: _FakeCollection(counts.get(name, 0)) for name in COLLECTIONS}
        self.created = []

    def __getitem__(self, name):
        return self.collections[name]

    def list_collection_names(self):
        return []

    def create_collection(self, name, **_kwargs):
        self.created.append(name)


def test_validators_and_indexes_cover_the_fourteen_collections():
    assert set(loader.VALIDATORS) == set(COLLECTIONS)
    assert set(loader.INDEXES) <= set(COLLECTIONS)


def test_each_validator_requires_the_id_fields_of_its_collection():
    schema = loader.VALIDATORS["orders"]["$jsonSchema"]
    assert {"status", "itemId", "buyerId", "sellerId"} <= set(schema["required"])


def test_load_refuses_a_non_empty_database_before_changing_anything():
    database = _FakeDatabase({"users": 30})
    with pytest.raises(loader.NotEmptyDatabaseError) as info:
        loader.load(database, REPO_ROOT / "mongo" / "seed")
    assert "mongo/reset.sh --load" in str(info.value)
    assert database.created == []


def test_existing_documents_lists_only_populated_collections():
    database = _FakeDatabase({"orders": 29, "messages": 326})
    assert loader.existing_documents(database) == {"orders": 29, "messages": 326}


def test_check_names_match_the_expected_list():
    expected = json.loads((REPO_ROOT / "tests" / "expected" / "health_checks.json").read_text())["checks"]
    assert list(checks.check_names()) == expected
    assert len(checks.CHECKS) == 14


def test_every_check_starts_from_a_known_collection():
    for name, start, pipeline in checks.CHECKS:
        assert start in COLLECTIONS, name
        assert pipeline[-1] == {"$count": "violations"}, name


def test_check_result_formatting():
    passed = checks.CheckResult("buyer is also the seller", 0)
    failed = checks.CheckResult("buyer is also the seller", 1)
    assert passed.passed and not failed.passed
    assert checks.failing([passed, failed]) == [failed]
