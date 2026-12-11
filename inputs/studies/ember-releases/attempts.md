# Attempts: ember-releases

| Job | Study commit | Result |
|---|---|---|
| 95576 (chain 95577) | 0d7c578 | Milan, x3002c0s20b1m0, 11:21–13:44 on 2026-12-11. Blocks 01-01 to 01-11 complete: 44 trials, all valid, 44/44 canaries 1.0. Block 01-12 failed at its canary: the oc-1.19.6 say-hello check-in sent one request to Muse Ember that got no response (no status, no output) before the 120 s agent limit (`AgentTimeoutError`), so hrr exit 1 and `failed`. No study trial launched. The 395 earlier check-in requests of Muse Ember all answered, the slowest in 12 s. |
| 95577 | 0d7c578 | Refused at start on the `failed` marker, as designed; nothing ran. Block 01-12's run folder, `.run-id` and `failed` moved to `runs/ember-releases-set-aside/` on scratch; it restarts fresh in the next job. |
| — | (correction, 2026-12-11) | The comment in `study.toml` about the reasoning setting is wrong and is left as written (a pinned input). The OpenCode Go free route passes `reasoning_effort` through to Meta: `none` returns Meta's HTTP 400, an unknown level returns 400, `minimal` cuts reasoning to about a third. With no setting sent, Muse Ember runs at Meta's documented default, `max`, so every trial of this study ran at `max`. See `analysis/ember-2.4.3/results.md`, Further checks. |
