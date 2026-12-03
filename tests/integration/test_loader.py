"""Loader against a live MongoDB: collections, counts, refusal."""

from decimal import Decimal

import pytest

from ie6700_mongo import db, loader
from ie6700_mongo.cli import main
from ie6700_mongo.model import COLLECTIONS
from ie6700_mongo.paths import seed_dir

pytestmark = pytest.mark.usefixtures("loaded_settings")


def test_database_holds_exactly_the_five_collections(database):
    assert set(database.list_collection_names()) == set(COLLECTIONS)


def test_collection_counts_match_the_seed(database, expected):
    assert dict(db.collection_counts(database)) == expected["collections"]


def test_money_round_trips_without_precision_loss(database):
    item = database.items.find_one({"_id": 4})
    assert item["askingPrice"].to_decimal() == Decimal("15.00")


def test_second_load_is_refused_and_changes_nothing(database, loaded_settings, capsys):
    before = dict(db.collection_counts(database))
    with pytest.raises(loader.NotEmptyDatabaseError) as info:
        loader.load(database, seed_dir())
    assert "mongo/reset.sh --load" in str(info.value)
    assert dict(db.collection_counts(database)) == before

    assert main(["load"]) == 1
    assert "mongo/reset.sh --load" in capsys.readouterr().err
    assert dict(db.collection_counts(database)) == before
