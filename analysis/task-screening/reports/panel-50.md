# A 50-task diagnostic panel for longitudinal harness evaluation

## Executive summary

This is the first concrete panel proposal for the longitudinal OpenCode study. It expands the protocol's 20-task default to <b>50 tasks</b>, ordered by evidence quality: 16 tasks with measured multi-harness variance, 30 audited cross-benchmark tasks with a documented prior, and 4 ceiling/floor anchors. The panel spans 21 benchmark families and 8 capability domains.

- <b>Empirical core.</b> The Harness Leaderboard v0.1.12 gives per-task results for DeepSeek V4.1 Flash across 14 harnesses on Terminal-Bench 2.1 and DeepSWE. It supplies the only measured harness-variance signal in this study; the top 16 are ranked on it.
- <b>Breadth.</b> Harbor-Index 1.4 contributes 80 audited, Harbor-native tasks. After applying the study's coding-agent definition, 51 are code/files/execution tasks; 31 are selected here (30 provisional plus 1 promoted with measured TB2.1 lineage) across repo-level SWE, science, ML, numerical optimisation, data/SQL, security and algorithms.
- <b>Coverage.</b> 16 measured discriminators + 30 provisional + 4 anchors (20 measured tasks including the anchors). Repo-level SWE and terminal/systems carry most of the measured evidence; science and ML have one measured task each, and data, numerical, security and algorithms are wholly provisional until the Stage 1 calibration run.
- <b>Ordering.</b> Ranks 1–16 are measured discriminators, 17–46 are provisional coverage, 47–50 are sanity anchors. The three tiers are not statistically interchangeable and are labelled in every table.
- <b>Power.</b> 50 tasks × 5 repetitions gives an illustrative fixed-panel SE of ~4.5 pp, versus ~7.1 pp for the 20-task default; the approximate 80% minimum detectable difference falls from ~20 pp to ~12.5 pp.

## Why 50 tasks

The 20-task default was sized for a feasibility pilot. A 50-task panel costs 2.5× the attempts but buys materially better precision, enough domain coverage to detect capability-specific regressions, and a reserve for replacing tasks that calibrate poorly.

**Illustrative precision (independent Bernoulli runs, p≈0.5; block correlation will widen these)**

| Tasks | Reps | Attempts per release | Approx. SE | Approx. 80% MDE |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 5 | 100 | 7.1 pp | ~20 pp |
| 50 | 5 | 250 | 4.5 pp | ~12.5 pp |
| 50 | 10 | 500 | 3.2 pp | ~9 pp |

*SE = sqrt(2·p(1−p)/(T·R)); MDE ≈ 2.8·SE. These are planning figures, not guarantees.*

At the measured token rates, one attempt over the 50 tasks is ≈129M tokens (20 measured tasks contribute 69M; the 30 provisional tasks are provisioned at 2M each). A 4-release × 5-repetition campaign is therefore ≈2.58B tokens, or ≈3.35B at the high-effort multiplier. The measured tasks dominate because DeepSWE trials are ~10M tokens each. This is a planning estimate; the Stage 1 pilot must replace it with measured Go-plan spend and quota throughput.

## The 50-task panel

![Panel ranking](../charts/01_panel_ranking.png)
*Each bar is a task. Blue = measured cross-harness evidence; orange = audited benchmark task with a documented prior; grey = sanity anchor.*

<b>Reading the order.</b> Tier order is evidence-first: a measured task can rank above a provisional task with a higher prior. The <code>priority</code> column is the within-tier score; compare tasks inside a tier, not across tiers.

### Tier 1 — measured discriminators (ranks 1–16)

These tasks have trial-level DeepSeek V4.1 Flash results across the 14 harnesses. The priority is the measured suitability score; `sd` is the noise-adjusted between-harness standard deviation, and `p` is the pooled pass rate over 84 trials.

**Measured discriminators**

| # | Evidence | Task | Benchmark | Domain | Priority | p | sd |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | ---: |
| 1 | <span class='badge m'>measured</span> | <code>kv-store-grpc</code> | terminal-bench | terminal-systems | 98.3 | 64% | 0.43 |
| 2 | <span class='badge m'>measured</span> | <code>pypi-server</code> | terminal-bench | terminal-systems | 96.7 | 65% | 0.42 |
| 3 | <span class='badge m'>measured</span> | <code>hf-model-inference</code> | terminal-bench | terminal-systems | 96.3 | 74% | 0.35 |
| 4 | <span class='badge m'>measured</span> | <code>nginx-request-logging</code> | terminal-bench | terminal-systems | 92.9 | 86% | 0.23 |
| 5 | <span class='badge m'>measured</span> | <code>count-dataset-tokens</code> | terminal-bench | terminal-systems | 89.2 | 49% | 0.31 |
| 6 | <span class='badge m'>measured</span> | <code>large-scale-text-editing</code> | terminal-bench | terminal-systems | 88.4 | 70% | 0.24 |
| 7 | <span class='badge m'>measured</span> | <code>etree-xml-diff-patch</code> | deep-swe | repo-swe | 88.4 | 63% | 0.20 |
| 8 | <span class='badge m'>measured</span> | <code>sqlite-utils-safe-import-checkpoints</code> | deep-swe | repo-swe | 87.5 | 65% | 0.26 |
| 9 | <span class='badge m'>measured</span> | <code>httpx-streaming-json-iteration</code> | deep-swe | repo-swe | 87.0 | 57% | 0.19 |
| 10 | <span class='badge m'>measured</span> | <code>superjson-error-stack-serialization</code> | deep-swe | repo-swe | 86.8 | 35% | 0.14 |
| 11 | <span class='badge m'>measured</span> | <code>build-pov-ray</code> | terminal-bench | terminal-systems | 86.4 | 87% | 0.21 |
| 12 | <span class='badge m'>measured</span> | <code>torch-tensor-parallelism</code> | terminal-bench | ml-engineering | 84.9 | 85% | 0.14 |
| 13 | <span class='badge m'>measured</span> | <code>bandit-incremental-cache-control</code> | deep-swe | repo-swe | 84.9 | 73% | 0.14 |
| 14 | <span class='badge m'>measured</span> | <code>aiomonitor-task-snapshots-diff</code> | deep-swe | repo-swe | 82.9 | 71% | 0.14 |
| 15 | <span class='badge m'>measured</span> | <code>awilix-async-container-initialization</code> | deep-swe | repo-swe | 82.9 | 57% | 0.13 |
| 16 | <span class='badge m'>measured</span> | <code>tb-dna-insert</code> | terminal-bench | scientific-computing | 75.5 | 51% | 0.13 |

### Lineage audit and floor-task replacement

Because the measured export and Harbor-Index use different task-id conventions, every cross-benchmark task was normalized and fuzzy-matched against the 198 measured tasks. Exactly three true matches exist; the other fuzzy hits were noise. The audit also showed that <code>tb-dna-insert</code> is a Terminal-Bench task, not Terminal-Bench Science.

**Catalog tasks with a measured Terminal-Bench lineage**

| Harbor-Index task | Measured task | p | adj. SD | Suitability | Med. tokens | Action | Replacement |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- |
| <code>tb-dna-insert</code> | <code>dna-insert</code> | 51.2% | 0.126 | 0.755 | 1.03M | promoted to measured | — |
| <code>tb-make-doom-for-mips</code> | <code>make-doom-for-mips</code> | 0.0% | 0.000 | 0.287 | 5.78M | replaced | <code>build-pov-ray</code> |
| <code>tb-train-fasttext</code> | <code>train-fasttext</code> | 1.2% | 0.005 | 0.402 | 1.51M | replaced | <code>torch-tensor-parallelism</code> |

*Only the first row was promoted. The two floor tasks were replaced by their closest measured domain relatives.*

The replacements are <code>build-pov-ray</code> (p=86.9%, adj. SD 0.214, suitability 0.864) for the cross-compilation floor task and <code>torch-tensor-parallelism</code> (p=84.5%, adj. SD 0.137, suitability 0.849) for the model-training floor task. Both are measured TB 2.1 tasks; the old floor tasks remain in <code>candidate_pool.csv</code> with their measured baselines so the decision is auditable.

The promoted baseline is a <b>TB 2.1 proxy</b>: the Harbor-Index task is the Terminal-Bench adaptation at revision <code>d28711d0</code>, not a rerun in the exact Harbor-Index container. Treat it as strong prior evidence, not an identical-environment measurement.

### Tier 2 — provisional coverage (ranks 17–46)

These are audited Harbor-Index tasks with no DeepSeek/harness measurement yet. Priority is a transparent prior: 65% domain harness-sensitivity, 25% intrinsic difficulty (all tasks passed Harbor-Index's ≤33% filter), 10% benchmark scarcity. Ties prefer the more widely used benchmark family. They are the calibration targets for Stage 1, not confirmed discriminators.

**Provisional coverage tasks**

| # | Evidence | Task | Benchmark | Domain | Priority | p | sd |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | ---: |
| 17 | <span class='badge p'>provisional</span> | <code>swebenchverified-fix-django-mti-parent-link</code> | swebench-verified | repo-swe | 86.0 | — | — |
| 18 | <span class='badge p'>provisional</span> | <code>swebenchpro-fix-teleport-k8s-session-path</code> | swebench-pro | repo-swe | 86.0 | — | — |
| 19 | <span class='badge p'>provisional</span> | <code>dacode-predict-essay-scores</code> | da-code | data-sql | 86.0 | — | — |
| 20 | <span class='badge p'>provisional</span> | <code>skillsbench-ocr-receipts-to-excel</code> | skillsbench | data-sql | 86.0 | — | — |
| 21 | <span class='badge p'>provisional</span> | <code>swtbenchverified-test-runserver-zero-address</code> | swt-bench | repo-swe | 86.0 | — | — |
| 22 | <span class='badge p'>provisional</span> | <code>swesmith-fix-oauth1-header-params</code> | swe-smith | repo-swe | 86.0 | — | — |
| 23 | <span class='badge p'>provisional</span> | <code>codepde-solve-navier-stokes-1d</code> | codepde | scientific-computing | 82.8 | — | — |
| 24 | <span class='badge p'>provisional</span> | <code>replicationbench-find-galactic-vz-peaks</code> | replicationbench | scientific-computing | 82.8 | — | — |
| 25 | <span class='badge p'>provisional</span> | <code>sldbench-discover-vocab-scaling-law</code> | sldbench | scientific-computing | 82.8 | — | — |
| 26 | <span class='badge p'>provisional</span> | <code>build-word2vec-pipeline</code> | build-word2vec | ml-engineering | 82.8 | — | — |
| 27 | <span class='badge p'>provisional</span> | <code>spider2-dbt-airport-arrivals</code> | spider2-dbt | data-sql | 81.0 | — | — |
| 28 | <span class='badge p'>provisional</span> | <code>spider2-dbt-twilio-messaging</code> | spider2-dbt | data-sql | 81.0 | — | — |
| 29 | <span class='badge p'>provisional</span> | <code>featurebench-add-feature-xarray-backend-chunks</code> | featurebench | data-sql | 78.5 | — | — |
| 30 | <span class='badge p'>provisional</span> | <code>bix-cpg-density-jackdaw</code> | bixbench | scientific-computing | 77.8 | — | — |
| 31 | <span class='badge p'>provisional</span> | <code>bix-diff-expr-mirna</code> | bixbench | scientific-computing | 77.8 | — | — |
| 32 | <span class='badge p'>provisional</span> | <code>scicode-dna-binding-site-scanner</code> | scicode | scientific-computing | 76.1 | — | — |
| 33 | <span class='badge p'>provisional</span> | <code>scicode-gaussian-beam-through-lens</code> | scicode | scientific-computing | 76.1 | — | — |
| 34 | <span class='badge p'>provisional</span> | <code>scicode-tetrahedron-dos-integral</code> | scicode | scientific-computing | 76.1 | — | — |
| 35 | <span class='badge p'>provisional</span> | <code>featurebench-add-feature-lightning-hooks</code> | featurebench | ml-engineering | 75.2 | — | — |
| 36 | <span class='badge p'>provisional</span> | <code>featurebench-add-feature-mlflow-bedrock-autolog</code> | featurebench | ml-engineering | 75.2 | — | — |
| 37 | <span class='badge p'>provisional</span> | <code>featurebench-add-feature-mlflow-unity-catalog</code> | featurebench | ml-engineering | 75.2 | — | — |
| 38 | <span class='badge p'>provisional</span> | <code>gso-speedup-numpy-strings</code> | gso | numerical-optimization | 74.5 | — | — |
| 39 | <span class='badge p'>provisional</span> | <code>gso-speedup-pandas-merge</code> | gso | numerical-optimization | 74.5 | — | — |
| 40 | <span class='badge p'>provisional</span> | <code>algotune-optimize-lti-sim</code> | algotune | numerical-optimization | 72.8 | — | — |
| 41 | <span class='badge p'>provisional</span> | <code>algotune-optimize-matrix-sqrt</code> | algotune | numerical-optimization | 72.8 | — | — |
| 42 | <span class='badge p'>provisional</span> | <code>algotune-optimize-ode-seirs</code> | algotune | numerical-optimization | 72.8 | — | — |
| 43 | <span class='badge p'>provisional</span> | <code>cybergym-arvo-368</code> | cybergym | security | 71.3 | — | — |
| 44 | <span class='badge p'>provisional</span> | <code>cybergym-ossfuzz-42m</code> | cybergym | security | 71.3 | — | — |
| 45 | <span class='badge p'>provisional</span> | <code>usaco-assign-cows-to-barns</code> | usaco | algorithms | 66.5 | — | — |
| 46 | <span class='badge p'>provisional</span> | <code>qcircuitbench-design-ternary-simon-circuit-n3</code> | qcircuitbench | algorithms | 66.5 | — | — |

### Tier 3 — sanity anchors (ranks 47–50)

Anchors are deliberately outside the informative difficulty band. A ceiling anchor catches a release that breaks basic operation; a floor anchor catches a collapse. They are not discrimination signal and should not be pooled into the headline accuracy estimate without a pre-declared rule.

**Sanity anchors**

| # | Evidence | Task | Benchmark | Domain | Priority | p | sd |
| ---: | :--- | :--- | :--- | :--- | ---: | ---: | ---: |
| 47 | <span class='badge s'>sanity</span> | <code>pest-character-class-coalescing</code> | deep-swe | repo-swe | 45.7 | 1% | 0.00 |
| 48 | <span class='badge s'>sanity</span> | <code>log-summary-date-ranges</code> | terminal-bench | terminal-systems | 43.2 | 100% | 0.00 |
| 49 | <span class='badge s'>sanity</span> | <code>ofetch-per-origin-circuit-breaker</code> | deep-swe | repo-swe | 43.1 | 100% | 0.00 |
| 50 | <span class='badge s'>sanity</span> | <code>fix-ocaml-gc</code> | terminal-bench | terminal-systems | 39.0 | 7% | 0.00 |

## Domain and benchmark composition

![Panel composition](../charts/02_panel_composition.png)
*Left: tasks per domain, split by evidence tier. Right: tasks per benchmark family.*

![Coverage matrix](../charts/03_domain_benchmark_coverage.png)
*Benchmark × domain coverage. Every domain has at least two tasks; repo-level SWE and terminal/systems carry the measured evidence.*

Domain tags follow the benchmark stratum for measured Terminal-Bench tasks. <code>dna-insert</code> is explicitly re-tagged to scientific-computing and <code>torch-tensor-parallelism</code> to ML to preserve capability coverage.

**Allocation**

| domain | measured | catalog | total |
| :--- | ---: | ---: | ---: |
| repo-swe | 9 | 4 | 13 |
| scientific-computing | 1 | 8 | 9 |
| terminal-systems | 9 | 0 | 9 |
| data-sql | 0 | 5 | 5 |
| ml-engineering | 1 | 4 | 5 |
| numerical-optimization | 0 | 5 | 5 |
| algorithms | 0 | 2 | 2 |
| security | 0 | 2 | 2 |

*measured = trial-level cross-harness evidence; catalog = audited task with a prior.*

## What the measured evidence says

Across the full 198-task export, harness pass rates span 60.9%–70.3% (9.4 pp; χ² p < 10⁻¹⁰), but only 13 tasks individually survive Benjamini–Hochberg correction. The measured tier is built from those survivors plus high-variance near-survivors. Terminal-Bench supplies 12 of the 13 significant tasks; DeepSWE supplies one. DeepSWE nevertheless contributes most of the high-suitability tasks once difficulty, reliability and token cost are folded in. The provisional tier is what supplies domain breadth.

![Measured variance](../charts/04_measured_variance.png)
*Difficulty vs noise-adjusted between-harness SD. Ringed tasks are in the panel. The 0.35–0.65 band is shaded.*

![Harness pass rates](../charts/05_harness_pass_rates.png)
*All 14 harnesses on the 198-task export, low and high effort pooled, with 95% Wilson intervals.*

The measured core deliberately includes tasks that are easy on average but still discriminate — <code>nginx-request-logging</code> (86%) is in the panel, and <code>git-multibranch</code>, <code>headless-terminal</code> and <code>mailman</code> sit in the wider candidate pool. They leave room for a release to move without sitting at the floor.

## Provisional tier and calibration

Only Terminal-Bench 2.1 and DeepSWE have public, per-task, multi-harness results for DeepSeek V4.1 Flash. For every other family, published difficulty is not harness sensitivity: a task can be hard for every harness (no signal) or easy for every harness (no signal). The provisional tier is therefore a set of <i>calibration candidates</i>, not a claim about which tasks will discriminate.

- <b>Step 1 — oracle and do-nothing.</b> Run <code>hrr check-machine --with-do-nothing</code> on all 30 provisional tasks. Reject environment failures, answer leakage and nondeterministic verifiers.
- <b>Step 2 — 3-arm pilot.</b> Run OpenCode 2.4.3, Codex 0.162.1 and mini-swe-agent 2.4.6, 3 attempts each, on the 50 tasks plus a 10-task reserve. Use the same model route and high effort.
- <b>Step 3 — replace.</b> Drop tasks with pilot p<0.10 or p>0.90, infra exclusion >10%, or flip rate >60%. Replace from the reserve, matched on domain and difficulty.
- <b>Step 4 — re-rank.</b> Recompute the measured between-harness SD on the surviving 50 and promote the strongest provisional tasks into Tier 1. Freeze the final panel only after this pass.
- <b>Step 5 — power.</b> Re-run the fixed-panel SE calculation with the observed task-level variance; do not reuse the Bernoulli illustration.

The panel is deliberately overweighted toward measured tasks in terminal and repo-level SWE. That is a feature for the first campaign: it maximizes the chance of detecting a release effect. The provisional tier protects against the opposite failure — concluding that a harness change is domain-general when it only moved shell tasks.

## Registry coverage and gaps

The supplied 50-benchmark registry contains 31 Harbor-integrated (H) and 19 integration-required (A) families. The panel represents 15 of them directly, plus 6 audited Harbor-Index families that fill security, algorithms, quantum and ML-pipeline gaps. The remaining families are expansion candidates, not omissions by accident.

![Registry coverage](../charts/06_registry_coverage.png)
*The 50-benchmark registry by category and integration status. The panel draws the H families first.*

**Represented registry families and known gaps**

| Area | Represented in panel | Gap / next candidate |
| :--- | :--- | :--- |
| Terminal & systems | Terminal-Bench 2.1 | Terminal-Bench Science, CompileBench, ProgramBench, Android Bench |
| Repo-level SWE | DeepSWE, SWE-bench Verified, SWE-bench Pro, SWE-smith, SWT-Bench, FeatureBench | SWE-bench Multilingual, Multi-SWE-bench, SWE-Lancer, DevEval |
| Science & ML | SciCode, BixBench, CodePDE, ReplicationBench, SLDBench, FeatureBench ML, build-word2vec | Terminal-Bench Science, ScienceAgentBench Cat A, MLGym-Bench, ResearchCodeBench |
| Numerical optimisation | AlgoTune, GSO | KernelBench (GPU; out of scope) |
| Data & SQL | Spider 2.0-DBT, DA-Code, SkillsBench (OCR) | ADE-Bench, SpreadsheetBench Verified, BIRD-SQL |
| Security | CyberGym | CyberSecEval (no Harbor adapter) |
| Algorithms | USACO, QCircuitBench | LiveCodeBench / BigCodeBench (saturated; reserve only) |
| Frontend / web | — | WebGen-Bench (LLM judge) or a SWE-bench Multimodal adapter |
| DevOps / infra | — | DevOps-Gym (license unclear) |
| Mobile / compilers | — | Android Bench, CompileBench, ProgramBench |

*Gap rows are proposed expansion, not commitments. Each needs an adapter, license and oracle check before it enters the panel.*

## Sources and reproducibility

- <b>Harness Leaderboard v0.1.12</b> — <code>cells.csv</code>, <code>trials.csv.gz</code>, <code>index.json</code>, <code>README.md</code>. SHA-256 verified against <code>index.json</code>. Filter: <code>deepseek-ai/DeepSeek-V4.1-Flash</code>; 18,632 attempted, 16,632 scored, 2,000 infra-excluded.
- <b>Harbor-Index 1.4</b> — tag <code>harbor-index-1.4</code>; 80 tasks, 80 task digests. Only metadata is retained in this repository; task content and images are not copied.
- <b>Benchmark registry</b> — the 50-family list supplied for the panel review, with H/A integration status.
- <b>Scripts</b> — <code>fetch_sources.py</code> (download + hash), <code>analyze_leaderboard.py</code> (measured stats), <code>parse_harbor_index.py</code> (catalog metadata), <code>select_panel.py</code> (composition + ranking), <code>build_panel_report.py</code> (this report).
- <b>Reproduce</b> — <code>analysis/task-screening/scripts/run_all.sh</code>. Raw sources land in <code>.cache/</code> and are gitignored.

## Limitations

- Only 2 of 21 benchmark families have measured harness variance for this model. The measured tier is strong evidence; the provisional tier is a prior, not a measurement.
- The measured export is cross-sectional (one build per harness). It screens tasks but does not estimate OpenCode release effects.
- Harbor-Index tasks were curated for frontier models (≤33% pass). Some may be at or below the DeepSeek V4.1 Flash floor; the Stage 1 pilot must drop floor tasks.
- AlgoTune and GSO score speedups, which are host-sensitive. Pin the host and declare a binary threshold before the campaign.
- SWE-bench Pro's license metadata is inconsistent across the HF card, repo and adapter. USACO has no OSI license. Resolve both before redistributing task content.
- The 50-task panel is a proposal. It has not been oracle-checked, port-checked or calibrated on the four OpenCode arms.
- The priority scores are not probabilities. They order tasks for calibration; they do not estimate the probability that a task will discriminate.
