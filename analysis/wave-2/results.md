# Wave 2: 15 tasks × 5 repetitions × 4 OpenCode versions

**What this is.** The second wave of the study: 75 blocks (one task at one repetition), each running
OpenCode 1.0.223, 1.19.6, 2.0.32 and 2.4.3 on the same task close together in time. 300 scored
trials, 75 per version, on 15 tasks not used in wave 1. Tables for waves 1 and 2 pooled (24 tasks,
120 blocks) follow the wave-2 tables.

- Study inputs: [`inputs/studies/wave-2/`](../../inputs/studies/wave-2/) (seed 20261206; order in `order.txt`). Every attempt, stop and restart: [`attempts.md`](../../inputs/studies/wave-2/attempts.md).
- Tasks: [`longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks) at `824800a`. Every task runs without internet (`no-network`, model proxy only).
- Model: `opencodego/deepseek-v4.1-flash`, variant `high`, on the OpenCode Go subscription.
- HRR: v0.1.10 for every block.
- Jobs: 94222–94224, 95014, 95015, 95054–95057 ran blocks (milan, 64 CPUs, 160 GB); 94225–94229 and 95016–95019 refused unstarted after a canary stop. Receipts in [`receipts/study-<job>/`](../../receipts/). Wave 2 finished 2026-12-08 11:58 UTC.
- Evidence: [`evidence/wave-2/<block>/<run-id>/`](../../evidence/wave-2/), unedited (all 675 files match the scratch copy by SHA-256); all 75 bundles pass `hrr verify-evidence`.
- Tables below are produced by [`scripts/summarise.py`](scripts/summarise.py) from the evidence: `python3 analysis/wave-2/scripts/summarise.py`.

## No-request trials

In all 20 featurebench trials, OpenCode 1.19.6 never sent a request to the model. Each ran the
full 30-minute agent limit and scored 0 (`timed_out`, `no_requests`; valid). In block 01-01 the
cause was checked: at startup 1.19.6 takes a git snapshot of the working tree, and on these large
codebases the snapshot ran at full CPU until the limit. The other 19 trials show the same pattern
(no request, full 30 minutes) but were not each inspected. The owner's decision (2026-12-06): the 0
stands as that release's default behaviour, and these trials are reported as their own outcome,
with every rate and comparison shown both with and without them. No other version had a
no-request trial.

## Per version

| Version | Pass | Rate (Wilson 95%) | No-request trials | Pass excl. no-request | Rate excl. (Wilson 95%) | Timed out | Median agent min | Requests | Prompt tok | Completion tok | Cost est. $ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0.223 | 37/75 | 49% (38%–60%) | 0 | 37/75 | 49% (38%–60%) | 23 | 4.5 | 2,160 | 117,848,944 | 3,144,009 | 14.96 |
| 1.19.6 | 29/75 | 39% (28%–50%) | 20 | 29/55 | 53% (40%–65%) | 24 | 7.1 | 945 | 30,412,200 | 1,033,690 | 0.95 |
| 2.0.32 | 51/75 | 68% (57%–77%) | 0 | 51/75 | 68% (57%–77%) | 12 | 4.5 | 3,377 | 361,216,803 | 2,499,926 | 3.48 |
| 2.4.3 | 46/75 | 61% (50%–72%) | 0 | 46/75 | 61% (50%–72%) | 10 | 3.6 | 3,295 | 324,332,176 | 2,513,615 | 3.43 |

All 300 trials are valid. All 300 say-hello canaries in the kept runs scored 1.0. Costs are
estimates at list prices; the subscription does not report quota used per request. 1.0.223's
higher cost comes from caching: 27% of its prompt tokens were cache reads, against 95–98% for the
other versions, and two featurebench tasks account for $11.55 of its $14.96.

## Per task (passes out of 5)

| Task | 1.0.223 | 1.19.6 | 2.0.32 | 2.4.3 | Median agent min (per version) |
|---|---|---|---|---|---|
| bix-cpg-density-jackdaw | 0/5 | 2/5 | 2/5 | 0/5 | 10 / 7 / 11 / 10 |
| bix-diff-expr-mirna | 4/5 | 3/5 | 5/5 | 5/5 | 2 / 2 / 3 / 4 |
| build-pov-ray | 5/5 | 5/5 | 5/5 | 5/5 | 2 / 2 / 3 / 3 |
| build-word2vec-pipeline | 0/5 | 0/5 | 1/5 | 0/5 | 1 / 0 / 1 / 0 |
| codepde-solve-navier-stokes-1d | 0/5 | 0/5 | 0/5 | 0/5 | 60 / 28 / 50 / 42 |
| dacode-predict-essay-scores | 1/5 | 0/5 | 2/5 | 2/5 | 30 / 29 / 30 / 25 |
| featurebench-add-feature-lightning-hooks | 1/5 | 0/5 (5 no-req) | 4/5 | 5/5 | 30 / 30 / 25 / 22 |
| featurebench-add-feature-mlflow-bedrock-autolog | 0/5 | 0/5 (5 no-req) | 5/5 | 3/5 | 30 / 30 / 27 / 30 |
| featurebench-add-feature-mlflow-unity-catalog | 5/5 | 0/5 (5 no-req) | 5/5 | 5/5 | 5 / 30 / 2 / 2 |
| featurebench-add-feature-xarray-backend-chunks | 5/5 | 0/5 (5 no-req) | 4/5 | 4/5 | 9 / 30 / 4 / 4 |
| hf-model-inference | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 3 / 1 / 1 |
| large-scale-text-editing | 1/5 | 2/5 | 3/5 | 2/5 | 3 / 2 / 11 / 4 |
| nginx-request-logging | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 0 / 1 / 1 |
| pypi-server | 5/5 | 5/5 | 5/5 | 4/5 | 2 / 1 / 1 / 1 |
| qcircuitbench-design-ternary-simon-circuit-n3 | 0/5 | 2/5 | 0/5 | 1/5 | 20 / 10 / 13 / 19 |

Six tasks carry no information about differences between versions: four were passed by every
version every time (build-pov-ray, hf-model-inference, nginx-request-logging, and pypi-server
apart from one 2.4.3 timeout), and two were failed almost every time (codepde 0/20; word2vec 1/20).
A mid-run spot check of word2vec repetitions 2–3 found real failures in the agents' pipelines
("must first build vocabulary"), not a verifier fault.

## Paired comparisons

Only blocks where exactly one of the two versions passed carry information. The right-hand columns
drop every block where either version made no request (the 20 featurebench blocks, for comparisons
involving 1.19.6). Holm adjusts the exact McNemar p for six comparisons. The task-level column
counts tasks where the first or the second version passed more often across the 5 repetitions;
it treats tasks, not blocks, as independent.

| Comparison | Only first passed | Only second passed | Exact McNemar p | Holm p | Blocks excl. no-request | Only first | Only second | p | Tasks favouring first / second |
|---|---|---|---|---|---|---|---|---|---|
| 1.0.223 vs 1.19.6 | 14 | 6 | 0.12 | 0.23 | 55 | 3 | 6 | 0.51 | 5 / 3 |
| 1.0.223 vs 2.0.32 | 2 | 16 | 0.001 | 0.007 | 75 | 2 | 16 | 0.001 | 1 / 7 |
| 1.0.223 vs 2.4.3 | 3 | 12 | 0.04 | 0.11 | 75 | 3 | 12 | 0.04 | 2 / 6 |
| 1.19.6 vs 2.0.32 | 4 | 26 | <0.001 | <0.001 | 55 | 4 | 8 | 0.39 | 1 / 8 |
| 1.19.6 vs 2.4.3 | 6 | 23 | 0.002 | 0.009 | 55 | 6 | 6 | 1.00 | 3 / 6 |
| 2.0.32 vs 2.4.3 | 9 | 4 | 0.27 | 0.27 | 75 | 9 | 4 | 0.27 | 5 / 2 |

- **2.0.32 beats 1.0.223** (16 blocks to 2), and the result holds after the Holm correction. It
  doesn't depend on no-request trials, since neither version had any. The task-level split is 7
  tasks to 1 (sign test p = 0.07), and 8 of the 16 blocks come from two featurebench tasks
  (lightning-hooks and mlflow-bedrock-autolog), where 1.0.223 timed out every time.
- **1.19.6 trails both 2.x versions only because of its no-request trials.** With them excluded,
  the comparisons are 4 to 8 and 6 to 6 (p ≥ 0.39).
- **2.0.32 vs 2.4.3 and 1.0.223 vs 1.19.6: no clear difference.**

## Statistical power

Two versions disagree in 28% of wave-2 blocks on average (21% in wave 1). Simulated power of the
exact McNemar test (two-sided, 5% level), with blocks treated as independent:

| True gap | 75 blocks | 120 blocks | 180 blocks | 400 blocks |
|---|---|---|---|---|
| 5% | 9% | 14% | 21% | 45% |
| 10% | 30% | 50% | 69% | 97% |
| 15% | 67% | 87% | 97% | 100% |
| 20% | 93% | 99% | 100% | 100% |

At 75 blocks a gap of about 17–18 points is detectable with 80% power. As in wave 1 this is
optimistic: repetitions of a task are correlated, and the significant results above rest on a few
tasks.

## Waves 1 and 2 pooled (24 tasks, 120 blocks)

Wave 1 ran on HRR v0.1.9/v0.1.10 with the same model, variant, versions and tasks commit
(Django at `a3cbf21`); see [wave 1](../wave-1/results.md).

| Version | Pass | Rate (Wilson 95%) | No-request trials | Pass excl. no-request | Rate excl. (Wilson 95%) | Timed out | Cost est. $ |
|---|---|---|---|---|---|---|---|
| 1.0.223 | 68/120 | 57% (48%–65%) | 0 | 68/120 | 57% (48%–65%) | 31 | 19.87 |
| 1.19.6 | 60/120 | 50% (41%–59%) | 20 | 60/100 | 60% (50%–69%) | 24 | 2.15 |
| 2.0.32 | 83/120 | 69% (60%–77%) | 0 | 83/120 | 69% (60%–77%) | 12 | 5.01 |
| 2.4.3 | 80/120 | 67% (58%–74%) | 0 | 80/120 | 67% (58%–74%) | 10 | 5.04 |

| Comparison | Only first | Only second | Exact McNemar p | Holm p | Blocks excl. no-request | Only first | Only second | p | Tasks favouring first / second |
|---|---|---|---|---|---|---|---|---|---|
| 1.0.223 vs 1.19.6 | 19 | 11 | 0.20 | 0.40 | 100 | 8 | 11 | 0.65 | 8 / 4 |
| 1.0.223 vs 2.0.32 | 7 | 22 | 0.008 | 0.03 | 120 | 7 | 22 | 0.008 | 4 / 8 |
| 1.0.223 vs 2.4.3 | 8 | 20 | 0.04 | 0.11 | 120 | 8 | 20 | 0.04 | 4 / 8 |
| 1.19.6 vs 2.0.32 | 7 | 30 | <0.001 | 0.001 | 100 | 7 | 12 | 0.36 | 2 / 10 |
| 1.19.6 vs 2.4.3 | 7 | 27 | <0.001 | 0.004 | 100 | 7 | 10 | 0.63 | 4 / 8 |
| 2.0.32 vs 2.4.3 | 13 | 10 | 0.68 | 0.68 | 120 | 13 | 10 | 0.68 | 6 / 4 |

The pooled data tell the same story. 2.0.32 beats 1.0.223 after correction (Holm p = 0.03), but at
the task level it is 8 tasks to 4. 1.19.6's deficit disappears without its no-request trials. The
two 2.x versions are indistinguishable. Pooled mean discordance is 0.25; at 120 blocks the power
to detect a 10-point gap is about 53%.

## Notes

- **Timeouts.** 1.0.223 hit the agent time limit in 23 trials: all 5 of featurebench
  lightning-hooks, mlflow-bedrock-autolog and qcircuitbench, 3 each of codepde and dacode, and 2
  of bix-cpg. 1.19.6's 24 timeouts are its 20 no-request trials plus 2 dacode and 2 qcircuitbench.
  2.0.32 timed out in 12 trials and 2.4.3 in 10, spread over dacode, qcircuitbench, featurebench,
  codepde, bix-cpg, large-scale-text-editing (2.0.32) and pypi-server (2.4.3). Timed-out trials are
  valid and scored on what they left behind.
- **1.19.6 non-zero exits.** 8 trials of 1.19.6 exited non-zero after working normally (15–33
  requests): 4 build-pov-ray, 3 bix-cpg, 1 bix-diff-expr-mirna. 6 of them passed. They are valid
  and scored like any other trial.
- **One OOM-killed trial.** 2.4.3 in block 05-04 (dacode): the memory watchdog killed it at a
  sampled peak of 27,358 MB against the task's declared 4,096 MB. It is valid and scored 0.
- **Rate limits inside kept runs.** 132 requests got HTTP 429 (`rate_limited`; never
  `quota_exhausted`), in 6 blocks: 88 in 05-13, 22 in 04-12, 7 each in 01-02 and 04-01, 4 each in
  02-05 and 03-04. HRR set aside the affected trials (20 for `upstream_errors`, plus 2
  `upstream_terminal_error`, 1 `no_verdict`, 1 `environment_failed` and 1 `cancelled`). It re-ran
  each within the same run, and the re-runs are the scored trials. Seven blocks therefore aren't
  fully time-matched (01-02, 02-05, 03-04, 03-09, 04-01, 04-12, 05-13). The spec says to flag them
  for the matched/unmatched sensitivity analysis.
- **Block 04-12 halted and resumed.** At 23:44 UTC on 2026-12-07, HRR halted block 04-12 after 5
  trials in a row were judged invalid because of rate limits (`upstream_invalid_streak`, not a
  quota halt). The study script treated this as resumable (`overall=2`), and the next job (95055)
  resumed the block at 00:00 UTC and completed it.
- **1.19.6 canary memory.** Its say-hello canary twice went over the 4096 MB kill limit at the
  start of a job (blocks 03-07 and 04-03), as in wave 1. Each block was restarted fresh; see
  `attempts.md`. The kept runs contain only the restarts.
- Blocks of hf-model-inference, nginx-request-logging and pypi-server ran at concurrency 1 (they
  listen on ports), so their four versions ran one after another, not side by side.
