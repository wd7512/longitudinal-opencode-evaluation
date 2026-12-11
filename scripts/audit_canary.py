"""Audit one canary run folder: the wiring checks the study needs before it trusts a version.

Usage: python audit_canary.py RUN_DIR EVIDENCE_RUN_DIR [EFFORT]
Prints one line per trial and a final `audit=pass` or `audit=fail`. Exit code 0 only on pass.

Pass needs, for every trial in trials.jsonl: at least one request (a trial whose harness never
reached the model fails, whatever its reward); every request sent `reasoning_effort` EFFORT (default "high"; "none": the key
absent, for a model run at its provider defaults); every response has a
finish reason and a usage block. Across the run: at least one response with tool calls, and every
say-hello canary trial scored 1.0. The pilot-task trial's reward is reported, not judged: this
checks wiring, not ability.
"""

from __future__ import annotations

import glob
import gzip
import json
import re
import sys
from collections import Counter
from pathlib import Path


def _load(value):
    if isinstance(value, str):
        try:
            return json.loads(value)
        except ValueError:
            return value
    return value


def main(run_dir: Path, evidence_dir: Path, expected_effort: str | None = "high") -> int:
    ok = True
    rewards = {}
    for line in (evidence_dir / "trials.jsonl").read_text().splitlines():
        row = json.loads(line)
        rewards[row["trial"]] = (row["location"], row["arm"], row["reward"], row.get("oom_source"))
    tool_responses = 0
    bodies = {
        Path(path).name.removesuffix(".jsonl.gz"): path
        for path in glob.glob(str(run_dir / "request-bodies" / "*.jsonl.gz"))
    }
    for trial in sorted(set(bodies) | set(rewards)):
        effort, finish, usage, requests = Counter(), Counter(), 0, 0
        lines = []
        if trial in bodies:
            with gzip.open(bodies[trial], "rt") as handle:
                lines = handle.read().splitlines()
        for line in lines:
            record = json.loads(line)
            request = _load(record["request"])
            response = record.get("response") or ""
            if not isinstance(response, str):
                response = json.dumps(response)
            requests += 1
            effort[request.get("reasoning_effort") if isinstance(request, dict) else None] += 1
            reasons = [r for r in re.findall(r'"finish_reason":"?([a-z_]+)', response) if r != "null"]
            finish[reasons[-1] if reasons else "missing"] += 1
            usage += '"usage":{' in response
            tool_responses += '"tool_calls"' in response
        location, arm, reward, oom = rewards.get(trial, ("?", "?", None, None))
        trial_ok = requests > 0 and set(effort) == {expected_effort} and "missing" not in finish and usage == requests
        if location == "canary-job" and reward != 1.0:
            trial_ok = False
        ok &= trial_ok
        print(
            f"{'ok' if trial_ok else 'FAIL'} {location} {arm} {trial} requests={requests} "
            f"effort={dict(effort)} finish={dict(finish)} usage={usage}/{requests} "
            f"reward={reward} oom={oom}"
        )
    if tool_responses == 0:
        print("FAIL no response carried tool calls")
        ok = False
    print(f"audit={'pass' if ok else 'fail'}")
    return 0 if ok else 1


if __name__ == "__main__":
    expected = sys.argv[3] if len(sys.argv) > 3 else "high"
    raise SystemExit(main(Path(sys.argv[1]), Path(sys.argv[2]), None if expected == "none" else expected))
