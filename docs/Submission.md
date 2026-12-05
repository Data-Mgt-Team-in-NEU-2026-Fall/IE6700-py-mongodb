# Seattle Campus Secondhand Marketplace

**Milestone: NoSQL Implementation (MongoDB)**

**Group 1**

| Member | Phone | Email |
| --- | --- | --- |
| Kun Yu | 206-687-6084 | yu.k1@northeastern.edu |
| Eduardo Gonzalez | 425-574-5312 | gonzalez.edu@northeastern.edu |
| Yuan Xia | 213-294-0563 | xia.yuan@northeastern.edu |

| Member | Percentage of effort |
| --- | --- |
| Kun Yu | 33.3% |
| Eduardo Gonzalez | 33.3% |
| Yuan Xia | 33.3% |

---

## Table of Contents

1. [Overview](#1-overview)
2. [Implementation](#2-implementation)
3. [Queries and Results](#3-queries-and-results)
4. [AI Usage](#4-ai-usage)

## 1. Overview

This milestone implements a small part of the Seattle Campus Secondhand Marketplace in **MongoDB 8.0**, using the same data and structure as the MySQL implementation, reduced to the size the assignment asks for. Each query is a MongoDB aggregation pipeline written in a **query file** (YAML) together with the result it must give. A small command, `ie6700-mongo run`, reads the file, runs the pipeline against the database and checks the result (PASS or FAIL).

| Requirement | How it is met | Where |
| --- | --- | --- |
| Implementation in NoSQL (MongoDB or Neo4j) | MongoDB 8.0 (Docker sandbox), database `seattle_marketplace` | Section 2 |
| 3 to 5 collections, 5 to 10 records each | 5 collections with 9, 10, 10, 7 and 7 documents | Section 2.2 |
| At least 3 queries, created and tested | Three queries (E0, P1, P4), one pipeline each, every one with an `expect` block that is checked on every run | Section 3 |
| Implementation details and query results | Sections 2 and 3 | Sections 2 and 3 |
| Cover page and project guideline | Cover at the top; same layout as the earlier milestones | Top, section 4 |

## 2. Implementation

### 2.1 Environment

| Item | Value |
| --- | --- |
| Database | MongoDB 8.0 (`mongo:8.0` Docker image; `mongo/reset.sh` starts it on `127.0.0.1:27018`) |
| Tool | Python 3.10 or later with PyMongo and PyYAML (the `ie6700-mongo` command) |
| Data | `mongo/seed/*.json`, loaded with `ie6700-mongo load` |
| Queries | `queries/*.yaml` |
| Source code | `repos/IE6700-py-mongodb` (GitHub: Data-Mgt-Team-in-NEU-2026-Fall/IE6700-py-mongodb) |

Setup and run (details in `README.md`):

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install -e ".[test]"
cp .env.example .env
mongo/reset.sh --load            # start MongoDB 8.0 and load the seed
ie6700-mongo run queries/        # run all query files and check their results
```

The same pipelines also run in mongosh or an online playground: copy the `pipeline` stages into `db.<collection>.aggregate([...])`.

### 2.2 Collections and data

The five collections are a consistent subset of the MySQL sample data (same ids, titles, prices and statuses). Full field list: `docs/DocumentModel.md`.

| Collection | Documents | Content |
| --- | --- | --- |
| `users` | 9 | buyers and sellers; one `SUSPENDED` user |
| `items` | 10 | 4 available, 2 reserved, 4 sold; tags embedded as an array |
| `purchase_requests` | 10 | 7 accepted, 2 pending, 1 rejected |
| `orders` | 7 | 4 completed, 2 pending, 1 cancelled |
| `reviews` | 7 | 6 published, 1 flagged |

Result of `ie6700-mongo status`:

```text
== Server (1 row)
mongodb_version    host       port    database
-----------------  ---------  ------  -------------------
8.0.38             127.0.0.1  27018   seattle_marketplace

== Collections in seattle_marketplace (5 rows)
collection         documents
-----------------  -----------
users              9
items              10
purchase_requests  10
orders             7
reviews            7
```

Example documents (one per collection; prices are stored as `Decimal128`, dates are left out here):

```json
{"_id": 1, "firstName": "Leo", "lastName": "Zhang", "email": "leo.zhang1@example.edu", "campus": "West Campus", "accountStatus": "ACTIVE"}
{"_id": 4, "title": "Wireless mouse", "askingPrice": 15.00, "status": "SOLD", "category": "Computers", "sellerId": 12, "tags": ["Student deal"]}
{"_id": 4, "itemId": 4, "buyerId": 22, "offeredPrice": 15.00, "status": "ACCEPTED"}
{"_id": 4, "itemId": 4, "buyerId": 22, "sellerId": 12, "agreedPrice": 15.00, "status": "COMPLETED"}
{"_id": 4, "orderId": 4, "authorId": 12, "recipientId": 22, "kind": "BUYER", "rating": 5, "reviewStatus": "FLAGGED"}
```

References between collections are by id (`items.sellerId` → `users._id`, `orders.itemId` → `items._id`, `reviews.orderId` → `orders._id`, and so on), so the two-collection queries use `$lookup`.

### 2.3 How a query file works

A query file holds the pipeline and what the result must be:

```yaml
collection: items            # the collection the pipeline starts from
pipeline:                    # the aggregation stages
  - $match: {status: AVAILABLE}
  - $sort: {askingPrice: 1, _id: 1}
expect:                      # checked on every run
  count: 4                   # number of rows
  rows: [{title: USB-C hub, askingPrice: "18.00"}]   # first rows, in order
  sums: {askingPrice: "203.00"}                      # column totals
```

`ie6700-mongo run` prints the result as a table and then one line per check, `PASS` or `FAIL`; it exits with status 1 when any check fails. Query files only read: `$out` and `$merge` are refused. The unit tests (`tests/test_queries_unit.py`) and integration tests (`tests/integration/test_queries.py`) cover the runner, including a deliberately wrong expectation that must fail.

## 3. Queries and Results

P1 reads one collection; P4 and the example E0 read two collections with one `$lookup`. P2, P3, P5 and P6 (Eduardo Gonzalez and Yuan Xia) are not part of this version; their briefs are in `docs/problems/`. Every result below is the real output of `ie6700-mongo run queries/<file>.yaml` against the loaded database; the lines starting with `PASS` are the checks of the `expect` block. Result: **all 3 queries pass** (`Queries: 3 passed, 0 failed`).

| ID | Query | Collections | Owner | Query file |
| --- | --- | --- | --- | --- |
| E0 | Items per campus (worked example) | `items` + `users` | example | `queries/e0_items_per_campus.yaml` |
| P1 | Available item search and price overview | `items` | Kun Yu | `queries/p1_search_and_price.yaml` |
| P4 | Completed orders versus asking price | `orders` + `items` | Kun Yu | `queries/p4_order_prices.yaml` |

### 3.1 E0 Items per campus (worked example) (`items` + `users`, example)

Query file `queries/e0_items_per_campus.yaml`:

```yaml
# E0 (worked example): how many items does each campus have, counted by the seller's campus?
# Run it:  ie6700-mongo run queries/e0_items_per_campus.yaml
id: E0
title: Items per campus
owner: example
collection: items          # the collection the pipeline starts from
uses: [items, users]       # all collections it reads
pipeline:
  - $lookup: {from: users, localField: sellerId, foreignField: _id, as: seller}   # join item -> seller
  - $unwind: $seller                                                              # one seller per item
  - $group: {_id: $seller.campus, items: {$sum: 1}}                               # count per campus
  - $project: {_id: 0, campus: $_id, items: 1}
  - $sort: {items: -1, campus: 1}
expect:                    # what the result must be (checked by the runner)
  count: 4                 # number of rows
  rows:                    # first rows, in order; only the listed fields are compared
    - {campus: Main Campus, items: 5}
    - {campus: West Campus, items: 3}
    - {campus: East Campus, items: 1}
    - {campus: South Campus, items: 1}
  sums: {items: 10}        # column totals
```

Result (`ie6700-mongo run queries/e0_items_per_campus.yaml`):

```text
campus        items
------------  -------
Main Campus   5
West Campus   3
East Campus   1
South Campus  1

  PASS  count = 4
  PASS  row 1: campus=Main Campus, items=5
  PASS  row 2: campus=West Campus, items=3
  PASS  row 3: campus=East Campus, items=1
  PASS  row 4: campus=South Campus, items=1
  PASS  sum of items = 10
```

### 3.2 P1 Available item search and price overview (`items`, Kun Yu)

Query file `queries/p1_search_and_price.yaml`:

```yaml
# P1 (Kun Yu): which items can a buyer still buy, cheapest first? One collection.
id: P1
title: Available item search and price overview
owner: Kun Yu
collection: items
uses: [items]
pipeline:
  - $match: {status: AVAILABLE}                                  # only items that can still be bought
  - $project: {_id: 0, itemId: $_id, title: 1, price: $askingPrice, category: 1, tags: 1}
  - $sort: {price: 1, itemId: 1}                                 # cheapest first; itemId breaks ties
expect:
  count: 4
  rows:
    - {itemId: 29, title: USB-C hub, price: "18.00", category: Computers}
    - {itemId: 30, title: Graphing calculator, price: "50.00", category: Textbooks}
    - {itemId: 19, title: "Camping tent, 2 person", price: "65.00", category: Sports & Outdoors}
    - {itemId: 31, title: Gaming chair, price: "70.00", category: Furniture, tags: [Free campus pickup]}
  sums: {price: "203.00"}
```

Result (`ie6700-mongo run queries/p1_search_and_price.yaml`):

```text
itemId    title                   price    category           tags
--------  ----------------------  -------  -----------------  ------------------
29        USB-C hub               18.00    Computers          Like new
30        Graphing calculator     50.00    Textbooks          Negotiable
19        Camping tent, 2 person  65.00    Sports & Outdoors  Free campus pickup
31        Gaming chair            70.00    Furniture          Free campus pickup

  PASS  count = 4
  PASS  row 1: itemId=29, title=USB-C hub, price=18.00, category=Computers
  PASS  row 2: itemId=30, title=Graphing calculator, price=50.00, category=Textbooks
  PASS  row 3: itemId=19, title=Camping tent, 2 person, price=65.00, category=Sports & Outdoors
  PASS  row 4: itemId=31, title=Gaming chair, price=70.00, category=Furniture, tags=['Free campus pickup']
  PASS  sum of price = 203.00
```

### 3.3 P4 Completed orders versus asking price (`orders` + `items`, Kun Yu)

Query file `queries/p4_order_prices.yaml`:

```yaml
# P4 (Kun Yu): for completed orders, how far below the asking price was the agreed price? Two collections.
id: P4
title: Completed orders versus asking price
owner: Kun Yu
collection: orders
uses: [orders, items]
pipeline:
  - $match: {status: COMPLETED}
  - $lookup: {from: items, localField: itemId, foreignField: _id, as: item}      # join order -> item
  - $unwind: $item
  - $project: {_id: 0, orderId: $_id, title: $item.title, asking: $item.askingPrice, agreed: $agreedPrice, difference: {$subtract: [$item.askingPrice, $agreedPrice]}}
  - $sort: {orderId: 1}
expect:
  count: 4
  rows:
    - {orderId: 4, title: Wireless mouse, asking: "15.00", agreed: "15.00", difference: "0.00"}
    - {orderId: 9, title: "Bookshelf, 5 shelves", asking: "35.00", agreed: "30.00", difference: "5.00"}
    - {orderId: 20, title: Yoga mat, asking: "10.00", agreed: "10.00", difference: "0.00"}
    - {orderId: 21, title: Rice cooker, asking: "25.00", agreed: "20.00", difference: "5.00"}
  sums: {asking: "85.00", agreed: "75.00", difference: "10.00"}
```

Result (`ie6700-mongo run queries/p4_order_prices.yaml`):

```text
orderId    title                 asking    agreed    difference
---------  --------------------  --------  --------  ------------
4          Wireless mouse        15.00     15.00     0.00
9          Bookshelf, 5 shelves  35.00     30.00     5.00
20         Yoga mat              10.00     10.00     0.00
21         Rice cooker           25.00     20.00     5.00

  PASS  count = 4
  PASS  row 1: orderId=4, title=Wireless mouse, asking=15.00, agreed=15.00, difference=0.00
  PASS  row 2: orderId=9, title=Bookshelf, 5 shelves, asking=35.00, agreed=30.00, difference=5.00
  PASS  row 3: orderId=20, title=Yoga mat, asking=10.00, agreed=10.00, difference=0.00
  PASS  row 4: orderId=21, title=Rice cooker, asking=25.00, agreed=20.00, difference=5.00
  PASS  sum of asking = 85.00
  PASS  sum of agreed = 75.00
  PASS  sum of difference = 10.00
```

## 4. AI Usage

Claude Code (Anthropic) was used to reduce the earlier 14-collection MongoDB variant to the 5-collection data set of this milestone, to design the query-file format and the `run` command, to write the tests, and to write the problem briefs. The query files (E0, P1 and P4) were written by hand by Kun Yu. The team reviewed the briefs, the seed data and the results. The results in section 3 are the real output of the command against the loaded database, and the automated tests (`python -m pytest tests` and `tests/integration`) pass.
