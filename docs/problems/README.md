# Course Application Problems (MongoDB Data Analysis)

Course requirement: build a Python application that connects to a database, embeds at least 3 queries that retrieve data, and performs simple analysis on the retrieved data. Modeling is not required. This variant implements every problem as a MongoDB aggregation with PyMongo; the MySQL variant of the same problems is in the IE6700-py repository.

Six problems are given here, and each person owns 2. Each problem states its business question, the data it needs, the Python analysis, and the expected results. The expected results are based on the seed data loaded by `ie6700-mongo load`. Problem files follow [TEMPLATE.md](TEMPLATE.md). The template is kept so that new problems can use it later.

To implement and verify a problem, follow [GUIDE.md](GUIDE.md). A worked, solved example is in [EXAMPLE.md](EXAMPLE.md).

## Problems and Assignments

The assignments are suggestions and can be edited directly in the table below.

| ID | Problem | Subsystems involved | Owner | Status |
| --- | --- | --- | --- | --- |
| [P1](P1-search-and-price.md) | Item search and price overview | Items and discovery | Kun Yu | Not started |
| [P2](P2-seller-report.md) | Seller performance report | Items, orders, reviews | Eduardo Gonzalez | Not started |
| [P3](P3-request-funnel.md) | Purchase request conversion funnel | Purchase requests, orders | Yuan Xia | Not started |
| [P4](P4-pickup-and-cross-campus.md) | Pickup points and cross-campus transactions | Pickup points, campuses | Kun Yu | Not started |
| [P5](P5-messaging-activity.md) | Conversation and message activity | Messaging | Eduardo Gonzalez | Not started |
| [P6](P6-trust-and-safety.md) | Trust analysis of reviews and reports | Reviews, reports | Yuan Xia | Not started |

## Requirements Shared by All Problems

1. **One aggregation per problem**: each problem is built around a single `aggregate` pipeline on one collection, with `$lookup`, `$unwind`, `$group`, `$match` or `$sort` as needed. The problem files state the problem and the data needed; the owner writes the pipeline in the Python module. User input is passed as bound values, never built into the pipeline text. The course requirement of at least 3 embedded queries is met by the project as a whole (6 problems, 6 aggregations), and each owner's two problems give two.
2. **Analysis in Python**: the aggregation returns summary documents, and Python computes the problem's metrics from them (ratios, averages, rankings). Printing raw documents alone is not enough.
3. **Read-only**: only reads; never write to the database or to any file under `repos/IE6700-py`.
4. **No modeling**: simple statistics only.
5. **Connection configuration**: reuse the `ie6700-mongo` configuration (`MONGODB_URI` and `MONGODB_DATABASE`, see `.env.example`). Code goes in `src/ie6700_mongo/analytics/`, one module per problem.
6. **Verified expectations**: every number in a problem file was checked on the sandbox with a throwaway aggregation. The owner re-checks it with the module's own pipeline, and the integration tests assert it.

## Data Baseline

The expected numbers were verified on the sandbox on 2026-12-02 (after `mongo/reset.sh --load`, the 14 collections of `seattle_marketplace`, 720 documents). If the seed data changes, the expected numbers in the problem files must be updated as well.
