"""Classify every failed 2.4.3 trial of Muse Ember and DeepSeek on the 20 tasks: no answer or wrong answer, and how it ended.

Usage, on Isambard (the test outputs are in the run folders on scratch, which are not committed):
    python3 classify_failures.py > failure-classes.csv
Reads $SCRATCHDIR/loe/evidence/<study>/ (kept runs) and $SCRATCHDIR/loe/runs/<study>/runs/<run-id>/
(each failed trial's verifier output). Writes one CSV row per failed trial; no agent text is copied.

answer: "no answer" when the task's required output was absent when the tests ran (a file not written,
a program not installed, a server not listening); otherwise "wrong answer" (output present, tests
failed). The rule per task is in REQUIRED, matched against the failing tests' messages when the
task writes a structured test report (ctrf.json), otherwise against its scoring output.
ended: from HRR's trial labels: "time limit" (timed_out), "crashed" (exit_nonzero), "memory kill"
(oom_killed), otherwise "agent ended its turn" (the agent stopped by itself).
"""

import csv
import glob
import json
import os
import re
import sys

L = os.path.expandvars("$SCRATCHDIR/loe")
STUDIES = {"muse-ember-1.1-free": ["ember-2.4.3"], "deepseek-v4.1-flash-high": ["wave-1", "wave-2"]}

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
    tasks = {json.loads(line)["task"] for f in glob.glob(f"{L}/evidence/ember-2.4.3/block-*/*/trials.jsonl") for line in open(f)} - {"say-hello"}
    out = csv.writer(sys.stdout)
    out.writerow(["model", "block", "task", "trial", "answer", "reason", "ended", "tests_passed", "tests_total", "agent_min"])
    for model, studies in STUDIES.items():
        for study in studies:
            for bundle in sorted(glob.glob(f"{L}/evidence/{study}/block-*/*/")):
                run_id = os.path.basename(bundle.rstrip("/"))
                for t in map(json.loads, open(bundle + "trials.jsonl")):
                    if t["location"] != "harbor-job" or not t["valid"] or t["arm"] != "oc-2.4.3" or t["task"] not in tasks or t["reward"] == 1.0:
                        continue
                    text, passed, total = verifier_text(f"{L}/runs/{study}/runs/{run_id}/harbor-job/{t['trial']}/")
                    reason, pattern = REQUIRED.get(t["task"], ("", None))
                    missing = bool(pattern and re.search(pattern, text))
                    out.writerow([model, f"{study}/{bundle.split('/')[-3]}", t["task"], t["trial"],
                                  "no answer" if missing else "wrong answer", reason if missing else "",
                                  ended(t["labels"] or []), "" if passed is None else passed, "" if total is None else total,
                                  round((t["agent_wall_s"] or 0) / 60, 1)])


if __name__ == "__main__":
    main()
