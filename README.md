# longitudinal-opencode-evaluation

A longitudinal benchmark of OpenCode releases. The model (DeepSeek V4.1 Flash via OpenCode Go) and a frozen, mixed-source task panel stay fixed. Each (task, repetition) block runs every release close together in time. Runs execute on [Harbor Research Runner](https://github.com/wd7512/harbor-research-runner) (HRR).

- **Results site:** <https://wd7512.github.io/longitudinal-opencode-evaluation/>: pass rate by release with intervals, head-to-head comparisons and per-task results, built from the committed evidence on every push to `main` ([how to update it](docs/how-to/how-to-update-the-site.md)).
- **Protocol:** [`docs/spec.md`](docs/spec.md) (v0.2, draft for review)
- **Task screening (v0.1):** [`analysis/task-screening/`](analysis/task-screening/README.md) — the 50-task panel proposal, measured harness-variance screen, sources and reproducible scripts. Report: [`panel-50.md`](analysis/task-screening/reports/panel-50.md).
- **Current stage:** wave 2 complete (15 new tasks × 5 repetitions × 4 versions, 300 trials, HRR v0.1.10). Results: [`analysis/wave-2/results.md`](analysis/wave-2/results.md), including waves 1 and 2 pooled (24 tasks, 120 blocks). Wave 1 (9 tasks, 180 trials): [`analysis/wave-1/results.md`](analysis/wave-1/results.md).
- **HRR version:** [`inputs/hrr-ref.txt`](inputs/hrr-ref.txt), installed with
  `uv tool install "harbor-research-runner @ git+https://github.com/wd7512/harbor-research-runner@$(cat inputs/hrr-ref.txt)"`
- **Task pins:** [`wd7512/longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks)
- **How-to guides:** start at [`docs/how-to/README.md`](docs/how-to/README.md): the study flow, the words every guide uses, and one guide per process
