# Attempts: meta-ember-2x

Key: `$SCRATCHDIR/.secrets/loe-meta-api.env` (600, `META_API_KEY`), a free Meta Model API key; limits on 2026-12-14: 150 requests and 3M tokens per minute. Run as five shards (`LOE_SHARD=k/5`), one node each: every free milan node at the time (a job takes 160 GB of a node's ~250 GB, so one per node).

| Job | Study commit | Result |
|---|---|---|
| 96311–96314 | cbba706 | Four shards (`k/4`), 2026-12-14 17:26; cancelled at ~17:28 while loading images (no block started, no run folders, no markers) to re-split over five nodes when a fifth became free. |
| 96315–96319 | cbba706 | Five shards (`LOE_SHARD=0/5`…`4/5`) on x3002c0s20b1m0, x3002c0s20b4m0, x3002c0s22b2m0, x3002c0s22b3m0, x3002c0s22b4m0, from 2026-12-14 ~17:30. All 30 say-hello canaries of the first blocks passed. Few 429s ("Output token rate limit exceeded", classed `rate_limited`, retried by OpenCode); Meta's API stalls mid-response in bursts (proxy cuts them, 504 `stalled`), which invalidated some trials (`upstream_errors`, re-run by HRR). Block 01-10 (django, shard 4): four trials `environment_failed` (task container start timed out after 3600 s; the django image is pulled per node, not in the image cache), retried by HRR. |
| 96315 | cbba706 | Shard 0 stopped 2026-12-14 19:22 with `overall=2` in block 01-06 (etree): HRR halted on `upstream_failure_streak` (10 consecutive failed requests, all `stalled`). Not a quota halt; block resumable. 7 blocks done study-wide. |
| 96335 | 586f0eb | Shard 0 resubmitted (`LOE_SHARD=0/5`) by decision, x3002c0s20b1m0, 2026-12-14 ~19:30; resumes block 01-06. |
