"""The 14 health checks against a live MongoDB, with targeted corruptions that are always undone."""

from __future__ import annotations

import uuid

import pytest

from ie6700_mongo import checks, db

pytestmark = pytest.mark.usefixtures("loaded_settings")


def _by_name(results):
    return {result.name: result for result in results}


def test_all_fourteen_checks_pass_on_the_seed(database):
    results = checks.run_checks(database)
    assert len(results) == 14
    assert [r.name for r in results] == list(checks.check_names())
    assert all(r.passed for r in results), [r for r in results if not r.passed]


def test_buyer_is_also_the_seller_fails_after_one_corrupted_order(database):
    order = database.orders.find_one({"_id": 1})
    seller = database.items.find_one({"_id": order["itemId"]})["sellerId"]
    before = dict(db.collection_counts(database))
    try:
        database.orders.update_one({"_id": order["_id"]}, {"$set": {"buyerId": seller}})
        result = _by_name(checks.run_checks(database))["buyer is also the seller"]
        assert result.violations == 1
        assert not result.passed
    finally:
        database.orders.update_one({"_id": order["_id"]}, {"$set": {"buyerId": order["buyerId"]}})
    assert dict(db.collection_counts(database)) == before
    assert _by_name(checks.run_checks(database))["buyer is also the seller"].passed


def test_order_status_mismatch_is_detected(database):
    order = database.orders.find_one({"_id": 1})
    item_status = database.items.find_one({"_id": order["itemId"]})["status"]
    try:
        database.items.update_one({"_id": order["itemId"]}, {"$set": {"status": "AVAILABLE"}})
        result = _by_name(checks.run_checks(database))["order status does not match item status"]
        assert result.violations == 1
    finally:
        database.items.update_one({"_id": order["itemId"]}, {"$set": {"status": item_status}})


def test_message_from_a_non_participant_is_detected_and_removed(database):
    conversation = database.conversations.find_one({"_id": 1})
    participants = {p["userId"] for p in conversation["participants"]}
    outsider = next(u["_id"] for u in database.users.find({}, {"_id": 1}) if u["_id"] not in participants)
    message_id = 100000 + uuid.uuid4().int % 100000
    before = dict(db.collection_counts(database))
    try:
        database.messages.insert_one(
            {"_id": message_id, "content": "intrusion", "sentAt": None,
             "conversationId": conversation["_id"], "authorId": outsider}
        )
        result = _by_name(checks.run_checks(database))["message written by a non-participant"]
        assert result.violations == 1
    finally:
        database.messages.delete_one({"_id": message_id})
    assert dict(db.collection_counts(database)) == before


def test_user_with_a_foreign_e_mail_domain_is_detected(database):
    user = database.users.find_one({"_id": 1})
    try:
        database.users.update_one({"_id": 1}, {"$set": {"email": "someone@elsewhere.org"}})
        result = _by_name(checks.run_checks(database))["user e-mail domain differs from the campus domain"]
        assert result.violations == 1
    finally:
        database.users.update_one({"_id": 1}, {"$set": {"email": user["email"]}})
