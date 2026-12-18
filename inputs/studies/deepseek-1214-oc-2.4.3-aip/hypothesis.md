# Hypotheses: deepseek-1214-oc-2.4.3-aip

Written: 2026-12-18 · Author: drafted by Claude at Will's request (Will unwell), from Will's stated
idea: "tps will be slower but perhaps quality will be higher". · Status: before launch; approved by
Will on 2026-12-18 ("ok commit and go") without edits, confidence left unassigned. This is a deviation from ETHOS.md ("AI does not draft a hypothesis"); Will's
review and any edits before the first scored trial are the record of his judgement. Lines marked
[Claude] are choices Claude made that Will has not yet made himself.

## Question
How different is DeepSeek V4.1 Flash 1214 served locally (vLLM 0.33, Isambard-AI GH200, released
weights, 1M context) from the same model through OpenCode Go, on the same 100 task × repetition
slots of `deepseek-1214-oc-2.4.3` with everything but the route held fixed?

## H1 (primary): local serving solves more
- Mechanism: the weights are identical (config, tokenizer and shard index match byte for byte), so
  any difference comes from serving. Locally the model runs on its released weights with vLLM's
  reference encoder and the model's own sampling defaults, every earlier reasoning block is fed back
  in the prompt, and there are no provider errors. OpenCode Go's precision, sampling defaults and
  handling of reasoning history are unknown, and it may serve a cheaper configuration. [Claude:
  wording of Will's idea]
- Prediction: the local arm's solve rate is higher than the Go arm's 67/100.
- Confidence: low ("perhaps", Will). [Claude: no percentage assigned; Will to set one.] Expected
  way to be wrong: no difference, because the serving differences are small next to the model's
  own variance, or a lower local rate from timeouts (local decode is about half Go's speed).
- Metric: solve rate (Harbor's pass verdict, `is_pass`) over the 100 scored trials per arm;
  difference local − Go. Trials that hit the agent time limit count as failures, as in the Go arm.
- Reject H0 when: the 95% bootstrap interval of the difference, resampling the 20 tasks, lies
  entirely above 0.
- Do not reject H0 when: the interval includes 0. If it lies entirely below 0, report that local
  serving solved fewer (H1 contradicted).
- Inconclusive when: [Claude] more than 10 of the local arm's 100 trials are invalid or
  unmeasured, or relay outages (failed relay probes or relay restarts) overlap more than 5 trials.

## H2 (secondary): local decoding is slower
- Mechanism: the pilot measured about 51 tok/s per stream locally against 95–112 on Go; four
  concurrent shards add little load at vLLM's 64-request capacity.
- Prediction: the median per-request decode rate (completion tokens over the time after the first
  chunk) is lower locally.
- Confidence: [Claude] high, because the pilot already measured it; this is a near-certain
  prediction and so weak evidence by itself.
- Metric: per-task median decode rate, difference local − Go, over the 20 tasks.
- Reject H0 when: the 95% bootstrap interval (resampling tasks) lies entirely below 0.
- Do not reject H0 when: the interval includes 0.
- Inconclusive when: as H1.

## Reported alongside (not hypotheses)
- Agent-limit timeouts per arm and per task, so a speed effect on solve rate is visible.
- Time to first chunk, raw and, in a separate labelled column, minus the relay's measured added
  time (latency probes every 30 s). Raw figures are never replaced.
- The all-attempt availability table for both arms, including invalid, setup and provider outcomes.
- Turns, requests and completion tokens per trial. No cost comparison (local zero against Go list
  prices is not meaningful).

## What changes
[Claude] If H1 holds: OpenCode Go results for this model carry a provider effect, and later
results should say so or use a self-hosted route. If not: Go's 67/100 stands as representative of
the model on these tasks, and the self-hosted route is a valid substitute for runs that need it.
