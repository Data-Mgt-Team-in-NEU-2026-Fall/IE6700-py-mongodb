## ADDED Requirements

### Requirement: Six unsolved problem briefs
The repository SHALL provide six problem briefs P1 to P6 under `docs/problems/`, covering item search and price overview, seller performance report, purchase request conversion funnel, pickup points and cross-campus transactions, conversation and message activity, and trust analysis of reviews and reports. Each brief SHALL follow `TEMPLATE.md` (business question, data needed, Python analysis, expected results, acceptance criteria), SHALL state its data needs as one aggregation over the MongoDB collections without giving the pipeline, and SHALL have the status `Not started`. The index `README.md` SHALL list all six with owner and status.

#### Scenario: Brief structure
- **WHEN** a member opens any of the six briefs
- **THEN** it has the five template sections, an unassigned or suggested owner, the status `Not started`, and no pipeline code

### Requirement: Expected results verified on the seed data
Every number in a brief's expected-results section SHALL be reproducible from the loaded seed data, and SHALL be recorded with the baseline date. The expected numbers SHALL be consistent with the MySQL variant wherever the question is the same.

#### Scenario: Number reproducible
- **WHEN** a maintainer runs the reference check for a brief's expected number on the loaded dataset
- **THEN** it produces the number stated in the brief

### Requirement: Stub modules with a fixed interface
For each problem there SHALL be one module under the analytics package with the command-line arguments already defined (for example a filter option and the validation that exits with status 2 on bad input), a pipeline placeholder, and `TODO` markers for the query, the analysis functions and the report. Running an unsolved module SHALL print one `error:` line saying the problem is not implemented yet and exit with status 3, never a traceback. No module SHALL contain a working pipeline or the analysis for its problem.

#### Scenario: Run an unsolved problem
- **WHEN** a member runs the P1 module before solving it
- **THEN** one `error:` line says the problem is not implemented, no traceback is printed, and the exit status is 3

#### Scenario: Unsolved stays unsolved
- **WHEN** the repository is delivered
- **THEN** no analytics module for P1 to P6 contains an aggregation pipeline or metric computation

### Requirement: Worked example
The repository SHALL provide one small worked example (`E0`, items per campus) with a brief, a module and tests, showing the module pattern: pipeline constant, fetch function, pure analysis functions, `main` and exit statuses. The example SHALL NOT overlap with the expected results of P1 to P6.

#### Scenario: Example runs
- **WHEN** a member runs the example on the loaded dataset
- **THEN** it prints items per campus summing to 40 and exits with status 0

### Requirement: Guide for members
`docs/problems/GUIDE.md` SHALL explain the steps: start the sandbox, load data, draft the pipeline in `mongosh`, write the module, write tests, run the opt-in problem test suite, and the checklist before submitting. It SHALL state the shared rules: one aggregation per problem, bound values only (no string-built queries or `$where`), read-only, analysis computed in Python, deterministic ordering with a tie-breaker.

#### Scenario: Guide covers the loop
- **WHEN** a member follows the guide for one problem
- **THEN** each step names a command that can be run and the file to edit

### Requirement: Problem tests are opt-in
Each problem SHALL have a test file with one assertion per expected number in its brief. These tests SHALL be marked `problems`, SHALL be excluded from the default test run and from CI, and SHALL run with `python -m pytest -m problems`. Running them before the problem is solved SHALL fail, and after a correct solution SHALL pass.

#### Scenario: Default run stays green
- **WHEN** a member runs `python -m pytest tests` on the delivered repository
- **THEN** no problem test is collected for execution and the run passes

#### Scenario: Opt-in run before solving
- **WHEN** `python -m pytest -m problems` runs on the delivered repository
- **THEN** every problem test fails because the problems are unsolved

### Requirement: Rules that every solution must keep
Documentation SHALL state that solutions are read-only against the database and must not alter `mongo/seed/`.

#### Scenario: Read-only rule is checkable
- **WHEN** a member finishes a problem and compares document counts before and after
- **THEN** the counts are equal
