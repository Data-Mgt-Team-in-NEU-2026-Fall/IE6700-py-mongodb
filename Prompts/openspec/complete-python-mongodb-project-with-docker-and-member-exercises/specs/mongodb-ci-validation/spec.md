## ADDED Requirements

### Requirement: Unit tests on three operating systems
A GitHub Actions workflow SHALL install the project into a `.venv` and run the unit tests on Ubuntu, Windows and macOS with Python 3.10 and 3.13, on every push and pull request. It SHALL check that `ie6700-mongo --help` and `python -m ie6700_mongo --help` start. No database is available in this workflow, so integration tests SHALL be skipped rather than failed.

#### Scenario: Matrix run
- **WHEN** a push is made
- **THEN** six jobs (three systems by two Python versions) install the project and pass the unit tests

#### Scenario: No database configured
- **WHEN** `MONGODB_URI` is not set
- **THEN** integration tests are reported as skipped

### Requirement: Integration tests against MongoDB
A second workflow SHALL start a MongoDB 8.0 service container with authentication, load the dataset, and run the integration tests: document counts per collection, the 14 data-health checks, and the example module. It SHALL fail when a count or check differs from `tests/expected/`.

#### Scenario: Counts verified
- **WHEN** the integration workflow runs on the delivered seed data
- **THEN** all 14 collection counts match the expected file and `check` reports 14 PASS

### Requirement: Problem tests are not run in CI
Neither workflow SHALL run tests marked `problems`, so that unsolved problems do not break the build.

#### Scenario: Unsolved problems
- **WHEN** both workflows run on the delivered repository
- **THEN** both succeed and no problem test appears in their results
