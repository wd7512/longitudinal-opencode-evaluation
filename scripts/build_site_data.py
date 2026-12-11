"""Write site/data.json (Python 3.11+, stdlib).

- releases and every valid scored trial (with its peak memory) and say-hello probe peak memory in evidence/wave-*/ and evidence/oc-*/ (single-release studies run
  later with the same model, variant, tasks and HRR; the site matches them to the waves by task and
  repetition);
- monitor: per UTC day and release, medians of the model requests of every committed run of the
  site's model (any evidence/<study>/ whose study.toml names it), to watch the hosted model for drift.
"""

import gzip
import json
import statistics
import sys
import tomllib
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site" / "data.json"
    releases = tomllib.loads((ROOT / "inputs/releases.toml").read_text())["release"]
    versions = {r["tag"].removeprefix("v") for r in releases}
    trials, probes, settings = [], [], set()
    for wave in sorted(p for p in (ROOT / "evidence").iterdir() if p.is_dir() and p.name.startswith(("wave-", "oc-"))):
        study = tomllib.loads((ROOT / "inputs/studies" / wave.name / "study.toml").read_text())
        settings.add((study["model"], study["variant"]))
        for path in sorted(wave.glob("block-*/*/trials.jsonl")):
            block = path.parent.parent.name
            for t in map(json.loads, path.read_text().splitlines()):
                if t["location"] == "canary-job" and t["valid"] and t["peak_memory_mb"] is not None:
                    probes.append({"task": t_task(block), "rep": int(block.split("-")[1]), "version": t["arm"].removeprefix("oc-"),
                                   "memory": round(t["peak_memory_mb"])})
                if t["location"] != "harbor-job" or not t["valid"]:
                    continue
                labels = t["labels"] or []
                trials.append({
                    "wave": wave.name, "block": path.parent.parent.name, "rep": int(path.parent.parent.name.split("-")[1]), "task": t["task"],
                    "version": t["arm"].removeprefix("oc-"), "pass": int(t["reward"] == 1.0),
                    "no_request": "no_requests" in labels, "timed_out": "timed_out" in labels,
                    "minutes": round((t["agent_wall_s"] or 0) / 60, 2), "cost": t["cost_usd_estimate"] or 0,
                    "memory": None if t["peak_memory_mb"] is None else round(t["peak_memory_mb"]),
                })
    unknown = {t["version"] for t in trials} - versions
    if unknown or len(settings) != 1:
        raise SystemExit(f"versions not in inputs/releases.toml: {sorted(unknown)}; model/variant per wave: {sorted(settings)}")
    model, variant = settings.pop()
    tested = {t["version"] for t in trials}
    releases = sorted(({"version": r["tag"].removeprefix("v"), "date": r["date"]} for r in releases if r["tag"].removeprefix("v") in tested),
                      key=lambda r: tuple(map(int, r["version"].split("."))))
    monitor = build_monitor(model)
    out.write_text(json.dumps({"model": model, "variant": variant, "releases": releases, "trials": trials, "probes": probes, "monitor": monitor}) + "\n")
    print(f"wrote {out}: {len(trials)} trials, {sum(r['n'] for r in monitor['days'])} monitored requests")


def t_task(block):
    """The task of a block folder name block-RR-NN-<task>."""
    return block.split("-", 3)[3]


def build_monitor(model):
    """Daily medians per release and kind (task or the say-hello probe), and one summary per run."""
    days, runs = defaultdict(list), []
    for study_dir in sorted(p for p in (ROOT / "evidence").iterdir() if p.is_dir()):
        study_file = ROOT / "inputs/studies" / study_dir.name / "study.toml"
        if not study_file.exists() or tomllib.loads(study_file.read_text())["model"] != model:
            continue
        served, rows = Counter(), []
        for bundle in sorted(study_dir.glob("block-*/*/")):
            arms = {t["trial"]: t["arm"].removeprefix("oc-") for t in map(json.loads, (bundle / "trials.jsonl").read_text().splitlines())}
            with gzip.open(bundle / "proxy-requests.jsonl.gz", "rt") as f:
                for r in map(json.loads, f):
                    if r["type"] != "request_start" or r["trial"] not in arms:
                        continue
                    served[r["served_model"] or "none"] += 1
                    rows.append(r)
                    day = datetime.fromtimestamp(r["t"], UTC).date().isoformat()
                    kind = "probe" if r["trial"].startswith("say-hello") else "task"
                    days[(day, arms[r["trial"]], kind)].append(r)
        if rows:
            stamps = [datetime.fromtimestamp(r["t"], UTC).date().isoformat() for r in rows]
            runs.append({"run": study_dir.name, "first": min(stamps), "last": max(stamps), "n": len(rows),
                         "errors": sum(r["upstream_status"] != "ok" for r in rows), "served": dict(served), **medians(rows)})
    return {"days": [{"day": d, "version": v, "kind": k, "n": len(rs), "errors": sum(r["upstream_status"] != "ok" for r in rs), **medians(rs)}
                     for (d, v, k), rs in sorted(days.items())], "runs": runs}


def medians(rows):
    """Medians over successful requests: time to first token (s), output speed (tokens/s), tokens out."""
    ok = [r for r in rows if r["upstream_status"] == "ok" and r["completion_tokens"] is not None]
    ttft = [r["first_chunk_s"] for r in ok if r["first_chunk_s"] is not None]
    speed = [r["completion_tokens"] / (r["duration_s"] - r["first_chunk_s"]) for r in ok
             if r["first_chunk_s"] is not None and r["duration_s"] - r["first_chunk_s"] >= 1]
    med = lambda xs, nd: round(statistics.median(xs), nd) if xs else None
    return {"ttft": med(ttft, 2), "speed": med(speed, 1), "tokens": med([r["completion_tokens"] for r in ok], 0)}


if __name__ == "__main__":
    main()
