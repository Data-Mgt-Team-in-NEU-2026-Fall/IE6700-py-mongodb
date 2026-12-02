# E0 Items per Campus (worked example, solved)

- **Owner**: Not applicable (solved reference)
- **Status**: Implemented (reference only; not one of the six problems)

This is the one solved example. It shows the module pattern that P1 to P6 follow. Read it before you start a problem; the module is `src/ie6700_mongo/analytics/example_campus_items.py`.

## 1. Business Question

How many items does each campus have on the marketplace, counted by the campus of the seller?

## 2. Data Needed

One aggregation starting from `items`. It returns one document per campus: the campus name and the number of items whose seller is on that campus. The seller's campus is reached by a `$lookup` to `users`, and the campus name by a second `$lookup` to `campuses`. No parameters.

## 3. Python Analysis

- Print the campus and item count of each document as a table.
- Add the counts to get the total, and print it on the last line.
- The example takes no arguments; an argument exits with status 2.

## 4. Expected Results (Seed Data, verified)

Verified on the sandbox on 2026-12-02 (after `mongo/reset.sh --load`).

| Campus | Items |
| --- | --- |
| Main Campus | 13 |
| West Campus | 10 |
| South Campus | 9 |
| East Campus | 6 |
| North Campus | 2 |
| **Total** | **40** |

The total equals the 40 documents in `items`, and the output is sorted by item count (highest first), then campus name.

## 5. Acceptance Criteria

- The campus counts add up to 40, the number of items.
- The command exits with status 0 and reads only: the document counts of all 14 collections are the same before and after it runs.
- Any argument exits with status 2 and prints one `error:` line.

## The pipeline, step by step

```python
PIPELINE = [
    {"$lookup": {"from": "users", "localField": "sellerId", "foreignField": "_id", "as": "seller"}},
    {"$unwind": "$seller"},
    {"$group": {"_id": "$seller.campusId", "items": {"$sum": 1}}},
    {"$lookup": {"from": "campuses", "localField": "_id", "foreignField": "_id", "as": "campus"}},
    {"$unwind": "$campus"},
    {"$project": {"_id": 0, "campus": "$campus.campusName", "items": 1}},
    {"$sort": {"items": -1, "campus": 1}},
]
```

1. `$lookup` joins each item to its seller (a user document) through `sellerId`.
2. `$unwind` turns the one-element array into the `seller` field.
3. `$group` counts the items per seller's `campusId`.
4. The second `$lookup` and `$unwind` join the campus document to get its name.
5. `$project` keeps only the name and the count, and `$sort` gives a deterministic order.

## Module pattern

| Part | In the example | Used by P1 to P6 |
| --- | --- | --- |
| Pipeline constant | `PIPELINE` | `PIPELINE`, one list of stages with bound values for user input |
| Fetch function | `fetch_items_per_campus(database)` | `fetch(database, args)` |
| Analysis and report | `total_items`, `report` | `analyse` and `report` |
| Entry point | `main(argv)` returns the exit status | `main(argv)` and `run` |

Run it with:

```bash
python -m ie6700_mongo.analytics.example_campus_items
```
