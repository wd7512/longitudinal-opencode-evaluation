# DeepSeek V4.1 Flash 1214 vs 1017 and Muse Ember 1.1 in OpenCode

**The 14 December DeepSeek update (1214) is a statistical tie with the older 1017 on solve rate
in OpenCode 2.4.3: 67/100 against 63/100. It gets there with roughly half the requests, tokens,
wall time and cost. Muse Ember 1.1 remains behind at 48/100.**

The full record and caveats are in [`results.md`](results.md); scripts are
[`scripts/compare.py`](scripts/compare.py) and [`scripts/charts.py`](scripts/charts.py).

## The question

Three models, same conditions: 20 offline tasks from the matched cohort, five repetitions, OpenCode
2.4.3, each as a Go subscriber would get it.

- **DeepSeek V4.1 Flash 1017**, variant `high`: the oc-2.4.3 arm of waves 1–2 (4–8 Dec 2026).
- **DeepSeek V4.1 Flash 1214**, variant `high`: OpenCode Go moved the `deepseek-v4.1-flash` id to
  the 1214 update on 14 Dec; this study ran 15–16 Dec with the same route, id, tasks, pins and HRR
  as the waves' 2.4.3 arm.
- **Muse Ember 1.1**, provider default `max`, free route: the 9–11 Dec 2026 run from the earlier
  post.

## Results table

Median (mean) per trial; Ember cost is a list-price what-if because it was served free.

| Metric | DeepSeek 1017 (high) | DeepSeek 1214 (high) | Muse Ember 1.1 (max) |
| --- | --- | --- | --- |
| Pass rate | 63.0% (63/100) | 67.0% (67/100) | 48.0% (48/100) |
| Model requests | 28.5 (32.3) | 16.0 (17.3) | 19.5 (23.0) |
| Total input tokens | 553k (1.60M) | 232k (512k) | 488k (1.11M) |
| ↳ Cached input tokens | 517k (1.54M) | 212k (476k) | 423k (1.03M) |
| ↳ Uncached input tokens | 34.5k (54.8k) | 19.9k (35.1k) | 41.9k (76.0k) |
| Output tokens | 15.6k (31.8k) | 8.4k (18.4k) | 16.1k (52.1k) |
| Agent wall time (min) | 4.47 (8.59) | 2.35 (5.85) | 3.04 (5.26) |
| Estimated cost ($/trial) | $0.0160 ($0.0319) | $0.0088 ($0.0177) | $0.0113 ($0.0256) |

![Six-panel comparison of solve rate, cost, wall time, requests, output tokens and tok/s](charts/workflow-summary.png)

Values are median (mean) per trial. Cost: DeepSeek at its recorded list-price estimate; Ember at
Meta's list card ($0.07/$0.002/$0.35 per 1M) as a what-if — it was served free. Box plots use all
100 valid trials per model; dots are single trials. Whole-task bootstrap intervals resample tasks,
not trials (10,000 resamples, seed 20261211). Between-run, not interleaved.

## What changed with 1214

- **Solve rate: 67/100 vs 63/100, +4 points, a statistical tie.** On the 100 task × repetition pairs,
  1214 wins 14 and loses 10 (exact McNemar p = 0.541). By task: 7 better, 3 worse, 10 tied (sign
  test p = 0.344). Whole-task bootstrap for the difference: −6 to +13 points.
- **About half the work and cost.** Median requests drop from 28.5 to 16.0 (−44%), total input
  tokens from 160M to 51M, output tokens from 3.2M to 1.8M, median wall time from 4.47 to 2.35 min
  (−47%) and median cost from $0.0160 to $0.0088 (−45%). Total recorded cost over the 100 trials is
  $1.77 vs $3.19.
- **Fewer, smaller exchanges; slightly slower per token.** Median output rate is 69.6 vs 86.9 tok/s
  (ratio 0.84×), but the output is shorter, so overall wall time is much lower.
- **Task changes are spread.** Biggest regression: `hf-model-inference` 5/5 → 2/5. Biggest gains:
  `bix-cpg-density-jackdaw` 0/5 → 2/5 and `dacode-predict-essay-scores` 2/5 → 4/5.

The efficiency gain repeats on OpenCode 2.5.1: DeepSeek 1214 scores 62/100 against 1017's 63/100
(9 wins / 10 losses, McNemar p = 1.000), while median requests fall from 25.5 to 13.0, median wall
time from 4.69 to 1.82 min and total recorded cost from $2.84 to $1.83. See
[`analysis/deepseek-1214/results.md`](../deepseek-1214/results.md).

## Ember is still behind

DeepSeek 1214 passes 67/100 against Ember's 48/100: +19 points, whole-task bootstrap +2 to +35
points. 1214 passes more often on 12 tasks and less often on only 2 (`hf-model-inference` 2/5 vs
4/5 and `build-word2vec-pipeline` 1/5 vs 5/5), tied on 6 (sign test p = 0.013). This is a between-run
comparison, not paired. The earlier 1017-vs-Ember comparison was +15 points (bootstrap −1 to +29),
so the new DeepSeek release does not change Ember's standing on these tasks.

At list price, 1214's median trial cost is about 78% of Ember's ($0.0088 vs $0.0113), and its
aggregate list cost is $1.77 vs $2.56. Ember is still the much faster token generator (median 182
vs 70 tok/s), but uses more output tokens and requests; its median wall time is 3.04 min vs 1214's
2.35 min. Its free id was retired on 2026-12-16. A partial 60-block repeat was stopped when the id
was retired (48/60 passed, against 32/60 on the same cells in the original run); because it is an
uneven partial subset, it is a footnote only and does not re-check the 48% result.

## Limits

- **Different dates.** 1017 ran 4–8 Dec, Ember 9–11 Dec, 1214 15–16 Dec 2026. They were not
  interleaved; the DeepSeek id also changed under the same `deepseek-v4.1-flash` name on 14 Dec.
- **Pairing.** 1214 vs 1017 is paired by task and repetition index for the McNemar test; it is not a
  simultaneous-block comparison. Ember comparisons are unpaired between-run comparisons.
- **Failure classes.** All 100 trials per model are classified from verifier outputs: DeepSeek 1214
  had 29 wrong answers, 4 no-answer time-limit trials, no self-ended no-answer trials and no
  crash/kill. Its four no-answers were three `hf-model-inference` trials (server not running) and
  one `dacode` trial. Ember's 19 self-ended no-answer trials remain the distinctive failure class;
  1214 keeps 1017's pattern. The verifier outputs are on Isambard scratch, not in the committed
  bundles; the rules match the earlier 1017/Ember CSV.
- **Twenty tasks, offline.** Results are about tasks like these; repetition is limited and
  confidence intervals are wide.
- **Costs are estimates.** Ember's served cost was $0; its table column is a list-price what-if.

## Bottom line

The 1214 update does not measurably change DeepSeek's solve rate on OpenCode 2.4.3 in these 100
trials, but it cuts the work behind each trial roughly in half — about 45% lower cost and 45% lower
median wall time than 1017. DeepSeek 1214 is also clearly ahead of Muse Ember 1.1 on this panel
(67 vs 48), while Ember's free route can no longer be re-checked.
