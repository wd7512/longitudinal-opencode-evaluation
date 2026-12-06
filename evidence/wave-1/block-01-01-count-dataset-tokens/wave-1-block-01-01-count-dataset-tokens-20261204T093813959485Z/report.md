# Run report

## Run

- Run id: wave-1-block-01-01-count-dataset-tokens-20261204T093813959485Z
- Tool version: 0.1.9 (commit 6a5adc5a0e51abe5d3425482692828f9892ca43c)
- Model: opencodego/deepseek-v4.1-flash
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["count-dataset-tokens"],"kind":"git","path":null}
- Tasks: 1 run; 0 excluded by the machine check (none)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-04 09:38:13 UTC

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
| oc-2.0.32 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.4.3 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-1.0.223 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-1.19.6 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.0.32 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-1.0.223 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.0.32 − oc-1.19.6 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-1.0.223 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.4.3 − oc-1.19.6 | 1 | 0.000 | [0.000, 0.000] |
| oc-1.0.223 − oc-1.19.6 | 1 | -1.000 | [-1.000, -1.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.0.32 | 76.00 | 5085321.00 | 49061.00 | 11776062.00 | 37829.00 | 74.00 | 0.063679 |
| oc-2.4.3 | 22.00 | 460475.00 | 15808.00 | 1310576.00 | 17775.00 | 22.00 | 0.016407 |
| oc-1.0.223 | 66.00 | 3100204.00 | 69994.00 | 10391824.00 | 40889.00 | 66.00 | 0.065378 |
| oc-1.19.6 | 52.00 | 2803748.00 | 31360.00 | 7522465.00 | 27768.00 | 53.00 | 0.040253 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-1.0.223 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-1.19.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

