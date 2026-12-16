# Run report

## Run

- Run id: meta-ember-2x-block-03-09-build-pov-ray-20261214T230706996529Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: meta/muse-ember-1.1
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["build-pov-ray"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-14 23:07:06 UTC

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
| oc-2.4.3 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.3.2 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.0.32 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.5.1 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.2.7 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.1.4 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.4.3 − oc-2.3.2 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.0.32 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.2.7 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.4.3 | 50.00 | 3722009.00 | 27554.00 | 11624859.00 | 36748.00 | 50.00 | 0.000000 |
| oc-2.3.2 | 78.00 | 8295755.00 | 51669.00 | 25088837.00 | 35638.00 | 78.00 | 0.000000 |
| oc-2.0.32 | 137.00 | 17543198.00 | 84531.00 | 54275162.00 | 78250.00 | 136.00 | 0.000000 |
| oc-2.5.1 | 64.00 | 7053431.00 | 53179.00 | 21455001.00 | 49033.00 | 64.00 | 0.000000 |
| oc-2.2.7 | 52.00 | 3898439.00 | 59309.00 | 11445607.00 | 29285.00 | 52.00 | 0.000000 |
| oc-2.1.4 | 61.00 | 3785069.00 | 42812.00 | 11767909.00 | 28870.00 | 60.00 | 0.000000 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

