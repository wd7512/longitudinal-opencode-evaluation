# Attempts: ember-releases

| Job | Study commit | Result |
|---|---|---|
| — | (correction, 2026-12-11) | The comment in `study.toml` about the reasoning setting is wrong and is left as written (a pinned input). The OpenCode Go free route passes `reasoning_effort` through to Meta: `none` returns Meta's HTTP 400, an unknown level returns 400, `minimal` cuts reasoning to about a third. With no setting sent, Muse Ember runs at Meta's documented default, `max`, so every trial of this study ran at `max`. See `analysis/ember-2.4.3/results.md`, Further checks. |
