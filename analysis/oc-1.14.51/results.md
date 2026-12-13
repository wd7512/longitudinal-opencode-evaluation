# OpenCode 1.14.51 with DeepSeek V4.1 Flash: stopped on memory (2026-12-13)

**Result: under the study's memory rules, OpenCode 1.14.51 cannot reliably finish the say-hello check-in, so the study was stopped after one block.** Decision 2026-12-13: report this as the result rather than raise the limit for this release only (that would run it under looser conditions than every other release) or keep restarting (that would favour lucky attempts).

## What happened

Every block opens with a say-hello check-in per release: the agent writes `/app/hello.txt`. HRR's memory watchdog kills a trial at 4x its task's declared memory, 4,096 MB for say-hello (declared 1,024 MB), the same for every release.

| Attempt | Job | Trial | OpenCode 1.14.51 peak memory | Outcome |
|---|---|---|---|---|
| Block 01-01 | 95738 | say-hello | 4,093 MB (process alone; container 4,097 MB) | killed at the limit, after writing hello.txt |
| Block 01-01, fresh restart | 95912 | say-hello | 2,743 MB | passed |
| Block 01-01 | 95912 | dacode-predict-essay-scores (limit 4,096 MB) | 2,554 MB | passed |
| Block 01-02 | 95912 | say-hello | 4,652 MB (process) | killed |

Two of three check-ins were killed. No trial failed for any other reason.

## Compared with the other releases (say-hello check-ins, DeepSeek studies)

| Release | Check-ins | Median peak | Highest peak |
|---|---|---|---|
| 1.0.223 | 139 | 486 MB | 560 MB |
| **1.14.51** | 3 | 2,743 MB | 4,652 MB (killed twice) |
| 1.19.6 | 139 | 787 MB | 3,691 MB |
| 2.0.32 | 139 | 386 MB | 498 MB |
| 2.1.4 | 20 | 382 MB | 457 MB |
| 2.2.7 | 20 | 495 MB | 614 MB |
| 2.3.2 | 20 | 518 MB | 560 MB |
| 2.4.3 | 139 | 490 MB | 630 MB |
| 2.5.1 | 100 | 471 MB | 532 MB |

Counts include only check-ins that finished (killed ones leave no trial record in the evidence bundle; their peaks come from `memory-watch.jsonl`). 1.19.6 is the only other release with large spikes, and its check-in is also occasionally killed in the Muse Ember study; 1.14.51 is far worse. The memory is OpenCode's own process, not the task, so this looks like a memory problem in the mid-1.x line that 2.0 removed.

## Evidence

On Isambard scratch (not committed): `runs/oc-1.14.51/` (block 01-01 done; `failed` marker from block 01-02 kept so the study cannot resume by accident), `runs/oc-1.14.51-set-aside/95738-block-01-01/`, `evidence/oc-1.14.51/block-01-01-…/`. Receipts `study-95738`, `study-95912`. History in `inputs/studies/oc-1.14.51/attempts.md`.
