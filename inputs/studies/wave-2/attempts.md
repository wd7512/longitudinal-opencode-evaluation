# Attempts: wave-2

| Job | Study commit | Result |
|---|---|---|
| 94222 (chain 94223–94229) | 5fab9c1 | First start. HRR v0.1.10, tasks `824800a`, 64 CPUs, 160 GB. |
| 94222 (during the job) | 5fab9c1 | **Block 01-01 (featurebench-add-feature-lightning-hooks): 1.19.6 made no model request.** Its startup git snapshot of the Lightning codebase ran at full CPU for the whole 30-minute limit (`timed_out`, `no_requests`, scored 0, valid). 2.0.32 and 2.4.3 passed; 1.0.223 timed out after 99 requests. Owner's decision (2026-12-06): keep running; the 0 stands as that release's default behaviour, and the write-up reports no-request trials as their own outcome, with results shown with and without them. |
