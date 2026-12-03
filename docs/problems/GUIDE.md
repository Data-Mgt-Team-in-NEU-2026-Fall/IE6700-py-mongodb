# How to Write and Check a Query

A query is one YAML file in `queries/`. Run every command from the repository root.

## 1. Steps

1. **Start the sandbox and load the data** (once):

   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   python -m pip install -e ".[test]"
   cp .env.example .env
   mongo/reset.sh --load            # or: mongo/reset.sh, then ie6700-mongo load
   ```

2. **Draft the pipeline in mongosh.** Run `mongo/db.sh shell` and try the stages on one collection, for example:

   ```js
   db.items.aggregate([{ $match: { status: "AVAILABLE" } }, { $sort: { askingPrice: 1 } }])
   ```

3. **Write the file** `queries/pN_<name>.yaml` (section 2) with the stages you tried.
4. **Run it and read the table:** `ie6700-mongo run queries/pN_<name>.yaml`.
5. **Fill in `expect`** with the result you checked by hand, run again, and make sure every line says `PASS`.

## 2. The query file

```yaml
id: P1                       # E0 or P1 to P6
title: Available item search and price overview
owner: Kun Yu
collection: items            # the collection the pipeline starts from (one of the 5)
uses: [items]                # every collection the pipeline reads (1 or 2)
pipeline:                    # the aggregation stages, one operator per list entry
  - $match: {status: AVAILABLE}
  - $sort: {askingPrice: 1, _id: 1}
expect:                      # what the result must be
  count: 4                   # number of rows
  rows:                      # the first rows, in order; only the listed fields are compared
    - {title: USB-C hub, askingPrice: "18.00"}
  sums: {askingPrice: "203.00"}   # column totals
```

Tips:

- Quote money and anything YAML could misread as another type: `"18.00"`. Numbers are compared by value, so `25`, `"25.00"` and `25.0` are the same.
- A list field is compared element by element: `tags: [Free campus pickup]`.
- Stages that write (`$out`, `$merge`) are refused, and a file with a mistake is reported with exit status 2 before any connection is opened.
- Every `$sort` needs a tie-breaker, so the order is always the same.

## 3. Run and finish

```bash
ie6700-mongo run queries/p1_search_and_price.yaml     # one query
ie6700-mongo run queries/                             # all queries; exit status 1 if one fails
python -m pytest tests                                # unit tests, no database needed
python -m pytest tests/integration                    # needs the loaded sandbox
```

Before you finish a query:

- [ ] The printed table shows what you expect, and every line says `PASS`.
- [ ] The pipeline reads only the collections listed in `uses` (one for P1 to P3, two for P4 to P6).
- [ ] The query is read only, and every `$sort` has a tie-breaker.
- [ ] `python -m pytest tests/integration` passes on a freshly loaded sandbox.
