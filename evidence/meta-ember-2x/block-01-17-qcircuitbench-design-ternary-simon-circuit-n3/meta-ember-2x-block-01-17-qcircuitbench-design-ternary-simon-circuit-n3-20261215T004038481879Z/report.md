# Run report

## Run

- Run id: meta-ember-2x-block-01-17-qcircuitbench-design-ternary-simon-circuit-n3-20261215T004038481879Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: meta/muse-ember-1.1
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["qcircuitbench-design-ternary-simon-circuit-n3"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-15 00:40:38 UTC

## Completeness

| Measure | Count |
|---|---:|
| Slots planned | 6 |
| Slots complete | 6 |
| Slots incomplete | 0 |
| Valid trials | 6 |
| Trials not yet judged | 0 |
| Unmeasured trials | 0 |
| Malformed resource samples | 0 |
| Malformed Docker OOM events | 0 |
| Malformed memory-watch samples | 0 |
| Tokens spent on set-aside trials | 0 |

Set aside by reason:

| Reason | Trials |
|---|---:|
| None | 0 |

Halt and resume history:

- None

## Pass rate by arm

| Arm | First attempt | Final | Final excluding reruns |
|---|---:|---:|---:|
| oc-2.0.32 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.1.4 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.2.7 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.5.1 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.3.2 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.4.3 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.0.32 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.2.7 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.0.32 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.2.7 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.1.4 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.5.1 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.2.7 − oc-2.3.2 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.2.7 − oc-2.4.3 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.5.1 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.0.32 | 41.00 | 1243413.00 | 59929.00 | 4054987.00 | 130840.00 | 40.00 | 0.000000 |
| oc-2.1.4 | 43.00 | 1189944.00 | 50004.00 | 3508624.00 | 66951.00 | 42.00 | 0.000000 |
| oc-2.2.7 | 53.00 | 1892174.00 | 113939.00 | 5568988.00 | 108676.00 | 53.00 | 0.000000 |
| oc-2.5.1 | 75.00 | 3500370.00 | 103057.00 | 9227571.00 | 124585.00 | 75.00 | 0.000000 |
| oc-2.3.2 | 34.00 | 871679.00 | 85858.00 | 2623043.00 | 38658.00 | 34.00 | 0.000000 |
| oc-2.4.3 | 43.00 | 1673447.00 | 80169.00 | 5558949.00 | 191037.00 | 43.00 | 0.000000 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

