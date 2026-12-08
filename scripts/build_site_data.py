"""Write site/data.json: releases and every valid scored trial in evidence/wave-*/ (Python 3.11+, stdlib)."""

import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "site" / "data.json"
    releases = tomllib.loads((ROOT / "inputs/releases.toml").read_text())["release"]
    versions = {r["tag"].removeprefix("v") for r in releases}
    trials, settings = [], set()
    for wave in sorted((ROOT / "evidence").glob("wave-*")):
        study = tomllib.loads((ROOT / "inputs/studies" / wave.name / "study.toml").read_text())
        settings.add((study["model"], study["variant"]))
        for path in sorted(wave.glob("block-*/*/trials.jsonl")):
            for t in map(json.loads, path.read_text().splitlines()):
                if t["location"] != "harbor-job" or not t["valid"]:
                    continue
                labels = t["labels"] or []
                trials.append({
                    "wave": wave.name, "block": path.parent.parent.name, "task": t["task"],
                    "version": t["arm"].removeprefix("oc-"), "pass": int(t["reward"] == 1.0),
                    "no_request": "no_requests" in labels, "timed_out": "timed_out" in labels,
                    "minutes": round((t["agent_wall_s"] or 0) / 60, 2), "cost": t["cost_usd_estimate"] or 0,
                })
    unknown = {t["version"] for t in trials} - versions
    if unknown or len(settings) != 1:
        raise SystemExit(f"versions not in inputs/releases.toml: {sorted(unknown)}; model/variant per wave: {sorted(settings)}")
    model, variant = settings.pop()
    releases = sorted(({"version": r["tag"].removeprefix("v"), "date": r["date"]} for r in releases), key=lambda r: tuple(map(int, r["version"].split("."))))
    out.write_text(json.dumps({"model": model, "variant": variant, "releases": releases, "trials": trials}) + "\n")
    print(f"wrote {out}: {len(trials)} trials")


if __name__ == "__main__":
    main()
