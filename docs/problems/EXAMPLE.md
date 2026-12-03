# E0 Items per Campus (worked example)

The file is [`queries/e0_items_per_campus.yaml`](../../queries/e0_items_per_campus.yaml). It shows the format that P1 to P6 follow.

## Question

How many items does each campus have on the marketplace, counted by the campus of the seller?

## The query

```yaml
collection: items
uses: [items, users]
pipeline:
  - $lookup: {from: users, localField: sellerId, foreignField: _id, as: seller}
  - $unwind: $seller
  - $group: {_id: $seller.campus, items: {$sum: 1}}
  - $project: {_id: 0, campus: $_id, items: 1}
  - $sort: {items: -1, campus: 1}
```

1. `$lookup` joins each item to its seller (a user document) through `sellerId`.
2. `$unwind` turns the one-element array into the `seller` field.
3. `$group` counts the items per seller campus.
4. `$project` renames `_id` to `campus`, and `$sort` gives a deterministic order.

## Expected results (seed data, verified)

| Campus | Items |
| --- | --- |
| Main Campus | 5 |
| West Campus | 3 |
| East Campus | 1 |
| South Campus | 1 |
| **Total** | **10** |

The total equals the 10 documents in `items`. Run it with:

```bash
ie6700-mongo run queries/e0_items_per_campus.yaml
```
