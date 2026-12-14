# Run report

## Run

- Run id: oc-2.1-2.3-block-03-04-swebenchverified-fix-django-mti-parent-link-20261213T065413362116Z
- Tool version: 0.1.10 (commit 8fb87756f5243f48d31750f106b6a12e6d8587e0)
- Model: opencodego/deepseek-v4.1-flash
- Task source: {"dataset":null,"exclude":[],"git_commit":"a3cbf216865be7a56620478011df64b5ed5c4a43","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["swebenchverified-fix-django-mti-parent-link"],"kind":"git","path":null}
- Tasks: 1 run; 0 excluded by the machine check (none)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-13 06:54:13 UTC

## Completeness

| Measure | Count |
|---|---:|
| Slots planned | 3 |
| Slots complete | 3 |
| Slots incomplete | 0 |
| Valid trials | 3 |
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
| oc-2.3.2 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.2.7 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.1.4 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.3.2 − oc-2.2.7 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.3.2 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.1.4 | 1 | 1.000 | [1.000, 1.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.3.2 | 36.00 | 874955.00 | 16142.00 | 2310393.00 | 7133.00 | 36.00 | 0.021503 |
| oc-2.2.7 | 50.00 | 1629836.00 | 29004.00 | 3994770.00 | 12666.00 | 50.00 | 0.033809 |
| oc-2.1.4 | 34.00 | 904585.00 | 20820.00 | 2346897.00 | 12198.00 | 33.00 | 0.022018 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

