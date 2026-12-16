# Run report

## Run

- Run id: ember-releases-block-03-18-httpx-streaming-json-iteration-20261212T232617245349Z
- Tool version: 0.1.11 (commit a64e3ec1f21e2e128c01399be6175776a86c6ca2)
- Model: opencodego/muse-ember-1.1-free
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["httpx-streaming-json-iteration"],"kind":"git","path":null}
- Tasks: 1 run; 0 excluded by the machine check (none)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-12 23:26:17 UTC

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
| oc-1.0.223 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-1.19.6 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.5.1 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.0.32 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-1.0.223 − oc-1.19.6 | 1 | -1.000 | [-1.000, -1.000] |
| oc-1.0.223 − oc-2.5.1 | 1 | 0.000 | [0.000, 0.000] |
| oc-1.0.223 − oc-2.0.32 | 1 | -1.000 | [-1.000, -1.000] |
| oc-1.19.6 − oc-2.5.1 | 1 | 1.000 | [1.000, 1.000] |
| oc-1.19.6 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.5.1 − oc-2.0.32 | 1 | -1.000 | [-1.000, -1.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.0.223 | 15.00 | 646035.00 | 73141.00 | 2454308.00 | 8335.00 | 16.00 | 0.000000 |
| oc-1.19.6 | 73.00 | 4271454.00 | 111481.00 | 15982795.00 | 74255.00 | 74.00 | 0.000000 |
| oc-2.5.1 | 105.00 | 13609433.00 | 110628.00 | 28128296.00 | 87080.00 | 105.00 | 0.000000 |
| oc-2.0.32 | 91.00 | 9576291.00 | 85728.00 | 21099809.00 | 82458.00 | 90.00 | 0.000000 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.0.223 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-1.19.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.5.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

