"""Run query files and check their expected results.

A query file (YAML, see the queries/ folder) holds one MongoDB aggregation
pipeline and what its result must be:

    id: P1
    title: ...
    collection: items            # the collection the pipeline starts from
    uses: [items]                # every collection it reads
    pipeline: [...]              # the aggregation stages
    expect:
      count: 4                   # number of rows
      rows: [{...}, {...}]       # the first rows, in order; only the listed fields are compared
      sums: {price: "203.00"}    # column totals

``run_file`` executes the pipeline and returns the rows and the checks.
Query files only read: stages that write ($out, $merge) are refused.
"""

import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

import yaml
from bson import json_util
from bson.decimal128 import Decimal128

from .model import COLLECTIONS

WRITE_STAGES = ("$out", "$merge")
REQUIRED_KEYS = ("id", "title", "collection", "pipeline", "expect")


class QueryFileError(Exception):
    """A query file that cannot be read or is not valid."""


def find_query_files(path):
    """A file is returned as it is; a folder gives its *.yaml files in name order."""
    path = Path(path)
    if path.is_dir():
        files = sorted(path.glob("*.yaml"))
        if not files:
            raise QueryFileError(f"{path} holds no .yaml query files")
        return files
    if not path.is_file():
        raise QueryFileError(f"{path} does not exist")
    return [path]


def load_query_file(path):
    """Read and check one query file. Extended JSON ($numberDecimal, $date) in it is decoded."""
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise QueryFileError(f"{path.name}: not valid YAML ({str(exc).splitlines()[0]})") from None
    if not isinstance(data, dict):
        raise QueryFileError(f"{path.name}: the file must hold a YAML mapping")
    for key in REQUIRED_KEYS:
        if key not in data:
            raise QueryFileError(f"{path.name}: missing '{key}'")
    if data["collection"] not in COLLECTIONS:
        raise QueryFileError(f"{path.name}: unknown collection '{data['collection']}'")
    pipeline = data["pipeline"]
    if not isinstance(pipeline, list) or not pipeline or not all(isinstance(s, dict) and len(s) == 1 for s in pipeline):
        raise QueryFileError(f"{path.name}: 'pipeline' must be a list of stages, one operator each")
    for stage in pipeline:
        if next(iter(stage)) in WRITE_STAGES:
            raise QueryFileError(f"{path.name}: {next(iter(stage))} is not allowed (query files only read)")
    expect = data["expect"]
    if not isinstance(expect, dict) or not expect:
        raise QueryFileError(f"{path.name}: 'expect' must list at least one check (count, rows or sums)")
    data["pipeline"] = json_util.loads(json.dumps(pipeline))
    return data


def run_pipeline(database, query):
    return list(database[query["collection"]].aggregate(query["pipeline"]))


def _number(value):
    """A Decimal for numbers (and numeric text); None for anything else."""
    if isinstance(value, bool):
        return None
    if isinstance(value, Decimal128):
        return value.to_decimal()
    if isinstance(value, (int, float, Decimal)):
        return Decimal(str(value))
    if isinstance(value, str):
        try:
            return Decimal(value)
        except InvalidOperation:
            return None
    return None


def same(actual, expected):
    """Equal values. 25 equals "25.00", and Decimal128 equals the text of its value."""
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(same(a, e) for a, e in zip(actual, expected))
    if isinstance(actual, str) and isinstance(expected, str):
        return actual == expected
    a, e = _number(actual), _number(expected)
    if a is not None and e is not None:
        return a == e
    return actual == expected


def check_results(rows, expect):
    """Compare the rows with the expectations. Returns a list of (passed, text)."""
    checks = []
    if "count" in expect:
        want = expect["count"]
        checks.append((len(rows) == want, f"count = {want}" + ("" if len(rows) == want else f" (got {len(rows)})")))
    for position, want_row in enumerate(expect.get("rows", []), start=1):
        if position > len(rows):
            checks.append((False, f"row {position}: missing"))
            continue
        wrong = []
        for field, want in want_row.items():
            got = rows[position - 1].get(field, "<missing>")
            if not same(got, want):
                wrong.append(f"{field}: expected {want}, got {_text(got)}")
        listed = ", ".join(f"{field}={_text(want)}" for field, want in want_row.items())
        checks.append((not wrong, f"row {position}: {listed}" + ("" if not wrong else f"  <- {'; '.join(wrong)}")))
    for field, want in expect.get("sums", {}).items():
        total = Decimal(0)
        for row in rows:
            number = _number(row.get(field))
            total += number if number is not None else 0
        ok = total == _number(want)
        checks.append((ok, f"sum of {field} = {want}" + ("" if ok else f" (got {total})")))
    return checks


def _text(value):
    number = _number(value) if not isinstance(value, str) else None
    return str(number) if number is not None else str(value)


def run_file(database, path):
    """Run one query file. Returns (query, rows, checks)."""
    query = load_query_file(path)
    rows = run_pipeline(database, query)
    return query, rows, check_results(rows, query["expect"])


def column_order(query, rows):
    """Columns in the order the last $project stage lists them (MongoDB itself reorders fields)."""
    present = list(rows[0].keys()) if rows else []
    listed = []
    for stage in reversed(query["pipeline"]):
        if "$project" in stage:
            listed = [name for name, value in stage["$project"].items() if name in present and value != 0]
            break
    return listed + [name for name in present if name not in listed]
