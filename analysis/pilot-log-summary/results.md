# Pilot: log-summary-date-ranges, 4 versions × 5 repetitions

**What this is.** A ceiling sanity check. Every harness in the screening data solved this task, so
it validates the setup (blocks, concurrency 4, canaries, memory policy, ledgers, evidence), not
version differences. Five trials per version give wide intervals: 5/5 is 57–100% (Wilson 95%).

- Study inputs: [`inputs/studies/pilot-log-summary/`](../../inputs/studies/pilot-log-summary/) (seed 20261202; order in `order.txt`)
- Job 91217, study commit `db82bbe`, HRR v0.1.6 (`f551a14`), milan node `x3002c0s20b1m0`. Receipt: [`receipts/study-91217/summary.txt`](../../receipts/study-91217/summary.txt), all blocks `=0`, `overall=0`, `work_removed=1`.
- Evidence: [`evidence/pilot-log-summary/block-NN/<run-id>/`](../../evidence/pilot-log-summary/), unedited; each passes `hrr verify-evidence`. Ledger audit per block: `evidence/pilot-log-summary/block-NN/audit.txt`, all `audit=pass`.
- Model: `opencodego/deepseek-v4.1-flash`, variant `high`. All 150 requests (canaries included): HTTP 200, `served_model=deepseek-v4.1-flash`, no failovers, no errors, no 429s, no `quota_exhausted`. Every request sent `reasoning_effort: high`; every response had a finish reason and usage.

## Per version (pilot task only; medians over 5 trials)

| Version | Pass | Valid | Agent wall s | TTFT s | Output tok/s | Turns | Tool calls | Prompt tok (sum) | Cached (sum) | Completion tok (sum) | Cost est. $ (sum) | Peak MB (median / max) | Trials over 1× (2048 MB) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1.0.223 | 4/5 | 5/5 | 17.9 | 2.29 | 58.7 | 4 | 3 | 234,895 | 124,032 | 4,663 | 0.0198 | 524 / 647 | 0/5 |
| 1.19.6 | 5/5 | 5/5 | 78.0 | 1.52 | 70.3 | 5 | 3 | 200,905 | 164,096 | 4,076 | 0.0085 | 2,480 / 2,525 (1.21–1.23×) | **5/5** |
| 2.0.32 | 5/5 | 5/5 | 25.5 | 2.11 | 76.4 | 7 | 6 | 330,628 | 292,480 | 9,834 | 0.0125 | 425 / 432 | 0/5 |
| 2.4.3 | 5/5 | 5/5 | 25.9 | 2.05 | 79.0 | 7 | 5 | 339,076 | 284,672 | 9,350 | 0.0146 | 552 / 660 | 0/5 |

Canaries: 20/20 scored 1.0 (cost est. $0.0364). Whole job: $0.0918 estimated at list prices; the
OpenCode Go subscription does not report quota used per request, and no quota limit was hit.
Wall time: job 23.4 min (10:11:56–10:35:21 UTC), of which the 5 blocks took 16 min.

## Notes

- **The one failure** (block-05, 1.0.223, `log-summary-date-ranges__CqLXX33`) is a wrong answer,
  not a harness fault: the verifier expected 370 `ERROR` lines for `today` and the summary had 93.
  Valid trial, no errors.
- **Memory (tracked version difference, spec v0.2 change 10).** 1.19.6 went over the task's
  declared 2048 MB in every trial (peak 1.21–1.23×; warning rows in `memory-watch.jsonl`), and over
  its 1024 MB canary limit in 2 of 5 canaries. No trial reached the 4× kill. Under the old 1× kill,
  all five would have been killed (as in canaries 90801 and 90819). Other versions stayed below
  0.33×.
- **Invalid or set-aside trials:** none in job 91217. Job 91211 was aborted before any study trial
  (see [`attempts.md`](../../inputs/studies/pilot-log-summary/attempts.md)); nothing from it is scored.
- 1.19.6's median agent wall time (78 s) is about 3× the 2.x versions' with fewer turns and the
  lowest median TTFT. The cause is not yet examined.
