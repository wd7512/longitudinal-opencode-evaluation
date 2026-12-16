"""Classify every failed deepseek-1214-oc-2.4.3 trial: no answer or wrong answer, and how it ended.

Usage, on Isambard (the test outputs are in the run folders on scratch, which are not committed):
    python3 classify_failures.py > failure-classes.csv
or from the Mac:
    ssh b36cb.macs3.isambard 'python3 -' < analysis/deepseek-1214-oc-2.4.3/scripts/classify_failures.py \
        > analysis/deepseek-1214-oc-2.4.3/failure-classes.csv

Reads $SCRATCHDIR/loe/evidence/deepseek-1214-oc-2.4.3/ (kept runs) and
$SCRATCHDIR/loe/runs/deepseek-1214-oc-2.4.3/runs/<run-id>/ (each failed trial's verifier
output). Writes one CSV row per failed trial; no agent text is copied. The rules match
analysis/ember-2.4.3/scripts/classify_failures.py.
"""

import csv
import glob
import json
import os
import re
import sys

L = os.path.expandvars("$SCRATCHDIR/loe")
STUDY = "deepseek-1214-oc-2.4.3"
MODEL = "deepseek-v4.1-flash-high"

REQUIRED = {
    "count-dataset-tokens": ("/app/answer.txt not written", r"No such file or directory: '/app/answer.txt'"),
    "dna-insert": ("/app/primers.fasta not written", r"primers.fasta does not exist"),
    "large-scale-text-editing": ("macro file not written", r"test_apply_macros_exists"),
    "build-pov-ray": ("povray not installed", r"No such file or directory: '/usr/local/bin/povray'"),
    "kv-store-grpc": ("server not running", r"StatusCode.UNAVAILABLE"),
    "nginx-request-logging": ("server not running", r"ConnectionError|Connection refused"),
    "hf-model-inference": ("server not running", r"ConnectionError|Connection refused"),
    "pypi-server": ("server not running", r"ConnectionError|Connection refused"),
    "dacode-predict-essay-scores": ("submission.csv not written", r"No such file or directory: '/app/output/submission.csv'"),
    "qcircuitbench-design-ternary-simon-circuit-n3": ("solution.py not written", r"Missing solution\.py"),
    "codepde-solve-navier-stokes-1d": ("solver.py not written", r"solver\.py (missing|not found|is empty)"),
    "bix-cpg-density-jackdaw": ("no answer submitted", r"No answer|answer file (missing|not found)"),
}


def verifier_text(trial_dir):
    parts = []
    ctrf = trial_dir + "verifier/ctrf.json"
    passed = total = None
    if os.path.exists(ctrf):
        tests = json.load(open(ctrf))["results"]["tests"]
        passed, total = sum(t["status"] == "passed" for t in tests), len(tests)
        parts += [f"{t.get('name')} {t.get('message') or ''} {t.get('trace') or ''}" for t in tests if t["status"] in ("failed", "error")]
        return " ".join(parts), passed, total
    for name in ("results.json", "test-stdout.txt"):
        path = trial_dir + "verifier/" + name
        if os.path.exists(path):
            parts.append(open(path, errors="replace").read())
    return " ".join(parts), passed, total


def ended(labels):
    for label, name in (("timed_out", "time limit"), ("exit_nonzero", "crashed"), ("oom_killed", "memory kill")):
        if label in labels:
            return name
    return "agent ended its turn"


def main():
    tasks = {
        json.loads(line)["task"]
        for f in glob.glob(f"{L}/evidence/{STUDY}/block-*/*/trials.jsonl")
        for line in open(f)
    } - {"say-hello"}
    out = csv.writer(sys.stdout)
    out.writerow(["model", "block", "task", "trial", "answer", "reason", "ended", "tests_passed", "tests_total", "agent_min"])
    for bundle in sorted(glob.glob(f"{L}/evidence/{STUDY}/block-*/*/")):
        run_id = os.path.basename(bundle.rstrip("/"))
        block = f"{STUDY}/{bundle.rstrip('/').split('/')[-2]}"
        for t in map(json.loads, open(bundle + "trials.jsonl")):
            if (t["location"] != "harbor-job" or not t["valid"] or t["arm"] != "oc-2.4.3"
                    or t["task"] not in tasks or t["reward"] == 1.0):
                continue
            trial_dir = f"{L}/runs/{STUDY}/runs/{run_id}/harbor-job/{t['trial']}/"
            text, passed, total = verifier_text(trial_dir)
            reason, pattern = REQUIRED.get(t["task"], ("", None))
            missing = bool(pattern and re.search(pattern, text))
            out.writerow([
                MODEL, block, t["task"], t["trial"],
                "no answer" if missing else "wrong answer",
                reason if missing else "",
                ended(t["labels"] or []),
                "" if passed is None else passed,
                "" if total is None else total,
                round((t["agent_wall_s"] or 0) / 60, 1),
            ])


if __name__ == "__main__":
    main()
