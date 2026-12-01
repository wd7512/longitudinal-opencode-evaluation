# How to screen tasks for the longitudinal panel

This is the repeatable process behind
[`analysis/task-screening/`](../../analysis/task-screening/README.md). It takes
the pinned public sources, rebuilds the measured screen, selects the 50-task
panel and renders the report.

## When to use it

- You are adding a benchmark or a task to the candidate pool.
- You have new trial results (a calibration run) and need to re-rank.
- A source revision changed and the panel must be re-derived.
- You are reviewing a panel PR and need to reproduce it.

## Prerequisites

- Python 3.9+ and `git`.
- Network access to the Harness Leaderboard bucket and GitHub.
- ~50 MB of disk for the Harness Leaderboard export; the Harbor-Index checkout
  is small.
- No credentials. Both sources are public.

## Run the whole thing

From the repository root:

```bash
bash analysis/task-screening/scripts/run_all.sh
```

This creates `.venv-analysis/`, fetches sources into `.cache/`, rebuilds every
derived table and chart, and writes
`analysis/task-screening/reports/panel-50.md` and `.html`.

`.cache/` and `.venv-analysis/` are gitignored. Do not commit them.

## Run one stage

```bash
. .venv-analysis/bin/activate

# 1. Fetch + verify. Writes sources.lock.json.
python3 analysis/task-screening/scripts/fetch_sources.py

# 2. Measured export: 198 tasks x 14 harnesses.
#    -> data/leaderboard_*.csv, charts/measured/*.png
python3 analysis/task-screening/scripts/analyze_leaderboard.py

# 3. Harbor-Index catalog metadata (no task content).
#    -> data/harbor_index_tasks.csv
python3 analysis/task-screening/scripts/parse_harbor_index.py

# 4. Panel selection + ranking.
#    -> data/panel-50.csv, data/candidate_pool.csv, allocation tables
python3 analysis/task-screening/scripts/select_panel.py

# 5. Report.
python3 analysis/task-screening/scripts/build_panel_report.py
```

## Add a benchmark to the registry

1. Add a row to
   `analysis/task-screening/data/benchmark_registry.csv` with:
   `n, category, benchmark, capability, integration, harbor_adapter, notes`.
2. `integration` is `H` (Harbor adapter or dataset exists) or `A` (needs
   integration).
3. If it is `H`, add at least one task to the catalog:
   - preferred: add the task to Harbor-Index and bump the tag;
   - temporary: add a `catalog` entry in `select_panel.py` with the task id and
     domain, and document the source.
4. Re-run `parse_harbor_index.py`, `select_panel.py` and
   `build_panel_report.py`.

## Add a task to the panel

The composition is explicit in `select_panel.py`:

- `TERMINAL_MEASURED`, `REPO_MEASURED` — measured discriminators.
- `TERMINAL_SANITY`, `REPO_SANITY` — anchors.
- `*_CATALOG` — provisional coverage by domain.

Add the task id to the relevant list and re-run. The script fails loudly if an
id is missing from the candidate pool or if the total is not 50.

## Re-rank after calibration

When a pilot produces trial-level results for the provisional tasks:

1. Put the new results in the same schema as
   `data/leaderboard_task_stats.csv` (one row per task; `harness_sd_adj`,
   `pass_rate`, `flip_rate`, `infra_rate`, `tokens_median`, `cost_median`,
   `suitability_score`).
2. Replace the relevant rows or append them.
3. Set `evidence = measured` for the calibrated tasks in `select_panel.py` and
   move them from the `*_CATALOG` lists to the measured lists.
4. Re-run `select_panel.py` and `build_panel_report.py`.
5. Record the calibration cohort and date in `sources.lock.json` or a short
   note in the report. Never silently overwrite a frozen panel.

## Acceptance checks

Before opening a PR:

- [ ] `fetch_sources.py` reports `OK` for `cells.csv`, `trials.csv.gz` and
      `README.md`.
- [ ] `panel-50.csv` has exactly 50 unique task ids.
- [ ] Every panel task exists in the candidate pool.
- [ ] The allocation table sums to 50.
- [ ] The report has no missing image links.
- [ ] `git status` does not show `.cache/`, `.venv-analysis/` or raw task
      content.
- [ ] The new tasks' licences and Harbor integration status are recorded.

## Troubleshooting

**Hash mismatch.** The bucket changed under the pinned release. Do not patch
the file. Re-check the release tag and `index.json`; open an issue if the
release was mutated.

**Harbor-Index tag missing.** `git ls-remote --tags` shows the available tags.
Update `HI_TAG` in `fetch_sources.py` deliberately and record the new commit in
`sources.lock.json`.

**Panel count is not 50.** The explicit composition lists no longer match the
quotas. Check that no task was added twice and that every catalogue id still
exists.

**Chart paths in Markdown.** Charts live under
`analysis/task-screening/charts/`; the report links to `../charts/...`. The HTML
report embeds the images, so it is self-contained.
