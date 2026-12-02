"""Output formats: table, CSV and JSON, and NULL display."""

from __future__ import annotations

import csv
import io
import json

from ie6700_mongo.render import ResultSet, csv_text, render_results, table_text


SAMPLE = ResultSet(
    heading="Collections",
    columns=("collection", "documents"),
    rows=(("campuses", 5), ("orders", None)),
)


def test_table_shows_heading_row_count_and_null():
    buffer = io.StringIO()
    render_results([SAMPLE], "table", buffer)
    text = buffer.getvalue()
    assert text.startswith("== Collections (2 rows)")
    assert "campuses" in text and "NULL" in text


def test_csv_has_a_header_row_and_data_rows():
    rows = list(csv.reader(io.StringIO(csv_text(SAMPLE.columns, SAMPLE.rows))))
    assert rows[0] == ["collection", "documents"]
    assert rows[1] == ["campuses", "5"]
    assert len(rows) == 3


def test_json_is_one_valid_document():
    buffer = io.StringIO()
    render_results([SAMPLE], "json", buffer)
    document = json.loads(buffer.getvalue())
    assert document[0]["heading"] == "Collections"
    assert document[0]["rows"][0] == ["campuses", 5]
    assert document[0]["row_count"] == 2


def test_table_text_keeps_values_unformatted():
    text = table_text(("price",), [("0.10",)])
    assert "0.10" in text
