"""Write one HRR job file per block of a study, with the arm order shuffled by a recorded seed.

Usage: python scripts/make_blocks.py inputs/studies/<study>/study.toml

A block is one repetition of every arm on one task: one job file, one `hrr run` (spec §4.1).
Reads the study file and inputs/releases.toml; writes block-NN.yaml and order.txt next to the
study file. The same study file always writes the same bytes, so the outputs are checked by
running this again and diffing. Commit the study file and its outputs before any run uses them.

The study file (TOML):
    name, seed, repetitions, concurrency, model, variant
    [tasks]  either url, commit, include (list), images
             or pins_repo, pins_commit, include (list): each task's source and image mode are
             read from tasks/<name>.toml in the task repository at pins_commit, through a local
             clone at $LOE_TASKS_REPO (default ../longitudinal-opencode-tasks); all pins must
             share one source url and commit
             optional host_ports
    [limits] optional, copied into every job file
"""

from __future__ import annotations

import os
import random
import subprocess
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _arms() -> list[tuple[str, str]]:
    releases = tomllib.loads((REPO / "inputs" / "releases.toml").read_text())["release"]
    return [(f"oc-{r['tag'].removeprefix('v')}", r["commit"]) for r in releases]


def _resolve_pins(tasks: dict) -> tuple[dict, str]:
    """Fill url, commit and images from the task repo's pins; return them and a provenance line."""
    if "pins_repo" not in tasks:
        return tasks, ""
    clone = Path(os.environ.get("LOE_TASKS_REPO", REPO.parent / "longitudinal-opencode-tasks"))
    sources = set()
    for name in tasks["include"]:
        text = subprocess.run(
            ["git", "-C", str(clone), "show", f"{tasks['pins_commit']}:tasks/{name}.toml"],
            check=True, capture_output=True, text=True,
        ).stdout
        pin = tomllib.loads(text)
        sources.add((pin["source"]["url"], pin["source"]["commit"], pin["image"]["mode"]))
    if len(sources) != 1:
        raise SystemExit(f"pinned tasks do not share one source: {sorted(sources)}")
    url, commit, images = sources.pop()
    resolved = {**tasks, "url": url, "commit": commit, "images": images}
    return resolved, f"# Tasks pinned in {tasks['pins_repo']} at {tasks['pins_commit']}.\n"


def _yaml_list(items: list[str]) -> str:
    return "[" + ", ".join(items) + "]"


def _block(study: dict, number: int, arms: list[tuple[str, str]]) -> str:
    tasks, provenance = _resolve_pins(study["tasks"])
    limits = study.get("limits", {})
    limit_text = "{" + ", ".join(f"{k}: {v}" for k, v in limits.items()) + "}"
    arm_lines = "".join(
        f"  - {{label: {label}, harness: opencode, commit: {commit}}}\n" for label, commit in arms
    )
    return (
        f"# Block {number} of study {study['name']}: one repetition of every arm on one task.\n"
        f"# Written by scripts/make_blocks.py from study.toml (seed {study['seed']}); do not edit.\n"
        f"{provenance}"
        f"name: {study['name']}-block-{number:02d}\n"
        f"model: {study['model']}\n"
        f"variant: {study['variant']}\n"
        "task_order: as_listed\n"
        "repetitions: 1\n"
        f"concurrency: {study['concurrency']}\n"
        "tasks:\n"
        "  git:\n"
        f"    url: {tasks['url']}\n"
        f"    commit: {tasks['commit']}\n"
        f"  include: {_yaml_list(tasks['include'])}\n"
        "  exclude: []\n"
        f"  images: {tasks['images']}\n"
        + (f"  host_ports: {tasks['host_ports']}\n" if "host_ports" in tasks else "")
        + "machine_check: ../../machine-check.json\n"
        "arms:\n"
        f"{arm_lines}"
        "proxy: {host: 0.0.0.0, port: 8766, container_host: 10.0.2.2}\n"
        f"limits: {limit_text}\n"
    )


def main(study_path: Path) -> int:
    study = tomllib.loads(study_path.read_text())
    rng = random.Random(study["seed"])
    arms = _arms()
    order_lines = [f"# seed {study['seed']}: arm order per block (random.Random(seed).shuffle)"]
    for number in range(1, study["repetitions"] + 1):
        shuffled = list(arms)
        rng.shuffle(shuffled)
        (study_path.parent / f"block-{number:02d}.yaml").write_text(_block(study, number, shuffled))
        order_lines.append(f"block-{number:02d} " + " ".join(label for label, _ in shuffled))
    (study_path.parent / "order.txt").write_text("\n".join(order_lines) + "\n")
    print("\n".join(order_lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
