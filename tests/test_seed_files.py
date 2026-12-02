"""The committed seed files: counts, embedded totals, money precision and the converter.

No database is needed. When the sibling IE6700-py checkout is present, the counts
are also compared with its MySQL row counts, and the converter is re-run to prove
its output is byte-identical to the committed files.
"""

from __future__ import annotations

import importlib.util
import json
import pytest
from bson.decimal128 import Decimal128

from ie6700_mongo.loader import read_seed_file
from ie6700_mongo.model import COLLECTIONS
from ie6700_mongo.paths import REPO_ROOT, seed_file_name

SEED = REPO_ROOT / "mongo" / "seed"
MYSQL_COUNTS = REPO_ROOT.parent / "IE6700-py" / "tests" / "expected" / "row_counts.json"
CONVERTER = REPO_ROOT / "tools" / "convert_mysql_seed.py"


def test_fourteen_seed_files_are_present():
    assert sorted(path.name for path in SEED.glob("*.json")) == sorted(seed_file_name(c) for c in COLLECTIONS)


def test_each_file_holds_the_expected_number_of_documents(expected):
    for name in COLLECTIONS:
        assert len(read_seed_file(SEED, name)) == expected["collections"][name], name


def test_embedded_totals_match_the_mysql_link_tables(expected):
    users = read_seed_file(SEED, "users")
    items = read_seed_file(SEED, "items")
    conversations = read_seed_file(SEED, "conversations")
    totals = {
        "users.roles": sum(len(u["roles"]) for u in users),
        "items.photos": sum(len(i["photos"]) for i in items),
        "items.tags": sum(len(i["tags"]) for i in items),
        "conversations.participants": sum(len(c["participants"]) for c in conversations),
    }
    assert totals == expected["embedded"]


def test_money_is_stored_as_decimal128_with_two_decimals():
    item = next(i for i in read_seed_file(SEED, "items") if i["_id"] == 1)
    price = item["askingPrice"]
    assert isinstance(price, Decimal128)
    assert str(price.to_decimal()) == "420.00"


def test_ids_are_unique_within_each_collection():
    for name in COLLECTIONS:
        if name == "saved_items":
            ids = [(doc["userId"], doc["itemId"]) for doc in read_seed_file(SEED, name)]
        else:
            ids = [doc["_id"] for doc in read_seed_file(SEED, name)]
        assert len(ids) == len(set(ids)), name


@pytest.mark.skipif(not MYSQL_COUNTS.is_file(), reason="sibling IE6700-py checkout not present")
def test_counts_equal_the_mysql_seed_counts():
    mysql = json.loads(MYSQL_COUNTS.read_text(encoding="utf-8"))["tables"]
    mapping = {
        "campuses": "Campus", "roles": "Role", "users": "User", "categories": "ItemCategory",
        "items": "SecondhandItem", "saved_items": "SavedItem", "addresses": "Address",
        "pickup_points": "PickupPoint", "purchase_requests": "PurchaseRequest", "orders": "TransactionOrder",
        "conversations": "Conversation", "messages": "Message", "reviews": "TransactionReview",
        "reports": "Report",
    }
    for collection, table in mapping.items():
        assert len(read_seed_file(SEED, collection)) == mysql[table], (collection, table)


@pytest.mark.skipif(not MYSQL_COUNTS.is_file(), reason="sibling IE6700-py checkout not present")
def test_converter_output_is_byte_identical(tmp_path):
    spec = importlib.util.spec_from_file_location("convert_mysql_seed", CONVERTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.convert(REPO_ROOT.parent / "IE6700-py" / "mysql", tmp_path)
    for name in COLLECTIONS:
        assert (tmp_path / seed_file_name(name)).read_bytes() == (SEED / seed_file_name(name)).read_bytes(), name
