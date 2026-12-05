# Prompt 2: Create the change (OpenSpec propose)

- **When:** 2026-12-02 14:34 (Pacific time)
- **Stage:** Proposal. Creates the change directory and shows the first artifact template.
- **Source:** The change description is the part after `Change Description`; the rest is the OpenSpec workflow template that the tool added.

The text below the line is the prompt exactly as it was sent, without edits.

---

``````text
**Input**: The workflow context provides the change name (kebab-case), OR a description of what the user wants to build.

**Change Name**: complete-python-mongodb-project-with-docker-and-member-exercises
**Change Description**: Complete the Python MongoDB Project with Docker and Member Exercises: ## Involved Repositories

### Repos

| Repository Name | Path | Edit Permission | Purpose |
| --- | --- | --- | --- |
| IE6700-py | repos/IE6700-py | - | Reference the Python/MySQL project and its commit history for familiar patterns. |
| IE6700-py-mongodb | repos/IE6700-py-mongodb | [editable] | Complete the Python/MongoDB project, add Docker support, and provide starter problems for members to solve. |

## Context

Use the Python/MySQL project as a reference for the Python/MongoDB project. Review the commit history to identify familiar patterns and ideas that fit the MongoDB project.

## Problem

The Python/MongoDB project needs to be filled out, including Docker support and basic unsolved problems that members can work on.

## Solution

Review the Python/MySQL project and its commit history, then complete the Python/MongoDB project in a similar, familiar style. Add Docker support and basic problems for members to solve, leaving those problems unsolved.

## Impact

Members will have a more complete Python/MongoDB project they can run with Docker and use to practice solving problems.

**No Background Research Constraint**:
- You MUST NOT perform background research. Do NOT spawn sub-agents, and do NOT use any out-of-session retrieval or generation mechanism to gather or produce content.
- You MUST NOT delegate artifact generation to sub-agents or any detached generation path.
- The proposal result MUST be generated directly in the current session, using only the context already present in the conversation.
---
**Stage Boundary Constraint (strictly exclusive)**:
- You are in the "proposal generation" stage. You may only create or update proposal artifacts under `changeRoot`, the change directory the CLI resolves.
- You MUST NOT execute the implementation: do NOT modify, add, or delete any source code, configuration, test, or documentation files (proposal artifacts excepted), do NOT run build, test, or migration commands to land the change, do NOT tick tasks in tasks.md as `- [x]`, and do NOT run `openspec instructions apply` or any implementation flow.
- You MUST NOT execute archiving: do NOT run `openspec archive`, do NOT move the change directory into `openspec/changes/archive/`, and do NOT sync delta specs into `openspec/specs/`.
- You MUST NOT perform Git commit-style operations: do NOT run `git add`, `git commit`, or `git push`, and do NOT create a PR.
- Proposal artifacts describe only the implementation of the change itself: proposal, design, specs, and tasks MUST NOT contain requirements or tasks beyond implementation, such as archiving the change, syncing main specs, committing or pushing code, creating a PR, deploying, or releasing. Those belong to later, separate stages that the user triggers independently.
- Exception: only when the change itself is about modifying archive, sync, Git, or release logic (for example, editing prompts like this one) may these be referenced as **descriptive content**, never as tasks to be executed by this change.
---
Start a new change using the experimental artifact-driven approach.
## Planning Directions For This Run
Apply the following planning directions for this generation run:
- Change map: include structured file-impact views so readers can immediately see which files or modules change, why they change, and where the implementation work lands. Typical outputs: a proposal code change table plus a design code change inventory.

### `change-map` direction
If enabled, `proposal.md` should include a structured code change table, and `design.md` can expand it into a more detailed inventory.
**Example Code Change Table**:
| File Path | Change Type | Change Reason | Impact Scope |
|-----------|-------------|---------------|--------------|
|           |             |               |              |
**Example Detailed Code Change Inventory**:
| File Path | Change Type | Change Description | Affected Module |
|-----------|-------------|-------------------|-----------------|
|           |             |                   |                 |
- Interaction flow: include Mermaid flowcharts when they clarify how users, data, or system states move through the proposal. Typical outputs: proposal interaction flows and design data-flow diagrams.

### `flowchart` direction
If enabled, include Mermaid flowcharts when they help explain interaction steps or design data flow. Choose the diagram type that fits the content: a flowchart for steps and data flow, a state diagram for status lifecycles, an ER diagram for data-model changes, and a flowchart with subgraphs for traceability from requirement to decision to task in `design.md`.

**Mermaid authoring and accuracy rules** (apply to every diagram in this proposal):
- Type: use a flowchart for steps and data flow, a sequence diagram for ordered calls between parties, a state diagram for lifecycle or status changes, and an ER diagram for data-model changes. Draw a diagram only when it clarifies the proposal.
- Syntax: quote any label that contains special characters such as brackets, parentheses, colons, slashes or quotes. Labels are plain text with no HTML. Keep each diagram to about 15 nodes and split a larger one.
- Theme: do not set a theme, `%%{init}`, `style` or `classDef` colours. The application themes every diagram from its own tokens.
- Language: write labels in the language of the proposal content. Keep identifiers, file paths and protocol literals such as `POST /api/auth/login` unchanged.
- Names: use the same names as the code change table and the specs. Mark a component that does not exist yet with `(new)` in its label.
- Caption: give each diagram a one-line caption that says what it asserts and which section it supports.

**Example Mermaid Interaction Flow**:
```mermaid
sequenceDiagram
    participant U as User
    participant UI as Login Screen
    participant API as Backend API
    participant DB as Database
    U->>UI: Click login button
    UI->>API: POST /api/auth/login
    API->>DB: Verify credentials
    DB-->>API: Return user info
    API-->>UI: Return auth result
```
**Example Data Flow Diagram**:
```mermaid
flowchart TD
    A[User Input] --> B[Validate Request]
    B -->|Validation Failed| C[Return Error]
    B -->|Validation Success| D[Process Business Logic]
    D --> E[Update Database]
    E --> F[Return Success Response]
```
**Example Status Lifecycle** (stateDiagram-v2, for a status with a trigger on every move):
```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Proposed : submit
    Proposed --> Approved : accept
    Proposed --> Draft : request changes
    Approved --> Applied : apply
    Applied --> [*]
```
*Caption: every status move has a named trigger and no state is unreachable. Supports the Decisions section.*

**Example Data Model Change** (erDiagram, for keyed relationships):
```mermaid
erDiagram
    PROPOSAL ||--o{ PLANNING_DIRECTION : "selects"
    PLANNING_DIRECTION ||--o{ FRAGMENT : "is written as"
    FRAGMENT {
        string direction_id PK, FK
        string locale PK
    }
```
*Caption: a fragment is keyed by its direction and locale, and each direction selects its fragments. Supports the Data Model section.*

**Example Requirement-to-Task Traceability** (flowchart with subgraphs):
```mermaid
flowchart LR
    subgraph SPEC["Requirements"]; R1["Preview shows diagram"]; R2["Source stays reachable"]; end
    subgraph DEC["Decisions"]; D1["D1 render by syntax"]; end
    subgraph TASK["Tasks"]; T1["2.3 PreviewSnippet"]; T2["2.4 replace pre blocks"]; end
    R1 --> D1 --> T1
    R2 --> D1 --> T2
```
*Caption: every requirement reaches a decision and a task; a requirement without an arrow to a task is a gap. Supports the Traceability section.*

**Example Cross-Repository Data Flow** (flowchart LR, one subgraph per repository):
```mermaid
flowchart LR
    subgraph LIBS["repos/Hagicode.Libs"]; PROV["Provider question event (new)"]; end
    subgraph CORE["repos/hagicode-core"]; SVC["Session service"]; end
    subgraph WEB["repos/web"]; UI["Question card"]; end
    PROV -->|"question event"| SVC -->|"realtime push"| UI
```
*Caption: a question raised by a provider reaches the card only through the session service. Supports the Interaction section.*
- Prototype: when UI changes are involved, include an ASCII interface prototype in the proposal artifact so layout, controls, and interaction shape are visible early.

### `prototype` direction
If enabled and the proposal changes UI, include an ASCII interface sketch in `proposal.md`.
**Example ASCII UI Prototype**:
```
┌─────────────────────────────────────────┐
│ User Login                         [×] │
├─────────────────────────────────────────┤
│  Email Address *                       │
│ ┌─────────────────────────────────────┐ │
│ │ user@example.com                   │ │
│ └─────────────────────────────────────┘ │
│  Password *                            │
│ ┌─────────────────────────────────────┐ │
│ │ ••••••••••••••••••••••••••••••••  │ │
│ └─────────────────────────────────────┘ │
│            [Login] [Register]            │
└─────────────────────────────────────────┘
```
- Repository scope: use the authoritative repository scope contract supplied for this run. For proposal.md, preserve its confirmed entries and permission markers exactly; do not infer repositories or permissions.
## Repository Scope Contract
The `repository-scope` direction is active. The authoritative contract below governs the single proposal repository section.
This repository scope comes from the current session's structured `targetRepositories` metadata and is the sole authority for permissions.
In `proposal.md`, generate exactly one `## Involved Repositories` section; do not generate this section in other artifacts.
That section must use these fixed columns: `| Repository Name | Path | Edit Permission | Purpose |`.
`[editable]` means confirmed `write` and `-` means confirmed `read`. Do not rewrite, upgrade, downgrade, or infer any permission, and do not add repositories not listed here.
Confirmed repository entries:
| Repository Name | Path | Edit Permission | Purpose |
| --- | --- | --- | --- |
| IE6700-py-mongodb | repos/IE6700-py-mongodb | [editable] | Current change context |
| IE6700-py | repos/IE6700-py | - | Current change context |
## Proposal Content Language
Generate all natural-language proposal content in `en-US`. Preserve code identifiers, file paths, commands, and protocol literals exactly when technical syntax requires them.
## Steps
**Store:** When a standalone store is selected for this run, append `--store <id>` to every `openspec` command in these steps. Otherwise add no `--store` flag.
1. **If no input provided, use reasonable defaults**
   If `changeDescription` or `changeName` is provided in the input context, use it.
   - Ask the user: "What change do you want to work on? Describe what you want to build or fix."
   - From their description, derive a kebab-case name (e.g., "add user authentication" → `add-user-auth`)
   **IMPORTANT**: Do NOT proceed without understanding what the user wants to build.
2. **Determine the workflow schema**
   Use the default schema (omit `--schema`) unless the user explicitly requests a different workflow.
   **Use a different schema only if the user mentions:**
   - A specific schema name → use `--schema <name>`
   - "show workflows" or "what workflows" → run `openspec schemas --json` and let them choose
   **Otherwise**: Omit `--schema` to use the default.
3. **Check the project root**
   ```bash
   openspec list --json
   ```
   Read `root` before the first write. A root object means the project is set up. `root: null` means it is not: there is no `openspec/` root here, and `openspec new change` would create one as a side effect.
   - **Auto-selected** (you chose OpenSpec yourself, without the user naming it): stop using OpenSpec and answer the request normally, without mentioning OpenSpec setup.
   - **Explicit OpenSpec request** (the user named OpenSpec): stop before writing. Ask how to proceed: set this project up (`openspec init`), target a store they already have (`--store <id>`), or continue without OpenSpec for this request. Wait for their answer.
   Never create the root as a side effect: do not run `openspec init` until the user asks for it, do not hand-create `openspec/` files, and do not let `openspec new change` create one.
4. **Create the change directory**
   ```bash
   openspec new change "<name>"
   ```
   Add `--schema <name>` only if the user requested a specific workflow.
   This creates a scaffolded change in the planning home the CLI resolves (`planningHome`), with the selected schema. Never create the change directory by hand.
5. **Show the artifact status**
   ```bash
   openspec status --change "<name>" --json
   ```
   Use the returned `planningHome`, `changeRoot`, `artifactPaths` and `nextSteps` instead of assuming repo-local paths. This shows which artifacts need to be created and which are ready (dependencies satisfied).
6. **Get instructions for the first artifact**
   The first artifact depends on the schema. Check the status output to find the first artifact with status "ready".
   ```bash
   openspec instructions <first-artifact-id> --change "<name>"
   ```
   This outputs the template and context for creating the first artifact.
## Output format
After completing the steps, summarize:
- Change name and location
- Schema/workflow being used and its artifact sequence
- Current status (0/N artifacts complete)
- The template for the first artifact
- Prompt: "Ready to create the first artifact? Continue the artifact creation flow, or just describe what this change is about and I'll draft it."
Report the outcome under this heading, with the labeled key facts first:
```
## Change Created
**Change:** <change-name> (`openspec/changes/<change-name>/`)
**Schema:** <schema-name>
**Progress:** 0/<N> artifacts complete
**Next artifact:** <first-artifact-id>
### Assumptions (if any)
- **Assumption:** <one sentence>
  - **Reason:** <one sentence>
  - **Impact:** <one sentence>
### Next step
<one sentence: the next action, for example creating the first artifact>
```
## Guardrails
- Do NOT create any artifacts yet - just show the instructions
- Do NOT advance beyond showing the first artifact template
- Create the change only through `openspec new change`; never create its directory by hand
- If the name is invalid (not kebab-case), ask for a valid name
- If a change with that name already exists, suggest continuing that change's artifact creation flow
- Pass --schema if using a non-default workflow
``````
