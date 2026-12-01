# longitudinal-opencode-evaluation

A study repository for HRR. The protocol is in `docs/spec.md`. Repeatable processes go in `docs/how-to/`.

- `inputs/`: pinned inputs (HRR ref, releases, harness manifest, task list). Commit them before any run that uses them.
- Each block is one single-task HRR job file plus one `hrr run` (spec §4.1).
- Evidence bundles are committed as produced and never edited. `hrr_outputs/runs/` is never committed.
- Never commit secrets (`.env*`, API keys) or unsanitised trajectories.
- Add tooling only when a stage needs it, and add a how-to with it.
