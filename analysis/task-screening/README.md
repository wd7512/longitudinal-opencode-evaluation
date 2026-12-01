# Task screening — the 50-task panel

This directory contains the first concrete task-panel proposal for the
longitudinal OpenCode study, plus the reproducible screen that produced it.
It is a proposal, not a protocol edit: `docs/spec.md` still states the 20-task
default until this panel is reviewed, calibrated and frozen.

- **Read the report:** [`reports/panel-50.md`](reports/panel-50.md) or the
  self-contained [`reports/panel-50.html`](reports/panel-50.html).
- **Edit the panel:** [`data/panel-50.csv`](data/panel-50.csv).
- **See the candidate pool:** [`data/candidate_pool.csv`](data/candidate_pool.csv).

## What the panel is

50 tasks, ordered by evidence quality:

| Tier | Tasks | What it is |
|---|---:|---|
| 1 — measured | 16 | Terminal-Bench 2.1 / DeepSWE tasks with trial-level DeepSeek V4.1 Flash results across 14 harnesses. Ranked on measured between-harness variance. |
| 2 — provisional | 30 | Audited Harbor-Index 1.4 tasks across the cross-benchmark catalog. No harness-variance measurement yet; ranked on a documented prior. |
| 3 — sanity | 4 | Two ceiling and two floor anchors. Detect regressions or collapse; not discrimination signal. |

The panel spans 8 capability domains and 21 benchmark families. Eleven are
Terminal-Bench 2.1 tasks, all with measured baselines:

| Domain | Tasks | Measured | Provisional | Sanity |
|---|---:|---:|---:|---:|
| repo-swe | 13 | 9 | 4 | 0 |
| terminal-systems | 9 | 9 | 0 | 0 |
| scientific-computing | 9 | 1 | 8 | 0 |
| data-sql | 5 | 0 | 5 | 0 |
| ml-engineering | 5 | 1 | 4 | 0 |
| numerical-optimization | 5 | 0 | 5 | 0 |
| security | 2 | 0 | 2 | 0 |
| algorithms | 2 | 0 | 2 | 0 |

## Why 50, not 20

The protocol's 20-task default was a feasibility size. Fifty tasks cost 2.5×
the attempts but give an illustrative fixed-panel SE of ~4.5 pp instead of
~7.1 pp (p≈0.5, 5 repetitions), and enough domain coverage to separate a
terminal regression from a repo-level one. See `reports/panel-50.md` for the
planning table and the token estimate.

## Sources

| Source | Pin | Use | Retained here |
|---|---|---|---|
| [Harness Leaderboard](https://huggingface.co/buckets/harness-hub/harness-leaderboard) | v0.1.12 | 198 tasks × 14 harnesses × 2 efforts × 3 attempts; DeepSeek V4.1 Flash | Derived CSVs + checksums; raw export is fetched to `.cache/` |
| [Harbor-Index](https://github.com/harbor-framework/harbor-index) | `harbor-index-1.4` @ `35f01ec` | 80 audited, Harbor-native tasks | Metadata + digests only; task content/images are not copied |
| Benchmark registry | supplied for this review | 50 candidate benchmark families, H/A status | `data/benchmark_registry.csv` |

`sources.lock.json` records the exact URLs, SHA-256 hashes and git commit.

## Reproduce

From the repository root:

```bash
bash analysis/task-screening/scripts/run_all.sh
```

The script creates `.venv-analysis/`, fetches the two public sources into
`.cache/`, rebuilds the measured tables and charts, selects the panel and
renders the report. `.cache/` and `.venv-analysis/` are gitignored.

To rebuild one stage:

```bash
. .venv-analysis/bin/activate
python3 analysis/task-screening/scripts/fetch_sources.py
python3 analysis/task-screening/scripts/analyze_leaderboard.py   # measured export -> data/leaderboard_*.csv + charts/measured/
python3 analysis/task-screening/scripts/parse_harbor_index.py    # catalog metadata -> data/harbor_index_tasks.csv
python3 analysis/task-screening/scripts/select_panel.py          # composition + rank -> data/panel-50.csv
python3 analysis/task-screening/scripts/build_panel_report.py    # charts + report
```

## Method

### Measured tier

The Harness Leaderboard export is filtered to
`deepseek-ai/DeepSeek-V4.1-Flash`: 18,632 attempted trials, 16,632 scored,
2,000 infra-excluded. Every task has 84 scored trials (14 harnesses × 2
efforts × 3 attempts). For each task we compute:

- pooled pass rate and Wilson interval;
- per-harness pass rate (6 trials each);
- noise-adjusted between-harness SD: sample variance of the 14 rates minus the
  expected binomial sampling variance `p̄(1−p̄)/6`;
- run-to-run flakiness: share of 3-attempt cells with mixed outcomes;
- χ² harness association, Benjamini–Hochberg FDR across 198 tasks;
- token, cost and wall-time quantiles.

The suitability score weights discrimination 45%, difficulty band 20%,
reliability 15%, determinism 10% and token feasibility 10%. All components are
columns in `data/leaderboard_task_stats.csv`, so the ranking can be re-weighted.

### Provisional tier

For Harbor-Index tasks we have no DeepSeek/harness measurement. The prior is
65% domain harness-sensitivity, 25% intrinsic difficulty (all tasks passed
Harbor-Index's ≤33% frontier filter) and 10% benchmark scarcity. Ties prefer the
more widely used benchmark family. These tasks are **calibration candidates**,
not confirmed discriminators.

### Calibration gate

Before the panel is frozen:

1. `hrr check-machine --with-do-nothing` on all 30 provisional tasks.
2. A 3-arm pilot (OpenCode 2.4.3, Codex 0.162.1, mini-swe-agent 2.4.6), 3
   attempts each, on the 50 plus a 10-task reserve.
3. Drop tasks with pilot p<0.10 or p>0.90, infra exclusion >10%, or flip rate
   >60%; replace from the reserve.
4. Recompute the measured between-harness SD and promote the strongest
   provisional tasks.

The detailed step-by-step is in
[`docs/how-to/how-to-screen-tasks.md`](../../docs/how-to/how-to-screen-tasks.md).

## Files

| Path | Contents |
|---|---|
| `reports/panel-50.md`, `.html` | The report. |
| `data/panel-50.csv` | The 50 tasks, ranked, with evidence tier and rationale. |
| `data/panel-50-allocation.csv` | Domain × evidence counts. |
| `data/panel-50-lineage.csv` | Three catalog→measured Terminal-Bench matches and the promote/replace decision. |
| `data/panel-50-benchmarks.csv` | Domain × benchmark counts. |
| `data/candidate_pool.csv` | All 198 measured + 51 coding-relevant catalog tasks with scores. |
| `data/leaderboard_task_stats.csv` | 198 tasks × measured metrics. |
| `data/leaderboard_harness_stats.csv` | 14 harnesses: pass rate, CI, infra, tokens, cost. |
| `data/leaderboard_benchmark_summary.csv` | Terminal-Bench vs DeepSWE contrasts. |
| `data/harbor_index_tasks.csv` | 80 Harbor-Index tasks with category, domain, resources, digest. |
| `data/benchmark_registry.csv` | The 50-benchmark registry with H/A status. |
| `charts/01…06_*.png` | Panel ranking, composition, coverage, measured scatter, harness rates, registry coverage. |
| `charts/measured/*.png` | Full 198-task measured export figures (difficulty, tokens, Pareto, heatmap, effort). |
| `sources.lock.json` | URLs, hashes, Harbor-Index commit. |

## Caveats

- Only Terminal-Bench 2.1 and DeepSWE have measured per-task harness variance
  for DeepSeek V4.1 Flash. The provisional tier covers the remaining
  benchmark families.
- The measured export is cross-sectional (one build per harness); it screens
  tasks but does not estimate OpenCode release effects.
- Harbor-Index tasks were curated for frontier models and may sit below the
  DeepSeek/OpenCode floor. Calibration must drop floor tasks.
- AlgoTune and GSO score speedups; pin the host and declare a threshold.
- SWE-bench Pro's licence metadata is inconsistent; USACO has no OSI licence.
  Resolve both before redistributing task content.
- The panel has not been oracle-checked, port-checked or calibrated.
