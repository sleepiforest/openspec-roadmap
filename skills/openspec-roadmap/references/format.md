# Roadmap format

The target project owns `openspec/roadmap.md` and optional Initiative history in `openspec/roadmaps/archive/`. These are project conventions; OpenSpec does not automatically read the Roadmap. Use UTF-8.

An Initiative heading is `## M0: Title`; a Change heading is `### M0.1: change-name`. Initiative numbers start at 0, Change numbers at 1; no leading zeroes are allowed, and gaps are allowed. Change names begin with a lowercase letter and contain lowercase letters, digits and hyphen-separated segments. IDs and Change names are unique across the main file and history.

Headings and fields start at the left margin and use ASCII colons. Fenced blocks and code indented by four spaces or a tab do not declare entries, outcomes or dependencies. Use fences when demonstrating reserved fields in prose.

| Location | Single-line field | Rule |
| --- | --- | --- |
| Before an Initiative's first Change | `- Priority: P0` | Required once; P0 through P3, in descending priority. |
| Same | `- Closed: reason and disposition` | Optional once; nonempty; removes the Initiative from scheduling. |
| Under a Change | `- Depends on: M0.1, M1.2` | Optional once; comma-separated Change IDs, all required. |
| Under a Change | `- Outcome: passed` | Optional once; `passed`, `failed`, `stopped`, or `superseded`; absent means unknown. |

Each Change ID normally maps to an OpenSpec Change by name; the date prefix of an archive is not part of the name. Candidate names may be planned before a Change is created. Preserve stable IDs and decisions; never reuse historical IDs. An Initiative records goals, shared decisions, completion criteria and closure; implementation details and acceptance belong to the Change.

Dependencies unlock only when exactly one matching OpenSpec Change record exists across active and archived records, that record is archived, its task count is nonzero and all tasks are completed, and the plan records `Outcome: passed` supported by acceptance evidence. If an active and an archived record share the same name, the state is `UNKNOWN` and dependents do not unlock. A checked task list, archive, closed Initiative, or static validation alone does not prove acceptance. When records are missing or ambiguous, investigate rather than infer success.

Scheduling excludes closed Initiatives and blocked Changes, sorts by Initiative priority, prefers active work at equal priority, then follows document order. Explain direct blockers when nothing is ready.

`Closed` only removes an Initiative from scheduling. A person may manually move its entire section to `openspec/roadmaps/archive/M0.md` after recording a nonempty closure reason. Keep IDs, priority, Changes, dependencies, outcomes and evidence; each directly contained `*.md` file holds exactly one Initiative and is named for its ID. Keep the main file, even if it contains only a title. Validate and check source files and lines after moving. Neither the CLI nor the agent performs this move automatically, and it does not replace Change archival or acceptance.
