# Upstream references and evidence boundaries

Checked 2026-12-17. These summaries describe public discussions, not commitments to ship.

- [Discussion #1088](https://github.com/Fission-AI/OpenSpec/discussions/1088) proposes an optional blueprint linking requirements, Changes, dependencies and progress, with LLM assistance and drift detection. The author describes a local implementation; the Ideas discussion showed no replies. Proposed commands are not evidence of upstream adoption.
- [Issue #889](https://github.com/Fission-AI/OpenSpec/issues/889) discusses lightweight Roadmap-to-Change mapping and progress visibility. It was open with `design-review` and `future-roadmap` labels, no milestone or linked branch. Comments suggest interim project-management tools and caution against scope growth.
- [Issue #2440](https://github.com/Fission-AI/OpenSpec/issues/2440) proposes Initiatives for shared planning and derived progress. It was open and assigned but explicitly paused pending [#2341](https://github.com/Fission-AI/OpenSpec/issues/2341). Its example commands and skill are proposals, not evidence of a local feature.

## Locally observed OpenSpec 2.3.0

Local help showed `openspec list --all --json` includes active and archived Changes, and `openspec status --change <id> --json` reports artifact completion. A read-only project check returned task counts for both active and date-prefixed archived Changes. One active Change reported planning artifacts complete while only 13 of 14 tasks were checked: planning completion is not implementation completion or acceptance. Other versions and exceptional outputs were not verified.
