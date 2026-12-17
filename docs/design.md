# Managing multiple OpenSpec Changes with a Roadmap

An OpenSpec Change covers an individual delivery; a Roadmap records the shared goal, priority, decisions and dependencies across Changes. The project owns `openspec/roadmap.md` and optional manually archived Initiative history. OpenSpec does not automatically read those files. See the bundled [format reference](../skills/openspec-roadmap/references/format.md) for the authoritative syntax and [upstream references](references.md) for the evidence behind this approach.

When a requirement takes several deliveries, the owner needs to know what this round should achieve, what can proceed now, and how to close it if the goal changes. Change-level dependencies and shared decisions make that visible without requiring manually synchronized task status.

## Design boundaries

One long-lived plan uses Initiatives as milestones and Changes as concrete work. The CLI reads the plan, history and OpenSpec records; it does not write or synchronize state, scan branches, aggregate projects, or change the native OpenSpec lifecycle. The agent explains results and only edits a plan with authorization. The owner decides goals, trade-offs and acceptance.

## One plan, optional history

| Approach | Benefit | Trade-off |
| --- | --- | --- |
| Keep every Initiative in the main file | Priorities, constraints and dependencies are visible in one place; the original single-file format remains valid. | Current goals become harder to find as history grows. |
| Move closed Initiatives to optional history | Keeps the current plan focused while preserving cross-round references. | A person must maintain the moves and related links. |

The main file remains `openspec/roadmap.md`; optional history lives in `openspec/roadmaps/archive/M0.md` and similarly numbered files. `Closed` removes an Initiative from scheduling, but its section can remain in the main file. A person decides whether to move it. The read-only CLI checks IDs, references and cycles across both locations.

## Workflow and evidence

```mermaid
flowchart TD
    A[Owner and agent align goals and trade-offs] --> B[Record the agreed plan in the project Roadmap]
    B --> C[Check dependencies and existing results against history and OpenSpec]
    C --> D{Can the next Change proceed?}
    D -->|Yes| E[Create or continue the Change using the native workflow]
    E --> F[Review acceptance results and evidence]
    F --> C
    D -->|Prerequisite missing| G[Explain the gap or suggest an alternative]
    D -->|Goal achieved or stopped| H[Record the outcome and disposition of remaining work]
    H --> I[Owner may manually archive the closed Initiative]
```

```mermaid
flowchart TD
    Owner[Owner] -->|Goals and priorities| Agent[Agent]
    subgraph Project[Business project worktree]
        R[openspec/roadmap.md]
        H[Optional Initiative history]
        S[OpenSpec Changes and archives]
        V[Acceptance records and deliverables]
    end
    Agent <-->|Authorized plan maintenance| R
    S --> Native[Native OpenSpec CLI]
    Native --> Tool[Read-only Roadmap CLI]
    R --> Tool
    H --> Tool
    Tool -->|Progress, dependencies and source locations| Agent
    V -->|Acceptance evidence| Agent
    Agent -->|Recommendation and reasons| Owner
```

The CLI compares the main plan and history with OpenSpec records; acceptance records and deliverables provide separate evidence for the agent and owner. A completed task list or archive alone is not acceptance.

| Information | Authoritative location |
| --- | --- |
| Goals, priorities, shared decisions, Change dependencies, closure | Project Roadmap or its Initiative history |
| Implementation, tasks and acceptance | The relevant OpenSpec Change and project specifications |
| Research and deliverables | Existing project documents, linked from the Roadmap |

Align the goal and completion conditions, plan stable IDs and dependencies, and use the read-only CLI to check what can be continued. Acceptance evidence determines the outcome; close an Initiative with a reason and disposition when finished, stopped or replaced. A human can then move its complete closed section to history. Closing or moving an Initiative is distinct from archiving and accepting a Change.

## Examples

The [fresh distribution example](../skills/openspec-roadmap/assets/roadmap.md) has no prerequisite history: with no same-name OpenSpec records, M0.1 is recommended and M0.2 is blocked on M0.1. Copying the plan never copies acceptance evidence. M0.2 becomes eligible only when exactly one matching M0.1 OpenSpec record exists across active and archived records, that record is archived, its task count is nonzero and all tasks are completed, and the plan records `Outcome: passed` based on acceptance evidence. A same-name active record and archive together yield `UNKNOWN` and do not unlock M0.2.

The [historical export exercise](../examples/roadmap.md) retains a closed M0 and its dependent M1 and M2. Its format comparison found CSV usable and JSON unusable; accepting the comparison does not prove JSON support. M1.2 waits for M1.1 to be accepted and archived, even if tasks are checked on a task branch. If delivery changes to API-only, close M1 as superseded, explain the disposition of M1.2 and reuse the accepted interface in a new Initiative.

The historical Markdown alone does not include the matching OpenSpec archives; without those records its `passed` outcome cannot unlock M1.1. A human can practice history extraction by moving the entire closed M0 section into `openspec/roadmaps/archive/M0.md`, preserving all fields and evidence, leaving the main file in place, then checking validation and source locations.
