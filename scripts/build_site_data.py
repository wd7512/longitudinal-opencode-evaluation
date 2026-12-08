"""Build the site's data file from the committed evidence bundles.

Usage: python3 scripts/build_site_data.py [site/data.json]
Reads inputs/releases.toml and every evidence/wave-*/ bundle; writes one JSON file the page renders.
Standard library only (Python 3.11+).
"""

import collections
import gzip
import itertools
import json
import math
import statistics
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_wave(wave_dir):
    trials, rate_limited = [], 0
    for bundle in sorted(wave_dir.glob("block-*/*/")):
        block = f"{wave_dir.name}/{bundle.parent.name}"
        for line in (bundle / "trials.jsonl").read_text().splitlines():
            trial = json.loads(line)
            if trial["location"] == "harbor-job" and trial["valid"]:
                trials.append(dict(trial, block=block, wave=wave_dir.name))
        with gzip.open(bundle / "proxy-requests.jsonl.gz", "rt") as handle:
            for line in handle:
                row = json.loads(line)
                rate_limited += row.get("type") == "request_start" and row.get("upstream_status") == "rate_limited"
    return trials, rate_limited


def wilson(passes, n, z=1.96):
    p = passes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def mcnemar_exact(only_a, only_b):
    n = only_a + only_b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(only_a, only_b) + 1)) / 2**n
    return min(1.0, 2 * tail)


def holm(p_values):
    order = sorted(range(len(p_values)), key=lambda i: p_values[i])
    adjusted, running = [0.0] * len(p_values), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p_values) - rank) * p_values[i]))
        adjusted[i] = running
    return adjusted


def no_request(trial):
    return "no_requests" in (trial["labels"] or [])


def passed(trial):
    return int(trial["reward"] == 1.0)


def rate(passes, n):
    low, high = wilson(passes, n)
    return {"pass": passes, "n": n, "rate": passes / n, "low": low, "high": high}


def version_summary(rows):
    reached = [t for t in rows if not no_request(t)]
    passes = sum(map(passed, rows))
    return {
        "all": rate(passes, len(rows)),
        "reached": rate(passes, len(reached)),
        "no_request": len(rows) - len(reached),
        "timed_out": sum("timed_out" in (t["labels"] or []) for t in rows),
        "median_agent_min": statistics.median(t["agent_wall_s"] or 0 for t in rows) / 60,
        "requests": sum(t["requests"] or 0 for t in rows),
        "prompt_tokens": sum(t["prompt_tokens"] or 0 for t in rows),
        "completion_tokens": sum(t["completion_tokens"] or 0 for t in rows),
        "cost_usd_estimate": sum(t["cost_usd_estimate"] or 0 for t in rows),
    }


def comparisons(blocks, versions):
    rows = []
    for a, b in itertools.combinations(versions, 2):
        row = {"a": a, "b": b}
        for key, kept in (("all", blocks), ("reached", [r for r in blocks if not no_request(r[a]) and not no_request(r[b])])):
            only_a = sum(passed(r[a]) > passed(r[b]) for r in kept)
            only_b = sum(passed(r[a]) < passed(r[b]) for r in kept)
            per_task = collections.Counter()
            for r in kept:
                per_task[r[a]["task"]] += passed(r[a]) - passed(r[b])
            row[key] = {
                "blocks": len(kept),
                "only_a": only_a,
                "only_b": only_b,
                "p": mcnemar_exact(only_a, only_b),
                "tasks_a": sum(v > 0 for v in per_task.values()),
                "tasks_b": sum(v < 0 for v in per_task.values()),
            }
        rows.append(row)
    for key in ("all", "reached"):
        for row, adjusted in zip(rows, holm([r[key]["p"] for r in rows])):
            row[key]["holm"] = adjusted
    return rows


def view(trials, versions):
    by_block = collections.defaultdict(dict)
    for t in trials:
        by_block[t["block"]][t["version"]] = t
    blocks = [b for b in by_block.values() if len(b) == len(versions)]
    tasks = []
    for task in sorted({t["task"] for t in trials}):
        cells = {}
        for version in versions:
            rows = [t for t in trials if t["task"] == task and t["version"] == version]
            cells[version] = {"pass": sum(map(passed, rows)), "n": len(rows), "no_request": sum(map(no_request, rows))}
        tasks.append({"task": task, "wave": next(t["wave"] for t in trials if t["task"] == task), "cells": cells})
    return {
        "blocks": len(blocks),
        "tasks": len(tasks),
        "trials": len(trials),
        "versions": {v: version_summary([t for t in trials if t["version"] == v]) for v in versions},
        "comparisons": comparisons(blocks, versions),
        "per_task": tasks,
    }


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site" / "data.json"
    releases = tomllib.loads((ROOT / "inputs" / "releases.toml").read_text())["release"]
    releases = sorted(
        ({"version": r["tag"].removeprefix("v"), "tag": r["tag"], "commit": r["commit"], "date": r["date"], "npm": r["npm"],
          "line": r["tag"].removeprefix("v").split(".")[0] + ".x"} for r in releases),
        key=lambda r: r["date"],
    )
    versions = [r["version"] for r in releases]
    waves, everything, rate_limited, settings = {}, [], 0, set()
    for wave_dir in sorted((ROOT / "evidence").glob("wave-*")):
        study = tomllib.loads((ROOT / "inputs" / "studies" / wave_dir.name / "study.toml").read_text())
        settings.add((study["model"], study["variant"]))
        trials, limited = load_wave(wave_dir)
        for t in trials:
            t["version"] = t["arm"].removeprefix("oc-")
        unknown = {t["version"] for t in trials} - set(versions)
        if unknown:
            raise SystemExit(f"{wave_dir.name}: versions not in inputs/releases.toml: {sorted(unknown)}")
        waves[wave_dir.name] = view(trials, versions)
        everything += trials
        rate_limited += limited
    if len(settings) != 1:
        raise SystemExit(f"waves differ in model or variant: {sorted(settings)}")
    model, variant = settings.pop()
    data = {
        "model": model,
        "variant": variant,
        "releases": releases,
        "rate_limited_requests": rate_limited,
        "views": {"all": view(everything, versions), **waves},
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1) + "\n")
    print(f"wrote {out}: {len(waves)} waves, {len(everything)} trials")


if __name__ == "__main__":
    main()
