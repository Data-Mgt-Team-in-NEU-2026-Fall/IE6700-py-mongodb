## ADDED Requirements

### Requirement: Connection settings from .env
The tool SHALL read the MongoDB connection string `MONGODB_URI` (form `mongodb://user:password@host:port`) and the database name `MONGODB_DATABASE`. It SHALL load a `.env` file from the current working directory, or from the repository root when none is there. `MONGODB_DATABASE` SHALL default to `seattle_marketplace` when it is not set. The repository SHALL provide `.env.example` whose defaults point at the Docker sandbox (`127.0.0.1`, port `27018`).

#### Scenario: Values read from .env
- **WHEN** `.env` contains `MONGODB_URI=mongodb://root:secret@127.0.0.1:27018` and neither variable is set in the environment
- **THEN** the tool connects to host `127.0.0.1`, port `27018`, as user `root`, using database `seattle_marketplace`

#### Scenario: Database name override
- **WHEN** `MONGODB_DATABASE=practice_db` is defined
- **THEN** every command reads and writes only the database `practice_db`

### Requirement: Environment overrides the file
A variable set in the process environment SHALL take precedence over the same variable in `.env`.

#### Scenario: CI-style override
- **WHEN** `.env` and the environment both define `MONGODB_URI` with different hosts
- **THEN** the tool uses the host from the environment

### Requirement: Fail early on missing or malformed configuration
When `MONGODB_URI` is missing or cannot be parsed, or its scheme is not `mongodb://`, the CLI SHALL exit with status 2 before contacting any server. The message SHALL say whether the value is missing or malformed and point to `.env.example`.

#### Scenario: No configuration
- **WHEN** neither `.env` nor the environment defines `MONGODB_URI`
- **THEN** the CLI exits with status 2 and tells the user to copy `.env.example` to `.env`

#### Scenario: Unsupported scheme
- **WHEN** `MONGODB_URI` starts with `mysql://`
- **THEN** the CLI exits with status 2 and states that only `mongodb://` is supported

### Requirement: Secrets are never displayed
Every message the tool prints, including connection errors and verbose output, SHALL show the password only as `***`.

#### Scenario: Connection failure message
- **WHEN** the server cannot be reached and the URI contains a password
- **THEN** the error message identifies host and port and shows `***` where the password would be
