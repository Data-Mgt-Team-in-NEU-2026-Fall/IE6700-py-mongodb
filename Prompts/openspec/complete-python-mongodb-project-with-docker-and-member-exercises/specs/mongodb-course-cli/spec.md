## ADDED Requirements

### Requirement: Cross-platform installation
The project SHALL install into a project-local virtual environment on Linux, macOS and Windows with Python 3.10 or later, and SHALL provide the command `ie6700-mongo` and the module entry `python -m ie6700_mongo`. The README SHALL give setup steps for bash or zsh, PowerShell and cmd. The tool SHALL NOT need Docker, Bash or `mongosh` to run; Docker is only the way to start the sandbox.

#### Scenario: Install and start
- **WHEN** a member follows the README setup steps on any supported platform
- **THEN** `ie6700-mongo --help` lists `load`, `status` and `check`, and `python -m ie6700_mongo --help` prints the same

### Requirement: Command surface
The CLI SHALL provide `load`, `status` and `check` and a `--version` flag. `status` and `check` SHALL accept `--format table|json|csv`. With `json` or `csv`, only data SHALL be written to standard output and progress and diagnostics SHALL go to standard error.

#### Scenario: Machine-readable output
- **WHEN** `ie6700-mongo status --format json` runs
- **THEN** standard output is one valid JSON document and standard error holds no data rows

#### Scenario: Unknown command
- **WHEN** an unknown command is given
- **THEN** a usage message is printed and the exit status is 2

### Requirement: Exit statuses
The exit status SHALL be 0 on success, 1 on a database, connection, load or verification failure, and 2 on a usage or configuration problem.

#### Scenario: Server not running
- **WHEN** the sandbox is stopped and `status` runs
- **THEN** the message names host and port, the password is shown as `***`, and the exit status is 1

### Requirement: Supported server versions
The CLI SHALL check the server version before any command and fail with status 1 for MongoDB older than 6.0, naming the sandbox as the supported way to run MongoDB 8.0.

#### Scenario: Old server
- **WHEN** the server reports version 4.4
- **THEN** the CLI exits with status 1 and names the required version

### Requirement: Seed folder discovery
The CLI SHALL find the seed folder from an installed package and from a source checkout. When it cannot, it SHALL exit with status 1, and the `IE6700_SEED_DIR` environment variable SHALL be honoured as an override.

#### Scenario: Override
- **WHEN** `IE6700_SEED_DIR` names a folder holding the seed JSON files
- **THEN** `load` reads the seed from that folder
