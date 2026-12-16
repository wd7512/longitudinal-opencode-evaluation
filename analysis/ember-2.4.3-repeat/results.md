# Muse Ember 1.1 repeat on OpenCode 2.4.3 (partial: 60/100 blocks)

**What this is.** `ember-2.4.3-repeat` attempted to re-run the earlier Muse Ember 1.1 free-route
study (`ember-2.4.3`, 48/100) under the same conditions: OpenCode 2.4.3, 20 tasks × 5 repetitions,
same free id (`opencodego/muse-ember-1.1-free`), pins, seed, order, limits and HRR 182d8e3. It is a
footnote only and is not part of the three-way 1214 comparison in
[`analysis/deepseek-1214-oc-2.4.3/results.md`](../deepseek-1214-oc-2.4.3/results.md).

- Study inputs: [`inputs/studies/ember-2.4.3-repeat/`](../../inputs/studies/ember-2.4.3-repeat/).
  Attempts and stop reason: [`attempts.md`](../../inputs/studies/ember-2.4.3-repeat/attempts.md).
- Jobs: 96549 (shard 2/5), 96669 (shard 3/5), 96670 (shard 4/5) completed 60 blocks on
  2026-12-15 16:45–22:49 UTC. Shards 0 and 1 (jobs 96716, 96717) failed the canary at
  2026-12-16 11:56 UTC: OpenCode Go returned HTTP 410 `ModelDeprecated` for
  `muse-ember-1.1-free` ("Use muse-ember-1.1 instead"). The study was stopped; the last block
  before the failure finished 2026-12-15 ~22:50 UTC.
- Evidence: [`evidence/ember-2.4.3-repeat/`](../../evidence/ember-2.4.3-repeat/); all 60 block
  audits pass and all 60 trials are valid.

## Result (partial, not comparable as a full study)

The 60 completed blocks are 12 of the 20 block positions across all five repetitions (block
positions 03, 04, 05, 08, 09, 10, 13, 14, 15, 18, 19, 20; the task order is permuted across
repetitions), covering all 20 tasks 1–4 times each. They passed **48/60**. On the same 60 cells the
original Ember run passed **32/60**. The free id is no longer available, so the original 48/100
result cannot be re-checked in full; because this subset is partial and uneven across tasks, the
48/60 figure is a documented footnote only, not a replacement for the 48/100 result.
