# Wave 1: 9 tasks × 5 repetitions × 4 OpenCode versions

**What this is.** The first wave of the study: 45 blocks (one task at one repetition), each running
OpenCode 1.0.223, 1.19.6, 2.0.32 and 2.4.3 on the same task close together in time. 180 scored
trials, 45 per version. It shows how the versions differ on these 9 tasks. It is too small to tell
apart versions whose pass rates differ by less than about 18 points (see "Statistical power").

- Study inputs: [`inputs/studies/wave-1/`](../../inputs/studies/wave-1/) (seed 20261203; order in `order.txt`). Every attempt, stop and restart: [`attempts.md`](../../inputs/studies/wave-1/attempts.md).
- Tasks: [`longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks) at `824800a`; the five Django blocks at `a3cbf21` (that task made offline; see `attempts.md`). Every task runs without internet (`no-network`, model proxy only).
- Model: `opencodego/deepseek-v4.1-flash`, variant `high`, on the OpenCode Go subscription.
- HRR: blocks 01-01 to 02-02 on v0.1.9; blocks 02-03 onwards on v0.1.10 (fixes resume of no-network blocks, HRR #293). Each block ran on one HRR version. The two versions differ only in where the run keeps its model-proxy socket folder and in a resume check (`git diff v0.1.9 v0.1.10 -- src`: `docker_host/proxy_socket.py`, `run/loop.py`); nothing the agent, model, proxy policy or verifier sees changed, so blocks from both are pooled.
- Jobs: 93142, 93353, 93413, 93489, 93571, 93572 (milan, 64 CPUs, 160 GB). Receipts in [`receipts/study-<job>/`](../../receipts/). Wave 1 finished 2026-12-06 08:32 UTC.
- Evidence: [`evidence/wave-1/<block>/<run-id>/`](../../evidence/wave-1/), unedited; all 45 bundles pass `hrr verify-evidence` (HRR v0.1.10).
- Tables below are produced by [`scripts/summarise.py`](scripts/summarise.py) from the evidence: `python3 analysis/wave-1/scripts/summarise.py`.

## Per version

| Version | Pass | Rate (Wilson 95%) | Timed out | Median agent min | Requests | Prompt tok | Completion tok | Cost est. $ |
|---|---|---|---|---|---|---|---|---|
| 1.0.223 | 31/45 | 69% (54%–80%) | 8 | 13.8 | 2,486 | 156,204,364 | 5,541,765 | 4.90 |
| 1.19.6 | 31/45 | 69% (54%–80%) | 0 | 4.3 | 1,331 | 55,598,533 | 1,142,125 | 1.20 |
| 2.0.32 | 32/45 | 71% (57%–82%) | 0 | 6.9 | 1,507 | 73,065,059 | 1,441,452 | 1.53 |
| 2.4.3 | 34/45 | 76% (61%–86%) | 0 | 5.7 | 1,690 | 84,580,407 | 1,533,809 | 1.60 |

All 180 trials are valid. All 180 say-hello canaries scored 1.0. Costs are estimates at list
prices; the subscription does not report quota used per request.

## Per task (passes out of 5)

| Task | 1.0.223 | 1.19.6 | 2.0.32 | 2.4.3 | Median agent min (per version) |
|---|---|---|---|---|---|
| count-dataset-tokens | 1/5 | 5/5 | 5/5 | 5/5 | 15 / 4 / 8 / 6 |
| dna-insert | 1/5 | 0/5 | 1/5 | 3/5 | 10 / 4 / 15 / 10 |
| etree-xml-diff-patch | 4/5 | 4/5 | 3/5 | 3/5 | 52 / 10 / 10 / 14 |
| fix-ocaml-gc | 5/5 | 5/5 | 5/5 | 5/5 | 13 / 6 / 8 / 7 |
| httpx-streaming-json-iteration | 4/5 | 2/5 | 3/5 | 2/5 | 65 / 9 / 9 / 11 |
| kv-store-grpc | 5/5 | 5/5 | 5/5 | 5/5 | 1 / 3 / 1 / 1 |
| log-summary-date-ranges | 5/5 | 5/5 | 5/5 | 5/5 | 0 / 0 / 0 / 0 |
| swebenchverified-fix-django-mti-parent-link | 1/5 | 0/5 | 0/5 | 1/5 | 22 / 4 / 2 / 4 |
| torch-tensor-parallelism | 5/5 | 5/5 | 5/5 | 5/5 | 14 / 6 / 7 / 6 |

## Paired comparisons

Each block runs every version on the same task, so versions are compared block by block. Only
blocks where exactly one of the two versions passed carry information.

| Comparison | Only first passed | Only second passed | Exact McNemar p |
|---|---|---|---|
| 1.0.223 vs 1.19.6 | 5 | 5 | 1.00 |
| 1.0.223 vs 2.0.32 | 5 | 6 | 1.00 |
| 1.0.223 vs 2.4.3 | 5 | 8 | 0.58 |
| 1.19.6 vs 2.0.32 | 3 | 4 | 1.00 |
| 1.19.6 vs 2.4.3 | 1 | 4 | 0.38 |
| 2.0.32 vs 2.4.3 | 4 | 6 | 0.75 |

No difference is significant, before or after correcting for six comparisons.

## Statistical power

Two versions disagree in 21% of blocks on average. Simulated power of the exact McNemar test
(two-sided, 5% level) to detect a true gap in pass rate, with blocks treated as independent:

| True gap | 45 blocks | 90 blocks | 180 blocks | 400 blocks |
|---|---|---|---|---|
| 5% | 5% | 12% | 25% | 55% |
| 10% | 20% | 48% | 82% | 99% |
| 15% | 51% | 89% | 100% | 100% |
| 20% | 88% | 100% | 100% | 100% |

At 45 blocks the gap detectable with 80% power is about 18–19 points; the largest observed gap is
3 of 45 (7 points). This is optimistic: blocks come from only 9 tasks, so repetitions of one task
are correlated, and four tasks (fix-ocaml-gc, kv-store-grpc, log-summary-date-ranges,
torch-tensor-parallelism) were passed by every version every time and carry no information. All
disagreements come from the other 25 blocks.

## Notes

- **httpx failures are real, not a flaky test.** Every failing httpx trial fails only
  `test_aiter_json_invalid_closes_response[trio]`. Re-running the verifier 30 times each on the
  reference solution, two passing patches and three failing patches gave the same result every
  time (job 93581, [`receipts/repeat-verifier-93581/`](../../receipts/repeat-verifier-93581/)).
- **1.0.223 is slow and long-running.** It hit the task's agent time limit in 8 trials (all 5
  count-dataset-tokens trials and 2 torch-tensor-parallelism trials at 15 minutes, 1 dna-insert
  trial at 30) and used two to three times the tokens of the other versions. On etree and httpx it takes 50–65 minutes against about 10, yet passes them
  more often. Timed-out trials are valid and scored on what they left behind.
- **Django's two passes.** 1.0.223's pass (block 02-04) was checked: it searched the container
  (git objects, pip cache, test files) and found nothing, then wrote the upstream fix from memory.
  2.4.3's pass has not been read yet. The task is offline, so no answer could be fetched.
- **Rate limits inside kept runs.** 20 requests got HTTP 429 (`rate_limited`, not
  `quota_exhausted`): 14 in block 03-08, 3 in 02-03, 2 in 03-04, 1 in 03-05. HRR set aside the 5
  trials affected (four in 03-08, one in 02-03; reason `upstream_errors`) and re-ran each within
  the same run; the re-runs are the scored trials. Those re-runs ran later than the rest of their
  block, so blocks 02-03 and 03-08 are not fully time-matched (spec: flag for the matched/unmatched
  sensitivity analysis).
- **1.19.6 memory.** Its say-hello canary twice went over the 4096 MB kill limit at the start of a
  job (blocks 01-06 and 04-01), stopping the chain. Each block was restarted fresh; see `attempts.md`.
- **Corrections to mid-run reports.** Interim status messages said torch-tensor-parallelism had
  one failure and implied 2.0.32 never passes etree. The tables above are the record.
- Blocks of kv-store-grpc and torch-tensor-parallelism ran at concurrency 1 (they listen on
  ports), so their four versions ran one after another, not side by side.
