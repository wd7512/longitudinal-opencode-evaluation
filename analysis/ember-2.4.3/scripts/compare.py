"""Compare Muse Ember 1.1 with DeepSeek V4.1 Flash (high) on OpenCode 2.4.3, from committed evidence.

Usage: python3 analysis/ember-2.4.3/scripts/compare.py
Muse Ember: evidence/ember-2.4.3 (100 blocks, 2026-12-09 to 12-11). DeepSeek: the oc-2.4.3 trials of
evidence/wave-1 and evidence/wave-2 on the same 20 tasks (2026-12-04 to 12-08). The two runs are on
different dates and blocks, so trials are not paired: intervals come from a bootstrap that
resamples whole tasks (all five repetitions of a task together, for both models), and the task-level
test counts tasks where one model passed more often. Standard library only.
"""

import collections
import gzip
import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load(study, arm):
    trials, requests = [], []
    for bundle in sorted((ROOT / "evidence" / study).glob("block-*/*/")):
        rows = [json.loads(line) for line in (bundle / "trials.jsonl").read_text().splitlines()]
        keep = {t["trial"] for t in rows if t["arm"] == arm}
        trials += [dict(t, study=study) for t in rows if t["trial"] in keep]
        with gzip.open(bundle / "proxy-requests.jsonl.gz", "rt") as handle:
            requests += [r for r in map(json.loads, handle) if r["type"] == "request_start" and r["trial"] in keep]
    return trials, requests


def wilson(k, n, z=1.96):
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def sign_test(wins, losses):
    n = wins + losses
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n)


def passed(t):
    return int(t["reward"] == 1.0)


SELF_KILLED = {"ember-2.4.3/block-01-06-kv-store-grpc", "ember-2.4.3/block-03-05-kv-store-grpc"}


def interval(per_task, seed=20261211, draws=10000):
    rng = random.Random(seed)
    keys = list(per_task)
    rate = lambda rows, i: sum(sum(r[i]) for r in rows) / sum(len(r[i]) for r in rows)
    diffs = sorted(rate(d, 0) - rate(d, 1) for d in ([per_task[rng.choice(keys)] for _ in keys] for _ in range(draws)))
    point = rate(per_task.values(), 0) - rate(per_task.values(), 1)
    wins = sum(sum(a) / len(a) > sum(b) / len(b) for a, b in per_task.values())
    losses = sum(sum(a) / len(a) < sum(b) / len(b) for a, b in per_task.values())
    return point, diffs[int(0.025 * draws) - 1], diffs[int(0.975 * draws) - 1], sum(d > 0 for d in diffs) / draws, wins, losses


def main():
    ember, ember_requests = load("ember-2.4.3", "oc-2.4.3")
    trial_ids = collections.defaultdict(set)
    for bundle in (ROOT / "evidence").glob("ember-2.4.3/block-*/*/"):
        for line in (bundle / "trials.jsonl").read_text().splitlines():
            trial_ids[f"ember-2.4.3/{bundle.parent.name}"].add(json.loads(line)["trial"])
    tasks = {t["task"] for t in ember if t["location"] == "harbor-job"}
    deepseek, deepseek_requests = [], []
    for wave in ("wave-1", "wave-2"):
        t, r = load(wave, "oc-2.4.3")
        deepseek += t
        deepseek_requests += r
    models = {"Muse Ember 1.1": ember, "DeepSeek V4.1 Flash high": deepseek}
    scored = {m: [t for t in rows if t["location"] == "harbor-job" and t["valid"] and t["task"] in tasks] for m, rows in models.items()}
    for m, rows in scored.items():
        assert len(rows) == 100 and len({t["task"] for t in rows}) == 20, (m, len(rows))

    print("| Model | Pass | Rate (Wilson 95%) | Timed out | Median agent min | Requests | Prompt tok | Cached share | Completion tok |")
    print("|---|---|---|---|---|---|---|---|---|")
    for m, rows in scored.items():
        k = sum(map(passed, rows))
        lo, hi = wilson(k, len(rows))
        prompt = sum(t["prompt_tokens"] or 0 for t in rows)
        cached = sum(t["cached_read_tokens"] or 0 for t in rows)
        print(f"| {m} | {k}/{len(rows)} | {k / len(rows):.0%} ({lo:.0%}–{hi:.0%}) | {sum('timed_out' in (t['labels'] or []) for t in rows)} | "
              f"{statistics.median(t['agent_wall_s'] or 0 for t in rows) / 60:.1f} | {sum(t['requests'] or 0 for t in rows):,} | {prompt:,} | "
              f"{cached / prompt:.0%} | {sum(t['completion_tokens'] or 0 for t in rows):,} |")

    names = list(scored)
    per_task = {task: [[passed(t) for t in scored[m] if t["task"] == task] for m in names] for task in sorted(tasks)}
    print("\n| Task | Muse Ember | DeepSeek | Difference | Median agent min (Ember / DeepSeek) |")
    print("|---|---|---|---|---|")
    for task, (a, b) in sorted(per_task.items(), key=lambda kv: sum(kv[1][0]) - sum(kv[1][1])):
        walls = [statistics.median(t["agent_wall_s"] or 0 for t in scored[m] if t["task"] == task) / 60 for m in names]
        print(f"| {task} | {sum(a)}/{len(a)} | {sum(b)}/{len(b)} | {sum(a) - sum(b):+d} | {walls[0]:.0f} / {walls[1]:.0f} |")

    for label, drop in (("All 100 trials", set()), ("Without the 2 self-killed kv-store trials (#299)", SELF_KILLED)):
        dropped = set().union(*(trial_ids[b] for b in drop))
        kept = {task: [[passed(t) for t in scored[m] if t["task"] == task and t["trial"] not in dropped] for m in names] for task in sorted(tasks)}
        point, lo, hi, ahead, wins, losses = interval(kept)
        n = sum(len(a) for a, _ in kept.values())
        print(f"\n{label} (Ember n = {n}): difference in pass rate (Ember minus DeepSeek) {point:+.0%}; whole-task bootstrap 95% interval "
              f"{lo:+.0%} to {hi:+.0%} (10,000 resamples of the 20 tasks); resamples with Ember ahead {ahead:.1%}. "
              f"Tasks where Ember's rate was higher: {wins}; lower: {losses}; tied: {20 - wins - losses}; two-sided sign test p = {sign_test(wins, losses):.3f}.")

    for m, reqs in (("Muse Ember", ember_requests), ("DeepSeek (waves, 2.4.3 arm)", deepseek_requests)):
        status = collections.Counter(r["upstream_status"] for r in reqs)
        served = collections.Counter(r["served_model"] for r in reqs)
        print(f"\n{m} requests: {sum(status.values()):,}; upstream status {dict(status)}; model reported {dict(served)}.")


if __name__ == "__main__":
    main()
