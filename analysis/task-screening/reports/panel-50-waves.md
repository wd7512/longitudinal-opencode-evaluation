# Panel-50 in three waves

The 50 panel tasks run in three waves of 10, 20 and 20 ([`panel-50-waves.csv`](../data/panel-50-waves.csv),
one row per task with its rationale). Each wave is run with the add-a-task process
([how-to](../../../docs/how-to/how-to-add-a-task-and-run-it.md)): every version, 5 repetitions,
one block per task and repetition.

## Rules

1. **Two anchors per wave**: one task every harness passes and one almost none pass. They show
   the setup can score both ends in that wave; they are not expected to separate versions.
2. **The rest are discriminators**, most measured first. Measured means the Harness Leaderboard
   gave a harness spread for the task (14 harnesses, DeepSeek V4.1 Flash): only Terminal-Bench 2.1
   and DeepSWE tasks have one. The 30 Harbor Index tasks have none yet; they are spread across
   waves by type, and wave 1–2 results decide whether they are kept.
3. **Variety in every wave**: as many benchmarks and domains as the measured evidence allows.
   The costliest task (sqlite-utils, about 12.8M tokens a trial) goes last.

## The waves

| Wave | Tasks | Anchors | Measured discriminators | Unmeasured | Benchmarks | Est. tokens per version per repetition |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | log-summary-date-ranges (pass), fix-ocaml-gc (fail) | 6 | 2 | 4 | ≈18M |
| 2 | 20 | ofetch-per-origin-circuit-breaker (pass), pest-character-class-coalescing (fail) | 7 | 11 | 13 | ≈50M |
| 3 | 20 | none measured left (see below) | 3 | 17 | 13 | ≈61M |

Token estimates use the leaderboard's median for measured tasks and 2M for unmeasured ones.
Multiply by 4 versions × 5 repetitions for a wave's total: about 0.36B, 1.0B and 1.2B tokens.

**Wave 1** covers terminal systems (kv-store-grpc, count-dataset-tokens), ML engineering
(torch-tensor-parallelism), scientific computing (dna-insert), repository work in Go and Python
(etree-xml-diff-patch, httpx-streaming-json-iteration, SWE-bench Verified django) and performance
optimisation (AlgoTune matrix-sqrt). log-summary-date-ranges has already been run (pilot).

**Wave 2** adds the remaining server-style Terminal-Bench tasks, two more DeepSWE languages, and
one task each from SWE-bench Pro, SWE-smith, DA-Code, Spider2-dbt, SkillsBench, CodePDE, SciCode,
FeatureBench, GSO, CyberGym and USACO.

**Wave 3** holds the rest. The panel has only four measured anchors (two pass, two fail) and
waves 1–2 use them, so wave 3 has no measured anchor. Before wave 3, pick its pass and fail
anchors from its own tasks once waves 1–2 show which unmeasured benchmarks sit at the ceiling
or floor; until then all 20 are listed as discriminators.

## Caveats

- Unmeasured tasks may not discriminate. Any task at 0% or 100% for every version after its
  wave is a candidate for replacement from the candidate pool, recorded in this file's history.
- Every task must first pass the machine check on the study host (oracle 1.0, do-nothing 0.0);
  a task that fails is replaced before its wave runs.
- DeepSWE and CyberGym tasks declare restricted agent networking; whether the agent can reach the
  model proxy under it is checked by the first trial of each, before its wave's blocks.
