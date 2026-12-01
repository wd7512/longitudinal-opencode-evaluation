#!/usr/bin/env python3
"""Fetch and verify the two pinned sources.

  .cache/leaderboard/          Harness Leaderboard v0.1.12 export
  .cache/harbor-index-1.4/     Harbor-Index 1.4 checkout

Raw task data is deliberately gitignored. The repository keeps only derived
CSVs, the source lock, and the scripts that rebuild them.
"""

import hashlib
import json
import os
import subprocess
import sys
import urllib.request

LB_BASE = "https://huggingface.co/buckets/harness-hub/harness-leaderboard/resolve/results"
LB_FILES = ["cells.csv", "index.json", "README.md", "trials.csv.gz"]
LB_DIR = ".cache/leaderboard"
HI_TAG = "harbor-index-1.4"
HI_DIR = ".cache/harbor-index-1.4"
LOCK = "analysis/task-screening/sources.lock.json"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    with urllib.request.urlopen(url, timeout=180) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    os.replace(tmp, dest)


def main():
    os.makedirs(LB_DIR, exist_ok=True)
    for name in LB_FILES:
        dest = os.path.join(LB_DIR, name)
        if not os.path.exists(dest):
            print("download", name)
            download(f"{LB_BASE}/{name}", dest)
        else:
            print("present ", name)

    # Verify the three files the release manifest hashes.
    idx = json.load(open(os.path.join(LB_DIR, "index.json")))
    manifest = idx["files"]
    checks = {}
    for name in ["cells.csv", "trials.csv.gz", "README.md"]:
        meta = manifest.get(f"results/{name}")
        if not meta:
            print("WARNING: no manifest hash for", name)
            continue
        got = sha256(os.path.join(LB_DIR, name))
        ok = got == meta["sha256"]
        checks[name] = {"sha256": got, "expected": meta["sha256"], "ok": ok}
        print(f"{'OK ' if ok else 'BAD'} {name} {got[:12]}")
        if not ok:
            sys.exit(f"hash mismatch for {name}")

    # Harbor-Index checkout.
    if not os.path.isdir(os.path.join(HI_DIR, ".git")):
        os.makedirs(os.path.dirname(HI_DIR), exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", "--branch", HI_TAG,
                        "https://github.com/harbor-framework/harbor-index.git", HI_DIR],
                       check=True)
    commit = subprocess.run(["git", "-C", HI_DIR, "rev-parse", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    ntasks = len([d for d in os.listdir(os.path.join(HI_DIR, "tasks"))
                  if os.path.isdir(os.path.join(HI_DIR, "tasks", d))])
    print(f"Harbor-Index {HI_TAG} @ {commit[:12]} ({ntasks} tasks)")

    lock = {
        "harness_leaderboard": {
            "release": idx.get("release"),
            "bucket": "https://huggingface.co/buckets/harness-hub/harness-leaderboard",
            "url_base": LB_BASE,
            "files": {n: {"sha256": sha256(os.path.join(LB_DIR, n))} for n in LB_FILES},
            "verified": checks,
        },
        "harbor_index": {
            "repo": "https://github.com/harbor-framework/harbor-index",
            "tag": HI_TAG,
            "commit": commit,
            "tasks": ntasks,
        },
    }
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    json.dump(lock, open(LOCK, "w"), indent=2)
    print("wrote", LOCK)


if __name__ == "__main__":
    main()
