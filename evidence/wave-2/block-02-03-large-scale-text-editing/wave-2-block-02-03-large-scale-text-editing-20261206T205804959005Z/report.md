# Run report

## Run

- Run id: wave-2-block-02-03-large-scale-text-editing-20261206T205804959005Z
- Tool version: 0.1.10 (commit 8fb87756f5243f48d31750f106b6a12e6d8587e0)
- Model: opencodego/deepseek-v4.1-flash
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["large-scale-text-editing"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-06 20:58:04 UTC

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
| oc-2.4.3 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.0.32 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-1.19.6 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-1.0.223 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.4.3 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-1.19.6 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-1.0.223 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.0.32 − oc-1.19.6 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-1.0.223 | 1 | 1.000 | [1.000, 1.000] |
| oc-1.19.6 − oc-1.0.223 | 1 | 1.000 | [1.000, 1.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.4.3 | 22.00 | 458914.00 | 28761.00 | 761383.00 | 13456.00 | 22.00 | 0.024283 |
| oc-2.0.32 | 15.00 | 146450.00 | 9093.00 | 397774.00 | 5819.00 | 14.00 | 0.008438 |
| oc-1.19.6 | 6.00 | 60667.00 | 3302.00 | 208607.00 | 1926.00 | 7.00 | 0.003724 |
| oc-1.0.223 | 13.00 | 160956.00 | 13367.00 | 640460.00 | 4701.00 | 14.00 | 0.012049 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-1.19.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-1.0.223 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

