# Run report

## Run

- Run id: meta-ember-2x-block-03-04-pypi-server-20261214T225316853087Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: meta/muse-ember-1.1
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"unknown","images":"prebuilt","include":["pypi-server"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-14 22:53:16 UTC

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
| oc-2.5.1 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.2.7 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.0.32 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.1.4 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.3.2 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.4.3 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.5.1 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.5.1 | 31.00 | 439179.00 | 10103.00 | 1494212.00 | 10914.00 | 31.00 | 0.000000 |
| oc-2.2.7 | 23.00 | 283623.00 | 13485.00 | 1062224.00 | 19966.00 | 23.00 | 0.000000 |
| oc-2.0.32 | 16.00 | 179268.00 | 7663.00 | 684876.00 | 7418.00 | 15.00 | 0.000000 |
| oc-2.1.4 | 14.00 | 121156.00 | 5040.00 | 475945.00 | 6172.00 | 13.00 | 0.000000 |
| oc-2.3.2 | 15.00 | 141841.00 | 5025.00 | 553624.00 | 5320.00 | 15.00 | 0.000000 |
| oc-2.4.3 | 17.00 | 178240.00 | 4960.00 | 690010.00 | 6657.00 | 17.00 | 0.000000 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

