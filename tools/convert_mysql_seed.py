#!/usr/bin/env python3
"""Convert the MySQL seed of IE6700-py into the MongoDB seed files in mongo/seed/.

The output is committed, so members never run this script. It is kept so the
conversion can be reviewed and repeated::

    python tools/convert_mysql_seed.py [MYSQL_DIR] [--out DIR]

MYSQL_DIR is the ``mysql`` folder of the IE6700-py repository and defaults to
``../IE6700-py/mysql`` next to this repository. The output is byte-identical on
every run (UTF-8, LF line endings, fixed key order).

Mapping (see docs/DocumentModel.md): 23 MySQL tables become 14 collections.
The MySQL integer primary key of each entity becomes ``_id`` (saved_items has no
key of its own, so MongoDB assigns one at load time).
Link tables are embedded (users.roles, items.photos, items.tags,
conversations.participants); the buyer/seller review and item/order report
subtypes are merged into reviews and reports with a ``kind`` field.

Money and coordinates are DECIMAL columns, written as ``$numberDecimal`` with the
column's scale (95.00 stays "95.00"). Dates are ``$date`` at UTC midnight, or the
DATETIME value read as UTC.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections.abc import Iterator
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = REPO_ROOT.parent / "IE6700-py" / "mysql"
DEFAULT_OUT = REPO_ROOT / "mongo" / "seed"

SCHEMA_FILE = "marketplace.sql"
SEED_FILES = (
    "seed/01_identity.sql",
    "seed/02_marketplace.sql",
    "seed/03_messaging_reviews_reports.sql",
)
COLLECTIONS = (
    "campuses",
    "roles",
    "users",
    "categories",
    "items",
    "saved_items",
    "addresses",
    "pickup_points",
    "purchase_requests",
    "orders",
    "conversations",
    "messages",
    "reviews",
    "reports",
)
# Rows that the embedded arrays must add up to (link-table row counts of the MySQL seed).
EMBEDDED_TOTALS = {
    "users.roles": 45,  # UserHasRole
    "items.photos": 80,  # ItemPhoto
    "items.tags": 53,  # ItemTags
    "conversations.participants": 155,  # ConversationParticipant
}
# The MySQL key that becomes _id (saved_items has none: its natural key is userId + itemId).
ID_FIELDS = {
    "campuses": "campusId",
    "roles": "roleId",
    "users": "userId",
    "categories": "categoryId",
    "items": "itemId",
    "addresses": "addressId",
    "pickup_points": "pickupPointId",
    "purchase_requests": "purchaseRequestId",
    "orders": "transactionId",
    "conversations": "conversationId",
    "messages": "messageId",
    "reviews": "reviewId",
    "reports": "reportId",
}
# Rows that each collection must hold (one per MySQL entity table).
COLLECTION_SOURCES = {
    "campuses": "Campus",
    "roles": "Role",
    "users": "User",
    "categories": "ItemCategory",
    "items": "SecondhandItem",
    "saved_items": "SavedItem",
    "addresses": "Address",
    "pickup_points": "PickupPoint",
    "purchase_requests": "PurchaseRequest",
    "orders": "TransactionOrder",
    "conversations": "Conversation",
    "messages": "Message",
    "reviews": "TransactionReview",
    "reports": "Report",
}

_TOKEN_RE = re.compile(
    r"""
      (?P<ws>\s+)
    | (?P<comment>--[^\n]*|\#[^\n]*|/\*.*?\*/)
    | (?P<string>'(?:[^'\\]|\\.|'')*')
    | (?P<ident>`(?:[^`]|``)*`)
    | (?P<number>-?\d+(?:\.\d+)?)
    | (?P<word>[A-Za-z_][A-Za-z0-9_]*)
    | (?P<punct>[(),;])
    """,
    re.VERBOSE | re.DOTALL,
)
_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "0": "\0", "Z": "\x1a"}
_NON_COLUMN_WORDS = {"PRIMARY", "UNIQUE", "CONSTRAINT", "FOREIGN", "CHECK", "KEY", "NOT"}


class SeedError(Exception):
    """The seed or the schema does not have the shape the converter expects."""


# --------------------------------------------------------------------------- parsing


def tokenize(text: str) -> Iterator[tuple[str, str]]:
    pos = 0
    while pos < len(text):
        match = _TOKEN_RE.match(text, pos)
        if match is None:
            raise SeedError(f"unexpected text: {text[pos:pos + 40]!r}")
        pos = match.end()
        kind = match.lastgroup or ""
        if kind in ("ws", "comment"):
            continue
        yield kind, match.group(kind)


def unquote_string(raw: str) -> str:
    body = raw[1:-1]
    out: list[str] = []
    index = 0
    while index < len(body):
        char = body[index]
        if char == "\\" and index + 1 < len(body):
            escaped = body[index + 1]
            out.append(_ESCAPES.get(escaped, escaped))
            index += 2
        elif char == "'" and index + 1 < len(body) and body[index + 1] == "'":
            out.append("'")
            index += 2
        else:
            out.append(char)
            index += 1
    return "".join(out)


def split_statements(tokens: Iterator[tuple[str, str]]) -> Iterator[list[tuple[str, str]]]:
    current: list[tuple[str, str]] = []
    for token in tokens:
        if token == ("punct", ";"):
            if current:
                yield current
            current = []
        else:
            current.append(token)
    if current:
        raise SeedError("the last statement has no terminating ';'")


AUTO = object()  # the DEFAULT keyword: MySQL assigns the next AUTO_INCREMENT value


def parse_value(kind: str, raw: str) -> Any:
    if kind == "string":
        return unquote_string(raw)
    if kind == "number":
        return Decimal(raw) if "." in raw else int(raw)
    if kind == "word" and raw.upper() == "NULL":
        return None
    if kind == "word" and raw.upper() in ("TRUE", "FALSE"):
        return raw.upper() == "TRUE"
    if kind == "word" and raw.upper() == "DEFAULT":
        return AUTO
    raise SeedError(f"unsupported value: {raw!r}")


def parse_insert(statement: list[tuple[str, str]]) -> tuple[str, list[str], list[list[Any]]]:
    """Parse ``INSERT INTO t (c1, c2) VALUES (...), (...)`` into table, columns and rows."""
    words = [value.upper() for kind, value in statement[:2] if kind == "word"]
    if words != ["INSERT", "INTO"]:
        raise SeedError(f"unsupported statement: {statement[0][1]!r}")
    index = 2
    table_kind, table_raw = statement[index]
    if table_kind not in ("ident", "word"):
        raise SeedError("INSERT without a table name")
    table = table_raw.strip("`")
    index += 1
    if statement[index] != ("punct", "("):
        raise SeedError(f"INSERT INTO {table} has no column list")
    index += 1
    columns: list[str] = []
    while statement[index] != ("punct", ")"):
        kind, raw = statement[index]
        if kind == "punct" and raw == ",":
            index += 1
            continue
        if kind not in ("ident", "word"):
            raise SeedError(f"bad column name in {table}: {raw!r}")
        columns.append(raw.strip("`"))
        index += 1
    index += 1
    if statement[index] != ("word", "VALUES") and statement[index][1].upper() != "VALUES":
        raise SeedError(f"INSERT INTO {table} has no VALUES")
    index += 1

    rows: list[list[Any]] = []
    while index < len(statement):
        if statement[index] == ("punct", ","):
            index += 1
            continue
        if statement[index] != ("punct", "("):
            raise SeedError(f"expected a row in {table}, found {statement[index][1]!r}")
        index += 1
        values: list[Any] = []
        while statement[index] != ("punct", ")"):
            kind, raw = statement[index]
            if kind == "punct" and raw == ",":
                index += 1
                continue
            values.append(parse_value(kind, raw))
            index += 1
        index += 1
        if len(values) != len(columns):
            raise SeedError(f"{table}: {len(values)} values for {len(columns)} columns")
        rows.append(values)
    return table, columns, rows


def auto_increment_columns(types: dict[str, dict[str, str]]) -> dict[str, list[str]]:
    """Return the AUTO_INCREMENT columns of each table from the schema."""
    return {
        table: [column for column, type_text in columns.items() if "AUTO_INCREMENT" in type_text.upper()]
        for table, columns in types.items()
    }


def read_seed(folder: Path, auto_columns: dict[str, list[str]]) -> dict[str, list[dict[str, Any]]]:
    """Return every MySQL table of the seed as a list of row dicts, in file order.

    AUTO_INCREMENT values that are left out of the column list, or written as
    DEFAULT, are numbered the way MySQL does it: the next value after the largest
    explicit value seen so far in that column.
    """
    tables: dict[str, list[dict[str, Any]]] = {}
    next_value: dict[tuple[str, str], int] = {}
    for name in SEED_FILES:
        path = folder / name
        if not path.is_file():
            raise SeedError(f"missing seed file: {path}")
        text = path.read_text(encoding="utf-8")
        for statement in split_statements(tokenize(text)):
            if statement[0][1].upper() == "USE":
                continue
            table, columns, rows = parse_insert(statement)
            bucket = tables.setdefault(table, [])
            for values in rows:
                row: dict[str, Any] = dict(zip(columns, values))
                for column in auto_columns.get(table, []):
                    key = (table, column)
                    if column not in row or row[column] is AUTO:
                        row[column] = next_value.get(key, 1)
                    value = row[column]
                    if isinstance(value, int) and not isinstance(value, bool):
                        next_value[key] = max(next_value.get(key, 1), value + 1)
                bucket.append(row)
    return tables


def read_column_types(folder: Path) -> dict[str, dict[str, str]]:
    """Return ``{table: {column: type text}}`` from the CREATE TABLE statements."""
    text = (folder / SCHEMA_FILE).read_text(encoding="utf-8")
    types: dict[str, dict[str, str]] = {}
    for match in re.finditer(r"CREATE TABLE\s+`?(\w+)`?\s*\((.*?)\n\)[^\n]*;", text, re.S):
        columns: dict[str, str] = {}
        for line in match.group(2).splitlines():
            column = re.match(r"\s*`?(\w+)`?\s+(.*)", line)
            if column and column.group(1).upper() not in _NON_COLUMN_WORDS:
                columns[column.group(1)] = column.group(2)
        types[match.group(1)] = columns
    if not types:
        raise SeedError(f"no CREATE TABLE statements found in {folder / SCHEMA_FILE}")
    return types


# --------------------------------------------------------------------------- conversion


class Converter:
    """Turn MySQL row dicts into BSON-ready values, using the column types of the schema."""

    def __init__(self, types: dict[str, dict[str, str]]) -> None:
        self.types = types

    def value(self, table: str, column: str, raw: Any) -> Any:
        type_text = self.types.get(table, {}).get(column, "").upper()
        if raw is None:
            return None
        decimal = re.match(r"DECIMAL\(\d+,\s*(\d+)\)", type_text)
        if decimal:
            return self._decimal(raw, int(decimal.group(1)), table, column)
        if type_text.startswith("DATETIME"):
            return self._datetime(raw, table, column)
        if type_text.startswith("DATE"):
            return self._date(raw, table, column)
        if type_text.startswith("BOOLEAN"):
            if raw in (0, 1, True, False):
                return bool(raw)
            raise SeedError(f"{table}.{column} is not a boolean: {raw!r}")
        if isinstance(raw, Decimal):
            if raw != raw.to_integral_value():
                raise SeedError(f"{table}.{column} should be an integer: {raw}")
            return int(raw)
        return raw

    @staticmethod
    def _decimal(raw: Any, scale: int, table: str, column: str) -> dict[str, str]:
        try:
            number = Decimal(str(raw))
        except InvalidOperation:
            raise SeedError(f"{table}.{column} is not a number: {raw!r}") from None
        exact = number.quantize(Decimal(1).scaleb(-scale), rounding=ROUND_HALF_UP)
        if exact != number:
            raise SeedError(f"{table}.{column} loses precision at scale {scale}: {raw}")
        return {"$numberDecimal": format(exact, "f")}

    @staticmethod
    def _date(raw: Any, table: str, column: str) -> dict[str, str]:
        try:
            day = dt.date.fromisoformat(str(raw))
        except ValueError:
            raise SeedError(f"{table}.{column} is not a DATE: {raw!r}") from None
        return {"$date": f"{day.isoformat()}T00:00:00Z"}

    @staticmethod
    def _datetime(raw: Any, table: str, column: str) -> dict[str, str]:
        try:
            moment = dt.datetime.fromisoformat(str(raw))
        except ValueError:
            raise SeedError(f"{table}.{column} is not a DATETIME: {raw!r}") from None
        return {"$date": moment.strftime("%Y-%m-%dT%H:%M:%SZ")}

    def rows(self, table: str, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [
            {column: self.value(table, column, raw) for column, raw in row.items()}
            for row in rows
        ]


def index_by(rows: list[dict[str, Any]], key: str) -> dict[Any, dict[str, Any]]:
    indexed: dict[Any, dict[str, Any]] = {}
    for row in rows:
        if row[key] in indexed:
            raise SeedError(f"duplicate {key} {row[key]}")
        indexed[row[key]] = row
    return indexed


def lookup(index: dict[Any, Any], key: Any, what: str) -> Any:
    if key not in index:
        raise SeedError(f"{what} {key} is referenced but does not exist")
    return index[key]


def build_collections(
    tables: dict[str, list[dict[str, Any]]], converter: Converter
) -> dict[str, list[dict[str, Any]]]:
    """Map the converted MySQL tables onto the 14 collections of docs/DocumentModel.md."""
    t = {name: converter.rows(name, rows) for name, rows in tables.items()}

    def rows_of(name: str) -> list[dict[str, Any]]:
        return t.get(name, [])

    def pick(row: dict[str, Any], *columns: str) -> dict[str, Any]:
        return {column: row[column] for column in columns}

    roles_of_user: dict[Any, list[Any]] = {}
    for link in rows_of("UserHasRole"):
        roles_of_user.setdefault(link["userId"], []).append(link["roleId"])

    photos_of_item: dict[Any, list[dict[str, Any]]] = {}
    for photo in sorted(rows_of("ItemPhoto"), key=lambda r: (r["displayOrder"], r["photoId"])):
        photos_of_item.setdefault(photo["itemId"], []).append(
            pick(photo, "photoId", "photoURL", "displayOrder")
        )

    tag_names = {tag["tagId"]: tag["tagName"] for tag in rows_of("ItemTag")}
    tags_of_item: dict[Any, list[str]] = {}
    for link in sorted(rows_of("ItemTags"), key=lambda r: (r["itemId"], r["tagId"])):
        tags_of_item.setdefault(link["itemId"], []).append(
            lookup(tag_names, link["tagId"], "ItemTag")
        )

    participants_of: dict[Any, list[dict[str, Any]]] = {}
    for link in sorted(rows_of("ConversationParticipant"), key=lambda r: (r["conversationId"], r["userId"])):
        participants_of.setdefault(link["conversationId"], []).append({"userId": link["userId"]})

    items = index_by(rows_of("SecondhandItem"), "itemId")
    requests = index_by(rows_of("PurchaseRequest"), "purchaseRequestId")
    orders = rows_of("TransactionOrder")
    buyer_reviews = {r["reviewId"]: r["transactionId"] for r in rows_of("BuyerReview")}
    seller_reviews = {r["reviewId"]: r["transactionId"] for r in rows_of("SellerReview")}
    item_reports = {r["reportId"]: r["itemId"] for r in rows_of("ItemReport")}
    order_reports = {r["reportId"]: r["transactionId"] for r in rows_of("TransactionReport")}

    collections: dict[str, list[dict[str, Any]]] = {}
    collections["campuses"] = [
        pick(r, "campusId", "campusName", "emailDomain", "address", "city", "state", "zipCode", "longitude", "latitude")
        for r in rows_of("Campus")
    ]
    collections["roles"] = [pick(r, "roleId", "roleName") for r in rows_of("Role")]
    collections["users"] = [
        {
            "userId": u["userId"],
            "firstName": u["firstName"],
            "lastName": u["lastName"],
            "email": u["email"],
            "phone": u["phone"],
            "birthDate": u["birthDate"],
            "dateJoined": u["dateJoined"],
            "accountStatus": u["accountStatus"],
            "campusId": u["campusId"],
            "primaryRoleId": u["primaryRoleId"],
            "roles": sorted(roles_of_user.get(u["userId"], [])),
        }
        for u in rows_of("User")
    ]
    collections["categories"] = [
        {
            "categoryId": c["categoryId"],
            "categoryName": c["categoryName"],
            "description": c["description"],
            "activeStatus": c["activeStatus"],
            "parentId": c["parentCategoryId"],
        }
        for c in rows_of("ItemCategory")
    ]
    collections["items"] = [
        {
            "itemId": i["itemId"],
            "title": i["title"],
            "description": i["description"],
            "askingPrice": i["askingPrice"],
            "listingDate": i["listingDate"],
            "status": i["status"],
            "brand": i["brand"],
            "model": i["model"],
            "condition": i["condition"],
            "yearAcquired": i["yearAcquired"],
            "categoryId": i["categoryId"],
            "sellerId": i["sellerId"],
            "photos": photos_of_item.get(i["itemId"], []),
            "tags": tags_of_item.get(i["itemId"], []),
        }
        for i in rows_of("SecondhandItem")
    ]
    collections["saved_items"] = [
        pick(s, "userId", "itemId", "dateSaved") for s in rows_of("SavedItem")
    ]
    collections["addresses"] = [
        pick(a, "addressId", "streetAddress", "city", "state", "zipCode", "longitude", "latitude")
        for a in rows_of("Address")
    ]
    collections["pickup_points"] = [
        pick(p, "pickupPointId", "pickupPointName", "addressId", "description", "activeStatus", "ownerId")
        for p in rows_of("PickupPoint")
    ]
    collections["purchase_requests"] = [
        pick(r, "purchaseRequestId", "purchaseRequestDate", "offeredPrice", "message", "status", "buyerId", "itemId")
        for r in rows_of("PurchaseRequest")
    ]
    order_docs: list[dict[str, Any]] = []
    for o in orders:
        request = lookup(requests, o["purchaseRequestId"], "PurchaseRequest")
        item = lookup(items, request["itemId"], "SecondhandItem")
        order_docs.append(
            {
                "transactionId": o["transactionId"],
                "agreedPrice": o["agreedPrice"],
                "transactionDate": o["transactionDate"],
                "pickupDateTime": o["pickupDateTime"],
                "status": o["status"],
                "completedAt": o["completedAt"],
                "cancelledAt": o["cancelledAt"],
                "purchaseRequestId": o["purchaseRequestId"],
                "pickupPointId": o["pickupPointId"],
                "itemId": request["itemId"],
                "buyerId": request["buyerId"],
                "sellerId": item["sellerId"],
            }
        )
    collections["orders"] = order_docs
    collections["conversations"] = [
        {
            "conversationId": c["conversationId"],
            "createdAt": c["createdAt"],
            "itemId": c["itemId"],
            "creatorId": c["creatorId"],
            "participants": participants_of.get(c["conversationId"], []),
        }
        for c in rows_of("Conversation")
    ]
    collections["messages"] = [
        pick(m, "messageId", "content", "sentAt", "conversationId", "authorId") for m in rows_of("Message")
    ]

    review_docs: list[dict[str, Any]] = []
    for r in rows_of("TransactionReview"):
        if r["reviewId"] in buyer_reviews:
            kind, order_id = "BUYER", buyer_reviews[r["reviewId"]]
        elif r["reviewId"] in seller_reviews:
            kind, order_id = "SELLER", seller_reviews[r["reviewId"]]
        else:
            raise SeedError(f"review {r['reviewId']} is neither a buyer nor a seller review")
        review_docs.append(
            {
                "reviewId": r["reviewId"],
                "reviewDate": r["reviewDate"],
                "rating": r["rating"],
                "comment": r["comment"],
                "reviewStatus": r["reviewStatus"],
                "authorId": r["authorId"],
                "recipientId": r["recipientId"],
                "kind": kind,
                "orderId": order_id,
            }
        )
    collections["reviews"] = review_docs

    report_docs: list[dict[str, Any]] = []
    for r in rows_of("Report"):
        base = pick(r, "reportId", "reason", "description", "reportDate", "status", "resolutionNote", "handledAt", "reporterId", "handledById")
        if r["reportId"] in item_reports:
            report_docs.append({**base, "kind": "ITEM", "itemId": item_reports[r["reportId"]]})
        elif r["reportId"] in order_reports:
            report_docs.append({**base, "kind": "ORDER", "orderId": order_reports[r["reportId"]]})
        else:
            raise SeedError(f"report {r['reportId']} is neither an item nor an order report")
    collections["reports"] = report_docs

    for name in COLLECTIONS:
        if name == "saved_items":
            collections[name].sort(key=lambda d: (d["userId"], d["itemId"]))
            continue
        id_field = ID_FIELDS[name]
        collections[name] = [_with_id(doc, id_field) for doc in sorted(collections[name], key=lambda d: d[id_field])]
    return {name: collections[name] for name in COLLECTIONS}


def _with_id(doc: dict[str, Any], id_field: str) -> dict[str, Any]:
    """Rename the MySQL key to ``_id`` (first), so the MySQL integer id is the document id."""
    return {"_id": doc[id_field], **{key: value for key, value in doc.items() if key != id_field}}


def check_totals(
    collections: dict[str, list[dict[str, Any]]], tables: dict[str, list[dict[str, Any]]]
) -> dict[str, int]:
    """Fail when a collection does not hold its MySQL rows, or an embedded array misses rows."""
    for collection, source in COLLECTION_SOURCES.items():
        expected = len(tables.get(source, []))
        actual = len(collections[collection])
        if expected != actual:
            raise SeedError(f"{collection} holds {actual} documents; {source} has {expected} rows")
    totals = {
        "users.roles": sum(len(u["roles"]) for u in collections["users"]),
        "items.photos": sum(len(i["photos"]) for i in collections["items"]),
        "items.tags": sum(len(i["tags"]) for i in collections["items"]),
        "conversations.participants": sum(len(c["participants"]) for c in collections["conversations"]),
    }
    for key, expected in EMBEDDED_TOTALS.items():
        if totals[key] != expected:
            raise SeedError(f"{key} totals {totals[key]}; expected {expected}")
    return totals


def dump(doc: Any) -> str:
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n"


def convert(source: Path, out: Path) -> dict[str, int]:
    types = read_column_types(source)
    tables = read_seed(source, auto_increment_columns(types))
    collections = build_collections(tables, Converter(types))
    totals = check_totals(collections, tables)
    out.mkdir(parents=True, exist_ok=True)
    for name in COLLECTIONS:
        target = out / f"{name}.json"
        with target.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(dump(collections[name]))
    return {**{name: len(collections[name]) for name in COLLECTIONS}, **totals}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_SOURCE,
                        help="the mysql folder of IE6700-py (default: %(default)s)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT,
                        help="output folder (default: mongo/seed)")
    args = parser.parse_args(argv)
    try:
        counts = convert(args.source, args.out)
    except (SeedError, OSError) as exc:
        print(f"convert_mysql_seed: error: {exc}", file=sys.stderr)
        return 1
    for name, value in counts.items():
        print(f"{name}: {value}")
    print(f"wrote {len(COLLECTIONS)} files to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
