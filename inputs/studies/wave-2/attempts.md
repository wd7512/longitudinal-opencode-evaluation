# Attempts: wave-2

| Job | Study commit | Result |
|---|---|---|
| 94222 (chain 94223–94229) | 5fab9c1 | First start. HRR v0.1.10, tasks `824800a`, 64 CPUs, 160 GB. |
| 94222 (during the job) | 5fab9c1 | **Block 01-01 (featurebench-add-feature-lightning-hooks): 1.19.6 made no model request.** Its startup git snapshot of the Lightning codebase ran at full CPU for the whole 30-minute limit (`timed_out`, `no_requests`, scored 0, valid). 2.0.32 and 2.4.3 passed; 1.0.223 timed out after 99 requests. Owner's decision (2026-12-06): keep running; the 0 stands as that release's default behaviour, and the write-up reports no-request trials as their own outcome, with results shown with and without them. |
| 94222 (chain 94223–94229) | 5fab9c1 | Blocks 01-01 to 01-15 and 02-01 onwards ran across 94222 (`overall=2`, time ran out), 94223 (`overall=2`) and 94224. |
| 94224 (chain 94225–94229 refused unstarted) | 5fab9c1 | Blocks to 03-06 done and valid (36 of 75). **Stopped at block 03-07 by the say-hello canary** at 05:29 UTC on 2026-12-07: the memory watchdog killed OpenCode 1.19.6 in its canary (`oom_killed`, reward None), so no study trial launched. Restarted fresh by the standing rule: `failed` moved to `failed-94224`, the run-id to `.run-id-canary-oom-94224`. Noticed at 11:00 UTC (no watcher was running, and the login had expired), so about 5.5 hours were lost. |
| 95014 (chain 95015–95019) | 9c36df3 | Resumes at block 03-07 (fresh). Study commit differs from 5fab9c1 only in `attempts.md`. |
| 95014 | 9c36df3 | Blocks 03-07 to 03-15 done and valid; stopped in 04-01 when its time ran out (`overall=2`, 17:28 UTC). |
| 95015 (chain 95016–95019 refused unstarted) | 9c36df3 | Blocks 04-01 and 04-02 done and valid (47 of 75). **Stopped at block 04-03 (bix-cpg-density-jackdaw) by the say-hello canary** at 18:40 UTC on 2026-12-07: the memory watchdog killed OpenCode 1.19.6 in its canary (`oom_killed`); the other three canaries passed and no study trial launched. Restarted fresh by the standing rule, automatically by the watcher at 19:19 UTC: `failed` moved to `failed-95015`, the run-id to `.run-id-canary-oom-95015`. About 40 minutes lost. |
| 95054 (chain 95055–95057) | 1db78bd | Resumes at block 04-03 (fresh). Study commit differs from 9c36df3 only in `attempts.md`. |
