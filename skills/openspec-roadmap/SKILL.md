---
name: openspec-roadmap
description: Manage a project's OpenSpec Roadmap across Changes when explicitly invoked or clearly requested. For a single Change, use the native OpenSpec workflow instead.
---

# OpenSpec Roadmap

Use this skill for an explicit `@openspec-roadmap` invocation (or the client's native syntax), or a clear request to manage a Roadmap. Do not introduce it into ordinary requirements discussions or a request to propose, implement, or archive one Change; use native OpenSpec for those.

Identify the target business worktree, read its applicable `AGENTS.md`, `openspec/roadmap.md`, related decisions and, when needed, numbered history under `openspec/roadmaps/archive/`. Reply in the user's language; write plans in the project's established language. A Chinese conversation about an English project therefore produces Chinese explanations and English plan text.

## Tools and evidence

Set `SKILL_DIR` to the directory containing this installed `SKILL.md` and `PROJECT` to the absolute path of the target business worktree. Locate resources relative to `SKILL_DIR`, never by searching parent directories or guessing a `roadmap` on PATH. Python 3.10+ is required. The `status` and `next` commands also require `openspec list --all --json` in the project environment.

```sh
python3 "$SKILL_DIR/scripts/roadmap" validate --root "$PROJECT" --json
python3 "$SKILL_DIR/scripts/roadmap" status --root "$PROJECT" --json
python3 "$SKILL_DIR/scripts/roadmap" next --root "$PROJECT" --json
```

Choose the appropriate read-only query. Check the exit code and `issues`: 1 means a plan error (report the file, line and IDs); 2 means a read or execution failure (check the path, Python and OpenSpec). Validation can succeed offline with a warning; it cannot establish actual progress. If OpenSpec records are unavailable, explain the limitation rather than guessing a recommendation.

The bundled [format reference](references/format.md) defines the syntax and evidence rules; [the example](assets/roadmap.md) is a fresh plan, not evidence of completed work.

## Query and planning

For a query, do not edit files or start or archive a Change. If the project has no `openspec/roadmap.md`, explain that it is missing and ask whether to plan; do not create it or start a Change.

When planning is authorized, read the project's conventions, existing specs, Changes and decisions, discuss goals, scope and dependencies, and write the agreed plan in the project's language. Run `validate` afterwards. Planning does not itself create or archive a Change.

Lead a recommendation with the current goal, recommended IDs and reasons. Preserve the order returned by `next`, distinguishing active work from planning candidates; explain key `blocked_by` IDs and their states. If there is no recommendation, distinguish completion, blocked work and missing or conflicting evidence that needs checking. Conclusions apply only to the queried worktree; verify the target branch and acceptance evidence when delivery is at issue.

## Authorized updates and closure

Change only planning content the user has authorized. Preserve historical IDs, existing evidence and valid decisions; dependencies reference Change IDs only. Explain downstream effects. If a goal is replaced, record a nonempty `Closed` reason and disposition, and use a new ID rather than reusing the old one. Closing an Initiative is not native Change archival.

Record `Outcome` only from existing acceptance evidence and cite that evidence. Checked tasks or an archive directory alone do not prove `passed`; report missing or conflicting conclusions. After any authorized edit, validate and report changed IDs, downstream effects and remaining warnings. Reuse valid decisions when scope is unchanged; do not invent extra approvals.

Initiative archival is manual: the agent may explain and check read-only but must not create archive files or move sections. A maintainer may move a complete section with nonempty `Closed` into `openspec/roadmaps/archive/M0.md`, retaining the original ID, fields, Changes and evidence; one Initiative per file, keep the main file, and never reuse historical IDs. Afterwards use `validate` and `status` to check cross-file dependencies and source `file` and `line`.

Moving an Initiative does not unlock dependencies. Dependents unlock only when exactly one matching OpenSpec Change record exists across active and archived records, that record is archived, its task count is nonzero and all tasks are completed, and the plan records `Outcome: passed`. A same-name active record and archive together produce `UNKNOWN` and do not unlock dependents.
