# IE6700-py-mongodb

MongoDB variant of [IE6700-py](https://github.com/Data-Mgt-Team-in-NEU-2026-Fall/IE6700-py), the IE6700 course project application in Python.

The course requirement: an application in Python that connects to the database, embeds at least 3 queries that retrieve data, and performs simple analysis on the retrieved data. Modeling is not required. This variant uses MongoDB 8.0 and PyMongo instead of MySQL.

## What this project does

`ie6700-mongo` is a small Python tool for the Seattle campus marketplace database:

- `load` creates the `seattle_marketplace` database (5 collections, 43 documents) from the seed in `mongo/seed/` and refuses to run on a database that already holds data.
- `status` prints the server version and the document count of each collection.

The database design is in [docs/DocumentModel.md](docs/DocumentModel.md): a small subset of the MySQL project: 5 collections with 7 to 10 documents each.

It needs Python 3.10 or later and either a local MongoDB 6.0 or later or the Docker sandbox in this repository. The Docker sandbox runs MongoDB 8.0.

## Setup

Run these commands from the repository root. The project is installed into a project-local `.venv`.

### Linux and macOS (bash or zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
cp .env.example .env
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
Copy-Item .env.example .env
```

### Windows (cmd)

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
copy .env.example .env
```

## Configuration

Settings come from the environment or from a `.env` file in the working directory or the repository root. A variable set in the environment wins over the same variable in the file.

| Variable | Default | Meaning |
| --- | --- | --- |
| `MONGODB_URI` | none (required) | `mongodb://user:password@host:port/?authSource=admin`. Only `mongodb://` is supported (not `mongodb+srv://`). |
| `MONGODB_DATABASE` | `seattle_marketplace` | The course database. Letters, digits and underscores only. |
| `IE6700_SEED_DIR` | `mongo/seed` in the repository | Folder with the 5 seed files, for example in the Docker image. |

Percent-encode special characters in the password (for example `@` as `%40`). The password is always shown as `***` in messages.

## Docker sandbox

The sandbox runs MongoDB 8.0 with authentication, a data volume and a health check. It listens on `127.0.0.1:27018` (change it with `MONGO_PORT`).

```bash
docker compose up -d --wait mongo
```

Then use the `ie6700-mongo` commands below on your machine, or run them in the app container without a local Python:

```bash
docker compose --profile app build app
docker compose --profile app run --rm --no-deps -T app ie6700-mongo status
```

The helper scripts `mongo/reset.sh` and `mongo/db.sh` wrap these commands. See [mongo/README.md](mongo/README.md) for the ports, credentials, the volume reset and the Windows equivalents.

## Usage

```bash
ie6700-mongo load                       # insert the seed into the 5 collections (empty database only)
ie6700-mongo status                     # server version and document count per collection
ie6700-mongo run queries/               # run the query files and check their results
ie6700-mongo status --format json       # table (default), csv or json; data only on stdout for csv and json
ie6700-mongo --help
```

`python -m ie6700_mongo` runs the same commands.

A fresh sandbox is empty. Load the seed once with `ie6700-mongo load` (or `mongo/reset.sh --load`, which recreates the sandbox and loads it). Running `load` again is refused and changes nothing.

## Exit statuses

| Status | Meaning |
| --- | --- |
| 0 | Success |
| 1 | A database, connection or load failure, or a query whose result differs from `expect` |
| 2 | A usage or configuration problem (unknown command, bad option, missing `MONGODB_URI`, a query file with a mistake) |

## Queries

The course queries are files in [queries/](queries/): each holds one MongoDB aggregation pipeline and the result it must give. `ie6700-mongo run` executes them and checks the result (see [docs/problems/](docs/problems/README.md)):

```bash
ie6700-mongo run queries/                          # all query files (E0 and P1 to P6)
ie6700-mongo run queries/p1_search_and_price.yaml  # one query
```

- [GUIDE.md](docs/problems/GUIDE.md) explains how to write and check a query file.
- [EXAMPLE.md](docs/problems/EXAMPLE.md) describes the worked example.
- [docs/Submission.md](docs/Submission.md) is the course submission: cover page, implementation details, queries and results. The status of each problem is in `docs/problems/README.md`.

## Tests

```bash
python -m pytest tests                  # unit tests; integration tests are skipped without MONGODB_URI
python -m pytest tests/integration -v   # needs the loaded sandbox or a loaded database
```

## Troubleshooting

- **`MONGODB_URI is missing`** (exit 2): copy `.env.example` to `.env` or set the variable.
- **`Only mongodb:// is supported`** (exit 2): use `mongodb://`, not `mongodb+srv://`.
- **`MongoDB error at mongodb://root:***@...` with `Connection refused`** (exit 1): the server is not running or the port is wrong. Start the sandbox with `docker compose up -d --wait mongo`.
- **Server version below 6.0** (exit 1): use MongoDB 6.0 or later; the sandbox runs 8.0.
- **`already holds documents`** on `load` (exit 1): the database is not empty; reset it with `mongo/reset.sh --load`.
- **`status` says the database is empty** (exit 1): run `ie6700-mongo load`.
- **Building the `app` image fails with a buildx permission error**: `DOCKER_BUILDKIT=0 docker compose --profile app build app` (PowerShell: `$env:DOCKER_BUILDKIT=0; docker compose --profile app build app`).
- **Port 27018 is in use**: set `MONGO_PORT` to another port and change the port in `MONGODB_URI`.

## Documentation

- [docs/DocumentModel.md](docs/DocumentModel.md): the 5 collections and their fields.
- [mongo/README.md](mongo/README.md): the sandbox, its ports and credentials, and the helper scripts.
- [docs/problems/](docs/problems/README.md): the six problems, the guide and the worked example.
- [Prompts/](Prompts/README.md): the prompts and OpenSpec records used to generate the structure. A record only; the application does not use them.

## License

Apache-2.0, see `LICENSE` and `NOTICE`.
