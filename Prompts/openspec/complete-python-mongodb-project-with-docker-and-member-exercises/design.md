# Design

## Context

`repos/IE6700-py-mongodb` currently holds `README.md`, `LICENSE`, `NOTICE` and `.gitea/workflows/sync-main-2way.yml`. `repos/IE6700-py` (read only) is the pattern source. Its history shows the order members already know: sandbox first (`build(mysql)`), data and queries (`feat(mysql)`), CLI (`feat(cli)`), packaging and CI (`build(project)`), docs and briefs (`docs(project)`, `docs(problems)`), then one commit per solved problem. Notes taken from it:

- `src/ie6700/` splits `cli`, `config`, `db`, `render`, `paths` and `analytics/` (`common.py` plus one module per problem). Exit statuses are 0, 1 and 2, and passwords print as `***`.
- A problem is one query plus Python analysis, with fixed rules (bound parameters, read-only, tie-breaker ordering, `-` for a zero denominator), a unit test file that needs no database and an integration test file that asserts the numbers in the brief.
- The 23-table schema, seed data (30 users, 40 items, 326 messages, ...) and 14 health checks live in `mysql/` and `tests/expected/`.

See proposal.md for motivation and the file list. Requirements are in `specs/`.

## Goals / Non-Goals

**Goals:**
- Same look and workflow as the MySQL project, so members move between the two without relearning.
- A Docker path that works with and without a local Python installation.
- Seed data that is provably equivalent to the MySQL seed, so briefs can reuse its expected numbers.
- Delivered problems are unsolved yet leave CI green.

**Non-Goals:**
- No solutions, hints in code, or reference pipelines for P1 to P6.
- No change to `repos/IE6700-py`, and no shared code package between the two repositories.
- No replica set, sharding, transactions, or MongoDB features beyond a single node.
- No ODM, web UI, or data-import tooling beyond the one conversion script.

## Decisions

### D1. Package `ie6700_mongo`, CLI `ie6700-mongo`, driver PyMongo
A separate name lets both projects be installed in one environment and keeps the MySQL names reserved. PyMongo is the official driver and needs no compiled extension on the three target platforms. *Alternatives:* Motor/async (extra concepts for a course exercise); reusing the name `ie6700` (collision).

### D2. Configuration: `MONGODB_URI` plus `MONGODB_DATABASE`
Mirrors `DATABASE_URL` handling (`.env` in cwd or repo root, environment wins, password redacted). The database name is separate because a MongoDB URI normally carries it only as an auth source. Default URI `mongodb://root:ie6700_local_root@127.0.0.1:27018/?authSource=admin`, port `27018` to avoid a local `27017`. *Alternative:* database name inside the URI path (members forget it, and tests could not switch databases).

### D3. Fourteen collections: embed what is read together, reference the rest

| MySQL tables | Collection | Shape |
| --- | --- | --- |
| Campus | `campuses` | one doc per campus |
| Role | `roles` | one doc per role |
| User, UserHasRole | `users` | `roles: [roleId, ...]`, `campusId` |
| ItemCategory | `categories` | `parentId` (null for top level) |
| SecondhandItem, ItemPhoto, ItemTag, ItemTags | `items` | `photos: [...]`, `tags: ["Like new", ...]`, `categoryId`, `sellerId` |
| SavedItem | `saved_items` | `userId`, `itemId` |
| Address, PickupPoint | `addresses`, `pickup_points` | referenced by id |
| PurchaseRequest | `purchase_requests` | `itemId`, `buyerId` |
| TransactionOrder | `orders` | `itemId`, `buyerId`, `sellerId`, `pickupPointId` |
| Conversation, ConversationParticipant | `conversations` | `participants: [{userId, ...}]` |
| Message | `messages` | separate: 326 documents, queried by conversation and time |
| TransactionReview, BuyerReview, SellerReview | `reviews` | `kind: "BUYER" or "SELLER"` |
| Report, ItemReport, TransactionReport | `reports` | `kind: "ITEM" or "ORDER"` |

Embedding the link tables (roles, tags, photos, participants) removes joins that were only plumbing, while the many-to-many parts that problems need to `$lookup` (items, users, orders, messages) stay referenced so P1 to P6 still require real pipelines. Identifiers keep the MySQL integer ids as `_id`, which makes the expected numbers comparable. Decimals are stored as `Decimal128` (D6). *Alternative:* a 1:1 copy of the 23 tables (a relational layout in MongoDB teaches nothing about the document model); embedding messages in conversations (documents would grow unbounded and P5 would not need `$lookup` or `$group`).

```mermaid
erDiagram
    CAMPUSES ||--o{ USERS : "campusId"
    ROLES ||--o{ USERS : "roles"
    USERS ||--o{ ITEMS : "sellerId"
    CATEGORIES ||--o{ ITEMS : "categoryId"
    ITEMS ||--o{ PURCHASE_REQUESTS : "itemId"
    ITEMS ||--o{ ORDERS : "itemId"
    PICKUP_POINTS ||--o{ ORDERS : "pickupPointId"
    ITEMS ||--o{ CONVERSATIONS : "itemId"
    CONVERSATIONS ||--o{ MESSAGES : "conversationId"
    ORDERS ||--o{ REVIEWS : "orderId"
    ORDERS ||--o{ REPORTS : "orderId (kind ORDER)"
    ITEMS ||--o{ REPORTS : "itemId (kind ITEM)"
    USERS ||--o{ REPORTS : "reporterId"
```

*Caption: the references that remain between the 14 collections; embedded arrays (roles, photos, tags, participants) are not drawn. Supports D3.*

### D4. Seed as JSON, loaded by Python, converted once from the MySQL seed
`mongo/seed/<collection>.json` (an array per file, Extended JSON for decimals and dates) is read by `loader.py` with PyMongo, so loading works inside and outside Docker and needs no `mongoimport`. `tools/convert_mysql_seed.py` parses the `INSERT` statements of `repos/IE6700-py/mysql/seed/*.sql`, maps rows through the D3 table and writes the JSON. It is committed so the conversion is reproducible and reviewable; the output is committed too, so members never run it. A conversion-equivalence check compares entity and embedded counts with `tests/expected/row_counts.json`. *Alternatives:* generate seed at load time from the SQL (would need the other repository); `mongoimport` in a container init script (loses the Windows/no-Docker path).

### D5. Docker layout: compose at the repository root, helpers under `mongo/`
`docker-compose.yaml` defines `mongo` (image `mongo:8.0`, `--auth`, healthcheck `mongosh --eval "db.adminCommand('ping')"`, volume `mongo_data`, `127.0.0.1:${MONGO_PORT:-27018}:27017`) and `app` (profile `app`, built from `Dockerfile`, `MONGODB_URI` pointing at `mongo:27017`, `depends_on` healthy). `mongo/reset.sh` and `mongo/db.sh` follow `mysql/reset.sh` and `mysql/db.sh` (strict bash, `--help`, error trap with recent logs, `load` delegating to the Python loader so there is one implementation). *Alternative:* compose inside `mongo/` like the MySQL project; rejected because the `app` profile needs the repository root as build context.

```mermaid
flowchart LR
    subgraph HOST["Host"]
        CLI["ie6700-mongo (local venv)"]
        DBSH["mongo/db.sh (new)"]
    end
    subgraph DOCKER["Docker Compose"]
        MONGO[("mongo 8.0 on 127.0.0.1:27018")]
        APP["app container (profile app, new)"]
    end
    CLI -->|"MONGODB_URI"| MONGO
    DBSH -->|"exec mongosh"| MONGO
    APP -->|"mongo:27017"| MONGO
```

*Caption: three ways to reach the same single sandbox; the app container uses the service name, not the published port. Supports D5.*

### D6. Money as `Decimal128`, converted to `Decimal` in Python
Prices and ratings arithmetic in the MySQL project uses `Decimal`. `Decimal128` keeps exact values in the database, and PyMongo's `Decimal128.to_decimal()` feeds the same `money()` helper. *Alternative:* store doubles (rounding differences against the briefs' expected numbers like 33.25 and 61.75).

### D7. Unsolved problems: stubs, exit status 3, opt-in tests
Each `pN_*.py` ships the argument parser (so the interface and its input validation, such as "min price above max price exits 2", is fixed), a `PIPELINE` placeholder, and `TODO` markers. `main()` raises a small `NotImplementedProblem` that `run_with_connection` turns into one `error:` line and exit status 3. Expected-number tests sit in `tests/problems/` with `@pytest.mark.problems`; `pyproject.toml` sets `addopts = -m "not problems"` so `pytest tests` and CI stay green. Running `pytest -m problems` fails until solved, which is the members' progress signal. *Alternatives:* `xfail` tests (turn into XPASS noise, and members must edit markers); raising `NotImplementedError` with a traceback (poor first impression); a reference solution in a private branch (not needed, and expected numbers are verified in the brief instead).

```mermaid
stateDiagram-v2
    [*] --> NotStarted : repository delivered
    NotStarted --> InProgress : member claims brief
    InProgress --> Implemented : pytest -m problems passes
    Implemented --> [*]
    InProgress --> NotStarted : member releases brief
```

*Caption: a brief's status moves only by the member's action, and "Implemented" requires the opt-in tests to pass. Supports D7.*

### D8. Expected numbers: derive, then verify twice
Briefs reuse the MySQL numbers when the question is unchanged (the datasets are equivalent by D4). The implementer re-verifies each number on the loaded MongoDB by running a throwaway reference pipeline (not committed), records the baseline date in `docs/problems/README.md`, and discards the pipeline. `E0` (items per campus) is the only committed solved query, chosen so it overlaps no expected number of P1 to P6.

### D9. CI mirrors the MySQL project
`ci.yml`: 3 OS by 2 Python versions, `.venv`, unit tests, CLI start check. `mongo-validation.yml`: `services.mongo` with `mongo:8.0`, root credentials, `MONGODB_URI` from the service, `load`, then `pytest tests/integration`. Neither selects `-m problems`.

## Code Change Inventory

| File Path | Change Type | Change Description | Affected Module |
|-----------|-------------|-------------------|-----------------|
| `pyproject.toml` | Add | setuptools packaging, `ie6700-mongo` entry point, dependencies, `test` extra, `problems` marker, `addopts` | Packaging |
| `.env.example` / `.gitignore` / `.dockerignore` | Add | Default `MONGODB_URI` and `MONGODB_DATABASE`; ignore `.env`, `.venv`, caches; keep them out of the image | Configuration |
| `README.md` | Modify | Setup for three shells, configuration, usage, Docker, troubleshooting, tests | Docs |
| `src/ie6700_mongo/__init__.py`, `__main__.py` | Add | Version string, module entry | Core |
| `src/ie6700_mongo/config.py` | Add | Parse and redact `MONGODB_URI`, `.env` lookup, `Settings` | Configuration |
| `src/ie6700_mongo/db.py` | Add | Connect, server version check (>= 6.0), ping, collection counts | Core |
| `src/ie6700_mongo/paths.py` | Add | Locate `mongo/seed/` (installed package or checkout, `IE6700_SEED_DIR`) | Core |
| `src/ie6700_mongo/loader.py` | Add | Create collections, validators, indexes; insert seed; refuse non-empty database | Dataset |
| `src/ie6700_mongo/checks.py` | Add | 14 data-health checks as read-only aggregations with PASS/FAIL results | Dataset |
| `src/ie6700_mongo/render.py` | Add | `table`, `json`, `csv` output, Windows-safe stdout | CLI |
| `src/ie6700_mongo/cli.py` | Add | `load`, `status`, `check`, `--version`, exit statuses | CLI |
| `src/ie6700_mongo/analytics/common.py` | Add | `run_with_connection`, `InvalidInput`, `NotImplementedProblem`, formatting helpers | Scaffolding |
| `src/ie6700_mongo/analytics/example_campus_items.py` | Add | Worked example E0 | Scaffolding |
| `src/ie6700_mongo/analytics/p1_search_and_price.py` ... `p6_trust_and_safety.py` | Add | Six stubs: parser, validation, placeholder, TODO markers | Member exercises |
| `mongo/seed/*.json` | Add | 14 seed files | Dataset |
| `tools/convert_mysql_seed.py` | Add | MySQL `INSERT` parser and D3 mapper | Dataset |
| `docker-compose.yaml`, `Dockerfile` | Add | Sandbox and `app` profile | Docker |
| `mongo/reset.sh`, `mongo/db.sh`, `mongo/README.md` | Add | Helper scripts and sandbox notes | Docker |
| `docs/DocumentModel.md` | Add | D3 table, per-collection fields, diagram | Docs |
| `docs/problems/README.md`, `GUIDE.md`, `TEMPLATE.md`, `EXAMPLE.md`, `P1-...P6-*.md` | Add | Index, guide, template, example brief, six unsolved briefs | Member exercises |
| `tests/conftest.py`, `tests/expected/*.json` | Add | Fixtures (skip without `MONGODB_URI`), expected counts and check names | Tests |
| `tests/test_config.py`, `test_cli.py`, `test_render.py`, `test_paths.py`, `test_db_version.py`, `test_analytics_pure.py` | Add | Unit tests without a database, including stub exit status 3 | Tests |
| `tests/integration/test_loader.py`, `test_checks.py`, `test_example.py` | Add | Counts, checks, corrupted-data FAIL case, E0 numbers, read-only guard | Tests |
| `tests/problems/test_p1.py` ... `test_p6.py` | Add | Opt-in expected-number tests | Member exercises |
| `.github/workflows/ci.yml`, `mongo-validation.yml` | Add | Unit matrix and MongoDB integration | CI |

## Traceability

```mermaid
flowchart LR
    subgraph SPEC["Requirements"]
        R1["connection settings and redaction"]
        R2["sandbox, helpers, app container"]
        R3["14 collections, seed counts, checks"]
        R4["CLI surface and exit statuses"]
        R5["unsolved briefs, stubs, opt-in tests"]
        R6["CI matrix and integration"]
    end
    subgraph DEC["Decisions"]
        D2["D2 config"]
        D3["D3 and D4 model and seed"]
        D5["D5 Docker layout"]
        D7["D7 stubs and markers"]
        D9["D9 CI"]
    end
    subgraph TASK["Task groups"]
        T1["1 scaffold, config, CLI core"]
        T2["2 data model, seed, loader, checks"]
        T3["3 Docker"]
        T4["4 problem scaffolding"]
        T5["5 CI and README"]
    end
    R1 --> D2 --> T1
    R4 --> D2
    R3 --> D3 --> T2
    R2 --> D5 --> T3
    R5 --> D7 --> T4
    R6 --> D9 --> T5
```

*Caption: every requirement group reaches a decision and a task group; none is left without a task. Supports the Decisions section.*

## Risks / Trade-offs

- [Seed conversion drifts from the MySQL data] -> counts asserted against `tests/expected/row_counts.json`, embedded array totals asserted, and 14 health checks must pass.
- [An expected number in a brief is wrong] -> each number is re-verified on the loaded MongoDB before the brief is written (D8), and the problem tests are the second check for members.
- [Expected numbers leak solutions] -> briefs state the question and results only; stubs carry no pipeline fragments; worked example is on a different question.
- [`addopts = -m "not problems"` surprises members] -> the guide and each problem test file header say how to run them.
- [Port 27018 or a Docker volume left over from an earlier run] -> documented in troubleshooting; `reset.sh` recreates the volume.
- [Stub exit status 3 extends the 0/1/2 contract] -> limited to problem modules, documented in the guide and tested.
- [Windows lacks bash for `mongo/*.sh`] -> README gives the equivalent `docker compose` and `ie6700-mongo` commands; the Python tool does not depend on the scripts.

## Migration Plan

New files only, inside `repos/IE6700-py-mongodb`; there is no existing behavior to migrate. Rollback is removing the added files; the existing `README.md` is replaced, so its original sentence and license note are kept in the new README.
