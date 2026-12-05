# Prompts

This folder keeps the prompts and the OpenSpec documents that were used to generate the structure of this application. It is a record for the AI Usage section (4.2) of the NoSQL Implementation (MongoDB) milestone report, which also says who wrote which part. Nothing in this folder is needed to run the application.

It follows the same layout as the `Prompts/` folder of `IE6700-py` (the MySQL variant).

## What is here

```text
Prompts/
├── README.md                                  this file
├── prompts/                                   the prompts, exactly as they were sent
│   ├── 01-create-repository.md                our request: create this repository next to IE6700-py
│   ├── 02-propose-new-change.md               OpenSpec: create the change
│   ├── 03-propose-fast-forward-artifacts.md   OpenSpec: generate proposal, design, specs, tasks
│   ├── 04-implement-tasks.md                  OpenSpec: implement the tasks
│   ├── 06-keep-it-basic.md                    our constraint: only 5 days to learn MongoDB, keep the code basic
│   ├── 07-assignment-requirements.md          the NoSQL assignment text and our request to simplify
│   ├── 08-query-files.md                      our request: query files instead of code
│   └── 09-members-own-queries.md              our decision: Yuan's and Ed's queries are not implemented
└── openspec/                                  what OpenSpec generated from prompts 02 and 03
    ├── config.yaml                            workflow schema (spec-driven)
    └── complete-python-mongodb-project-with-docker-and-member-exercises/
        ├── proposal.md                        why, what changes, code change table
        ├── design.md                          design decisions
        ├── tasks.md                           the implementation checklist (as archived)
        └── specs/                             six capability specs
            ├── mongodb-connection-config/
            ├── mongodb-docker-sandbox/
            ├── mongodb-marketplace-dataset/
            ├── mongodb-course-cli/
            ├── member-practice-problems/
            └── mongodb-ci-validation/
```

Times are Pacific time. Prompts 02 to 04 consist of two parts: our change description (the text after `Change Description` in prompt 02 and prompt 03), and the standard OpenSpec workflow template that the tool adds around it. The other prompts are short requests typed by us; the Chinese ones also have an English translation. Only the prompts that shaped the code are kept here; the other messages of those sessions (Git, pull requests, short chat) are not.

## The order in which they were used

| Step | Prompt | Result |
| --- | --- | --- |
| 1 | `prompts/01` | The repository `IE6700-py-mongodb`, next to `IE6700-py` |
| 2 | `prompts/02` and `prompts/03` | `openspec/complete-python-mongodb-project-with-docker-and-member-exercises/` (proposal, design, tasks, six specs) |
| 3 | `prompts/04` | The base of the application: `pyproject.toml`, `src/ie6700_mongo/` (the `ie6700-mongo` command), the Docker sandbox, the seed data, `tests/` and `.github/workflows/`. **The six problems were left unsolved** (see the proposal: "leaving those problems unsolved") |
| 4 | `prompts/06` to `prompts/09` | The reduction to the size of the assignment: from 14 to 5 collections, and from code stubs to query files (`queries/*.yaml`) that are run and checked by `ie6700-mongo run` |

## How the specs map to the code

The OpenSpec change describes the first version: 14 collections, a `check` command and unsolved Python stubs for the six problems. Step 4 simplified it, so the code now differs from the specs in these places:

| Spec | Where it is implemented now | What changed in step 4 |
| --- | --- | --- |
| `mongodb-connection-config` | `src/ie6700_mongo/config.py`, `.env.example` | Same |
| `mongodb-docker-sandbox` | `docker-compose.yaml`, `Dockerfile`, `mongo/` | Same |
| `mongodb-marketplace-dataset` | `docs/DocumentModel.md`, `mongo/seed/*.json`, `src/ie6700_mongo/loader.py` | 14 collections reduced to 5 (43 documents); no validators or indexes; the `check` command and `checks.py` were removed |
| `mongodb-course-cli` | `src/ie6700_mongo/cli.py`, `src/ie6700_mongo/render.py` | Commands are now `load`, `status` and `run` |
| `member-practice-problems` | `docs/problems/`, `queries/*.yaml`, `src/ie6700_mongo/queries.py` | The Python stubs and the opt-in `problems` tests were replaced by query files with an `expect` block |
| `mongodb-ci-validation` | `.github/workflows/ci.yml`, `.github/workflows/mongo-validation.yml`, `tests/` | Same |
