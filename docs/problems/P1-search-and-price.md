# P1 Available Item Search and Price Overview

- **Owner**: Kun Yu (suggested, can be changed)
- **Collections**: 1: `items`
- **Query file**: [`queries/p1_search_and_price.yaml`](../../queries/p1_search_and_price.yaml)

## Question

Which items can a buyer still buy, and what do they cost?

## The query

`$match` keeps the items with `status = AVAILABLE`, `$project` picks the title, price, category and tags, `$sort` puts the cheapest first (ties by item id).

## Expected results (seed data, verified)

- 4 rows: USB-C hub 18.00, Graphing calculator 50.00, Camping tent 65.00, Gaming chair 70.00.
- The prices add up to 203.00.

These numbers are the `expect` block of the query file. Run the check with:

```bash
ie6700-mongo run queries/p1_search_and_price.yaml
```
