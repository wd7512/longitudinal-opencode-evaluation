# Muse Ember 1.1 vs DeepSeek V4.1 Flash on OpenCode 2.4.3

**What this is.** Muse Ember 1.1 (free, on the OpenCode Go subscription) on OpenCode 2.4.3, on the
20 tasks of the dashboard's matched cohort, 5 repetitions each: 100 scored trials. It is compared
with the 100 OpenCode 2.4.3 trials of DeepSeek V4.1 Flash (variant `high`) on the same tasks from
waves 1 and 2 (the 63/100 on the [dashboard](https://wd7512.github.io/longitudinal-opencode-evaluation/)).
DeepSeek was not re-run.

- Study inputs: [`inputs/studies/ember-2.4.3/`](../../inputs/studies/ember-2.4.3/) (seed 20261209). Every attempt, stop and restart: [`attempts.md`](../../inputs/studies/ember-2.4.3/attempts.md).
- Tasks: [`longitudinal-opencode-tasks`](https://github.com/wd7512/longitudinal-opencode-tasks) at `824800a`, django at `a3cbf21` as in wave 1. Every task runs without internet.
- Model: `opencodego/muse-ember-1.1-free`, no variant: the provider's default sampling and effort (the audit confirms no request sent `reasoning_effort`). DeepSeek ran with variant `high`. Each model is compared as it would normally be used, not at matched settings.
- HRR: 182d8e3 (v0.1.10 plus the Muse Ember model cards, PR #298), the same proxy, limits and job size as the waves.
- Machine: milan (AMD EPYC 7713, 64 CPUs), 48 GB per job (one trial at a time), the same partition and machine checks as the waves.
- Jobs: 95401 (blocks 01-01 to 03-13, 2026-12-09 19:20 to 12-10 02:53), then 95452 (03-14 to 05-20, 12-10 22:17 to 12-11 05:22; its follow-on 95453 found nothing left). 95397 (OpenRouter route) and the ampere attempts 95446/95447 are recorded in `attempts.md` and contribute no trials. Receipts in [`receipts/study-<job>/`](../../receipts/).
- Evidence: [`evidence/ember-2.4.3/<block>/<run-id>/`](../../evidence/ember-2.4.3/), unedited (all 900 files match the scratch copy by SHA-256); all 100 bundles pass `hrr verify-evidence`. Each block's request audit is `evidence/ember-2.4.3/<block>/audit.txt`.
- Tables are produced by [`scripts/compare.py`](scripts/compare.py) from the evidence: `python3 analysis/ember-2.4.3/scripts/compare.py`.

## Result

Muse Ember passed **48/100**, DeepSeek **63/100**: 15 points lower. Resampling whole tasks, the 95%
interval for the difference is −29 to +1 points, and only 2.9% of resamples put Muse Ember ahead.
By task, Muse Ember passed less often on 12 tasks, more often on 2 and tied on 6 (sign test p = 0.013).
Muse Ember is very likely the weaker of the two on these tasks, by roughly 15 points, though with 20
tasks the size of the gap is uncertain.

| Model | Pass | Rate (Wilson 95%) | Timed out | Median agent min | Requests | Prompt tok | Cached share | Completion tok |
|---|---|---|---|---|---|---|---|---|
| Muse Ember 1.1 | 48/100 | 48% (38%–58%) | 4 | 3.0 | 2,304 | 110,912,934 | 93% | 5,213,471 |
| DeepSeek V4.1 Flash high | 63/100 | 63% (53%–72%) | 7 | 4.5 | 3,232 | 159,846,527 | 97% | 3,182,641 |

All 100 Muse Ember trials are valid; all 100 say-hello canaries scored 1.0. Muse Ember is free on
this route, so no cost is reported. It used fewer requests and prompt tokens than DeepSeek but
produced 64% more completion tokens, and its median agent time was shorter (3.0 against 4.5
minutes).

## Per task (passes out of 5)

| Task | Muse Ember | DeepSeek | Difference | Median agent min (Ember / DeepSeek) |
|---|---|---|---|---|
| kv-store-grpc | 1/5 | 5/5 | -4 | 2 / 1 |
| count-dataset-tokens | 2/5 | 5/5 | -3 | 3 / 6 |
| build-pov-ray | 3/5 | 5/5 | -2 | 2 / 3 |
| dacode-predict-essay-scores | 0/5 | 2/5 | -2 | 11 / 25 |
| dna-insert | 1/5 | 3/5 | -2 | 4 / 10 |
| httpx-streaming-json-iteration | 0/5 | 2/5 | -2 | 5 / 11 |
| etree-xml-diff-patch | 2/5 | 3/5 | -1 | 7 / 14 |
| fix-ocaml-gc | 4/5 | 5/5 | -1 | 13 / 7 |
| hf-model-inference | 4/5 | 5/5 | -1 | 1 / 1 |
| large-scale-text-editing | 1/5 | 2/5 | -1 | 7 / 4 |
| nginx-request-logging | 4/5 | 5/5 | -1 | 1 / 1 |
| swebenchverified-fix-django-mti-parent-link | 0/5 | 1/5 | -1 | 2 / 4 |
| bix-diff-expr-mirna | 5/5 | 5/5 | +0 | 1 / 4 |
| codepde-solve-navier-stokes-1d | 0/5 | 0/5 | +0 | 9 / 42 |
| log-summary-date-ranges | 5/5 | 5/5 | +0 | 0 / 0 |
| pypi-server | 4/5 | 4/5 | +0 | 1 / 1 |
| qcircuitbench-design-ternary-simon-circuit-n3 | 1/5 | 1/5 | +0 | 4 / 19 |
| torch-tensor-parallelism | 5/5 | 5/5 | +0 | 4 / 6 |
| bix-cpg-density-jackdaw | 1/5 | 0/5 | +1 | 1 / 10 |
| build-word2vec-pipeline | 5/5 | 0/5 | +5 | 1 / 0 |

The largest single difference favours Muse Ember: build-word2vec-pipeline, 5/5 against 0/5 (DeepSeek's
median agent time there is under a minute; not investigated here). Without that task the gap would be wider.

## kv-store-grpc: two trials killed by a setup bug

Muse Ember passed kv-store-grpc 1/5 against DeepSeek's 5/5. Two of its four failures (blocks 01-06
and 03-05) were caused by the harness setup, not the model: OpenCode received the task instruction
on its command line, and the instruction mentions `server.py`. When the agent stopped its own
server by matching `server.py` in the process list, it also matched and stopped OpenCode itself
(exit 143, SIGTERM, within a minute; the process listing in 03-05 shows OpenCode's command line
containing the instruction). This is HRR issue
[#299](https://github.com/wd7512/harbor-research-runner/issues/299), fixed in PR #301 (instruction
read from a file), which this run predates. The trials are valid under the study's rules and stay in
the result. The other two failures are the agent's own: it started the server in the foreground,
which blocked its shell until the 15-minute limit.

Without the two self-killed trials the conclusion does not change:

- All 100 trials (Ember n = 100): difference in pass rate (Ember minus DeepSeek) -15%; whole-task bootstrap 95% interval -29% to +1% (10,000 resamples of the 20 tasks); resamples with Ember ahead 2.9%. Tasks where Ember's rate was higher: 2; lower: 12; tied: 6; two-sided sign test p = 0.013.
- Without the 2 self-killed kv-store trials (#299) (Ember n = 98): difference in pass rate (Ember minus DeepSeek) -14%; whole-task bootstrap 95% interval -27% to +2% (10,000 resamples of the 20 tasks); resamples with Ember ahead 3.5%. Tasks where Ember's rate was higher: 2; lower: 12; tied: 6; two-sided sign test p = 0.013.

## Audit

98 of 100 block audits pass outright. Two failed on one request each with no finish reason or
usage, both explained and left valid by HRR's rules (the waves had the same kinds of error):

- block-02-17 (codepde-solve-navier-stokes-1d): request 63 got HTTP 429 (`rate_limited`); OpenCode retried and the trial went on for 22 minutes.
- block-03-03 (etree-xml-diff-patch): request 17 stalled for 3 minutes and was dropped (`stalled`); the trial went on.

Muse Ember requests: 2,582; upstream status {'ok': 2578, 'client_disconnect': 2, 'rate_limited': 1, 'stalled': 1}; model reported {'muse-ember-1.1-free': 2581, None: 1}.

DeepSeek (waves, 2.4.3 arm) requests: 5,867; upstream status {'ok': 5837, 'rate_limited': 17, 'client_disconnect': 4, 'stalled': 4, 'truncated': 1, 'transport_error': 4}; model reported {'deepseek-v4.1-flash': 5842, None: 25}.

## Further checks (2026-12-11)

- **Reasoning setting (corrected 2026-12-11).** Every Muse Ember request carried no `reasoning_effort`; every DeepSeek request carried `"high"`. Meta's documentation gives Muse Ember's default when the parameter is omitted as `max` ([reasoning](https://dev.meta.ai/docs/reasoning), [Muse Ember](https://dev.meta.ai/docs/muse-ember)). Probing the Go free route directly shows it passes the setting through to Meta: `none` returns Meta's HTTP 400 ("reasoning_effort 'none' is not supported for model 'muse-ember-1.1-free'"), an unknown level returns 400, and `minimal` cut reasoning to 132 tokens on an easy question against 296–432 with the setting omitted and 247–382 at `max`. So Muse Ember ran at `max` throughout, the setting Artificial Analysis rates (Intelligence Index 41 against 32 for DeepSeek V4.1 Flash). An earlier version of this section said the route ignores the setting; that came from comparing only `low`, `high` and `max` on an easy question, where those levels overlap within single-request noise.
- **Runaway output.** 9 Muse Ember responses, in 7 trials, ran to the full 256,000-token output limit (finish reason `length`), each with 0.6–1.7 million characters of visible output, in 8–10 minutes each (84 minutes in all). 5 of those trials still passed; 2 failed (httpx-streaming-json-iteration in block 02-09, pypi-server in block 04-19). DeepSeek had 5 responses over 30,000 tokens across all of waves 1 and 2. This is the model, or its free route, looping; it costs at most 2 passes here.
- **Stability within the run.** Passes per repetition (each covers all 20 tasks): 10, 11, 7, 10, 10, spread over 2026-12-09 to 12-11. No sign of drift during the run.

## Failure classes (2026-12-11)

Every failed trial of both models, classified from the tests' own output and HRR's trial labels
only (no reading of agent text): [`failure-classes.csv`](failure-classes.csv), one row per failed
trial, written by [`scripts/classify_failures.py`](scripts/classify_failures.py) from the run
folders on scratch (the test outputs are not in the committed bundles). "No answer" means the
task's required output was absent when the tests ran (a file not written, a program not installed,
a server not listening); the rule per task is in the script. "Wrong answer" means it was present and
the tests failed.

| | Muse Ember | DeepSeek (high) |
|---|---|---|
| Passed | 48 | 63 |
| Wrong answer | 27 | 35 |
| No answer, the agent ended its own turn | 19 | 0 |
| No answer, time limit | 4 | 1 |
| No answer, crash or kill | 2 (#299) | 1 (memory watchdog) |

Muse Ember's 19 trials that ended without the required output are spread over 7 tasks:
`/app/primers.fasta` (dna-insert, 4), the macro file (large-scale-text-editing, 4),
`submission.csv` (dacode, 5), `/app/answer.txt` (count-dataset-tokens, 2), `povray` not installed
(build-pov-ray, 2), a server not running (nginx, 1) and `solution.py` (qcircuitbench, 1). DeepSeek
has none. Among trials where a model did produce an answer, the pass rates are the same: Muse Ember
48 of 75 (64%), DeepSeek 63 of 98 (64%). The gap between the models is the trials where Muse Ember
stopped without producing anything. Those trials are not a random sample of tasks, so the equal
rates are not a like-for-like accuracy comparison. Whole-task bootstrap 95% intervals for those
conditional rates: Muse Ember 64% [44%, 84%], DeepSeek 64% [47%, 81%]. Chart (composition of all
100 trials, the conditional rates, and agent minutes by class):
[`charts/failure-classes.png`](charts/failure-classes.png), generated by
[`scripts/charts.py`](scripts/charts.py) from this CSV.

## Caveats

- **HRR pin.** Muse Ember ran on HRR 182d8e3 (v0.1.10 plus the Muse Ember cards). After HRR PR #298 was squash-merged that commit is no longer on a branch; fetch it with `git fetch origin pull/298/head`. Its changes were released in v0.1.11, together with changes that alter the inputs (#299, #300).

- **Different dates.** DeepSeek ran 2026-12-04 to 12-08, Muse Ember 12-09 to 12-11. The models were not interleaved in blocks, so a change in either provider between the runs would not be visible here. The dashboard's model drift monitor shows DeepSeek's serving stable through 12-08.
- **Different settings by design.** DeepSeek used variant `high`; Muse Ember used its provider default, which is `max` (see Further checks). OpenCode 2.4.3 also gives Muse Ember a longer system prompt (about 17,000 characters against 12,000–13,000 for DeepSeek), its own choice per model.
- **Not paired.** The intervals resample tasks, not blocks; there is no block-level McNemar test as in the waves.
- **Free tier.** The model is `muse-ember-1.1-free`, at its default `max` effort, the setting public benchmarks use. Those benchmarks rate Muse Ember 1.1 above DeepSeek V4.1 Flash; here it is behind, and the failure classes show the gap is trials where it ended its turn without producing the task's output. Whether that is the model, the free route or OpenCode 2.4.3's prompt for it is not separated here.
