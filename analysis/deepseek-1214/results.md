# DeepSeek V4.1 Flash 1214 vs 1017 on OpenCode 2.5.1 (replication)

**What this is.** The replication of the 1214-vs-1017 comparison on OpenCode 2.5.1: DeepSeek
V4.1 Flash 1214 (`high`) on the 20-task matched cohort, 5 repetitions, 100 scored trials, against
the 100 OpenCode 2.5.1 trials of 1017 (`high`) from the earlier `oc-2.5.1` study. The 2.4.3 result
and its full caveats are in
[`analysis/deepseek-1214-oc-2.4.3/results.md`](../deepseek-1214-oc-2.4.3/results.md).

- Study inputs: [`inputs/studies/deepseek-1214/`](../../inputs/studies/deepseek-1214/) (seed
  20261210) and the partner [`inputs/studies/oc-2.5.1/`](../../inputs/studies/oc-2.5.1/). The
  `deepseek-1214` study is the `oc-2.5.1` study file with only the study name changed; the model
  behind the same route id changed on 2026-12-14.
- Tasks: [`longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks) at
  `824800a`, django at `a3cbf21`; same 20 tasks, pins and limits. Every task runs without internet.
- Model: `opencodego/deepseek-v4.1-flash`, variant `high`, arm `oc-2.5.1`. The 1214 run's five
  shards were jobs 96385–96389 (milan, 2026-12-15 04:13–10:30 UTC; scored trials 04:33–10:27 UTC).
  The 1017 partner ran 2026-12-10 to 12-11, before the id moved to 1214.
- HRR: v0.1.10. Evidence: [`evidence/deepseek-1214/`](../../evidence/deepseek-1214/) and
  [`evidence/oc-2.5.1/`](../../evidence/oc-2.5.1/); all bundles pass `hrr verify-evidence`.
- Tables: [`analysis/deepseek-1214-oc-2.4.3/scripts/compare.py`](../deepseek-1214-oc-2.4.3/scripts/compare.py)
  prints this study's table and paired test from the committed evidence.

## Summary table (old-post format: median (mean) per trial)

| Metric | DeepSeek 1017 (high), 2.5.1 | DeepSeek 1214 (high), 2.5.1 |
| --- | --- | --- |
| Pass rate | 63.0% (63/100) | 62.0% (62/100) |
| Model requests | 25.5 (30.0) | 13.0 (16.4) |
| Total input tokens | 466k (1.36M) | 146k (506k) |
| ↳ Cached input tokens | 427k (1.31M) | 128k (469k) |
| ↳ Uncached input tokens | 30.6k (48.6k) | 18.7k (36.6k) |
| Output tokens | 13.7k (28.7k) | 7.5k (19.0k) |
| Agent wall time (min) | 4.69 (8.16) | 1.82 (5.16) |
| Estimated cost ($/trial) | $0.0150 ($0.0284) | $0.0079 ($0.0183) |

Total recorded cost over 100 trials: **$2.84 (1017) vs $1.83 (1214)**, −36%. Both arms have 100
valid trials; the 1214 arm had 3 timeouts and 1 OOM-killed trial, the 1017 partner 5 timeouts and 1
OOM-killed trial.

## Result

DeepSeek 1214 passed **62/100** against 1017's **63/100**: −1 point. On the 100 task × repetition
pairs, 1214 won 9 and lost 10; the exact two-sided McNemar p is **1.000**. As on OpenCode 2.4.3
(67 vs 63, p = 0.541), this is a statistical tie on pass rate. Comparing 1214 across harnesses:
67/100 on 2.4.3 vs 62/100 on 2.5.1, 12 wins and 7 losses for 2.4.3, exact p = 0.359; no clear
OpenCode-version effect is detected.

The efficiency gain repeats: median requests 13.0 vs 25.5, total input 50.6M vs 135.5M, median wall
time 1.82 vs 4.69 min, median cost $0.0079 vs $0.0150, total recorded cost $1.83 vs $2.84.
Output rate is slightly lower as in the main study (median 79.0 vs 86.3 tok/s), while completed
work is shorter.

## Per task (passes out of 5)

Sorted by 1017 passes, then task name.

| Task | 1017 | 1214 | Median agent min (1017 / 1214) |
| --- | --- | --- | --- |
| build-pov-ray | 5/5 | 5/5 | 2 / 1 |
| count-dataset-tokens | 5/5 | 4/5 | 5 / 3 |
| dacode-predict-essay-scores | 5/5 | 4/5 | 19 / 18 |
| fix-ocaml-gc | 5/5 | 5/5 | 5 / 6 |
| log-summary-date-ranges | 5/5 | 5/5 | 0 / 0 |
| nginx-request-logging | 5/5 | 5/5 | 1 / 0 |
| torch-tensor-parallelism | 5/5 | 5/5 | 5 / 2 |
| bix-diff-expr-mirna | 4/5 | 5/5 | 2 / 1 |
| hf-model-inference | 4/5 | 5/5 | 1 / 1 |
| pypi-server | 4/5 | 5/5 | 1 / 1 |
| etree-xml-diff-patch | 3/5 | 5/5 | 15 / 11 |
| kv-store-grpc | 3/5 | 3/5 | 1 / 1 |
| large-scale-text-editing | 3/5 | 3/5 | 3 / 2 |
| build-word2vec-pipeline | 2/5 | 0/5 | 1 / 0 |
| httpx-streaming-json-iteration | 2/5 | 2/5 | 10 / 10 |
| bix-cpg-density-jackdaw | 1/5 | 0/5 | 9 / 2 |
| dna-insert | 1/5 | 1/5 | 4 / 2 |
| qcircuitbench-design-ternary-simon-circuit-n3 | 1/5 | 0/5 | 12 / 7 |
| codepde-solve-navier-stokes-1d | 0/5 | 0/5 | 38 / 24 |
| swebenchverified-fix-django-mti-parent-link | 0/5 | 0/5 | 4 / 1 |

The largest task shifts are gains for 1214 on `etree-xml-diff-patch` (3/5 → 5/5), `bix-diff-expr-mirna`,
`hf-model-inference` and `pypi-server`, against losses on `build-word2vec-pipeline` (2/5 → 0/5) and
four one-pass tasks. They are spread rather than concentrated.

## Audit

The 1017 partner (`oc-2.5.1`) passes all 100 block audits. The 1214 arm has 95/100 passing and five
audit failures, all on a single non-OK request with missing finish reason/usage, the same pattern
as the 2.4.3 studies:

- `block-02-07-count-dataset-tokens`: one `client_disconnect` in the scored trial; valid, reward 0.
- `block-02-12-qcircuitbench-design-ternary-simon-circuit-n3`: six `rate_limited` in a discarded
  `set-aside-trials` attempt; the kept trial's audit is ok.
- `block-03-11-dna-insert`: one `truncated` in the scored trial; valid, reward 0.
- `block-03-16-etree-xml-diff-patch`: two `truncated` in a discarded `set-aside-trials` attempt; the
  kept trial's audit is ok.
- `block-04-04-qcircuitbench-design-ternary-simon-circuit-n3`: two `truncated` in a discarded
  `set-aside-trials` attempt; the kept trial's audit is ok.

Scored 1214 requests: 1,640 = 1,638 ok + 1 `client_disconnect` + 1 `truncated`. All requests in its
bundles: 1,950 = 1,938 ok + 6 `rate_limited` + 5 `truncated` + 1 `client_disconnect`. All 100
scored trials remain valid; set-aside trials are not scored.

## Caveats

- **Different dates.** The 1017 partner ran 2026-12-10 to 12-11; 1214 ran 2026-12-15. They are not
  interleaved, so a provider change between those dates would not show separately from the model
  update. The paired McNemar test uses task × repetition cells, not simultaneous blocks.
- **Same route id.** Both use `opencodego/deepseek-v4.1-flash`, variant `high`; the proxy's
  `served_model` is `deepseek-v4.1-flash` on every request. The 1017/1214 labels follow OpenCode
  Go's 2026-12-14 switch of that id to 1214 and the run dates before/after it.
- **Twenty offline tasks.** Same fixed panel and five repetitions; the pass-rate tie is precise
  enough only to rule out large differences, and the efficiency ratios are still task-sampled.
- **Costs are list-price estimates**, not subscription quota. No Ember arm is part of this
  replication.
