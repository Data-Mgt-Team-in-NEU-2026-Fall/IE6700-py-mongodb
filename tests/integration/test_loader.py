"""Loader against a live MongoDB: collections, counts, validators, uniqueness, refusal."""

from __future__ import annotations

import uuid
from decimal import Decimal

import pytest
from pymongo.errors import DuplicateKeyError, WriteError

from ie6700_mongo import db, loader
from ie6700_mongo.cli import main
from ie6700_mongo.model import COLLECTIONS
from ie6700_mongo.paths import seed_dir

pytestmark = pytest.mark.usefixtures("loaded_settings")


def test_database_holds_exactly_the_fourteen_collections(database):
    assert set(database.list_collection_names()) == set(COLLECTIONS)


def test_collection_counts_match_the_seed(database, expected):
    assert dict(db.collection_counts(database)) == expected["collections"]


def test_embedded_arrays_hold_the_mysql_link_rows(database, expected):
    roles = sum(len(u["roles"]) for u in database.users.find({}, {"roles": 1}))
    photos = sum(len(i["photos"]) for i in database.items.find({}, {"photos": 1}))
    tags = sum(len(i["tags"]) for i in database.items.find({}, {"tags": 1}))
    participants = sum(len(c["participants"]) for c in database.conversations.find({}, {"participants": 1}))
    assert {
        "users.roles": roles,
        "items.photos": photos,
        "items.tags": tags,
        "conversations.participants": participants,
    } == expected["embedded"]


def test_duplicate_identifier_is_rejected_and_nothing_is_added(database):
    with pytest.raises(DuplicateKeyError):
        database.users.insert_one(
            {"_id": 1, "email": f"dup-{uuid.uuid4().hex}@example.edu", "campusId": 1,
             "primaryRoleId": 1, "accountStatus": "ACTIVE", "roles": [1]}
        )
    assert database.users.count_documents({}) == 30


def test_validator_rejects_an_unknown_account_status(database):
    with pytest.raises(WriteError):
        database.users.insert_one(
            {"_id": 999, "email": f"bad-{uuid.uuid4().hex}@example.edu", "campusId": 1,
             "primaryRoleId": 1, "accountStatus": "BANNED", "roles": [1]}
        )


def test_money_round_trips_without_precision_loss(database):
    item = database.items.find_one({"_id": 1})
    assert item["askingPrice"].to_decimal() == Decimal("420.00")
    assert str(item["askingPrice"].to_decimal()) == "420.00"


def test_second_load_is_refused_and_changes_nothing(database, loaded_settings, capsys):
    before = dict(db.collection_counts(database))
    with pytest.raises(loader.NotEmptyDatabaseError) as info:
        loader.load(database, seed_dir())
    assert "mongo/reset.sh --load" in str(info.value)
    assert dict(db.collection_counts(database)) == before

    assert main(["load"]) == 1
    assert "mongo/reset.sh --load" in capsys.readouterr().err
    assert dict(db.collection_counts(database)) == before
