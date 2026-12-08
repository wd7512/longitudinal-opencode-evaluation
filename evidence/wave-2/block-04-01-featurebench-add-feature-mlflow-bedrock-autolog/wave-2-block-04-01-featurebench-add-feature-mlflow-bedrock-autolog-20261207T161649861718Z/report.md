# Run report

## Run

- Run id: wave-2-block-04-01-featurebench-add-feature-mlflow-bedrock-autolog-20261207T161649861718Z
- Tool version: 0.1.10 (commit 8fb87756f5243f48d31750f106b6a12e6d8587e0)
- Model: opencodego/deepseek-v4.1-flash
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["featurebench-add-feature-mlflow-bedrock-autolog"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-07 16:16:49 UTC

## Completeness

| Measure | Count |
|---|---:|
| Slots planned | 4 |
| Slots complete | 4 |
| Slots incomplete | 0 |
| Valid trials | 4 |
| Trials not yet judged | 0 |
| Unmeasured trials | 2 |
| Malformed resource samples | 0 |
| Malformed Docker OOM events | 0 |
| Malformed memory-watch samples | 0 |
| Tokens spent on set-aside trials | 122642913 |

Set aside by reason:

| Reason | Trials |
|---|---:|
| no_verdict | 1 |
| upstream_errors | 4 |
| upstream_terminal_error | 1 |

Halt and resume history:

- 2026-12-07 17:24:04 UTC: halt — upstream_invalid_streak: 5 consecutive proxy-invalid trial verdicts
- 2026-12-07 17:39:26 UTC: resume — 0.1.10 (commit 8fb87756f5243f48d31750f106b6a12e6d8587e0)

## Pass rate by arm

| Arm | First attempt | Final | Final excluding reruns |
|---|---:|---:|---:|
| oc-1.19.6 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-1.0.223 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | — |
| oc-2.4.3 | 0/1; 0.0% [0.0%, 79.3%] | 1/1; 100.0% [20.7%, 100.0%] | — |
| oc-2.0.32 | 0/1; 0.0% [0.0%, 79.3%] | 1/1; 100.0% [20.7%, 100.0%] | — |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-1.19.6 − oc-1.0.223 | 1 | 0.000 | [0.000, 0.000] |
| oc-1.19.6 − oc-2.4.3 | 1 | -1.000 | [-1.000, -1.000] |
| oc-1.19.6 − oc-2.0.32 | 1 | -1.000 | [-1.000, -1.000] |
| oc-1.0.223 − oc-2.4.3 | 1 | -1.000 | [-1.000, -1.000] |
| oc-1.0.223 − oc-2.0.32 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.4.3 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.19.6 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | — | 0.000000 |
| oc-1.0.223 | 60.00 | 4701808.00 | 152762.00 | 18626380.00 | 20824.00 | 60.00 | 0.775234 |
| oc-2.4.3 | 237.00 | 51605659.00 | 96083.00 | 158084197.00 | 129640.00 | 234.00 | 0.282052 |
| oc-2.0.32 | 196.00 | 46615492.00 | 113531.00 | 147959682.00 | 139811.00 | 193.00 | 0.276089 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.19.6 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| oc-1.0.223 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| no_verdict | 1 |
| upstream_errors | 4 |
| upstream_terminal_error | 1 |

Tokens spent: 122642913

