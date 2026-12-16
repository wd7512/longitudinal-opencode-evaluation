# Run report

## Run

- Run id: meta-ember-2x-block-02-19-dna-insert-20261214T223547897116Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: meta/muse-ember-1.1
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["dna-insert"],"kind":"git","path":null}
- Tasks: 1 run; 0 excluded by the machine check (none)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-14 22:35:47 UTC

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
| oc-2.3.2 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.4.3 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.2.7 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.1.4 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.5.1 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.0.32 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-2.3.2 − oc-2.4.3 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.2.7 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.3.2 − oc-2.1.4 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.3.2 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.3.2 − oc-2.0.32 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.4.3 − oc-2.2.7 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.4.3 − oc-2.1.4 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.4.3 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.0.32 | 1 | 1.000 | [1.000, 1.000] |
| oc-2.2.7 − oc-2.1.4 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.2.7 − oc-2.5.1 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.2.7 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.1.4 − oc-2.5.1 | 1 | -1.000 | [-1.000, -1.000] |
| oc-2.1.4 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.0.32 | 1 | 1.000 | [1.000, 1.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.3.2 | 20.00 | 434052.00 | 31653.00 | 1331419.00 | 21803.00 | 20.00 | 0.000000 |
| oc-2.4.3 | 30.00 | 1014971.00 | 37398.00 | 2853450.00 | 68283.00 | 30.00 | 0.000000 |
| oc-2.2.7 | 29.00 | 830761.00 | 50737.00 | 2545233.00 | 69237.00 | 29.00 | 0.000000 |
| oc-2.1.4 | 27.00 | 574646.00 | 24262.00 | 1832673.00 | 32302.00 | 26.00 | 0.000000 |
| oc-2.5.1 | 30.00 | 658161.00 | 36273.00 | 2024615.00 | 32034.00 | 30.00 | 0.000000 |
| oc-2.0.32 | 34.00 | 906511.00 | 54801.00 | 2695936.00 | 34320.00 | 33.00 | 0.000000 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-2.3.2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.2.7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.1.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

