# OpenSpec Roadmap

**English** · [简体中文](README.zh-CN.md)

Find the next [OpenSpec](https://github.com/Fission-AI/OpenSpec) change you can work on. One long-lived Roadmap tracks business milestones as Initiatives and specific requirements as Changes. This independent, read-only CLI checks the main plan and optional Initiative history against actual tasks and OpenSpec archives. It does not create, edit, move, or archive them.

## Quick start

Use Python 3.10+ with the standard library. `status` and `next` also need the `openspec` CLI on `PATH` (tested with 2.3.0). Keep the `roadmap` executable beside `plan.py`. Try this repository's own plan from the repository root:

```sh
./roadmap validate
./roadmap status
./roadmap next
```

| Command | What it tells you |
| --- | --- |
| `validate` | Finds malformed declarations, duplicates, missing references, and cycles. If OpenSpec is unavailable, static checks still run with a warning. |
| `status` | Lists all changes, their states, and unmet direct dependencies. |
| `next` | Ranks work you can start or continue. If nothing is ready, it explains why. |

Human-readable diagnostics are in Chinese. Use `--json` for machine-readable states and IDs.

## Use it in another project

In an existing OpenSpec project, create `openspec/roadmap.md` in UTF-8:

```markdown
# Roadmap

## M0: Ship CSV export
- Priority: P0

Users can download the filtered rows. The row count must match the filtered view.

### M0.1: export-filtered-csv

### M0.2: download-csv
- Depends on: M0.1
```

With no matching changes yet, `M0.1` is a candidate to plan and `M0.2` is blocked. Create the corresponding OpenSpec changes when you are ready to work on them.

From this tool's directory, point `--root` at the target worktree root, **not** its `openspec/` subdirectory. It defaults to the current directory.

```sh
PROJECT=/path/to/your/project
./roadmap validate --root "$PROJECT"
./roadmap status --root "$PROJECT" --json
./roadmap next --root "$PROJECT"
```

### Format and dependency rules

- Start an initiative with `## M0: Title` and a required `- Priority: P0` line. P0 ranks highest and P3 lowest. Ties favor work in progress, then document order.
- Use `### M0.1: change-name` for each change. Keep IDs unique and stable. Initiative numbers start at 0 and change numbers at 1, without leading zeros. Use the OpenSpec name without its archive date.
- Optional `- Depends on: M0.1, M1.2` requires **all** listed changes, even across initiatives. Reference change IDs only. Write headings and fields at the left margin with ASCII colons.
- Record the verified result with `- Outcome: passed`, `failed`, `stopped`, or `superseded`. A dependency clears only when **one matching archive has at least one task, all tasks are complete, and the outcome is `passed`**.
- To retire an initiative, put `- Closed: reason and follow-up` before its first change. Closing stops scheduling; it may remain in the main file. Neither closing nor Initiative archiving approves or archives an OpenSpec Change.

### Manually archive an Initiative

You decide whether and when to archive an Initiative. To move the closed M0 in [the example](examples/roadmap.md) by hand:

1. Ensure M0 has a nonempty `Closed` field and records its conclusion, evidence and follow-up. Create `openspec/roadmaps/archive/` if needed.
2. Cut the entire M0 section from `openspec/roadmap.md`, starting at `## M0: ...` and stopping before the next `##` heading or at the end of the file. Paste it into `openspec/roadmaps/archive/M0.md`. Each `.md` file holds one Initiative and takes its original ID as the filename.
3. Run `roadmap validate` and `roadmap status` from the project root. Keep the main file even after moving the last Initiative. It can contain just the title until you add a new Initiative with a fresh ID.

Existing single-file plans remain valid. Keep the main file and archives inside the project worktree, including any symlink targets. The CLI checks IDs, names and dependencies across the main file and history. `status --json` shows the source file and line of each historical entry. `next` never recommends work from closed Initiatives.

See [this project's plan](openspec/roadmap.md), a [cross-initiative example](examples/roadmap.md), [design notes](docs/design.md), and [upstream discussions](docs/references.md). Copying the example does not copy its archive records.

## Automation

With `--json`, stdout contains one JSON object and logs go to stderr. Check `issues` for diagnostics. For queries, `items` includes `state`, `created`, `blocked_by`, `file`, and `line`, including for history; `next` lists IDs in recommendation order. Results describe only the selected worktree, not whether a branch has merged.

`READY` and `IN_PROGRESS` are eligible. `BLOCKED` means a prerequisite is unmet. `REVIEW` calls for checking the archive and outcome; `UNKNOWN` indicates conflicting or missing evidence. Only `DONE` satisfies a dependency. An empty `next` list does not imply success.

Exit codes: `0` success, possibly with warnings; `1` invalid plan; `2` usage, file, or query environment error.

## Agent integration

Add this repository's `skills` directory to the `skills` array in your [OpenCode configuration](https://opencode.ai/docs/skills/#sources), keeping any existing entries:

```json
{
  "skills": ["/path/to/openspec-roadmap/skills"]
}
```

In the target project, ask `@roadmap What can I work on next?` You can also reference [SKILL.md](skills/roadmap/SKILL.md) directly. Copying just that file leaves the CLI behind.

## Development checks

Run from the repository root. The Python tests use isolated fixtures. The last command checks native OpenSpec changes and specs, not roadmap dependencies.

```sh
python3 -m unittest discover -s tests
openspec validate --all --strict
```
