# Run report

## Run

- Run id: meta-ember-2x-block-01-03-codepde-solve-navier-stokes-1d-20261214T174616809349Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: meta/muse-ember-1.1
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["codepde-solve-navier-stokes-1d"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-14 17:46:16 UTC

## Completeness

| Measure | Count |
|---|---:|
| Slots planned | 6 |
| Slots complete | 3 |
| Slots incomplete | 3 |
| Valid trials | 3 |
| Trials not yet judged | 0 |
| Unmeasured trials | 2 |
| Malformed resource samples | 0 |
| Malformed Docker OOM events | 0 |
| Malformed memory-watch samples | 0 |
| Tokens spent on set-aside trials | 14145373 |

Set aside by reason:

| Reason | Trials |
|---|---:|
| upstream_errors | 6 |

Halt and resume history:

- 2026-12-14 22:31:08 UTC: halt — upstream_failure_streak: 10 consecutive failed requests (last status stalled)
- 2026-12-14 23:25:52 UTC: resume — 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)

## Pass rate by arm

| Arm | First attempt | Final | Final excluding reruns |
|---|---:|---:|---:|
| oc-2.1.4 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.3.2 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.4.3 | 0/1; 0.0% [0.0%, 79.3%] | — | — |
| oc-2.5.1 | 0/1; 0.0% [0.0%, 79.3%] | — | — |
| oc-2.0.32 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.2.7 | 0/1; 0.0% [0.0%, 79.3%] | — | — |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.1.4 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.4.3 | 0 | — | — |
| oc-2.1.4 − oc-2.5.1 | 0 | — | — |
| oc-2.1.4 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.2.7 | 0 | — | — |
| oc-2.3.2 − oc-2.4.3 | 0 | — | — |
| oc-2.3.2 − oc-2.5.1 | 0 | — | — |
| oc-2.3.2 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.2.7 | 0 | — | — |
| oc-2.4.3 − oc-2.5.1 | 0 | — | — |
| oc-2.4.3 − oc-2.0.32 | 0 | — | — |
| oc-2.4.3 − oc-2.2.7 | 0 | — | — |
| oc-2.5.1 − oc-2.0.32 | 0 | — | — |
| oc-2.5.1 − oc-2.2.7 | 0 | — | — |
| oc-2.0.32 − oc-2.2.7 | 0 | — | — |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.1.4 | 21.00 | 304424.00 | 46793.00 | 1054568.00 | 38069.00 | 19.00 | 0.000000 |
| oc-2.3.2 | 72.00 | 3454326.00 | 80223.00 | 8845591.00 | 104858.00 | 71.00 | 0.000000 |
| oc-2.4.3 | — | — | — | — | — | — | — |
| oc-2.5.1 | — | — | — | — | — | — | — |
| oc-2.0.32 | 34.00 | 957791.00 | 67002.00 | 2571866.00 | 62552.00 | 33.00 | 0.000000 |
| oc-2.2.7 | — | — | — | — | — | — | — |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| upstream_errors | 6 |

Tokens spent: 14145373

