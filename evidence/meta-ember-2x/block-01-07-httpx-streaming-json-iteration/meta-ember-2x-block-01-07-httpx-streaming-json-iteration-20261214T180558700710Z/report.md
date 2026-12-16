# Run report

## Run

- Run id: meta-ember-2x-block-01-07-httpx-streaming-json-iteration-20261214T180558700710Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: meta/muse-ember-1.1
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["httpx-streaming-json-iteration"],"kind":"git","path":null}
- Tasks: 1 run; 0 excluded by the machine check (none)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-14 18:05:58 UTC

## Completeness

| Measure | Count |
|---|---:|
| Slots planned | 6 |
| Slots complete | 6 |
| Slots incomplete | 0 |
| Valid trials | 6 |
| Trials not yet judged | 0 |
| Unmeasured trials | 1 |
| Malformed resource samples | 0 |
| Malformed Docker OOM events | 0 |
| Malformed memory-watch samples | 0 |
| Tokens spent on set-aside trials | 46357328 |

Set aside by reason:

| Reason | Trials |
|---|---:|
| cancelled | 1 |
| upstream_errors | 6 |

Halt and resume history:

- 2026-12-14 19:33:31 UTC: halt — upstream_invalid_streak: 5 consecutive proxy-invalid trial verdicts
- 2026-12-14 23:25:23 UTC: resume — 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)

## Pass rate by arm

| Arm | First attempt | Final | Final excluding reruns |
|---|---:|---:|---:|
| oc-2.0.32 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | — |
| oc-2.3.2 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | — |
| oc-2.1.4 | 0/1; 0.0% [0.0%, 79.3%] | 1/1; 100.0% [20.7%, 100.0%] | — |
| oc-2.4.3 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | — |
| oc-2.5.1 | 1/1; 100.0% [20.7%, 100.0%] | 0/1; 0.0% [0.0%, 79.3%] | — |
| oc-2.2.7 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | — |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.0.32 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.1.4 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.0.32 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.1.4 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.3.2 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.4.3 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.1.4 − oc-2.5.1 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.1.4 − oc-2.2.7 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.4.3 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.0.32 | 165.00 | 15883915.00 | 159927.00 | 60457224.00 | 200411.00 | 164.00 | 0.000000 |
| oc-2.3.2 | 104.00 | 6863910.00 | 101816.00 | 26403468.00 | 134777.00 | 104.00 | 0.000000 |
| oc-2.1.4 | 212.00 | 22811872.00 | 213666.00 | 86006014.00 | 206989.00 | 208.00 | 0.000000 |
| oc-2.4.3 | 97.00 | 7984097.00 | 151385.00 | 30509435.00 | 123102.00 | 97.00 | 0.000000 |
| oc-2.5.1 | 91.00 | 6972791.00 | 268743.00 | 25276240.00 | 117940.00 | 91.00 | 0.000000 |
| oc-2.2.7 | 170.00 | 15133847.00 | 243717.00 | 55939844.00 | 176551.00 | 170.00 | 0.000000 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| cancelled | 1 |
| upstream_errors | 6 |

Tokens spent: 46357328

