# Attempts: oc-2.1-2.3

| Job | Study commit | Result |
|---|---|---|
| 95933, 95934, 95935 (builds) | a0f1fbb | HRR v0.1.10, one release each: 2.1.4 `sha256:f42b18cf695f…`, 2.2.7 `sha256:6aa7d3f6898b…`, 2.3.2 `sha256:d85f1ebddbc6…`, all `overall=0`; pinned in `inputs/harness-manifest.toml`. |
| 95936 (chain 95937) | c7141bb | Queued `afterany` the ember-releases chain (95932); started 2026-12-12 ~19:22 on x3002c0s20b2m0 when 95932 ended. |
| 95936 | c7141bb | x3002c0s20b2m0, 2026-12-12 19:22 to 12-13 ~19:00 (24-hour limit, resumable). |
| 95937 | c7141bb | x3002c0s20b2m0, 2026-12-13 ~19:00–19:59. 88 blocks done. Block 05-09: the say-hello canaries got HTTP 429 `GoUsageLimitError` ("OpenCode Go usage limit reached (weekly, resets in 4h 1m)"), so the oc-2.2.7 canary was invalid and the block `failed` (not a quota-halt marker, because the 429 came at the canary). No study trial launched. Held per the weekly-quota rule; restart the block fresh after the reset (~2026-12-14 00:00 UTC). |
| restart | 6b0923e | Decision 2026-12-13: restart after the Go weekly reset. Block 05-09 set aside (`runs/oc-2.1-2.3-set-aside/95937-block-05-09/`) and the study submitted with `--begin=2026-12-14T00:05:00` (Ember stays paused). |
