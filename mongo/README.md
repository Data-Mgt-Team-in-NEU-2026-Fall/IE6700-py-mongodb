# MongoDB sandbox

This folder holds the helper scripts for the course database. The database
runs in Docker from the repository root's `docker-compose.yaml`
(image `mongo:8.0`, authentication on, data in the named volume `mongo_data`).

| Item | Value |
| --- | --- |
| Host and port | `127.0.0.1:27018` (change with `MONGO_PORT`) |
| Container port | `27017` (only the app container reaches it by name `mongo`) |
| User and password | `root` / `ie6700_local_root` (change with `MONGO_ROOT_PASSWORD`) |
| Auth database | `admin` |
| Course database | `seattle_marketplace` (`MONGODB_DATABASE`) |
| Connection string | `mongodb://root:ie6700_local_root@127.0.0.1:27018/?authSource=admin` |

These credentials are for a local sandbox only. Do not reuse them anywhere else.

The defaults match `.env.example`. Copy it to `.env` to use `ie6700-mongo` on
the host.

## Commands

Run every command from the repository root, not from `mongo/`. The
`mongo/*.sh` scripts need bash, which is available on macOS, Linux, and
Windows through Git Bash or WSL. The plain `docker compose` commands in the
right-hand column work everywhere, including PowerShell and `cmd`.

| Task | `mongo/` script | Plain Docker Compose |
| --- | --- | --- |
| Start the server, empty | `mongo/reset.sh` | `docker compose down --volumes` then `docker compose up -d --wait mongo` |
| Recreate and load the seed | `mongo/reset.sh --load` | the two commands above, then the load row below |
| Load the seed into an empty database | `mongo/db.sh load` | `docker compose --profile app run --rm --no-deps -T app ie6700-mongo load` |
| Server version and collection counts | `mongo/db.sh status` | `docker compose --profile app run --rm --no-deps -T app ie6700-mongo status` |
| Run the 14 health checks (read-only) | `mongo/db.sh check` | `docker compose --profile app run --rm --no-deps -T app ie6700-mongo check` |
| Open mongosh on the course database | `mongo/db.sh shell` | `docker compose exec mongo mongosh --quiet -u root -p ie6700_local_root --authenticationDatabase admin seattle_marketplace` |
| Stop the server, keep the data | — | `docker compose stop mongo` |
| Delete the data and stop the server | — | `docker compose down --volumes` (`mongo/reset.sh` deletes the data and starts the server again) |

`status` and `check` also accept `--format table|csv|json` (for example
`mongo/db.sh status --format json`). The other commands take no arguments.

`mongo/reset.sh --help` and `mongo/db.sh --help` print the usage. An unknown
argument exits with status 2.

### Windows (PowerShell or cmd)

Use the plain Docker Compose rows above. Run each command on its own line from
the repository root, and replace the `mongosh` password if you changed
`MONGO_ROOT_PASSWORD`. In PowerShell, set `$env:MONGO_ROOT_PASSWORD` before
`docker compose up` to use a different password.

## Resetting the data

The course data lives in the `mongo_data` volume. `load` refuses to run on a
database that already holds documents, so a second load never changes the
data. To load the seed again, delete the volume first:

```bash
mongo/reset.sh --load
```

Plain commands: `docker compose down --volumes`, `docker compose up -d --wait mongo`,
then the `load` command from the table.

## Troubleshooting

- **"The MongoDB container is not running"** (exit 1): start it with
  `mongo/reset.sh` or `docker compose up -d --wait mongo`.
- **`status` exits 1 and says to run `load`**: the database is empty. Run
  `mongo/db.sh load`.
- **`load` exits 1 with "already holds documents"**: the database is not
  empty. Reset with `mongo/reset.sh --load`.
- **Building the `app` image fails on buildx permissions**: build it with the
  classic builder, `DOCKER_BUILDKIT=0 docker compose --profile app build app`
  (PowerShell: `$env:DOCKER_BUILDKIT=0; docker compose --profile app build app`).
- **Port 27018 is already in use**: set `MONGO_PORT` to another port (for
  example `MONGO_PORT=27019`) and update the port in `.env`.
- **Logs**: `docker compose logs --tail 60 mongo`.
