"""The committed seed files: counts, references between collections and money precision.

No database is needed.
"""

from bson.decimal128 import Decimal128

from ie6700_mongo.loader import read_seed_file
from ie6700_mongo.model import COLLECTIONS
from ie6700_mongo.paths import REPO_ROOT, seed_file_name

SEED = REPO_ROOT / "mongo" / "seed"


def ids(collection):
    return {doc["_id"] for doc in read_seed_file(SEED, collection)}


def test_five_seed_files_are_present():
    assert sorted(path.name for path in SEED.glob("*.json")) == sorted(seed_file_name(c) for c in COLLECTIONS)


def test_each_file_holds_the_expected_number_of_documents(expected):
    for name in COLLECTIONS:
        assert len(read_seed_file(SEED, name)) == expected["collections"][name], name


def test_each_collection_has_between_5_and_10_documents():
    for name in COLLECTIONS:
        assert 5 <= len(read_seed_file(SEED, name)) <= 10, name


def test_ids_are_unique_within_each_collection():
    for name in COLLECTIONS:
        values = [doc["_id"] for doc in read_seed_file(SEED, name)]
        assert len(values) == len(set(values)), name


def test_every_reference_points_to_an_existing_document():
    users, items, orders = ids("users"), ids("items"), ids("orders")
    for item in read_seed_file(SEED, "items"):
        assert item["sellerId"] in users
    for request in read_seed_file(SEED, "purchase_requests"):
        assert request["buyerId"] in users and request["itemId"] in items
    for order in read_seed_file(SEED, "orders"):
        assert {order["buyerId"], order["sellerId"]} <= users and order["itemId"] in items
    for review in read_seed_file(SEED, "reviews"):
        assert {review["authorId"], review["recipientId"]} <= users and review["orderId"] in orders


def test_money_is_stored_as_decimal128_with_two_decimals():
    item = next(i for i in read_seed_file(SEED, "items") if i["_id"] == 4)
    price = item["askingPrice"]
    assert isinstance(price, Decimal128)
    assert str(price.to_decimal()) == "15.00"
