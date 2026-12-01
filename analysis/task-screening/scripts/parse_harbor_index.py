#!/usr/bin/env python3
"""Parse the pinned Harbor-Index task catalog into a flat metadata table.

Input : .cache/harbor-index-1.4/tasks/<task-id>/task.toml + instruction.md
Output: analysis/task-screening/data/harbor_index_tasks.csv

Only metadata is retained: no task content, images, tests or solutions are
copied into the repository. `coding_relevant` applies the study's stricter
definition: tasks must involve code, files, execution or computational
experiments, not merely question answering.
"""

import os
import sys

import pandas as pd
import tomli

ROOT = os.environ.get("HARBOR_INDEX_ROOT", ".cache/harbor-index-1.4")
OUT = "analysis/task-screening/data/harbor_index_tasks.csv"

# Explicit family map: do not naive-split on "-" (ids like build-word2vec-pipeline).
FAMILY = {
    "algotune": "algotune",
    "arcagi2": "arc-agi-2",
    "bix": "bixbench",
    "build-word2vec-pipeline": "build-word2vec",
    "codepde": "codepde",
    "cybergym": "cybergym",
    "dacode": "da-code",
    "featurebench": "featurebench",
    "gaia": "gaia",
    "gaia2": "gaia2",
    "gpqadiamond": "gpqa-diamond",
    "gso": "gso",
    "hle": "hle",
    "labbench": "lab-bench",
    "omnimath": "omnimath",
    "qcircuitbench": "qcircuitbench",
    "replicationbench": "replicationbench",
    "scicode": "scicode",
    "skillsbench": "skillsbench",
    "sldbench": "sldbench",
    "spider2": "spider2-dbt",
    "swebenchpro": "swebench-pro",
    "swebenchverified": "swebench-verified",
    "swesmith": "swe-smith",
    "swtbenchverified": "swt-bench",
    "tb": "terminal-bench",
    "usaco": "usaco",
    "widesearch": "widesearch",
}

# Question-answering / reasoning suites excluded by the coding-agent definition.
NON_CODING = {"arc-agi-2", "gaia", "gaia2", "gpqa-diamond", "hle",
              "lab-bench", "omnimath", "widesearch"}


def family_of(task_id: str) -> str:
    for prefix in sorted(FAMILY, key=len, reverse=True):
        if task_id == prefix or task_id.startswith(prefix + "-"):
            return FAMILY[prefix]
    return task_id.split("-")[0]


def domain_of(task_id: str, family: str, category: str) -> str:
    if family == "terminal-bench":
        if task_id == "tb-dna-insert":
            return "scientific-computing"
        if task_id == "tb-train-fasttext":
            return "ml-engineering"
        return "terminal-systems"
    if family in {"swebench-verified", "swebench-pro", "swe-smith", "swt-bench"}:
        return "repo-swe"
    if family == "featurebench":
        if category == "machine-learning":
            return "ml-engineering"
        if category == "data-engineering":
            return "data-sql"
        return "repo-swe"
    if family in {"scicode", "codepde", "bixbench", "replicationbench", "sldbench"}:
        return "scientific-computing"
    if family in {"algotune", "gso"}:
        return "numerical-optimization"
    if family in {"spider2-dbt", "da-code", "skillsbench"}:
        return "data-sql"
    if family == "cybergym":
        return "security"
    if family in {"usaco", "qcircuitbench"}:
        return "algorithms"
    if family == "build-word2vec":
        return "ml-engineering"
    return "other"


def main():
    if not os.path.isdir(ROOT):
        sys.exit(f"Harbor-Index checkout not found at {ROOT}. Run fetch_sources.py first.")
    # Canonical task digests from the pinned dataset manifest.
    digests = {}
    ds_path = os.path.join(ROOT, "dataset.toml")
    if os.path.exists(ds_path):
        with open(ds_path, "rb") as f:
            ds = tomli.load(f)
        digests = {t["name"].split("/")[-1]: t.get("digest", "") for t in ds.get("tasks", [])}

    rows = []
    tdir = os.path.join(ROOT, "tasks")
    for tid in sorted(os.listdir(tdir)):
        d = os.path.join(tdir, tid)
        if not os.path.isdir(d):
            continue
        meta = {}
        tp = os.path.join(d, "task.toml")
        if os.path.exists(tp):
            with open(tp, "rb") as f:
                meta = tomli.load(f)
        task = meta.get("task", {})
        md = meta.get("metadata", {})
        env = meta.get("environment", {})
        ver = meta.get("verifier", {})
        agent = meta.get("agent", {})
        instr = os.path.join(d, "instruction.md")
        ilen = len(open(instr).read()) if os.path.exists(instr) else 0
        fam = family_of(tid)
        cat = md.get("category", "")
        rows.append(dict(
            task_id=tid,
            benchmark=fam,
            category=cat,
            domain=domain_of(tid, fam, cat),
            coding_relevant=fam not in NON_CODING,
            keywords=";".join(task.get("keywords", [])),
            instruction_chars=ilen,
            cpus=env.get("cpus"),
            memory_mb=env.get("memory_mb"),
            agent_timeout_s=agent.get("timeout_sec"),
            verifier_timeout_s=ver.get("timeout_sec"),
            digest=digests.get(tid, ""),
        ))
    df = pd.DataFrame(rows)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(df)} tasks, {df.coding_relevant.sum()} coding-relevant")
    print(df.groupby(["domain", "coding_relevant"]).size().to_string())


if __name__ == "__main__":
    main()
