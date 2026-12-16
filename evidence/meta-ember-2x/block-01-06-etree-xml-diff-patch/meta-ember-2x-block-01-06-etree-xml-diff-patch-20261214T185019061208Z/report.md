# Run report

## Run

- Run id: meta-ember-2x-block-01-06-etree-xml-diff-patch-20261214T185019061208Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: meta/muse-ember-1.1
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["etree-xml-diff-patch"],"kind":"git","path":null}
- Tasks: 1 run; 0 excluded by the machine check (none)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-14 18:50:19 UTC

## Completeness

| Measure | Count |
|---|---:|
| Slots planned | 6 |
| Slots complete | 3 |
| Slots incomplete | 3 |
| Valid trials | 3 |
| Trials not yet judged | 0 |
| Unmeasured trials | 3 |
| Malformed resource samples | 0 |
| Malformed Docker OOM events | 0 |
| Malformed memory-watch samples | 0 |
| Tokens spent on set-aside trials | 14140834 |

Set aside by reason:

| Reason | Trials |
|---|---:|
| cancelled | 8 |
| upstream_errors | 3 |

Halt and resume history:

- 2026-12-14 19:21:15 UTC: halt — upstream_failure_streak: 10 consecutive failed requests (last status stalled)
- 2026-12-14 19:51:04 UTC: resume — 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- 2026-12-14 20:07:44 UTC: halt — upstream_failure_streak: 10 consecutive failed requests (last status stalled)
- 2026-12-14 23:25:12 UTC: resume — 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)

## Pass rate by arm

| Arm | First attempt | Final | Final excluding reruns |
|---|---:|---:|---:|
| oc-2.2.7 | 0/1; 0.0% [0.0%, 79.3%] | 1/1; 100.0% [20.7%, 100.0%] | — |
| oc-2.0.32 | 0/1; 0.0% [0.0%, 79.3%] | 1/1; 100.0% [20.7%, 100.0%] | — |
| oc-2.5.1 | 0/1; 0.0% [0.0%, 79.3%] | — | — |
| oc-2.1.4 | 0/1; 0.0% [0.0%, 79.3%] | — | — |
| oc-2.3.2 | 1/1; 100.0% [20.7%, 100.0%] | 0/1; 0.0% [0.0%, 79.3%] | — |
| oc-2.4.3 | 1/1; 100.0% [20.7%, 100.0%] | — | — |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.2.7 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.5.1 | 0 | — | — |
| oc-2.2.7 − oc-2.1.4 | 0 | — | — |
| oc-2.2.7 − oc-2.3.2 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.2.7 − oc-2.4.3 | 0 | — | — |
| oc-2.0.32 − oc-2.5.1 | 0 | — | — |
| oc-2.0.32 − oc-2.1.4 | 0 | — | — |
| oc-2.0.32 − oc-2.3.2 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.0.32 − oc-2.4.3 | 0 | — | — |
| oc-2.5.1 − oc-2.1.4 | 0 | — | — |
| oc-2.5.1 − oc-2.3.2 | 0 | — | — |
| oc-2.5.1 − oc-2.4.3 | 0 | — | — |
| oc-2.1.4 − oc-2.3.2 | 0 | — | — |
| oc-2.1.4 − oc-2.4.3 | 0 | — | — |
| oc-2.3.2 − oc-2.4.3 | 0 | — | — |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.2.7 | 43.00 | 2257596.00 | 117401.00 | 7867104.00 | 107268.00 | 42.00 | 0.000000 |
| oc-2.0.32 | 29.00 | 1243522.00 | 99821.00 | 4417918.00 | 68926.00 | 27.00 | 0.000000 |
| oc-2.5.1 | — | — | — | — | — | — | — |
| oc-2.1.4 | — | — | — | — | — | — | — |
| oc-2.3.2 | 45.00 | 2439948.00 | 120819.00 | 8403225.00 | 95130.00 | 44.00 | 0.000000 |
| oc-2.4.3 | — | — | — | — | — | — | — |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| cancelled | 8 |
| upstream_errors | 3 |

Tokens spent: 14140834

