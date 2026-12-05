## ADDED Requirements

### Requirement: Local MongoDB 8.0 sandbox
The repository SHALL provide a Docker Compose definition that starts one MongoDB 8.0 server with authentication enabled, a named data volume, and a health check. The server SHALL be published only on `127.0.0.1`, on host port `27018` by default (overridable with `MONGO_PORT`), so it does not clash with a MongoDB already using `27017`. The root password SHALL default to a documented local-only value and be overridable with `MONGO_ROOT_PASSWORD`.

#### Scenario: Start and wait for health
- **WHEN** a member runs `docker compose up -d --wait`
- **THEN** the command returns after the server reports healthy, and the default `.env.example` URI connects to it

#### Scenario: Not reachable from other machines
- **WHEN** the sandbox is running
- **THEN** its port is bound to `127.0.0.1` only

### Requirement: Reset helper
The repository SHALL provide `mongo/reset.sh`, which deletes the sandbox data volume and starts a fresh empty server. With `--load` it SHALL also load the course dataset. It SHALL print a usage text for `--help` and exit with status 2 for an unknown argument.

#### Scenario: Reset with data
- **WHEN** a member runs `mongo/reset.sh --load`
- **THEN** the sandbox is recreated empty and the dataset is loaded, so `ie6700-mongo status` shows every collection populated

#### Scenario: Reset without data
- **WHEN** a member runs `mongo/reset.sh`
- **THEN** the sandbox is running and the course database has no documents

### Requirement: Database helper
The repository SHALL provide `mongo/db.sh` with the commands `load`, `status`, `shell` and `check`. `shell` SHALL open `mongosh` on the course database inside the container. When the container is not running, every command SHALL print how to start it and exit with status 1.

#### Scenario: Shell into the database
- **WHEN** the sandbox is running and a member runs `mongo/db.sh shell`
- **THEN** `mongosh` opens with the course database selected

#### Scenario: Container not running
- **WHEN** the sandbox is stopped and a member runs `mongo/db.sh status`
- **THEN** the script prints how to start it and exits with status 1

### Requirement: Optional application container
The repository SHALL provide a `Dockerfile` and a Compose profile `app` that run the `ie6700-mongo` tool inside a container on the same network as the sandbox, so a member without a local Python installation can run every command with `docker compose run --rm app <command>`. The container SHALL reach the database by service name, not through the published port.

#### Scenario: Run a command without local Python
- **WHEN** the sandbox is running and a member runs `docker compose run --rm app ie6700-mongo status`
- **THEN** the status report is printed and the exit status is 0

### Requirement: Secrets and data stay out of the image
The build context SHALL exclude `.env`, `.venv`, caches and `.git`. Credentials SHALL be passed at run time through environment variables, never written into the image.

#### Scenario: No env file in the image
- **WHEN** the application image is built
- **THEN** no `.env` file is present in the image
