# DeepSeek V4.1 Flash 1017 and 1214 vs Muse Ember 1.1 on OpenCode 2.4.3

**What this is.** Three models on the same 20 offline tasks and OpenCode 2.4.3, five repetitions
each: 100 scored trials per model.

- **DeepSeek V4.1 Flash 1017 (`high`)**: the oc-2.4.3 arm of waves 1 and 2, 4–8 December 2026. This
  is the 63/100 from the earlier Ember post.
- **DeepSeek V4.1 Flash 1214 (`high`)**: `deepseek-1214-oc-2.4.3`, 15–16 December 2026. OpenCode Go
  moved its `deepseek-v4.1-flash` id to the 1214 update on 2026-12-14; the study uses the same
  route, id, variant, tasks, pins and HRR as the waves' 2.4.3 arm.
- **Muse Ember 1.1 (`max`, free route)**: `ember-2.4.3`, 9–11 December 2026. Ember sent no
  `reasoning_effort` and ran at Meta's documented default, `max`. Its free id was retired on
  2026-12-16, after these runs.

The three runs are on different dates and are not interleaved. 1214 and 1017 can additionally be
compared as 100 task × repetition pairs (as in the handover's `table.py`), but the paired McNemar
test is not a simultaneous-block test; comparisons with Ember use the whole-task bootstrap and
task-level sign test instead.

- Study inputs: [`inputs/studies/deepseek-1214-oc-2.4.3/`](../../inputs/studies/deepseek-1214-oc-2.4.3/)
  (seed 20261210; attempts in [`attempts.md`](../../inputs/studies/deepseek-1214-oc-2.4.3/attempts.md)).
  Ember: [`inputs/studies/ember-2.4.3/`](../../inputs/studies/ember-2.4.3/); waves:
  [`inputs/studies/wave-1/`](../../inputs/studies/wave-1/) and
  [`inputs/studies/wave-2/`](../../inputs/studies/wave-2/).
- Tasks: [`longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks) at
  `824800a`, django at `a3cbf21`, the 20-task matched cohort. Every task runs without internet.
- Evidence: [`evidence/deepseek-1214-oc-2.4.3/`](../../evidence/deepseek-1214-oc-2.4.3/),
  [`evidence/ember-2.4.3/`](../../evidence/ember-2.4.3/), and the `oc-2.4.3` rows of
  [`evidence/wave-1/`](../../evidence/wave-1/) and [`evidence/wave-2/`](../../evidence/wave-2/).
  All bundles pass `hrr verify-evidence`.
- Tables and checks: [`scripts/compare.py`](scripts/compare.py) (`uv run python analysis/deepseek-1214-oc-2.4.3/scripts/compare.py`), which follows the handover's `scripts/table.py` filtering and format.
- HRR v0.1.10 for 1214; 182d8e3 (v0.1.10 plus the Muse Ember cards) for Ember; same pins and limits.
  1214 ran on milan nodes `x3002c0s22b2m0/b3m0/b4m0` and `x3002c0s20b4m0`, 48 GB per job.

## Summary table (old-post format: median (mean) per trial)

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

Ember's cost row is a **list-price what-if** ($0.07/M input, $0.002/M cached input, $0.35/M output);
it was served free, so its recorded cost is $0.00 (total list-price $2.56 against DeepSeek 1017's
$3.19 and 1214's $1.77). DeepSeek costs are the recorded estimates at the DeepSeek card
($0.15/M input, $0.003/M cached input, $0.60/M output; the formula reproduces every recorded cost
exactly).

## Result

### 1214 vs 1017: statistical tie on pass rate, about half the work

DeepSeek 1214 passed **67/100** against 1017's **63/100**: +4 points. On the 100 task × repetition
pairs, 1214 won 14, lost 10, and the exact two-sided McNemar p is **0.541**. By task, 1214 passed more
often on 7, less often on 3, and tied on 10 (sign test p = 0.344). The whole-task bootstrap 95%
interval for the difference is **−6 to +13 points**. With 20 tasks the data cannot show a meaningful
accuracy difference either way; the handover's summary is "statistical tie".

The efficiency change is large and consistent in direction:

- median requests per trial 16.0 vs 28.5 (−44%); mean 17.3 vs 32.3
- total input tokens 51.2M vs 159.8M (−68% in aggregate; median per trial 232k vs 553k)
- output tokens 1.8M vs 3.2M (−42% in aggregate; median per trial 8.4k vs 15.6k)
- median agent wall time 2.35 vs 4.47 min (−47%); mean 5.85 vs 8.59 min
- estimated cost $0.0088 vs $0.0160 per trial (−45% median); total $1.77 vs $3.19
- cached share 93.1% vs 96.6% of prompt tokens

The output rate of 1214 is somewhat lower (median 69.6 vs 86.9 tok/s; ratio of per-task means
0.84×, 95% interval 0.77×–0.92×), but fewer requests and fewer output tokens still give a shorter
median wall time. Ratios of per-task means: requests 0.53× (0.44–0.68), cost 0.55× (0.45–0.69),
wall time 0.68× (0.52–0.92), output tokens 0.58× (0.46–0.72). See
[`charts/paired-forest.png`](charts/paired-forest.png).

The ten tasks whose pass counts changed between 1017 and 1214:

| Task | 1017 | 1214 | Change |
| --- | --- | --- | --- |
| bix-cpg-density-jackdaw | 0/5 | 2/5 | +2 |
| build-word2vec-pipeline | 0/5 | 1/5 | +1 |
| dacode-predict-essay-scores | 2/5 | 4/5 | +2 |
| dna-insert | 3/5 | 2/5 | −1 |
| etree-xml-diff-patch | 3/5 | 4/5 | +1 |
| hf-model-inference | 5/5 | 2/5 | −3 |
| httpx-streaming-json-iteration | 2/5 | 3/5 | +1 |
| large-scale-text-editing | 2/5 | 3/5 | +1 |
| pypi-server | 4/5 | 5/5 | +1 |
| swebenchverified-fix-django-mti-parent-link | 1/5 | 0/5 | −1 |

The biggest single regression is `hf-model-inference` (5/5 → 2/5); gains are spread across several
tasks, with `bix-cpg-density-jackdaw` and `dacode-predict-essay-scores` the largest improvements.

### 1214 vs Ember: the 1017 advantage is retained

DeepSeek 1214 passed **67/100** against Muse Ember's **48/100**: +19 points. The whole-task bootstrap
95% interval is **+2 to +35 points**, and 98.4% of resamples put 1214 ahead. 1214 passed more often
on 12 tasks, less often on 2 (`hf-model-inference` 2/5 vs 4/5 and `build-word2vec-pipeline` 1/5 vs
5/5), and tied on 6; task sign test p = 0.013. This is a between-run comparison (different dates and
blocks), not paired.

For reference, the old 1017 vs Ember comparison on these same tasks gives +15 points, whole-task
bootstrap −1 to +29 points, the same 12/2/6 task split and sign test p = 0.013.

Every failed trial is now classified from the tests' own output with the same rules as the earlier
post ([`failure-classes.csv`](failure-classes.csv) for 1214, written by
[`scripts/classify_failures.py`](scripts/classify_failures.py) from the verifier outputs on Isambard
scratch; the verifier outputs themselves are not in the committed bundles):

| Outcome class | DeepSeek 1017 | DeepSeek 1214 | Muse Ember 1.1 |
| --- | ---: | ---: | ---: |
| Passed | 63 | 67 | 48 |
| Wrong answer | 35 | 29 | 27 |
| No answer — agent ended its turn | 0 | 0 | 19 |
| No answer — time limit | 1 | 4 | 4 |
| No answer — crash/kill | 1 | 0 | 2 |

DeepSeek 1214's 33 failures are 29 wrong answers and 4 no-answer time-limit trials, with no
self-ended no-answer trials and no crash/kill; its four no-answer failures are three
`hf-model-inference` trials (server not running, all three of its failures there) and one `dacode`
trial. So 1214 keeps 1017's pattern: the distinctive 19 self-ended no-answer trials are still
Ember's. Ember's output is also much longer-tailed (5.2M output tokens total, including nine
responses that hit the 256k cap in the old run), which explains its higher list-price mean cost
and tok/s.

At list price, 1214's median trial cost is about 78% of Ember's (22% cheaper), and its aggregate
list cost is $1.77 vs $2.56 (31% less). On per-task mean ratios, 1214 uses 0.75× the requests
(0.61–0.92), 0.35× the output tokens (0.20–0.65), and 0.69× the cost (0.44–1.16); its output rate is
0.39× Ember's (Ember generates faster), while mean wall time ratio is 1.11× (0.75–1.49) even though
median wall time is shorter (2.35 vs 3.04 min). In short, 1214 is cheaper and shorter overall, but not
faster at generating tokens.

## Per task (passes out of 5)

Sorted by 1017 passes, then task name.

| Task | 1017 | 1214 | Ember | Median agent min (1017 / 1214 / Ember) |
| --- | --- | --- | --- | --- |
| bix-diff-expr-mirna | 5/5 | 5/5 | 5/5 | 4 / 1 / 1 |
| build-pov-ray | 5/5 | 5/5 | 3/5 | 3 / 2 / 2 |
| count-dataset-tokens | 5/5 | 5/5 | 2/5 | 6 / 2 / 3 |
| fix-ocaml-gc | 5/5 | 5/5 | 4/5 | 7 / 6 / 13 |
| hf-model-inference | 5/5 | 2/5 | 4/5 | 1 / 15 / 1 |
| kv-store-grpc | 5/5 | 5/5 | 1/5 | 1 / 1 / 2 |
| log-summary-date-ranges | 5/5 | 5/5 | 5/5 | 0 / 0 / 0 |
| nginx-request-logging | 5/5 | 5/5 | 4/5 | 1 / 1 / 1 |
| torch-tensor-parallelism | 5/5 | 5/5 | 5/5 | 6 / 2 / 4 |
| pypi-server | 4/5 | 5/5 | 4/5 | 1 / 1 / 1 |
| dna-insert | 3/5 | 2/5 | 1/5 | 10 / 3 / 4 |
| etree-xml-diff-patch | 3/5 | 4/5 | 2/5 | 14 / 12 / 7 |
| dacode-predict-essay-scores | 2/5 | 4/5 | 0/5 | 25 / 19 / 11 |
| httpx-streaming-json-iteration | 2/5 | 3/5 | 0/5 | 11 / 8 / 5 |
| large-scale-text-editing | 2/5 | 3/5 | 1/5 | 4 / 8 / 7 |
| qcircuitbench-design-ternary-simon-circuit-n3 | 1/5 | 1/5 | 1/5 | 19 / 12 / 4 |
| swebenchverified-fix-django-mti-parent-link | 1/5 | 0/5 | 0/5 | 4 / 1 / 2 |
| bix-cpg-density-jackdaw | 0/5 | 2/5 | 1/5 | 10 / 4 / 1 |
| build-word2vec-pipeline | 0/5 | 1/5 | 5/5 | 0 / 1 / 1 |
| codepde-solve-navier-stokes-1d | 0/5 | 0/5 | 0/5 | 42 / 19 / 9 |

## Replication on OpenCode 2.5.1 (1214 vs 1017)

`deepseek-1214` reran DeepSeek 1214 on OpenCode 2.5.1; `oc-2.5.1` is the partner 1017 run, which
ran on 2026-12-10 to 12-11 (before the Go id moved to 1214). Both have 100/100 valid trials.

| Metric | DeepSeek 1017 (high), 2.5.1 | DeepSeek 1214 (high), 2.5.1 |
| --- | --- | --- |
| Pass rate | 63.0% (63/100) | 62.0% (62/100) |
| Model requests | 25.5 (30.0) | 13.0 (16.4) |
| Total input tokens | 466k (1.36M) | 146k (506k) |
| ↳ Cached input tokens | 427k (1.31M) | 128k (469k) |
| ↳ Uncached input tokens | 30.6k (48.6k) | 18.7k (36.6k) |
| Output tokens | 13.7k (28.7k) | 7.5k (19.0k) |
| Agent wall time (min) | 4.69 (8.16) | 1.82 (5.16) |
| Estimated cost ($/trial) | $0.0150 ($0.0284) | $0.0079 ($0.0183) |

The pass-rate tie replicates: 62 vs 63, 9 paired wins and 10 losses for 1214, exact McNemar
p = 1.000. The efficiency gain also replicates: median requests 13.0 vs 25.5, total input 50.6M vs
135.5M, median wall time 1.82 vs 4.69 min, total recorded cost $1.83 vs $2.84 (−36%). On 2.5.1,
1214 had 3 timeouts and 1 OOM-killed trial; 1017 had 5 timeouts and 1 OOM-killed trial. Comparing
1214 across OpenCode versions: 67/100 on 2.4.3 vs 62/100 on 2.5.1, 12 wins and 7 losses for 2.4.3,
p = 0.359; no clear version effect is detected.

See [`analysis/deepseek-1214/results.md`](../deepseek-1214/results.md) for the replication study's
record.

## Ember repeat: partial, stopped when the free id was retired

`ember-2.4.3-repeat` was started to re-run Ember under the old conditions, but OpenCode Go returned
HTTP 410 `ModelDeprecated` for `muse-ember-1.1-free` on 2026-12-16 ("Use muse-ember-1.1 instead").
The study stopped after **60 of 100 blocks** (12 of 20 block positions across all five repetitions,
covering all 20 tasks 1–4 times). Those 60 completed blocks passed **48/60**; on the same 60 cells
the original Ember run passed 32/60. Because the subset is partial and uneven across tasks, this is
a footnote only and not used in the three-way comparison above. Ember's 48% cannot be re-checked
because the free id is gone. See
[`inputs/studies/ember-2.4.3-repeat/attempts.md`](../../inputs/studies/ember-2.4.3-repeat/attempts.md).

## Audit

The new 1214 studies have request-audit failures of the same kind the Ember results explained: a
request with no finish reason or usage (an upstream `rate_limited`, `stalled`, `truncated`, or
`client_disconnect`), which HRR leaves valid when the trial went on, or which belongs to a discarded
`set-aside-trials` attempt.

- **deepseek-1214-oc-2.4.3**: 96/100 block audits pass. The four failing blocks are
  `block-02-12` (one `rate_limited` request inside the scored qcircuitbench trial; trial valid,
  reward 0), `block-02-13` (one `rate_limited` inside the scored etree trial; valid, reward 0),
  `block-04-15` (two `rate_limited` in a set-aside build-pov-ray attempt; the kept trial passed and
  its audit is ok), and `block-05-09` (two 180 s `stalled` requests in a set-aside httpx attempt;
  the kept trial is ok). Scored requests: 1,728 = 1,726 ok + 2 `rate_limited`; all requests in the
  bundles: 2,028 = 2,021 ok + 4 `rate_limited` + 3 `stalled`.
- **deepseek-1214**: 95/100 block audits pass. The five failing blocks are `block-02-07` (one
  `client_disconnect` in the scored count-dataset-tokens trial; valid, reward 0), `block-02-12` (six
  `rate_limited` in a set-aside qcircuitbench attempt), `block-03-11` (one `truncated` in the scored
  dna-insert trial; valid, reward 0), `block-03-16` (two `truncated` in a set-aside etree attempt),
  and `block-04-04` (two `truncated` in a set-aside qcircuitbench attempt). Scored requests: 1,640 =
  1,638 ok + 1 `client_disconnect` + 1 `truncated`; all requests: 1,950 = 1,938 ok + 6
  `rate_limited` + 5 `truncated` + 1 `client_disconnect`.
- For context, `ember-2.4.3` had 2/100 audit failures (both single-request `rate_limited`/`stalled`
  in scored trials, as documented in its results); `oc-2.5.1` has 100/100 pass; the Ember repeat has
  60/60 pass.

## Caveats

- **Different dates and not interleaved.** 1017 (waves) ran 4–8 December, Ember 9–11 December, 1214
  15–16 December 2026. For the replication, 1017 on 2.5.1 ran 10–11 December and 1214 on 15 December.
  A provider change between dates would not be visible in a single run; the dashboard drift monitor
  showed DeepSeek serving stable through 8 December, but no drift series covers the 1214 dates here.
- **Same route id, changed upstream model.** Both DeepSeek studies use
  `opencodego/deepseek-v4.1-flash`, variant `high`; the proxy's `served_model` only reports
  `deepseek-v4.1-flash`. The 1017/1214 labels come from OpenCode Go moving that id to the 1214 update
  on 2026-12-14, and from run dates before/after the switch.
- **Pairing.** 1214 vs 1017 uses 5 repetitions × 20 tasks as 100 task × repetition pairs, as the
  handover requested; the two runs were not simultaneous blocks, so the McNemar p is a comparison of
  paired task-repetition cells, not a matched-block test. Ember comparisons are unpaired between-run
  comparisons, using whole-task bootstrap intervals and task-level sign tests.
- **Power and multiplicity.** Twenty tasks, five repetitions each; the 1214 vs 1017 pass-rate
  confidence interval is wide (−6 to +13 points) even though the point estimate is +4. The 1214 vs
  Ember interval is +2 to +35.
- **Failure classes.** The 1214 classification uses verifier outputs from the scratch run folders,
  with the same rules as the earlier 1017/Ember CSV; those verifier outputs are not committed.
  Classification excludes agent text.
- **Costs are estimates.** DeepSeek costs use the recorded list-price estimate; Ember was free and
  its cost column is a list-price what-if. The subscription does not report quota used per request.
- **Ember free id retired.** `muse-ember-1.1-free` returned `ModelDeprecated` (HTTP 410) during the
  attempted repeat; Ember's original 48% cannot be re-checked. The repeat is a partial 60-block
  footnote (48/60 vs 32/60 on the same cells), not a completed study.
- **Reasoning settings differ by design.** DeepSeek ran with variant `high`; Ember ran at its
  provider default `max` (no `reasoning_effort` sent). Settings were not matched, as in the earlier
  post.

## Charts

Generated by [`scripts/charts.py`](scripts/charts.py) into [`charts/`](charts/):

- [`charts/workflow-summary.png`](charts/workflow-summary.png) — six panels: solve rate, cost per
  trial (Ember at list price), agent wall time, model requests, output tokens, and tok/s.
- [`charts/pass-rate.png`](charts/pass-rate.png) — pass rates with 95% whole-task bootstrap CIs.
- [`charts/task-heatmap.png`](charts/task-heatmap.png) — passes out of 5 by task and model.
- [`charts/paired-forest.png`](charts/paired-forest.png) — pairwise task-bootstrap comparison of
  pass rate, cost, wall time, requests, output tokens and output rate.
- [`charts/outcome-classes.png`](charts/outcome-classes.png) — outcome classes for all three
  models: 1017 and Ember from the old failure-classes CSV, 1214 from its
  [`failure-classes.csv`](failure-classes.csv); generated by
  [`scripts/outcome_classes.py`](scripts/outcome_classes.py).
