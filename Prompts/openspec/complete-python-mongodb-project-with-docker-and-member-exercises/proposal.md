# Proposal

## Why

`IE6700-py-mongodb` is announced as the MongoDB variant of the IE6700 course project, but it holds only a README, the license files and a sync workflow. The MySQL project `IE6700-py` already has a runnable Python tool, a Docker sandbox, seed data, CI and six analytics problem briefs. Members cannot run or practice anything on MongoDB until the variant reaches the same level, and the six briefs must stay unsolved so members have real work to do.

## What Changes

- Add a Python package `ie6700_mongo` (PyMongo) with the CLI `ie6700-mongo` and the commands `load`, `status` and `check`, following the shape of the `ie6700` CLI (same exit statuses 0/1/2, no password in output, `--format table|json|csv`).
- Add `MONGODB_URI` / `MONGODB_DATABASE` configuration read from `.env` or the environment, with `.env.example` pointing at the Docker sandbox.
- Add Docker support: a MongoDB 8.0 sandbox (`docker-compose.yaml`, `mongo/reset.sh`, `mongo/db.sh`) and an optional `app` container (`Dockerfile`, compose profile `app`) so members can run the whole project without installing Python.
- Add a document model for the same Seattle campus marketplace domain (23 MySQL tables become 14 collections; link tables, photos, tags, participants and review/report subtypes are embedded or discriminated), documented in `docs/DocumentModel.md`.
- Add seed data as JSON files under `mongo/seed/`, converted once from the `IE6700-py` MySQL seed with a committed script `tools/convert_mysql_seed.py`, so entity counts and the expected numbers of the briefs stay comparable across both variants.
- Add six problem briefs P1 to P6 (same business questions as the MySQL project, rewritten for aggregation pipelines), a `GUIDE.md`, the `TEMPLATE.md`, and one small worked example (`E0`) that shows the module pattern. **The six problems are left unsolved**: each module under `src/ie6700_mongo/analytics/` is a stub with a fixed command-line interface and `TODO` markers, and every brief has status `Not started`.
- Add tests: unit tests for configuration, rendering and CLI parsing; integration tests for the loader and checks (row counts, health checks); a separate, opt-in `problems` test suite that holds the expected-number assertions for P1 to P6 and is excluded from the default run, so CI stays green while the problems are unsolved.
- Add GitHub Actions workflows `ci.yml` (unit tests on Linux, Windows, macOS, Python 3.10 and 3.13) and `mongo-validation.yml` (integration tests against a MongoDB 8.0 service container).
- Replace the placeholder README with setup, configuration, usage, Docker and troubleshooting sections.
- No **BREAKING** changes. `IE6700-py` is only read, and the existing `.gitea/workflows/sync-main-2way.yml` is not touched.

## Capabilities

### New Capabilities
- `mongodb-connection-config`: how the tool learns where MongoDB is (`MONGODB_URI`, `MONGODB_DATABASE`, `.env` precedence, early failure, password never printed).
- `mongodb-docker-sandbox`: the local MongoDB 8.0 sandbox and the optional app container, with reset and shell helper scripts and a health check.
- `mongodb-marketplace-dataset`: the 14-collection document model, the JSON seed data, the loader (`load`), the status report and the data-health checks (`status`, `check`).
- `mongodb-course-cli`: the `ie6700-mongo` command surface, output formats, exit statuses and cross-platform behavior.
- `member-practice-problems`: the six unsolved problem briefs, the stub modules with fixed interfaces, the guide and worked example, and the rule that the problems stay unsolved and out of the default test run.
- `mongodb-ci-validation`: the GitHub Actions workflows that run unit tests on three operating systems and integration tests against a MongoDB service.

### Modified Capabilities
<!-- None. The existing specs (course-sql-cli, database-connection-config, python-environment-setup, sql-script-execution, sql-ci-validation) describe the MySQL variant and are left unchanged. -->

## Involved Repositories

| Repository Name | Path | Edit Permission | Purpose |
| --- | --- | --- | --- |
| IE6700-py-mongodb | repos/IE6700-py-mongodb | [editable] | Current change context |
| IE6700-py | repos/IE6700-py | - | Current change context |

## Code Change Table

All paths below are inside `repos/IE6700-py-mongodb` unless they start with `repos/IE6700-py`, which is read only.

| File Path | Change Type | Change Reason | Impact Scope |
|-----------|-------------|---------------|--------------|
| `pyproject.toml` | Add | Package `ie6700-mongo`, PyMongo, python-dotenv, tabulate, pytest extra, `problems` marker | Packaging |
| `.env.example`, `.gitignore`, `.dockerignore` | Add | Default sandbox URI, ignore local env and caches | Configuration |
| `README.md` | Modify | Replace placeholder with setup, Docker, usage, troubleshooting | Documentation |
| `src/ie6700_mongo/{__init__,__main__,cli,config,db,render,paths}.py` | Add | CLI, configuration, connection, output formats, locating the seed folder | Core tool |
| `src/ie6700_mongo/loader.py`, `checks.py` | Add | Load seed JSON into collections and indexes; data-health checks | Dataset |
| `src/ie6700_mongo/analytics/common.py` | Add | Shared connection runner, `money()`, `percent()`, `average()`, `print_table()` | Problem scaffolding |
| `src/ie6700_mongo/analytics/example_campus_items.py` | Add | Worked example `E0` that shows the module pattern | Problem scaffolding |
| `src/ie6700_mongo/analytics/p1_...p6_*.py` (6 files) | Add | Unsolved stubs with fixed CLI and `TODO` markers | Member exercises |
| `mongo/seed/*.json` (14 files) | Add | Seed documents converted from the MySQL seed | Dataset |
| `tools/convert_mysql_seed.py` | Add | One-off, repeatable conversion from `repos/IE6700-py/mysql/seed/*.sql` | Dataset |
| `docker-compose.yaml`, `Dockerfile` | Add | MongoDB 8.0 sandbox and optional app container | Docker |
| `mongo/reset.sh`, `mongo/db.sh`, `mongo/README.md` | Add | Reset, load, shell and status helpers; sandbox notes | Docker |
| `docs/DocumentModel.md` | Add | Collection design and mapping from the 23 MySQL tables | Documentation |
| `docs/problems/{README,GUIDE,TEMPLATE,EXAMPLE,P1..P6}.md` | Add | Briefs, guide and index for members | Member exercises |
| `tests/test_*.py`, `tests/conftest.py`, `tests/expected/*.json` | Add | Unit tests and expected counts and checks | Tests |
| `tests/integration/test_{loader,checks}.py` | Add | Loader and health-check tests against a live MongoDB | Tests |
| `tests/problems/test_p1..p6.py` | Add | Opt-in expected-number tests members make pass | Member exercises |
| `.github/workflows/ci.yml`, `mongo-validation.yml` | Add | Unit matrix and MongoDB integration run | CI |
| `repos/IE6700-py/**` | Read only | Source of patterns, seed data and expected numbers | Reference |
| `.gitea/workflows/sync-main-2way.yml`, `LICENSE`, `NOTICE` | Unchanged | Already in place | - |

## Impact

- **Members** get a runnable MongoDB project: `docker compose up -d`, `ie6700-mongo load`, and six aggregation problems to solve, with a guide, a worked example and tests that turn green as they finish each problem.
- **Dependencies** introduced: PyMongo, python-dotenv, tabulate (runtime), pytest (test); Docker image `mongo:8.0`.
- **Systems**: only `repos/IE6700-py-mongodb` changes. The MySQL repository stays read only, so its seed numbers act as a cross-check for the MongoDB data.
- **Risk**: seed conversion must keep entity counts equal to the MySQL data; the loader test and `tests/expected/row_counts.json` guard this.

### Interaction Flow

```mermaid
flowchart TD
    A["Member clones repository"] --> B["docker compose up -d (new)"]
    B --> C["ie6700-mongo load (new)"]
    C --> D["ie6700-mongo status / check (new)"]
    D --> E["Pick a problem brief docs/problems/Pn (new)"]
    E --> F["Write pipeline in analytics/pn_*.py stub (new)"]
    F --> G["pytest -m problems (new)"]
    G -->|"numbers differ"| F
    G -->|"numbers match"| H["Set brief status to Implemented"]
```

*Caption: a member goes from a Docker sandbox to a loaded dataset, then loops on one problem until its expected numbers pass. Supports the What Changes section.*

### Cross-Repository Data Flow

```mermaid
flowchart LR
    subgraph REF["repos/IE6700-py (read only)"]
        SQL["mysql/seed/*.sql"]
        BRIEF["docs/problems/P1..P6"]
    end
    subgraph MONGO["repos/IE6700-py-mongodb"]
        CONV["tools/convert_mysql_seed.py (new)"]
        SEED["mongo/seed/*.json (new)"]
        LOAD["ie6700_mongo.loader (new)"]
        DB[("MongoDB 8.0 in Docker (new)")]
        STUB["analytics/pn_*.py stubs (new)"]
    end
    SQL -->|"parse INSERT rows"| CONV --> SEED --> LOAD --> DB
    BRIEF -->|"adapt wording and numbers"| STUB
    DB -->|"aggregate"| STUB
```

*Caption: the MySQL seed and briefs are read once as sources; everything the MongoDB project runs lives in its own repository. Supports the Impact section.*
