# Course Queries (MongoDB)

Course requirement: an implementation in MongoDB with at least 3 queries that are created and tested, and the query results. Modeling is not required.

Six queries are given here, and each person owns 2: the first reads **one collection**, the second **two collections**. Each query is **one file** in [`queries/`](../../queries/): the aggregation pipeline plus the result it must give (`expect`). The command `ie6700-mongo run` reads the file, runs the pipeline on the loaded database and checks the result. There is no Python to write.

How to write or change a query: [GUIDE.md](GUIDE.md). A worked, solved example: [EXAMPLE.md](EXAMPLE.md).

## Queries and assignments

| ID | Query | Collections | Owner | Status |
| --- | --- | --- | --- | --- |
| [P1](P1-search-and-price.md) | Available item search and price overview | 1: `items` | Kun Yu | Implemented |
| [P2](P2-seller-report.md) | Seller order report | 1: `orders` | Eduardo Gonzalez | Open |
| [P3](P3-request-status.md) | Purchase request outcomes | 1: `purchase_requests` | Yuan Xia | Open |
| [P4](P4-order-prices.md) | Completed orders versus asking price | 2: `orders`, `items` | Kun Yu | Implemented |
| [P5](P5-seller-items.md) | Items per seller | 2: `items`, `users` | Eduardo Gonzalez | Open |
| [P6](P6-review-ratings.md) | Review ratings by account status | 2: `reviews`, `users` | Yuan Xia | Open |

P1 and P4 (Kun Yu) are implemented and checked. P2, P3, P5 and P6 (Eduardo Gonzalez and Yuan Xia) are open: their briefs give the question, the data needed and the expected results, and each owner writes the query file.

## Rules for every query

1. **One simple pipeline per query**: P1 to P3 read one collection (`$match`, `$group`, `$project`, `$sort`); P4 to P6 add one `$lookup` (and `$unwind`). No query joins more than two collections.
2. **Read only**: the runner refuses `$out` and `$merge`.
3. **The statistics are computed in the pipeline** (`$sum`, `$avg`, `$round`, `$cond`); there is no analysis code outside the query file.
4. **Deterministic order**: every `$sort` has a tie-breaker.
5. **Verified expectations**: every number in the briefs was checked on the loaded sandbox; for the implemented queries `ie6700-mongo run` checks it again every time.

## Data baseline

The expected numbers were verified on 2026-12-03 after `ie6700-mongo load` (5 collections of `seattle_marketplace`, 43 documents). If the seed data changes, the `expect` blocks must be updated as well.
