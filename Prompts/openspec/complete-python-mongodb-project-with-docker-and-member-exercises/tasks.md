# Tasks

All paths are inside `repos/IE6700-py-mongodb` unless stated. `repos/IE6700-py` is read only.

## 1. Project scaffold, configuration and connection

- [x] 1.1 Add `pyproject.toml` (package `ie6700-mongo`, entry point `ie6700-mongo`, Python >= 3.10, PyMongo, python-dotenv, tabulate, `test` extra, `problems` marker, `addopts = -m "not problems"`), `.gitignore`, `.dockerignore` and `.env.example`; verify `python -m pip install -e ".[test]"` succeeds in a fresh `.venv`
- [x] 1.2 Add `src/ie6700_mongo/{__init__,__main__,config,paths}.py`: parse and redact `MONGODB_URI`, default `MONGODB_DATABASE`, `.env` lookup with environment precedence, `IE6700_SEED_DIR`; verify with `tests/test_config.py` and `tests/test_paths.py` (missing, malformed, wrong scheme, `%40` password, override, password shown as `***`)
- [x] 1.3 Add `src/ie6700_mongo/db.py` (connect, ping, server version check for MongoDB >= 6.0, collection counts) with `tests/test_db_version.py`; verify old-version rejection with a fake version string and no server
- [x] 1.4 Add `tests/conftest.py` fixtures that skip integration tests when `MONGODB_URI` is unset; verify `python -m pytest tests` with no `.env` reports integration tests as skipped, not failed

## 2. Document model, seed data, loader and checks

- [x] 2.1 Write `docs/DocumentModel.md` (the D3 mapping table from every one of the 23 MySQL tables, fields per collection, reference diagram); verify every MySQL table name from `repos/IE6700-py/tests/expected/row_counts.json` appears in the mapping
- [x] 2.2 Add `tools/convert_mysql_seed.py` that reads `repos/IE6700-py/mysql/seed/*.sql`, maps rows to the 14 collections, writes Extended JSON with `Decimal128` money, and accepts the source folder as an argument; verify by running it and diffing a second run (byte-identical output)
- [x] 2.3 Commit the generated `mongo/seed/*.json` (14 files) and `tests/expected/row_counts.json` (14 counts plus embedded totals 45, 80, 53, 155); verify the counts equal the MySQL numbers in the spec using a small count script
- [x] 2.4 Add `src/ie6700_mongo/loader.py` (collections, JSON-schema validators, unique indexes, insert, refuse non-empty database with the reset hint, progress on stderr); verify with `tests/integration/test_loader.py` (14 collections, counts, duplicate `_id` rejected, second `load` exits 1 and changes nothing)
- [x] 2.5 Add `src/ie6700_mongo/checks.py` with the 14 health checks translated from the MySQL variant, and `tests/expected/health_checks.json` with their names; verify with `tests/integration/test_checks.py` (all PASS on seed data, a corrupted order makes "buyer is also the seller" FAIL with count 1, collection counts unchanged afterwards)
- [x] 2.6 Add the unit tests for `loader` and `checks` that need no server (document mapping helpers, check result formatting); verify they pass with `MONGODB_URI` unset

## 3. CLI and output

- [x] 3.1 Add `src/ie6700_mongo/render.py` (`table`, `json`, `csv`, UTF-8 stdout on Windows) with `tests/test_render.py`; verify JSON output parses and CSV has a header row
- [x] 3.2 Add `src/ie6700_mongo/cli.py` with `load`, `status`, `check`, `--version`, exit statuses 0/1/2, data only on stdout for `json` and `csv`; verify with `tests/test_cli.py` (unknown command exits 2, missing configuration exits 2, `--help` lists the commands) and, with a server, `status --format json` as one valid JSON document
- [x] 3.3 Verify against the Docker sandbox from group 4 that `status` on an empty database exits 1 naming `load`, and that `status` and `check` leave all 14 counts unchanged (`tests/integration/test_cli_readonly.py`)

## 4. Docker support

- [x] 4.1 Add `docker-compose.yaml` (`mongo:8.0`, auth, volume, healthcheck, `127.0.0.1:${MONGO_PORT:-27018}`, `app` profile); verify `docker compose config --quiet` passes and `docker compose up -d --wait` returns healthy
- [x] 4.2 Add `Dockerfile` (slim Python image, installs the package, no `.env`, entry runs `ie6700-mongo`); verify `docker compose run --rm app ie6700-mongo status` prints the report and that the image holds no `.env`
- [x] 4.3 Add `mongo/reset.sh` and `mongo/db.sh` (`--help`, unknown argument exits 2, `load`, `status`, `shell`, `check`, hint and exit 1 when the container is down); verify `mongo/reset.sh --load` then `mongo/db.sh status` shows all 14 counts, and `mongo/db.sh status` with the container stopped exits 1
- [x] 4.4 Write `mongo/README.md` (ports, credentials, volume reset, Windows equivalents with plain `docker compose` commands); verify every command in it is run once by hand

## 5. Problem scaffolding, worked example and briefs

- [x] 5.1 Add `src/ie6700_mongo/analytics/common.py` (`run_with_connection`, `InvalidInput`, `NotImplementedProblem` mapped to one `error:` line and status 3, `money`, `percent`, `average`, `print_table`) with unit tests in `tests/test_analytics_pure.py`; verify zero denominators print `-` and the stub status is 3
- [x] 5.2 Add the worked example `analytics/example_campus_items.py`, `docs/problems/EXAMPLE.md` and `tests/integration/test_example.py`; verify items per campus print and sum to 40, exit 0, and the read-only guard (counts equal before and after)
- [x] 5.3 Add the six stubs `analytics/p1_search_and_price.py` to `p6_trust_and_safety.py` with fixed argument parsers and validation (for example P1 minimum price above maximum exits 2, P2 `--seller`, P3 `--month YYYY-MM`, P5 `--item`, P6 `--top N`), `PIPELINE` placeholder and `TODO` markers; verify each module exits 3 with a single `error:` line and no traceback, a bad argument exits 2, and grep finds no `$group`, `$lookup` or `$match` in them
- [x] 5.4 Verify every expected number for the six briefs on the loaded MongoDB with throwaway pipelines kept outside the repository (start from the numbers in the MySQL briefs), and record the baseline date; verify by listing each number with the value found
- [x] 5.5 Write `docs/problems/P1-search-and-price.md` to `P6-trust-and-safety.md` from `TEMPLATE.md` (business question, data needed, Python analysis, verified expected results, acceptance criteria; status `Not started`; no pipeline code), `TEMPLATE.md`, and the index `docs/problems/README.md` with owners and the baseline date; verify each brief has the five template sections
- [ ] 5.6 Write `docs/problems/GUIDE.md` (steps, `mongosh` drafting, module parts, rules, the `-m problems` loop, checklist); verify every command in it runs against the sandbox
- [x] 5.7 Add `tests/problems/test_p1.py` to `test_p6.py` with one assertion per expected number in each brief, marked `problems`; verify `python -m pytest tests` collects none of them and passes, and `python -m pytest -m problems` fails for all six on the delivered repository

## 6. CI, README and final integration

- [x] 6.1 Add `.github/workflows/ci.yml` (Ubuntu, Windows, macOS by Python 3.10 and 3.13, `.venv` install, `--help` checks, unit tests) and `.github/workflows/mongo-validation.yml` (MongoDB 8.0 service with auth, `load`, `pytest tests/integration`); verify both parse as valid YAML and that neither mentions `-m problems`
- [ ] 6.2 Replace `README.md` (keep the opening sentence and license note; add project purpose, setup for bash/zsh, PowerShell and cmd, configuration, Docker usage with and without local Python, usage, exit statuses, troubleshooting, tests, and a pointer to `docs/problems/`); verify the README commands against a fresh clone
- [x] 6.3 Run the whole path on a clean checkout: `docker compose up -d --wait`, `ie6700-mongo load`, `status`, `check`, `python -m pytest tests` (green, integration included) and `python -m pytest -m problems` (all six fail); verify results match the specs' scenarios
- [x] 6.4 Verify the delivered repository contains no solved problem: no pipeline or metric code in `analytics/p*.py`, all six briefs `Not started`, `.gitea/workflows/sync-main-2way.yml`, `LICENSE` and `NOTICE` unchanged, nothing changed under `repos/IE6700-py`
