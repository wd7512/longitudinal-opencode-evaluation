# Run report

## Run

- Run id: wave-2-block-04-03-bix-cpg-density-jackdaw-20261207T193111521208Z
- Tool version: 0.1.10 (commit 8fb87756f5243f48d31750f106b6a12e6d8587e0)
- Model: opencodego/deepseek-v4.1-flash
- Task source: {"dataset":null,"exclude":[],"git_commit":"824800aec4110f9cc8b7cb03061738e0d7ab7c57","git_path":null,"git_url":"https://github.com/wd7512/longitudinal-opencode-tasks.git","host_ports":"none","images":"prebuilt","include":["bix-cpg-density-jackdaw"],"kind":"git","path":null}
- Tasks: 1 run; 2 excluded by the machine check (cybergym-arvo-368, cybergym-ossfuzz-42m)
- Machine: f1d61cc04d9f, amd64, memory_cap=none, rootless=true
- Date: 2026-12-07 19:31:11 UTC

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
| oc-1.19.6 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |
| oc-2.4.3 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-1.0.223 | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] | 0/1; 0.0% [0.0%, 79.3%] |
| oc-2.0.32 | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] | 1/1; 100.0% [20.7%, 100.0%] |

## Paired comparison

Final view; difference is first arm minus second arm.

| Arms | Paired tasks | Mean difference | 95% interval |
|---|---:|---:|---:|
| oc-1.19.6 − oc-2.4.3 | 1 | 1.000 | [1.000, 1.000] |
| oc-1.19.6 − oc-1.0.223 | 1 | 1.000 | [1.000, 1.000] |
| oc-1.19.6 − oc-2.0.32 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-1.0.223 | 1 | 0.000 | [0.000, 0.000] |
| oc-2.4.3 − oc-2.0.32 | 1 | -1.000 | [-1.000, -1.000] |
| oc-1.0.223 − oc-2.0.32 | 1 | -1.000 | [-1.000, -1.000] |

## Usage by arm

Final view; medians are per valid trial.

| Arm | Requests | Prompt tokens | Completion tokens | Prompt characters | Completion characters | Turns | Estimated cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.19.6 | 26.00 | 607439.00 | 30354.00 | 1367308.00 | 14275.00 | 27.00 | 0.026895 |
| oc-2.4.3 | 54.00 | 2293764.00 | 96708.00 | 3710961.00 | 20958.00 | 53.00 | 0.085153 |
| oc-1.0.223 | 37.00 | 1258056.00 | 96008.00 | 4210325.00 | 20256.00 | 37.00 | 0.070478 |
| oc-2.0.32 | 60.00 | 3383946.00 | 86181.00 | 4977026.00 | 28784.00 | 59.00 | 0.079850 |

## Outcome labels by arm

| Arm | timed_out | exit_nonzero | verifier_failed | harness_could_not_start | no_requests | possible_bypass | oom_killed |
|---|---:|---:|---:|---:|---:|---:|---:|
| oc-1.19.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.4.3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-1.0.223 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| oc-2.0.32 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

## Set-aside trials

| Reason | Trials |
|---|---:|
| None | 0 |

Tokens spent: 0

