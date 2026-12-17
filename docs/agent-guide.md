# OpenSpec Roadmap · Agent operation guide

[English README](../README.md) · [Chinese README](../README.zh-CN.md) · [Install](#install) · [Planning and queries](#planning-and-queries) · [Store example](#try-the-store-example) · [Maintenance and migration](#maintenance-and-migration)

This guide is for coding Agents acting on user requests. **If asked only to install, stop after installation**; do not initialize OpenSpec, create a plan or write business-project configuration.

## Install

1. Identify the current Agent and any existing installation source. If it already loads this repository's `skills/` parent directory, keep the [source checkout](#maintenance-and-migration) setup rather than installing another copy. Check the source-specific migration instructions for an old version.
2. Check for Python 3.10+ and a working `openspec`. Roadmap uses only the Python standard library. OpenSpec installed through npm also needs Node.js. For `status` and `next`, `openspec list --all --json` must work in the target project. Without it, only static `validate` checks are available, with a warning. Report any missing dependencies.
3. By default, install at user scope for the current Agent only. Prefer [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md); **replace** `<agent-id>` before running, for example with `opencode` for OpenCode. If the target is unknown, ask first. Add other `-a` targets only on explicit user request.

```sh
npx skills add sleepiforest/openspec-roadmap --skill openspec-roadmap -g -a <agent-id>
```

Without Node.js or Skills CLI, obtain the complete `skills/openspec-roadmap/` directory from the [GitHub repository](https://github.com/sleepiforest/openspec-roadmap) and copy it to the current Agent's documented user-level skill directory. Keep the directory name and all contents. Running Roadmap itself requires neither Node.js nor a source checkout or a `roadmap` entry on `PATH`.

Check that the installation contains the following files, then report the actual location, missing dependencies and any reload needed. Other clients may also discover Skills in a shared directory.

```text
openspec-roadmap/
  SKILL.md
  LICENSE
  scripts/roadmap
  scripts/plan.py
  references/format.md
  assets/roadmap.md
```

## Planning and queries

Invoke the [Skill](../skills/openspec-roadmap/SKILL.md) using the client's native syntax. Communicate in the user's language and write plans in the target project's language. Do not edit files for a query; if the plan is missing, ask whether to plan. When explicitly authorized to create one, first read project conventions, specifications, existing Changes and relevant decisions; discuss goals, delivery scope and dependencies, then write and validate the plan. Use native OpenSpec workflows for proposing, implementing and archiving a single Change.

## Try the store example

When the user wants to try it, create this UTF-8 `openspec/roadmap.md` in a separate OpenSpec example project without an existing Roadmap. Changes need not be created beforehand.

```markdown
# Roadmap

Goal: Let merchants run a store online.

## M0: V1 online transactions
- Priority: P0

Customers can complete a purchase independently. Merchants handle shipping and refunds manually for now.

### M0.1: browse-products
Customers can view products and prices.

### M0.2: place-order
- Depends on: M0.1

Customers can select products, enter a delivery address and submit an order.

### M0.3: pay-order
- Depends on: M0.2

Customers can pay for an order and see the payment result.
```

**IDs express dependencies; names link to OpenSpec.** For example, `M0.3` (payment) depends on `M0.2` (ordering). The `pay-order` name can be planned before creating its matching Change when ready to implement it.

### From requirement to task

When asked to work on payment, use the target project's OpenSpec workflow. In the default `spec-driven` workflow, `M0.3` maps to:

```text
openspec/
  roadmap.md                 # M0.3: pay-order and its dependencies
  changes/pay-order/
    proposal.md              # purpose and scope
    specs/                   # behavior added or changed
    design.md                # technical design when needed
    tasks.md                 # implementation tasks and completion
  specs/                     # current project specifications
```

For example, `openspec/changes/pay-order/tasks.md` might include:

```markdown
- [ ] 1.1 Show the order number and amount due on the payment page
- [ ] 1.2 Update the order status after successful payment
- [ ] 1.3 Verify repeated clicks on the payment button do not charge twice
```

Maintain tasks only in the Change. Check OpenSpec records for progress rather than copying task lists or counts into Roadmap. When goals change, preserve existing IDs and valid decisions, explain what continues, is handed off or stops, and identify affected downstream work.

## Run the read-only CLI

Set `SKILL_DIR` to the directory containing the loaded `SKILL.md` and `PROJECT` to the absolute target worktree root, not its `openspec/` subdirectory. Choose commands according to the user's intent:

```sh
SKILL_DIR="/path/to/installed/openspec-roadmap"
PROJECT="/path/to/your/project"
python3 "$SKILL_DIR/scripts/roadmap" validate --root "$PROJECT" --json
python3 "$SKILL_DIR/scripts/roadmap" status --root "$PROJECT" --json
python3 "$SKILL_DIR/scripts/roadmap" next --root "$PROJECT" --json
```

| Command | Purpose |
| --- | --- |
| `validate` | Check format, duplicates, missing references and cycles. Without OpenSpec, static checks still run with a warning. |
| `status` | List states and unmet direct dependencies. |
| `next` | Rank work to start or continue; explain when nothing is ready. |

With no same-name OpenSpec records, `next` recommends only `M0.1` (browsing). `status` shows `M0.2` waiting on `M0.1` and `M0.3` waiting on `M0.2`. See also the bundled [CSV example](../skills/openspec-roadmap/assets/roadmap.md) and [format reference](../skills/openspec-roadmap/references/format.md).

From the source repository root, use `./roadmap` with the same arguments. `--root` defaults to the current directory. Without `--json`, the tool's own messages are in English; project text and external errors are not translated.

## Format and dependencies

- Start an Initiative with `## M0: Title` and a required `- Priority: P0`. P0 ranks highest, P3 lowest; ties favor work in progress, then document order.
- Use `### M0.1: change-name` for a Change. Keep IDs unique and stable; Initiative numbers start at 0 and Change numbers at 1, without leading zeros. Use the OpenSpec name without an archive date.
- Optional `- Depends on: M0.1, M1.2` requires all listed Changes, even across Initiatives. Reference Change IDs only; headings and fields start at the left margin and use ASCII colons.
- Cite existing acceptance evidence and record the result with `- Outcome: passed`, `failed`, `stopped` or `superseded`. A dependency clears only when **exactly one matching record exists across active Changes and archives, that record is archived, it has at least one task, all tasks are complete, and the outcome is `passed`**. An active Change and archive with the same name yield `UNKNOWN`, not an unlocked dependency.
- Put `- Closed: reason and follow-up` before the first Change when closing an Initiative. Closing stops scheduling; it can remain in the main file. Neither closing nor Initiative archiving accepts or archives an OpenSpec Change.

## Manually archive an Initiative

A person decides whether and when to archive and performs the move; the Agent only explains and checks read-only, without creating archives or moving content. To move the closed M0 in [the example](../examples/roadmap.md):

1. Ensure M0 has a nonempty `Closed` field and records its conclusion, evidence and follow-up. Create `openspec/roadmaps/archive/` if needed.
2. Cut the complete M0 section from `openspec/roadmap.md`, from `## M0: ...` to the next `##` heading or the end of the file, and paste it into `openspec/roadmaps/archive/M0.md`. Each `.md` file holds one Initiative and uses its original ID as filename.
3. Run the installed script with `validate` and `status` and `--root "$PROJECT"` as above. Keep the main file even after moving the last Initiative; it can contain just the title. Use a fresh ID for the next Initiative.

Existing single-file plans remain valid. Keep the main file and archives, including symlink targets, inside the project worktree. The CLI checks IDs, names and dependencies across both. `status --json` shows the source file and line of historical entries; `next` never recommends work from closed Initiatives.

See [this project's plan](../openspec/roadmap.md), a [cross-initiative example](../examples/roadmap.md), [design notes](design.md) and [upstream discussions](references.md). Copying an example does not copy its archive records.

## Automation

With `--json`, stdout contains one JSON object and logs go to stderr. `issues` contains diagnostics; query `items` include `state`, `created`, `blocked_by`, `file` and `line`, including for history; `next` lists IDs in recommendation order. Results describe only the selected worktree, not whether a branch has merged.

`READY` and `IN_PROGRESS` are eligible. `BLOCKED` means a prerequisite is unmet. `REVIEW` calls for checking the archive and outcome; `UNKNOWN` indicates conflicting or missing evidence. Only `DONE` satisfies a dependency. An empty `next` list does not imply success.

Exit codes: `0` success, possibly with warnings; `1` invalid plan; `2` usage, file or query environment error. Automation should read structured fields rather than matching messages.

## Maintenance and migration

Identify the source and actual path before changes: an unrelated Skill may also be named `roadmap`. Preserve local changes before replacing a directory.

- **Source checkout:** If the Agent already searches this repository's `skills/` parent directory, keep that configuration; no uninstall or second copy is needed. Only after the referenced main worktree is updated, reload if needed and switch `@roadmap` to `@openspec-roadmap`; there is no old Skill alias. Updating a separate task worktree does not update the referenced checkout. Update references to the old child directory or single file to the new path. `./roadmap`, project plans and historical archives remain unchanged.
- **Skills CLI:** Update this user-level Skill with `npx skills update openspec-roadmap -g`. Before removing either name or migrating old `roadmap`, inspect **every same-named path the command could affect**, including old Agent directories and shared directories, their symlinks and targets; verify each source and impact. `skills remove` cleans by name and Agent, including shared paths, and cannot restrict removal by source. Only if all affected paths are confirmed safe, remove with `npx skills remove openspec-roadmap -g -a <agent-id>`, replacing the placeholder with the identified Agent; for the verified old name use `roadmap` instead, then install the new name. If paths conflict or scope is unclear, do not use CLI remove or bulk removal by name: handle only old paths confirmed to belong to this tool, preserving other sources and shared targets. If ownership or impact cannot be confirmed, stop.
- **Manual copy:** Check shared-directory impact, then replace or remove only the identified complete Skill directory at its actual user-level location. Verify an old copy's origin before replacing it with the complete new directory; reload as needed.

To roll back, restore the previously saved complete version by the same installation method or restore the previous source checkout reference; do not mix instruction and script versions. Do not delete business plans, archives, unrelated Skills or configuration.

### Source checkout configuration

Add this repository's `skills` directory to the `skills` array in your [OpenCode configuration](https://opencode.ai/docs/skills/#sources), keeping existing entries:

```json
{
  "skills": ["/path/to/openspec-roadmap/skills"]
}
```

The entry point is [SKILL.md](../skills/openspec-roadmap/SKILL.md); copying just that file leaves the CLI behind.

## Development checks

Run from the repository root. Python tests use isolated fixtures; the last command checks OpenSpec specifications and Changes, not Roadmap dependencies.

```sh
python3 -m unittest discover -s tests
openspec validate --all --strict
```

## License and contact

[MIT](../LICENSE) · Copyright (c) 2026 Jacky Lian · jacky@sleepingforest.cn
