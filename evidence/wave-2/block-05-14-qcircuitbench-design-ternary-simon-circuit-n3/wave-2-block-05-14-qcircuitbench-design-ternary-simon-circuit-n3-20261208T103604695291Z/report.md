# Run report

## Run

- Run id: wave-2-block-05-14-qcircuitbench-design-ternary-simon-circuit-n3-20261208T103604695291Z
- Tool version: 0.1.10 (commit 8fb87756f5243f48d31750f106b6a12e6d8587e0)
- Model: opencodego/deepseek-v4.1-flash
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["qcircuitbench-design-ternary-simon-circuit-n3"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-08 10:36:04 UTC

## Completeness

| Measure | Count |
|---|---:|
| Slots planned | 4 |
| Slots complete | 4 |
| Slots incomplete | 0 |
| Valid trials | 4 |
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
| oc-1.19.6 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-1.0.223 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.4.3 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.0.32 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-1.19.6 − oc-1.0.223 | 1 | 0.000 | [0.000, 0.000] |
| oc-1.19.6 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-1.19.6 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-1.0.223 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-1.0.223 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.19.6 | 27.00 | 940706.00 | 38162.00 | 1732107.00 | 24524.00 | 28.00 | 0.033646 |
| oc-1.0.223 | 20.00 | 382947.00 | 82908.00 | 1465436.00 | 5359.00 | 20.00 | 0.055349 |
| oc-2.4.3 | 36.00 | 2065962.00 | 66699.00 | 2558554.00 | 39478.00 | 36.00 | 0.059733 |
| oc-2.0.32 | 46.00 | 3073223.00 | 94099.00 | 3784856.00 | 43043.00 | 45.00 | 0.083640 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.19.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-1.0.223 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

