# How to Implement and Verify a Problem

Each problem is one aggregation plus a small amount of Python analysis. The problem file states the question and the data needed; you write the pipeline in the module. The worked example is [EXAMPLE.md](EXAMPLE.md) and its module `src/ie6700_mongo/analytics/example_campus_items.py`. Shared requirements are in [README.md](README.md).

Run every command from the repository root. The examples use bash; PowerShell and cmd users can use the same commands except where noted.

## 1. Steps

1. **Start the sandbox and install the project.**

   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   python -m pip install -e ".[test]"
   cp .env.example .env
   mongo/reset.sh                 # fresh, empty MongoDB 8.0 sandbox
   ie6700-mongo load              # or: mongo/reset.sh --load
   ```

   On Windows, use `py -m venv .venv`, `.venv\Scripts\activate` and `copy .env.example .env`, then start the server with `docker compose up -d --wait mongo` and load with `ie6700-mongo load`.

2. **Draft the pipeline in mongosh.** Run `mongo/db.sh shell` and try the stages on the collection your problem starts from, for example:

   ```js
   db.items.aggregate([{ $group: { _id: "$status", n: { $sum: 1 } } }])
   ```

   Compare the output with section 4 of the problem file. If it does not match, find out whether the pipeline or the problem file is wrong; do not bend the code to fit a wrong number.
3. **Write the module** `src/ie6700_mongo/analytics/pN_<name>.py` (section 2), with the pipeline as one constant.
4. **Write the tests** (section 3).
5. **Run and finish** (section 4).

## 2. The Module

The stub modules already define the command-line arguments and their validation, the exit statuses, and this call sequence: `main(argv)` → `run(database, args)` → `fetch(database, args)` → `analyse(rows)` → `report(...)`. Fill in the TODO markers. Until you do, a stub prints one `error:` line and exits with status 3.

| Part | Content |
| --- | --- |
| `PIPELINE` | The one aggregation. Stages only; bound values for user input |
| `fetch(database, args)` | Runs `database.<collection>.aggregate(...)` with the values from `args` and returns the documents as plain Python values |
| `analyse` and `report` | Pure functions that compute the metrics, then printing and exit status |

Use `analytics/common.py`: `run_with_connection` (connection, version check, exit statuses, no password in output), `InvalidInput` (bad argument, status 2), `money()`, `percent()` (prints `-` for a zero denominator), `average()` and `print_table()`.

Rules:

1. User values go into the pipeline as values (for example `{"$match": {"status": status}}`), never by building the pipeline text from strings.
2. Read only: no `$out`, `$merge`, insert, update or delete stages, and no write to any file under `repos/IE6700-py`.
3. Compute the metrics in Python from the returned documents. Use `Decimal` for money (`Decimal128` values arrive as `Decimal` after `.to_decimal()`).
4. `$sort` must have a tie-breaker so output is deterministic.
5. Bad input prints one `error:` line on standard error and exits with status 2.

## 3. The Tests

| File | Database | Covers |
| --- | --- | --- |
| `tests/test_analytics_pure.py` | not needed | Analysis functions on small hand-made documents, zero denominators, argument errors and exit statuses |
| `tests/problems/test_pN.py` | needed (skipped without `.env`) | One assertion per expected number in section 4 of the problem file, marked `problems` |

The problem tests are marked `problems` and are excluded from the default run, so they do not fail the normal test run while a problem is open. Run them with:

```bash
python -m pytest -m problems                       # all six problems
python -m pytest -m problems tests/problems/test_p1.py   # one problem
```

Each test runs the module's `main` and checks the exit status or a line of the printed output. Copy each number from the problem file into one assertion, so a change on either side fails the test.

## 4. Run and Finish

```bash
python -m pytest tests                       # unit tests; integration tests are skipped without a database
python -m pytest tests/integration -v        # needs the loaded sandbox
python -m ie6700_mongo.analytics.p1_search_and_price --category Electronics   # run the module by hand
```

Before you finish a problem:

- [ ] The printed output shows the numbers from section 4 of the problem file.
- [ ] The module runs one aggregation on one collection, with bound values and no string-built pipeline.
- [ ] Error paths behave as the problem file says (status 2 for bad input).
- [ ] `python -m pytest tests` passes without a database, and `python -m pytest tests/integration` passes on a freshly reset sandbox.
- [ ] The problem's tests in `tests/problems/` pass with `python -m pytest -m problems tests/problems/test_pN.py`.
- [ ] The status in the problem file and in the table in [README.md](README.md) is updated to `Implemented`.
