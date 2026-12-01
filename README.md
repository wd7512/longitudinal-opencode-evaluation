# longitudinal-opencode-evaluation

A longitudinal study of OpenCode releases. The model (DeepSeek V4.1 Flash via OpenCode Go) and a frozen, mixed-source task panel stay fixed. Each (task, repetition) block runs every release close together in time. Runs execute on [Harbor Research Runner](https://github.com/wd7512/harbor-research-runner) (HRR).

- **Protocol:** [`docs/spec.md`](docs/spec.md) (v0.2, draft for review)
- **Task screening (v0.1):** [`analysis/task-screening/`](analysis/task-screening/README.md) — the 50-task panel proposal, measured harness-variance screen, sources and reproducible scripts. Report: [`panel-50.md`](analysis/task-screening/reports/panel-50.md).
- **Current stage:** 0, release builds, candidate-task oracle checks and qualification pilot
- **HRR version:** [`inputs/hrr-ref.txt`](inputs/hrr-ref.txt), installed with
  `uv tool install "harbor-research-runner @ git+https://github.com/wd7512/harbor-research-runner@$(cat inputs/hrr-ref.txt)"`
- **How-to guides:** [`docs/how-to/`](docs/how-to/), one per process, written the first time it is done for real
