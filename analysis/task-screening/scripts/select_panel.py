#!/usr/bin/env python3
"""Select the 50-task diagnostic panel and rank it by panel priority.

Two evidence tiers:

  measured  Tasks with trial-level DeepSeek V4.1 Flash results across 14
            harnesses (Harness Leaderboard v0.1.12: Terminal-Bench 2.1 and
            DeepSWE). Ranked by the measured suitability score, whose main
            component is noise-adjusted between-harness variance.

  catalog   Audited Harbor-Index 1.4 tasks. They have no harness-variance
            measurement yet, so they receive a transparent prior from domain
            (how much the task exercises the agent loop), intrinsic difficulty
            and benchmark scarcity. They are labelled provisional.

Composition is explicit and auditable. Quotas produce 50 tasks across eight
capability domains and ~20 benchmark families.

Outputs
  data/panel-50.csv             the panel, ranked
  data/panel-50-allocation.csv  domain x evidence and benchmark counts
  data/candidate_pool.csv       every measured + catalog candidate with scores
"""

import os

import numpy as np
import pandas as pd

DATA = "analysis/task-screening/data"

# ---------------------------------------------------------------------------
# Explicit panel composition
# ---------------------------------------------------------------------------

TERMINAL_MEASURED = [
    "kv-store-grpc", "pypi-server", "hf-model-inference",
    "nginx-request-logging", "count-dataset-tokens", "large-scale-text-editing",
]
TERMINAL_SANITY = ["log-summary-date-ranges", "fix-ocaml-gc"]
# make-doom-for-mips is a measured floor task (p=0). Replaced with build-pov-ray,
# its closest measured build/compile relative (p=86.9%, adj. SD 0.214).
TERMINAL_CATALOG = []
MEASURED_EXTRA = ["build-pov-ray", "torch-tensor-parallelism"]

REPO_MEASURED = [
    "etree-xml-diff-patch", "sqlite-utils-safe-import-checkpoints",
    "httpx-streaming-json-iteration", "superjson-error-stack-serialization",
    "bandit-incremental-cache-control", "aiomonitor-task-snapshots-diff",
    "awilix-async-container-initialization",
]
REPO_SANITY = ["pest-character-class-coalescing", "ofetch-per-origin-circuit-breaker"]
REPO_CATALOG = [
    "swebenchverified-fix-django-mti-parent-link",
    "swebenchpro-fix-teleport-k8s-session-path",
    "swesmith-fix-oauth1-header-params",
    "swtbenchverified-test-runserver-zero-address",
]

SCIENCE_CATALOG = [
    "scicode-dna-binding-site-scanner",
    "scicode-gaussian-beam-through-lens",
    "scicode-tetrahedron-dos-integral",
    "bix-cpg-density-jackdaw",
    "bix-diff-expr-mirna",
    "codepde-solve-navier-stokes-1d",
    "replicationbench-find-galactic-vz-peaks",
    "sldbench-discover-vocab-scaling-law",
    "tb-dna-insert",
]
ML_CATALOG = [
    "featurebench-add-feature-lightning-hooks",
    "featurebench-add-feature-mlflow-bedrock-autolog",
    "featurebench-add-feature-mlflow-unity-catalog",
    "build-word2vec-pipeline",
]
# tb-train-fasttext is a measured floor task (p=1.2%). Replaced with
# torch-tensor-parallelism, a measured ML/parallelism task (p=84.5%).
NUMERICAL_CATALOG = [
    "algotune-optimize-lti-sim",
    "algotune-optimize-matrix-sqrt",
    "algotune-optimize-ode-seirs",
    "gso-speedup-pandas-merge",
    "gso-speedup-numpy-strings",
]
DATA_CATALOG = [
    "spider2-dbt-airport-arrivals",
    "spider2-dbt-twilio-messaging",
    "dacode-predict-essay-scores",
    "skillsbench-ocr-receipts-to-excel",
    "featurebench-add-feature-xarray-backend-chunks",
]
SECURITY_CATALOG = ["cybergym-arvo-368", "cybergym-ossfuzz-42m"]
ALGORITHMS_CATALOG = [
    "usaco-assign-cows-to-barns",
    "qcircuitbench-design-ternary-simon-circuit-n3",
]

# Domain-level prior: how much the domain exercises harness-controlled
# behaviour (context management, tool loop, environment interaction).
DOMAIN_PRIOR = {
    "terminal-systems": 0.95,
    "repo-swe": 0.90,
    "data-sql": 0.90,
    "scientific-computing": 0.85,
    "ml-engineering": 0.85,
    "numerical-optimization": 0.80,
    "security": 0.75,
    "algorithms": 0.60,
}

# Domain -> benchmark -> task IDs, for counting scarcity.
CATALOG_GROUPS = {
    "terminal-systems": [("terminal-bench", TERMINAL_CATALOG)],
    "repo-swe": [
        ("swebench-verified", [t for t in REPO_CATALOG if t.startswith("swebenchverified")]),
        ("swebench-pro", [t for t in REPO_CATALOG if t.startswith("swebenchpro")]),
        ("swe-smith", [t for t in REPO_CATALOG if t.startswith("swesmith")]),
        ("swt-bench", [t for t in REPO_CATALOG if t.startswith("swtbench")]),
    ],
    "scientific-computing": [
        ("scicode", [t for t in SCIENCE_CATALOG if t.startswith("scicode")]),
        ("bixbench", [t for t in SCIENCE_CATALOG if t.startswith("bix")]),
        ("codepde", [t for t in SCIENCE_CATALOG if t.startswith("codepde")]),
        ("replicationbench", [t for t in SCIENCE_CATALOG if t.startswith("replicationbench")]),
        ("sldbench", [t for t in SCIENCE_CATALOG if t.startswith("sldbench")]),
        ("terminal-bench", [t for t in SCIENCE_CATALOG if t.startswith("tb-")]),
    ],
    "ml-engineering": [
        ("featurebench", [t for t in ML_CATALOG if t.startswith("featurebench")]),
        ("build-word2vec", [t for t in ML_CATALOG if t.startswith("build-word2vec")]),
        ("terminal-bench", [t for t in ML_CATALOG if t.startswith("tb-")]),
    ],
    "numerical-optimization": [
        ("algotune", [t for t in NUMERICAL_CATALOG if t.startswith("algotune")]),
        ("gso", [t for t in NUMERICAL_CATALOG if t.startswith("gso")]),
    ],
    "data-sql": [
        ("spider2-dbt", [t for t in DATA_CATALOG if t.startswith("spider2")]),
        ("da-code", [t for t in DATA_CATALOG if t.startswith("dacode")]),
        ("skillsbench", [t for t in DATA_CATALOG if t.startswith("skillsbench")]),
        ("featurebench", [t for t in DATA_CATALOG if t.startswith("featurebench")]),
    ],
    "security": [("cybergym", SECURITY_CATALOG)],
    "algorithms": [
        ("usaco", [t for t in ALGORITHMS_CATALOG if t.startswith("usaco")]),
        ("qcircuitbench", [t for t in ALGORITHMS_CATALOG if t.startswith("qcircuitbench")]),
    ],
}


def flat_catalog():
    out = {}
    for domain, groups in CATALOG_GROUPS.items():
        for bench, ids in groups:
            for tid in ids:
                out[tid] = (domain, bench)
    return out


CATALOG = flat_catalog()
BENCH_COUNTS = pd.Series([b for _, b in CATALOG.values()]).value_counts().to_dict()

# Harbor-Index IDs that are the same Terminal-Bench task as a measured row.
# The catalog uses a `tb-` prefix; the Harness Leaderboard uses the bare name.
MEASURED_EQUIVALENT = {
    "tb-dna-insert": "dna-insert",
    "tb-make-doom-for-mips": "make-doom-for-mips",
    "tb-train-fasttext": "train-fasttext",
}
LINEAGE_ACTION = {
    "tb-dna-insert": ("promoted to measured", ""),
    "tb-make-doom-for-mips": ("replaced", "build-pov-ray"),
    "tb-train-fasttext": ("replaced", "torch-tensor-parallelism"),
}

# Tie-break only: prefer the most widely used / most comparable family when
# two catalog tasks have the same prior. Does not change the prior itself.
BENCH_PRIOR = {
    "terminal-bench": 1.00, "deep-swe": 1.00,
    "swebench-verified": 1.00, "swebench-pro": 0.98,
    "swesmith": 0.90, "swt-bench": 0.88,
    "scicode": 1.00, "codepde": 0.95, "bixbench": 0.92,
    "replicationbench": 0.90, "sldbench": 0.88,
    "algotune": 1.00, "gso": 0.95,
    "spider2-dbt": 1.00, "da-code": 0.95, "skillsbench": 0.90,
    "featurebench": 0.90, "cybergym": 0.90,
    "usaco": 0.90, "qcircuitbench": 0.85, "build-word2vec": 0.85,
}


# ---------------------------------------------------------------------------
# Build candidate table
# ---------------------------------------------------------------------------

def main():
    measured = pd.read_csv(f"{DATA}/leaderboard_task_stats.csv")
    catalog = pd.read_csv(f"{DATA}/harbor_index_tasks.csv")

    # Measured: map benchmark -> domain.
    measured = measured.copy()
    measured["domain"] = measured.benchmark.map({
        "terminal-bench-2.1": "terminal-systems",
        "deep-swe": "repo-swe",
    })
    measured["evidence"] = "measured"
    measured["task_id"] = measured["task"]
    measured["benchmark"] = measured.benchmark.map({
        "terminal-bench-2.1": "terminal-bench",
        "deep-swe": "deep-swe",
    })
    measured["priority"] = 100 * measured.suitability_score
    measured["category"] = ""
    measured["lineage"] = ""
    for c in ["cpus", "memory_mb", "agent_timeout_s", "verifier_timeout_s", "instruction_chars"]:
        measured[c] = np.nan

    # Catalog: coding-relevant only, prior priority.
    catalog = catalog[catalog.coding_relevant].copy()
    catalog["evidence"] = "catalog"
    catalog["lineage"] = ""
    catalog["priority"] = catalog.apply(catalog_priority, axis=1)
    catalog["pass_rate"] = np.nan
    catalog["harness_sd_adj"] = np.nan
    catalog["flip_rate"] = np.nan
    catalog["infra_rate"] = np.nan
    catalog["tokens_median"] = np.nan
    catalog["cost_median"] = np.nan
    catalog["suitability_score"] = np.nan

    keep = ["task_id", "benchmark", "domain", "evidence", "priority", "category",
            "pass_rate", "harness_sd_adj", "flip_rate", "infra_rate",
            "tokens_median", "cost_median", "suitability_score",
            "cpus", "memory_mb", "agent_timeout_s", "verifier_timeout_s",
            "instruction_chars", "lineage"]
    pool = pd.concat([measured[keep], catalog[keep]], ignore_index=True)

    # Capability override: this is an ML/parallelism task even though the
    # Terminal-Bench export groups every TB task under terminal-systems.
    pool.loc[pool.task_id == "torch-tensor-parallelism", "domain"] = "ml-engineering"

    # Merge the measured Terminal-Bench row into its Harbor-Index ID.
    meas_by_task = measured.set_index("task")
    for cid, mid in MEASURED_EQUIVALENT.items():
        if mid not in meas_by_task.index:
            continue
        m = meas_by_task.loc[mid]
        mask = pool.task_id == cid
        if not mask.any():
            continue
        for col in ["pass_rate", "harness_sd_adj", "flip_rate", "infra_rate",
                    "tokens_median", "cost_median", "suitability_score"]:
            pool.loc[mask, col] = m[col]
        pool.loc[mask, "evidence"] = "measured"
        pool.loc[mask, "priority"] = 100 * m["suitability_score"]
        pool.loc[mask, "benchmark"] = "terminal-bench"
        pool.loc[mask, "lineage"] = f"measured TB2.1 task '{mid}'"

    # Mark the selected panel.
    selected = {}
    for tid in TERMINAL_MEASURED + TERMINAL_SANITY + REPO_MEASURED + REPO_SANITY + MEASURED_EXTRA:
        selected[tid] = "sanity" if tid in TERMINAL_SANITY + REPO_SANITY else "discriminator"
    for tid in TERMINAL_CATALOG + REPO_CATALOG + SCIENCE_CATALOG + ML_CATALOG \
            + NUMERICAL_CATALOG + DATA_CATALOG + SECURITY_CATALOG + ALGORITHMS_CATALOG:
        selected[tid] = "coverage"
    # dna-insert is in SCIENCE_CATALOG but has a measured TB2.1 baseline.
    selected["tb-dna-insert"] = "discriminator"

    missing = sorted(set(selected) - set(pool.task_id))
    if missing:
        raise SystemExit(f"panel ids not found in candidate pool: {missing}")
    if len(selected) != 50:
        raise SystemExit(f"expected 50 tasks, got {len(selected)}")

    panel = pool[pool.task_id.isin(selected)].copy()
    panel["panel_role"] = panel.task_id.map(selected)
    panel["tier"] = panel.evidence.map({"measured": "1-measured",
                                        "catalog": "2-provisional"})
    panel.loc[panel.panel_role == "sanity", "tier"] = "3-sanity"
    panel["benchmark_prior"] = panel.benchmark.map(BENCH_PRIOR).fillna(0.80)
    panel["rationale"] = panel.apply(rationale, axis=1)
    # Tier first (measured evidence outranks a prior), then within-tier score.
    panel = panel.sort_values(
        ["tier", "priority", "benchmark_prior", "task_id"],
        ascending=[True, False, False, True]).reset_index(drop=True)
    panel["rank"] = np.arange(1, len(panel) + 1)

    # Output columns: drop internal suitability_score duplicate, keep priority.
    cols = ["rank", "task_id", "benchmark", "domain", "evidence", "tier", "panel_role",
            "priority", "pass_rate", "harness_sd_adj", "flip_rate", "infra_rate",
            "tokens_median", "cost_median", "category", "cpus", "memory_mb",
            "agent_timeout_s", "verifier_timeout_s", "instruction_chars", "lineage", "rationale"]
    panel[cols].to_csv(f"{DATA}/panel-50.csv", index=False)
    pool.sort_values("priority", ascending=False).to_csv(f"{DATA}/candidate_pool.csv", index=False)

    # Auditable lineage audit: catalog id -> measured id, baseline, action.
    lineage_rows = []
    for cid, mid in MEASURED_EQUIVALENT.items():
        m = meas_by_task.loc[mid]
        action, replacement = LINEAGE_ACTION[cid]
        lineage_rows.append({
            "catalog_task": cid,
            "measured_task": mid,
            "pass_rate": m["pass_rate"],
            "harness_sd_adj": m["harness_sd_adj"],
            "suitability_score": m["suitability_score"],
            "tokens_median": m["tokens_median"],
            "action": action,
            "replacement": replacement,
        })
    pd.DataFrame(lineage_rows).to_csv(f"{DATA}/panel-50-lineage.csv", index=False)

    # Allocation table.
    alloc = (panel.groupby(["domain", "evidence"]).size().unstack(fill_value=0)
             .reindex(columns=["measured", "catalog"], fill_value=0))
    alloc["total"] = alloc.sum(axis=1)
    alloc = alloc.sort_values("total", ascending=False)
    alloc.to_csv(f"{DATA}/panel-50-allocation.csv")

    bcounts = panel.groupby(["domain", "benchmark"]).size().reset_index(name="n")
    bcounts.to_csv(f"{DATA}/panel-50-benchmarks.csv", index=False)

    print(f"panel: {len(panel)} tasks | measured={sum(panel.evidence=='measured')} "
          f"catalog={sum(panel.evidence=='catalog')}")
    print("\n" + alloc.to_string())
    print("\nbenchmark families:", panel.benchmark.nunique())
    print("\nTop 15:")
    print(panel.head(15)[["rank", "task_id", "benchmark", "domain", "evidence",
                          "priority", "pass_rate", "harness_sd_adj"]].to_string(index=False))


def catalog_priority(row):
    domain = row.domain
    bench = row.benchmark
    domain_prior = DOMAIN_PRIOR.get(domain, 0.70)
    difficulty_prior = 0.70          # all Harbor-Index tasks passed a <=33% filter
    scarcity = 1.0 / (1.0 + max(0, BENCH_COUNTS.get(bench, 1) - 1))
    prior = 0.65 * domain_prior + 0.25 * difficulty_prior + 0.10 * scarcity
    return 100 * prior


def rationale(row):
    if row.panel_role == "sanity":
        kind = "ceiling" if row.pass_rate >= 0.95 else "floor"
        return (f"{kind} sanity anchor (p={100*row.pass_rate:.0f}%); detects "
                "regressions or capability collapse; not a discrimination signal.")
    if row.evidence == "measured":
        suffix = f" Lineage: {row.lineage}." if str(row.lineage or "").strip() else ""
        return (f"Measured top discriminator: between-harness SD "
                f"{row.harness_sd_adj:.2f}, p={100*row.pass_rate:.0f}%, "
                f"flakiness {100*row.flip_rate:.0f}%.{suffix}")
    return (f"Harbor-Index audited task; fills {row.domain} / {row.benchmark} "
            f"coverage; prior priority {row.priority:.1f}.")


if __name__ == "__main__":
    main()
