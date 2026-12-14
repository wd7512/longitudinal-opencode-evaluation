"""Write one HRR job file per block of a study, with the arm order shuffled by a recorded seed.

Usage: python scripts/make_blocks.py inputs/studies/<study>/study.toml

A block is one repetition of every arm on one task: one job file, one `hrr run` (spec §4.1).
Reads the study file and inputs/releases.toml; writes the block files and order.txt next to the
study file. The same study file always writes the same bytes, so the outputs are checked by
running this again and diffing. Commit the study file and its outputs before any run uses them.

The study file (TOML):
    name, seed, repetitions, concurrency, model, optional variant
    optional arms (list of labels such as "oc-2.4.3"): only these releases; default every release
             in inputs/releases.toml without `extra = true`
    [tasks]  either url, commit, include (list), images, optional host_ports  (one source)
             or pins_repo, pins_commit, include (list): each task's source is read from
             tasks/<name>.toml in the task repository at pins_commit, through a local clone at
             $LOE_TASKS_REPO (default ../longitudinal-opencode-tasks).
             optional [tasks.pin_commits]: task name = commit, to read that task at another
             commit of the task repository instead of pins_commit
    [limits] optional, copied into every job file

With one task, blocks are block-NN.yaml (repetition NN). With several, blocks are
block-RR-II-<task>.yaml: repetition RR first, so every task's first repetition runs before any
second one, and within a repetition the task order is shuffled by the seed (II is the position).

Pins written by import_tasks.py (they have `vendored`) also choose, per task:
    source       vendored: the task repository at pins_commit; otherwise the pinned source, with
                 tasks.git.path when the task sits in a folder (needs HRR with tasks.git.path)
    machine check  the file in inputs/machine-check/ whose task source matches and which includes
                 the task (oracle 1.0, do-nothing 0.0); refused if there is none. A study file may
                 set machine_check = "<file name>" to use only that file (for a study on another
                 partition, whose host profile only its own check matches).
    concurrency  the study's when the check found no listening port (and host_ports: none);
                 otherwise 1. The check's concurrency must be at least this.
"""

from __future__ import annotations

import json
import os
import random
import subprocess
import sys
import tomllib
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parent.parent
CHECKS = REPO / "inputs" / "machine-check"


def _arms(study: dict) -> list[tuple[str, str]]:
    releases = tomllib.loads((REPO / "inputs" / "releases.toml").read_text())["release"]
    arms = [(f"oc-{r['tag'].removeprefix('v')}", r["commit"]) for r in releases]
    if "arms" not in study:
        extra = {r["commit"] for r in releases if "extra" in r and r["extra"]}
        return [(name, commit) for name, commit in arms if commit not in extra]
    unknown = set(study["arms"]) - {name for name, _ in arms}
    if unknown:
        raise SystemExit(f"arms not in inputs/releases.toml: {sorted(unknown)}")
    return [(name, commit) for name, commit in arms if name in study["arms"]]


def _pin_commit(tasks: dict, name: str) -> str:
    overrides = tasks["pin_commits"] if "pin_commits" in tasks else {}
    return overrides[name] if name in overrides else tasks["pins_commit"]


def _pin(tasks: dict, name: str) -> dict:
    clone = Path(os.environ.get("LOE_TASKS_REPO", REPO.parent / "longitudinal-opencode-tasks"))
    text = subprocess.run(
        ["git", "-C", str(clone), "show", f"{_pin_commit(tasks, name)}:tasks/{name}.toml"],
        check=True, capture_output=True, text=True,
    ).stdout
    return tomllib.loads(text)


def _check_for(source: dict, name: str, concurrency: int, only: str | None) -> tuple[str, dict]:
    """The machine-check file for this source that includes the task at enough concurrency."""
    found = []
    for path in [CHECKS / only] if only else sorted(CHECKS.glob("*.json")):
        check = json.loads(path.read_text())
        if check["task_source"] != {"git": source} or name not in check["included"]:
            continue
        row = next(t for t in check["tasks"] if t["name"] == name)
        needed = concurrency if row.get("listen_ports") == [] else 1
        if check["concurrency"] >= needed:
            found.append((path, row, needed))
    if not found:
        raise SystemExit(f"{name}: no machine check in {CHECKS} includes it for {source}")
    path, row, needed = found[0]
    return path.name, {
        "concurrency": needed, "host_ports": row.get("listen_ports") == [],
    }


def _task_plan(study: dict, name: str) -> dict:
    """Source, include name, machine check and concurrency for one task."""
    tasks = study["tasks"]
    if "pins_repo" not in tasks:
        plan = {
            "source": {"url": tasks["url"], "commit": tasks["commit"]},
            "include": name, "images": tasks["images"],
            "machine_check": "../../machine-check.json", "concurrency": study["concurrency"],
            "host_ports": tasks.get("host_ports"), "provenance": "",
        }
        return plan
    pin = _pin(tasks, name)
    provenance = f"# Tasks pinned in {tasks['pins_repo']} at {_pin_commit(tasks, name)}.\n"
    if "vendored" not in pin:  # pins written before import_tasks.py: one shared source
        return {
            "source": {"url": pin["source"]["url"], "commit": pin["source"]["commit"]},
            "include": name, "images": pin["image"]["mode"],
            "machine_check": "../../machine-check.json", "concurrency": study["concurrency"],
            "host_ports": tasks.get("host_ports"), "provenance": provenance,
        }
    if pin["vendored"]:
        url = tasks["pins_repo"].removesuffix(".git") + ".git"
        source = {"url": url, "commit": _pin_commit(tasks, name)}
    else:
        source = {"url": pin["source"]["url"], "commit": pin["source"]["commit"]}
        folder = str(PurePosixPath(pin["source"]["path"]).parent)
        if folder != ".":
            source["path"] = folder
    check_name, fit = _check_for(source, name, study["concurrency"], study.get("machine_check"))
    return {
        "source": source, "include": name, "images": pin["image"]["mode"],
        "machine_check": f"../../machine-check/{check_name}", "concurrency": fit["concurrency"],
        "host_ports": "none" if fit["concurrency"] > 1 and fit["host_ports"] else None,
        "provenance": provenance,
    }


def _block(
    study: dict, label: str, plan: dict, arms: list[tuple[str, str]], heading: str
) -> str:
    limits = study.get("limits", {})
    limit_text = "{" + ", ".join(f"{k}: {v}" for k, v in limits.items()) + "}"
    arm_lines = "".join(
        f"  - {{label: {name}, harness: opencode, commit: {commit}}}\n" for name, commit in arms
    )
    source = plan["source"]
    return (
        f"# Block {heading} of study {study['name']}: one repetition of every arm on one task.\n"
        f"# Written by scripts/make_blocks.py from study.toml (seed {study['seed']}); do not edit.\n"
        f"{plan['provenance']}"
        f"name: {study['name']}-block-{label}\n"
        f"model: {study['model']}\n"
        + (f"variant: {study['variant']}\n" if "variant" in study else "")
        + "task_order: as_listed\n"
        "repetitions: 1\n"
        f"concurrency: {plan['concurrency']}\n"
        "tasks:\n"
        "  git:\n"
        f"    url: {source['url']}\n"
        f"    commit: {source['commit']}\n"
        + (f"    path: {source['path']}\n" if "path" in source else "")
        + f"  include: [{plan['include']}]\n"
        "  exclude: []\n"
        f"  images: {plan['images']}\n"
        + (f"  host_ports: {plan['host_ports']}\n" if plan["host_ports"] else "")
        + f"machine_check: {plan['machine_check']}\n"
        "arms:\n"
        f"{arm_lines}"
        "proxy: {host: 0.0.0.0, port: 8766, container_host: 10.0.2.2}\n"
        f"limits: {limit_text}\n"
    )


def main(study_path: Path) -> int:
    study = tomllib.loads(study_path.read_text())
    rng = random.Random(study["seed"])
    arms = _arms(study)
    names = list(study["tasks"]["include"])
    plans = {name: _task_plan(study, name) for name in names}
    single = len(names) == 1
    order_lines = [f"# seed {study['seed']}: arm order per block (random.Random(seed).shuffle)"]
    if not single:
        order_lines[0] = f"# seed {study['seed']}: task order per repetition, then arm order per block"
    for rep in range(1, study["repetitions"] + 1):
        task_order = list(names)
        if not single:
            rng.shuffle(task_order)
        for position, name in enumerate(task_order, start=1):
            shuffled = list(arms)
            rng.shuffle(shuffled)
            label = f"{rep:02d}" if single else f"{rep:02d}-{position:02d}-{name}"
            (study_path.parent / f"block-{label}.yaml").write_text(
                _block(study, label, plans[name], shuffled, str(rep) if single else label)
            )
            order_lines.append(f"block-{label} " + " ".join(arm for arm, _ in shuffled))
    (study_path.parent / "order.txt").write_text("\n".join(order_lines) + "\n")
    print("\n".join(order_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
