# Working on OpenSpec Roadmap

- `roadmap` is an executable Python script, not a package. Keep it executable and beside `plan.py`. The parser owns Markdown and graph checks; the script joins OpenSpec records and ranks work. Use only the Python 3.10+ standard library.
- For planning or handoff, read `skills/roadmap/SKILL.md`. This repo has its own live `openspec/roadmap.md`. When querying another project, pass `--root` **its worktree root**, not its `openspec/` directory or the tool checkout.
- Keep queries read-only and logs on stderr. `validate` can succeed offline with a warning; `status` and `next` need `openspec list --all --json`. Only a unique archive with nonzero, fully completed tasks **and** `Outcome: passed` unlocks dependents.
- Run `python3 -m unittest discover -s tests` from the repo root. Focus with `-p test_plan.py` or `-p test_cli.py`. CLI tests isolate `PATH` and exercise a real 10-second timeout; they do not verify the installed OpenSpec CLI.
- Run both `./roadmap validate` for the dependency graph and `openspec validate --all --strict` for specs and changes. Use `./roadmap next --json` for a live integration check.
- Keep English `README.md` and `README.zh-CN.md` examples aligned. OpenSpec artifacts follow `openspec/config.yaml`: Chinese prose, English structural headings and SHALL/MUST keywords.
