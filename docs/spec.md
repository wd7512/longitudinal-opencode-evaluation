# A Longitudinal Evaluation of Coding-Agent Harnesses

**Research specification v0.2 (draft for review) — 1 December 2026**  
**Status:** Proposed protocol; freeze after feasibility and task calibration.  
**Initial subject:** OpenCode. **Initial reference model:** DeepSeek V4.1 Flash via OpenCode Go (`opencodego/deepseek-v4.1-flash`), `high` variant (provisional).  
**Execution engine:** [Harbor Research Runner (HRR)](https://github.com/wd7512/harbor-research-runner), pinned tag in `inputs/hrr-ref.txt`.  
**Working public project name:** Harness Evolution Index (provisional).

## Changes from v0.1

v0.2 pins the design to what HRR does today. All other text is unchanged from v0.1.

1. **Model route and effort (header, §4.1):** OpenCode Go subscription, HRR model card `opencodego/deepseek-v4.1-flash`, `high` variant (provisional; may change before the freeze).
2. **Initial releases (§4.1, §4.2):** the oldest and newest minor line of each major version at its latest patch: 1.0.223, 1.19.6, 2.0.32, 2.4.3 (H = 4). The 1.19.0/2.2.6 Niklaus pair is optional and later. The full inventory remains the long-term target.
3. **Blocks (§4.1, §8):** one block = one (task, repetition) = one single-task HRR job file = one `hrr run`. Arm order is a seeded shuffle of the `arms:` list. Port-safe tasks run all arms concurrently. This replaces the barrier and balanced-wave wording.
4. **Qualification (§4.3):** the synthetic-endpoint check is replaced by oracle/do-nothing checks, the per-arm canary and a ledger audit of a live pilot.
5. **Quota failures (§4.3, §8):** an OpenCode Go quota 429 must halt the run. It is never scored as a failure.
6. **Task pipeline (§5):** tasks are chosen first. A candidate pool goes through the oracle filter, then version qualification. Tasks are pinned in a separate task repository.
7. **Sizing (§6, §9):** the minimum decisive experiment is now 4 × 20 × 5 = 400 attempts. The budget is set from Stage 0/1 measurements, including Go quota throughput.
8. **HRR (§8):** "Minimal HRR changes" is replaced by a capability mapping and a short issue list.
9. **Stages (§9) and open decisions (§11):** updated to match items 1–8.
10. **Memory (§4.1, §7), decided 2026-12-02:** every job sets `memory_warn_multiplier: 1.0` and `memory_kill_multiplier: 4.0`. A trial is killed only above 4× the task's declared memory. Use above 1× is recorded and reported as a secondary outcome. Reason: in both qualification canaries OpenCode 1.19.6 was killed by HRR's memory watchdog on log-summary-date-ranges at 2093 MB and 2122 MB, against a declared 2048 MB. The other three releases peaked at 457–988 MB.

## 1. Abstract and purpose

Coding-agent capabilities depend on both the underlying language model and the harness that supplies instructions, manages context, executes tools and coordinates the agent loop. Model leaderboards and cross-sectional harness leaderboards do not necessarily establish how an individual harness has evolved. This study evaluates historical OpenCode releases against a fixed model and a small, diverse, repeatedly evaluated task panel, using time-matched execution blocks and external instrumentation. It measures changes in accuracy, inference expenditure, execution time and reliability, identifies regressions, and investigates selected mechanisms through source inspection and controlled follow-up experiments. The same data architecture supports an independently maintained public longitudinal index and later expansion to additional models, tasks and harnesses.

## 2. Prior work and contribution

### 2.1 Joël Niklaus's Harness Leaderboard

The [Harness Leaderboard](https://huggingface.co/spaces/joelniklaus/harness-leaderboard) evaluates alternative harnesses with the same open model, using Harbor, a metering proxy, three attempts per task and public trajectories. Its two benchmarks are Terminal-Bench 2.1 and DeepSWE v1.1. The v0.1.12 export reports 196 cells and 68,632 trial records (including infrastructure-excluded records). It covers 14 harnesses and multiple models/efforts. See [1–4].

A historical snapshot reported on 11 November 2026 compared the board before and after OpenCode 1.19.0 was replaced by 2.2.6: aggregate accuracy rose from 35.5% to 52.0%, and cost per solve fell from $3.35 to $0.45 [5]. This is a secondary-source reconstruction of a historical board, not a controlled estimate of the version effect. The primary changelog records changes in API protocol, reply limits, context configuration, provider routes and evaluation dates. In particular, the old OpenCode route used a Responses-to-Chat-Completions bridge, and the changelog describes loss of tool-call arguments in that bridge. The new route uses Chat Completions directly. These observations motivate explicit protocol qualification rather than treating a proxy as automatically lossless [3].

**Current published comparison (board v0.1.12, retrieved 30 November 2026):**

| Harness | DeepSeek low effort | DeepSeek high effort |
|---|---:|---:|
| OpenCode 2.2.6 | 71.80% | 69.79% |
| Codex 0.162.1 | 68.60% | 70.66% |
| Claude Code 2.1.300 | 69.47% | 69.80% |
| Pi 1.2.0 | 67.65% | 68.42% |

Source: public `results/cells.csv`, `setup_score` column [4]. Each setup macro-averages the two benchmarks, with three scored attempts per task; OpenCode is in the board's rank-1 statistical group at both efforts. These are selected harnesses, not a complete ranking. Neither a shared rank nor the largest point estimate establishes unique superiority.

### 2.2 Distinct contribution

The research is complementary to cross-sectional harness selection [1], studies of model–harness effects [6–8], and harness optimization work [9]. Its proposed distinction is release-resolved measurement over a fixed task panel, with concurrent or tightly interleaved comparisons of historical builds, a common reference model, and traceable version changes. Do not claim first-of-kind novelty before a fuller literature review. The public platform is an output, not a substitute for an academic contribution.

## 3. Research questions and scope

| ID | Question | Outcome |
|---|---|---|
| RQ1 | Does OpenCode performance change across releases when the model is held fixed? | Mean per-attempt success, per-task success probability |
| RQ2 | How do efficiency and reliability change? | Input/output/cached tokens, cost, wall time, completion/failure rates |
| RQ3 | Are changes consistent across tasks, or capability-specific? | Task-level and domain-level contrasts |
| RQ4 | Which source changes plausibly explain major discontinuities? | Trace evidence, diffs and separately tested ablations |
| RQ5 (extension) | Do observed effects generalize to other models and harnesses? | Model–release and model–harness interactions |

Primary estimand: the difference in expected headless task success between two qualified OpenCode builds, on the frozen task panel under the specified model route and budget. The primary confirmatory contrast is latest qualified release versus earliest qualified release; chronological trends and adjacent releases are secondary. No monotonic improvement is assumed. A historical build is evaluated with today's model under a retrospective controlled protocol, not reconstructed historical user experience. No claims about interactive UX, all real-world tasks, or all models from the initial experiment.

## 4. Experimental design

### 4.1 Factors

| Factor | Initial setting |
|---|---|
| Harness | OpenCode, historical released builds. Initial arms: oldest and newest minor line of each major at its latest patch: 1.0.223, 1.19.6, 2.0.32, 2.4.3 (H = 4) |
| Model | DeepSeek V4.1 Flash via OpenCode Go (`opencodego/deepseek-v4.1-flash`), `high` variant (provisional), held fixed for the campaign |
| Tasks | Frozen 20-task diagnostic panel, heterogeneous benchmark origins |
| Repetitions | Five planned valid attempts per task/release; optional separately declared extension to ten |
| Environment | Pinned Harbor task image and verifier, clean per-trial sandbox, homogeneous cluster CPU architecture |
| Scheduling | One block per (task, repetition), each its own single-task HRR job file and `hrr run`; seeded random arm order |
| Budget | Common task-specific wall-time cap; no additional step/token caps unless explicitly pre-registered; global campaign budget |
| Interaction | Headless, direct prompt, no human assistance; shipped tools/prompts/compaction except documented compatibility and safety settings |

For a fixed model m, a block (t,r) contains one attempt for every release. **Each block is its own HRR job file:** a single task in `tasks.include`, `repetitions: 1`, and one arm per release. It runs as one `hrr run` with one evidence bundle, and the block ID (campaign, task, repetition) goes in the job `name`. This gives a hard boundary between blocks with no HRR extension. Arm launch order is a seeded random permutation of the `arms:` list, generated and committed with the job file. HRR launches arms in list order. A task is port-safe when it has been shown to bind no fixed host ports (oracle run at concurrency H). Port-safe tasks run at `concurrency: H`, so all releases execute simultaneously. Other tasks run at `concurrency: 1`, so the releases run back to back. Blocks run sequentially on one node at first. Record actual start/end times and the maximum within-block span. Do not give the newest release systematically better resources. Distinct sessions and workspaces, not repeated turns within one session. Do not use an identical random seed as evidence of matching stochastic trajectories.

```
Campaign (one model, pinned protocol)
  Task t (one pinned environment/verifier)
    Repetition r / block b
      OpenCode release 1 ─ isolated trial ─┐
      OpenCode release 2 ─ isolated trial ─┼─ metering proxy ─ fixed model route
      ...                                  │
      OpenCode release H ─ isolated trial ─┘
    Next repetition (barrier / balanced waves)
```

### 4.2 Release inventory

Enumerate stable release tags from upstream [10], map tags to commits and dates, identify major architecture/CLI transitions, and build immutable images with pinned dependencies. **Initial set (v0.2):** the oldest and newest minor line of each major version, each at its latest patch: 1.0.223, 1.19.6, 2.0.32 and 2.4.3 (commits and dates in `inputs/releases.toml`). 2.0.x predates OpenCode's GitHub releases (which begin at 2.2.0) but was a normal npm release of `@opencode/cli`. These span the legacy-1.0, modern-1.x and 2.x eras that HRR distinguishes. Exact tags, commits and dates are recorded in `inputs/releases.toml`. Final target: every compatible stable release within a declared historical window, subject to resources. Later screening may use 10–30 chronologically spaced checkpoints including major/minor transitions and the oldest/latest qualified builds; do not label a checkpoint panel as exhaustive. Select checkpoints by calendar/version rules before seeing outcome data, then densify around changes with independently collected confirmatory trials. Record every omitted release and reason; separate pre-release builds and patched builds. Optionally, and later, test an exact 1.19.0/2.2.6 pair to complement Niklaus's observation.

### 4.3 API and environment qualification

HRR already supports pinned harness builds, model cards, a proxy ledger, valid-trial screening, oracle checks, resumable runs, and Slurm [11]. Qualify each historical build in three layers before expensive trials:

1. **Task validity:** `hrr check-machine --with-do-nothing` (oracle 1.0, do-nothing 0.0) on every candidate task. This checks the environment and verifier only, with no harness or model involved.
2. **Wiring:** HRR's per-arm `say-hello` canary, which runs at the start of every `hrr run`. The trial must be valid, score 1.0, and report `served_model == upstream_model`.
3. **Protocol audit:** a short live pilot (a few tasks × 1 repetition × all releases), followed by a scripted audit of the proxy ledger and request bodies per release.

Use a common native wire format when possible. In the audit, confirm message roles, reasoning round trips, multiple streamed tool calls and arguments, finish/length reasons, malformed responses, retry semantics, context and output limits, image inputs if used, and usage counters. Keep harness-specific prompts and policies as shipped; only normalize access to the same model facts and environment. Log every compatibility shim, adapter version and deviation. If an era requires materially different translation, label it as an integration comparison or omit it from the main controlled series, rather than silently patching it. An API alias does not guarantee immutable weights: record reported model/revision, endpoint, precision when known, actual reasoning settings, route/failover and calibration responses; disclose opaque provider changes. No unqualified provider failovers. Record the reasoning parameters each release actually sends with the `high` variant. **Quota:** the OpenCode Go subscription has spend caps (5-hour and weekly). A quota 429 (`quota_exhausted` in HRR) must halt the run and leave the affected trials invalid and resumable. It is never scored as a clean failure. A previous campaign on this route recorded 681 spurious zero-pass trials during a weekly-limit outage.

## 5. Task selection

The panel is a **capability-diverse diagnostic suite**, not a probability sample of all workloads. Favor original Harbor tasks, deterministic verifiers, headless execution, prebuilt or reproducible environments and no credentials/sidecars/accelerators unless supported across every release. Use publicly available Niklaus per-task results to screen overlapping tasks for difficulty and token demand; do not choose tasks based on the observed release effect. The Harbor-Mix source pool includes numerous adapters [12], so no need to implement every benchmark from scratch. Its difficulty means it should be mined for individual feasible tasks, not blindly used as a panel.

| Proposed source | Tasks | Coverage | Candidate source |
|---|---:|---|---|
| Terminal-Bench 2.1 | 4 | Shell, build, systems, debugging | [13] |
| DeepSWE v1.1 | 3 | Repository-level changes and long trajectories | [14] |
| Terminal-Bench Science | 4 | Computational scientific workflows, data, reproducibility | [15] |
| SciCode | 3 | Scientific numerical programming | [12] |
| AlgoTune | 2 | Numerical optimization and performance | [16] |
| USACO | 2 | Algorithmic implementation | [12] |
| Spider 2 or comparable data/SQL adapter | 2 | Data manipulation and database tooling | [12] |
| **Total** | **20** | | |

Allocations are provisional, not confirmed compatible task IDs. Replace unavailable, expensive or nondeterministically graded tasks with tasks from the same capability stratum (or transparently revise strata before freezing). Additional candidate families include SWE-bench Pro, ScienceAgentBench, SkillsBench and Toolathlon; avoid skills-dependent evaluation or benchmark-specific MCP wiring until a common protocol is established.

**Calibration procedure**

Tasks are chosen before releases are qualified on them. The selected tasks are mirrored, with licence and provenance files, into a separate pinned task repository (pattern: `tb21-arm64`), kept private until each task's licence is confirmed for redistribution. Each block's job file references that repository as `tasks.git{url, commit}` with a single `include` entry. Since every block names its own task, tasks from different upstream sources can share a campaign.

1. Assemble 30–40 candidates from the strata, using published trial-level data where available. Pin upstream source and license, image digest, prompt, verifier and task identifier.
2. Run oracle and do-nothing negative control (the latter where meaningful); repeat any noisy reference check. Run the oracle once at concurrency H to classify each task as port-safe or not. Reject environment failures and answer leakage. Enforce appropriate egress restrictions and no hidden-test access.
3. Run short feasibility canaries, then 2–3 attempts on a reference release (and separately one or two historical compatibility anchors if needed). Use only pooled, blinded difficulty/runtime and capability tags for selection; do not select on version differences. Exclude calibration attempts from confirmatory estimates.
4. Prefer a mix of intermediate difficulty and a few near-floor/near-ceiling tasks that serve as stress and sanity checks. A pilot of two or three runs is too small to precisely estimate task probabilities, so use broad bands and external evidence. Preserve tasks that are informative for cost/latency even if accuracy is saturated.
5. Freeze `core-v1` (20 task IDs, per-task budgets, weights, environment hashes, eligibility rules and replacement order) before main runs. Maintain a separate community/expansion cohort; future representative generalization requires a larger, independently sampled panel.

## 6. Sizing and stopping

For H releases, T tasks, R repetitions and M model routes, planned trials N = H × T × R × M. Retries, calibration, canaries and invalid attempts are extra.

| Releases | Tasks | Reps | Planned trials | Tokens at 150k/trial | Tokens at 1M/trial |
|---:|---:|---:|---:|---:|---:|
| 4 (v0.2 initial) | 20 | 5 | 400 | 60M | 400M |
| 10 | 20 | 5 | 1,000 | 150M | 1B |
| 20 | 20 | 5 | 2,000 | 300M | 2B |
| 30 | 20 | 5 | 3,000 | 450M | 3B |
| 30 | 20 | 10 | 6,000 | 900M | 6B |
| 100 | 20 | 5 | 10,000 | 1.5B | 10B |

These are scenarios, not measured demand. **Do not assume 150k tokens per trial.** Niklaus's v0.1.12 OpenCode/DeepSeek low-effort cells list ~996,300 tokens per Terminal-Bench trial and ~13,120,000 per DeepSWE trial; high effort lists ~1,298,000 and ~16,590,000, respectively [4]. Tokens sum across requests, including cached input. Different task selection and provider settings may produce very different demand in HRR. Use your pilot's measured costs and upper-quantile demand to authorize the main grid. **v0.2:** there is no fixed ceiling yet. The budget is set from Stage 0/1 measurements of tokens, Go-plan spend and quota throughput (trials per 5-hour and per weekly window). The quota caps throughput as well as cost. A single added task costs H × R attempts per model; one new release costs T × R attempts plus concurrent reference reruns. Engineering can be incremental, but inference and storage are not free.

Begin with five repetitions. Decide before the main run whether a fixed ten-repetition campaign is affordable, or predeclare a two-stage design with independent confirmatory extension data and corrected inference if outcomes trigger expansion. Do not stop selectively when a release wins. If small effect detection is the goal, use a pilot-based power simulation rather than claiming 100 or 200 independent tasks from repeated runs. Example: under independent Bernoulli runs, p≈0.5 for both releases and T=20, R=5, an approximate fixed-panel SE for a difference is 7.1 percentage points; R=10 gives 5.0 pp. The corresponding approximate 80%-power thresholds are ~20 and ~14 pp. These are illustrative, not generalizable power guarantees; block correlation and heterogeneous tasks alter them.

## 7. Outcomes and statistical analysis

Primary metric per release: equal-weight mean of per-task empirical success probabilities, p̂_h = (1/T) Σ_t (1/R) Σ_r Y_htr. Y=1 only for an independently verified success. Keep any graded reward as a separate secondary metric; do not silently pool incompatible reward scales. Report equal-domain macro-average as a sensitivity analysis if domains have unequal counts.

For release h versus anchor a, compute paired block differences D_tr = Y_htr − Y_atr, then average equally across tasks. Report effect in percentage points, not merely relative change. For fixed-panel uncertainty, resample whole repetition blocks within each task, preserving all release outcomes. For cautious task-population exploratory inference, use a task-cluster bootstrap or hierarchical logistic model with task, release, task×release and block effects (stratified if sufficient tasks); explicitly acknowledge that 20 purposively selected tasks cannot establish population representativeness. Do not treat the 100–200 runs as independent tasks. Use simultaneous intervals or Holm correction for a declared family of adjacent-release comparisons; exploratory change-point scans should be labelled and followed by fresh confirmation. Report confidence intervals, effect sizes and full completeness, not ranking alone.

Memory is a tracked version difference. Per release, report the share of trials whose memory exceeded the task's declared limit (a `warning` row in `memory-watch.jsonl`), peak memory as a ratio to the declared limit, and the share killed above 4×. A kill above 4× is a valid failed trial.

Secondary metrics: mean and median tokens (input, cached input, uncached input, output and reasoning where available), provider-reported cost plus fixed-price normalized cost, model and total agent wall time, requests/tool actions, normal completion and tool errors, timeouts, compaction/recovery events where reliably identified, success-per-dollar and success-per-token. Include failed valid trials in expenditure. Cost per success = total expenditure / number of successes, undefined if zero; report valid-trial cost and actual total including infrastructure overhead separately. Compare paired costs and runtime with robust intervals; include timeouts rather than only successful runs. Plot cost/quality Pareto frontiers. Do not equate an absence of significant change with equivalence.

## 8. Integrity and execution implementation

- Each block is one `hrr run` (see §4.1). HRR re-runs an invalid trial as a single trial inside the same run, after the first pass; partner arms are not re-run (HRR decision D3). The delay is usually minutes. Blocks containing a re-run are flagged as unmatched and enter the matched/unmatched sensitivity analysis below. Clean harness failures are final.
- Use one fresh task container/workspace and independently identified trial per arm. Fix architecture, CPU/memory allocation, task limits, permissions, verifier, local proxy policy, network access, model route and reasoning effort within a campaign.
- A shared node/proxy can create CPU, memory, disk, API queueing and caching interference. Qualify concurrency empirically; record resource and queue telemetry, cap traffic, randomize launches, and balance waves. On host-network Docker (Isambard), HRR refuses concurrency above 1 unless the job declares `tasks.host_ports: none`. Declare it only for tasks the concurrency-H oracle run showed to be port-safe [11]. Avoid shared writable state. Use explicit cache accounting; never reuse a previous response as a new trial.
- Classify verifier pass/fail, harness-induced crash/configuration error, infrastructure disturbance, unmeasured usage, and incomplete slot independently. A valid harness failure counts as failure. External disturbances may be retried according to fixed rules; keep original records and retry reason. Retrying a single arm later breaks strict temporal matching; either rerun the whole block for the primary matched analysis or preserve and flag unmatched blocks with a separate sensitivity analysis. Publish planned/attempted/valid counts and exclusions. Never relabel harness bugs as infrastructure failures to improve a score.
- Block answer retrieval, reference solutions, hidden tests, unintended additional model routes and grader tampering. Scan available trajectories (e.g. atif-scan, as in Niklaus [2]); audit flagged passes and publish adjudication rules. Keep secrets out of traces and public bundles; respect dataset/provider terms. Treat unknown provenance/contamination as a limitation.

**HRR capability mapping (HRR v0.1.5):**

| Requirement | HRR support | Notes |
|---|---|---|
| Pin historical OpenCode commits | Yes | `hrr build-harness`, `harness-manifest.toml`, era handling for 1.0 / modern 1.x / 2.x |
| Common model proxy and ledger | Yes | One proxy per run; per-request tokens, status, `served_model` |
| Repeated trials | Yes | `repetitions`; here always 1 per job (one job per block) |
| Parallel execution | Partly | Only within a run (`concurrency`), one job per node (host lock), and on host-network Docker only for port-safe tasks |
| Slurm integration | Yes | `run-study.sbatch`, resubmit-to-resume |
| External failure detection | Yes | Validity rules, halt rules, 429 classification. Quota halt still to be verified (issue 2) |
| Oracle task verification | Yes | `hrr check-machine --with-do-nothing` |
| Token and latency telemetry | Yes | `trials.jsonl`, proxy requests, resource stats |
| Resumable experiments | Yes | `hrr run --resume` |
| Paired statistical comparisons | Partly | Within one evidence bundle only. Pairing across block bundles is study-side analysis code |
| Strict task-level execution blocks | Yes, by construction | One single-task job file per (task, repetition), with a seeded arm shuffle. No HRR extension |
| Fixed reasoning variant per job | No | Needs a job-level `variant:` key (issue 1) |

**HRR issues to raise:**

1. [#258](https://github.com/wd7512/harbor-research-runner/issues/258) Add an optional job-level `variant:` key, validated against the model card and recorded in `run-metadata.json`. The plumbing exists (`harness/agents.py`), but `run/loop.py` always passes the card's `default_variant`, which is null for DeepSeek V4.1 Flash.
2. [#259](https://github.com/wd7512/harbor-research-runner/issues/259) Verify that an OpenCode Go quota 429 (`quota_exhausted`) halts the run and leaves the affected trials invalid rather than scored. Add a regression test.
3. [#260](https://github.com/wd7512/harbor-research-runner/issues/260) Verify `build-harness` and config rendering, including variants, for the 1.0.x and 1.19.x eras on amd64.
4. [#261](https://github.com/wd7512/harbor-research-runner/issues/261) Verify that the oracle check can run at concurrency H to establish `host_ports: none` per task.

Study-side tooling (in this repository, added when first needed): block job-file generation with seeded arm permutation, a sequential Slurm driver over pending blocks, the ledger audit, and the cross-bundle analysis (paired block differences, within-task block bootstrap, task-cluster bootstrap).

## 9. Stages and acceptance gates

| Stage | Work | Exit criteria |
|---|---|---|
| 0 | Resolve and build the 4 initial releases; assemble the candidate task pool and run oracle/do-nothing and port-safety checks; run a short live qualification pilot with canary and ledger audit; one Isambard node, sequential | Every included release qualified or omission documented; per-trial tokens, spend, wall time and quota burn measured |
| 1 | Task calibration on oracle survivors; cost/concurrency calibration | 20 task IDs frozen; predicted budget fits; analysis plan registered |
| 2 | Initial longitudinal campaign | All planned blocks complete or explicitly marked incomplete; primary contrasts estimated |
| 3 | Additional releases/repeats | Independent data; versioned cohort, no silent overwrites |
| 4 | Investigate discontinuities | Candidate source diffs and controlled ablations; distinguish association from causal attribution |
| 5 | Publish and maintain | Reproducible static site, frozen manuscript dataset, immutable evidence releases |

Minimum decisive experiment: the 4 initial qualified releases (1.0.x, 1.19.x, 2.0.x, 2.4.x), 20 tasks × 5 repeats = 400 planned attempts in 100 blocks, if the calibrated budget permits. This is a pilot diagnostic trajectory, not the full historical claim. Proceed to the full release inventory after verifying the design actually exposes enough meaningful differences or useful precision in efficiency outcomes. The five-repeat core and full release scope are the main target; the MDE is not a replacement for it.

## 10. Public platform and extensibility

Separate experimental engine (HRR), study manifest/evidence and static website. Publish a versioned, append-only trial table indexed by campaign, harness family, build SHA, model route/revision, protocol ID, task content hash, block, repetition, attempt and verdict. Store timestamps, usage, configuration hashes and artifact checksums; use Git for manifests and compact summaries, release/object storage for large sanitized trajectories. A campaign records provider and time epoch; old and new models or suites must not be silently pooled.

Website views: (1) release history and intervals for frozen core, (2) task × release heatmap, (3) cost/latency/reliability, (4) model-filtered comparisons and coverage/missingness, (5) evidence and reproduction instructions, (6) community task and regression submissions. Version dataset cohorts and chart labels; retain frozen paper snapshot even when the live site expands. Require a common-support task intersection and contemporaneous anchor comparisons for trends. A new model is a new experimental series; evaluate old and current anchor releases at least, then fill the historical matrix as budget permits. A new release should be evaluated alongside a pinned reference build, not compared naively with a months-old baseline. Periodically rerun anchors to detect provider drift; never claim drift correction without sufficient bridging observations.

**Extensions, in order:**

1. Continue OpenCode releases; expand task panel and model routes (new DeepSeek revisions and other model families) with explicit cohort versions.
2. Add a model-agnostic comparator such as Pi or mini-swe-agent, then Codex and Claude Code. Validate their protocol adapters, licenses and headless settings; off-native model results estimate a harness–model–integration combination.
3. Evaluate native model/harness pairs in a separate product-comparison series; do not interpret native product differences as isolated harness effects.
4. Run targeted controlled studies of planning, tool-output compression, compaction, skills or regression mechanisms once the longitudinal results justify them. Use community submissions to propose hypotheses, not to retroactively alter the primary core.

## 11. Risks, decisions and unresolved details

- **Open decisions (v0.2):** the reasoning effort (`high` is provisional); exact release tags and commits (resolved in Stage 0); exact task IDs; whether several nodes can run blocks in parallel under the shared Go quota; the final budget. Decided: model route (OpenCode Go), target architecture (Isambard x86_64), and block design (§4.1). Proposed task allocations and five-repeat design are defaults, not validated feasibility results.
- **Task internet access (2026-12-03):** wave-1 agents copied fixes and answer keys from the web on internet-enabled tasks (`fix-ocaml-gc`, `count-dataset-tokens`). On Isambard (rootless Docker, host network only) HRR 0.1.8 supports `no-network` tasks: the task container has no network for its whole life, verifier included, and the agent reaches the model proxy through a relay over a Unix socket. Allowlists are not supported. Direction: tasks get their solution's packages and their test tools pre-installed in the image and declare `no-network`; any task changed this way has its discriminatory power re-assessed. Log-based detection is a backstop only, since it cannot rule out leaks it does not know about.
- **Future stratum (proposed):** one open-ended task class where full internet access is intended: a research or optimisation task scored deterministically on a continuous scale (for example, improvement over a baseline), so finding and using good information online is part of the skill measured. Chosen so no published best answer exists to copy. The dropped speed tasks (AlgoTune, GSO) are candidates: their score is already a continuous speedup. Measuring it reliably needs conditions the shared study nodes lack: a dedicated node or pinned CPUs, repeated timings, or a load-independent measure such as CPU time or instruction counts.
- **Speed-measuring tasks dropped (2026-12-03, owner's decision):** algotune-optimize-lti-sim, -matrix-sqrt and -ode-seirs, and gso-speedup-numpy-strings and -pandas-merge pass by a speedup measured during verification. On shared Isambard nodes their oracles passed or failed with the load from other users' jobs (machine checks 92829, 92852, 92903, 92904), so a trial's reward would carry noise unrelated to the harness. The panel is 45 tasks; wave 1 is 9 tasks (algotune-optimize-matrix-sqrt removed, not replaced).
- DeepSeek V4.1 Flash is a relevant reference model, not a universal proxy for LLM behavior. Previously observed zero-pass runs should be reconciled with proxy/adapter, grader and environment checks before paid trials.
- Provider revisions, runtime drift, incompatible older builds, task contamination and fixed-panel sampling all limit inference. Time-matched blocks reduce temporal confounding, but do not eliminate it across campaigns or guarantee identical provider behavior within each block.
- No exact task-level power calculation, measured token forecast, execution or source-code ablation has been completed. Prior estimates are illustrative. The proposal does not assert unique OpenCode superiority or that historical improvements are already established.

## References and source links

1. Niklaus, J. [Harness Leaderboard repository and method](https://huggingface.co/spaces/joelniklaus/harness-leaderboard/blob/main/README.md), accessed 30 Nov 2026.
2. Niklaus, J. [Live Harness Leaderboard and FAQ](https://joelniklaus-harness-leaderboard.hf.space/), accessed 30 Nov 2026.
3. Niklaus, J. [Changelog, especially v0.1.2, 9 Nov 2026](https://huggingface.co/spaces/joelniklaus/harness-leaderboard/blob/main/CHANGELOG.md); [harness settings](https://huggingface.co/spaces/joelniklaus/harness-leaderboard/blob/main/docs/harness-settings.md).
4. Niklaus, J. [Results export v0.1.12](https://huggingface.co/buckets/joelniklaus/harness-leaderboard/tree/results); [cells.csv](https://huggingface.co/buckets/joelniklaus/harness-leaderboard/tree/results/cells.csv); [experiment trail](https://huggingface.co/buckets/joelniklaus/harness-leaderboard/tree/experiments). Archive the exact release and checksums locally before analysis.
5. Senn, F. (2026). [Coding-agent harnesses compared: the same model, up to 26 points apart](https://senn-tech.com/en/blog/coding-agent-harnesses-compared). Secondary source for historical OpenCode metrics.
6. [Beyond the Model: Demystifying Harness Effects in Software Engineering Agents](https://arxiv.org/abs/2609.32459), 2026.
7. [When Agents Fail: Model or Harness—Who's to Blame?](https://arxiv.org/abs/2610.32483), 2026.
8. [The Scaffold Effect in Coding Agents: Harness Choice as a Hidden Variable in Coding-Agent Evaluation](https://arxiv.org/abs/2607.22585), 2026.
9. Hugging Face. [Introducing harness adapters](https://huggingface.co/blog/harness-adapters-at-scale), 2026.
10. [OpenCode source and releases](https://github.com/anomalyco/opencode/releases).
11. [Harbor Research Runner](https://github.com/wd7512/harbor-research-runner), [architecture](https://github.com/wd7512/harbor-research-runner/blob/main/docs/architecture.md), [Slurm guide](https://github.com/wd7512/harbor-research-runner/blob/main/docs/how-to/how-to-run-on-a-slurm-cluster.md), [study guide](https://github.com/wd7512/harbor-research-runner/blob/main/docs/how-to/how-to-run-a-study.md).
12. [Harbor-Mix source benchmark families](https://huggingface.co/datasets/harborframework/harbor-mix); [Harbor dataset loading](https://huggingface.co/docs/datasets/en/harbor_load).
13. [Terminal-Bench 2.1](https://huggingface.co/datasets/harborframework/terminal-bench-2.1).
14. [DeepSWE](https://huggingface.co/datasets/datacurve/deep-swe).
15. [Terminal-Bench Science](https://huggingface.co/datasets/harborframework/terminal-bench-science).
16. [AlgoTune Harbor adapter and parity experiment](https://huggingface.co/datasets/harborframework/parity-experiments/blob/0f0bb43972f32fdaf9e1a75871dc512115a555bc/adapters/algotune/README.md).
