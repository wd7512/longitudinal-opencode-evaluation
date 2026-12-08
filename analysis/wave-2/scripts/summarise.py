"""Summarise wave 2 from its committed evidence bundles, alone and pooled with wave 1.

Usage: python3 analysis/wave-2/scripts/summarise.py [evidence/wave-2 [evidence/wave-1]]
Prints the Markdown tables used in analysis/wave-2/results.md. Standard library only.
Trials labelled no_requests (the agent never reached the model) are reported as their own
outcome, and every rate and comparison is shown with and without them.
"""

import collections
import gzip
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path


def load(root):
    trials, requests, events = [], [], []
    for bundle in sorted(root.glob("block-*/*/")):
        block = f"{root.name}/{bundle.parent.name}"
        for line in (bundle / "trials.jsonl").read_text().splitlines():
            trials.append(dict(json.loads(line), block=block))
        with gzip.open(bundle / "proxy-requests.jsonl.gz", "rt") as handle:
            requests += [dict(json.loads(line), block=block) for line in handle]
        for line in (bundle / "run-events.jsonl").read_text().splitlines():
            events.append(dict(json.loads(line), block=block))
    return trials, requests, events


def mcnemar_exact(only_a, only_b):
    n = only_a + only_b
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(min(only_a, only_b) + 1)) / 2**n
    return min(1.0, 2 * tail)


def wilson(passes, n, z=1.96):
    p = passes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def power(blocks, discordance, gap, sims=4000, seed=1):
    rng = random.Random(seed)
    discordance = max(discordance, gap)
    hits = 0
    for _ in range(sims):
        only_a = only_b = 0
        for _ in range(blocks):
            u = rng.random()
            if u < discordance / 2 + gap / 2:
                only_a += 1
            elif u < discordance:
                only_b += 1
        hits += mcnemar_exact(only_a, only_b) < 0.05
    return hits / sims


def no_request(trial):
    return "no_requests" in (trial["labels"] or [])


def passed(trial):
    return int(trial["reward"] == 1.0)


def matrix(valid, arms):
    blocks = collections.defaultdict(dict)
    for t in valid:
        blocks[t["block"]][t["arm"]] = t
    return [b for b in blocks.values() if len(b) == len(arms)]


def version_table(valid, arms):
    print("| Version | Pass | Rate (Wilson 95%) | No-request trials | Pass excl. no-request | Rate excl. (Wilson 95%) | Timed out | Median agent min | Requests | Prompt tok | Completion tok | Cost est. $ |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for arm in arms:
        rows = [t for t in valid if t["arm"] == arm]
        reached = [t for t in rows if not no_request(t)]
        passes = sum(map(passed, rows))
        low, high = wilson(passes, len(rows))
        low2, high2 = wilson(passes, len(reached))
        timed = sum("timed_out" in (t["labels"] or []) for t in rows)
        wall = statistics.median(t["agent_wall_s"] or 0 for t in rows) / 60
        print(f"| {arm[3:]} | {passes}/{len(rows)} | {passes / len(rows):.0%} ({low:.0%}–{high:.0%}) | {len(rows) - len(reached)} | "
              f"{passes}/{len(reached)} | {passes / len(reached):.0%} ({low2:.0%}–{high2:.0%}) | {timed} | {wall:.1f} | "
              f"{sum(t['requests'] or 0 for t in rows):,} | {sum(t['prompt_tokens'] or 0 for t in rows):,} | "
              f"{sum(t['completion_tokens'] or 0 for t in rows):,} | {sum(t['cost_usd_estimate'] or 0 for t in rows):.2f} |")


def task_table(valid, arms):
    print("| Task | " + " | ".join(a[3:] for a in arms) + " | Median agent min (per version) |")
    print("|---|" + "---|" * len(arms) + "---|")
    for task in sorted({t["task"] for t in valid}):
        cells, walls = [], []
        for arm in arms:
            rows = [t for t in valid if t["task"] == task and t["arm"] == arm]
            silent = sum(map(no_request, rows))
            cells.append(f"{sum(map(passed, rows))}/{len(rows)}" + (f" ({silent} no-req)" if silent else ""))
            walls.append(f"{statistics.median(t['agent_wall_s'] or 0 for t in rows) / 60:.0f}")
        print(f"| {task} | " + " | ".join(cells) + " | " + " / ".join(walls) + " |")


def comparisons(complete, arms):
    print("| Comparison | Blocks | Only first passed | Only second passed | Exact McNemar p | Blocks excl. no-request | Only first | Only second | p |")
    print("|---|---|---|---|---|---|---|---|---|")
    discordance = []
    for a, b in itertools.combinations(arms, 2):
        only_a = sum(passed(r[a]) > passed(r[b]) for r in complete)
        only_b = sum(passed(r[a]) < passed(r[b]) for r in complete)
        reached = [r for r in complete if not no_request(r[a]) and not no_request(r[b])]
        ra = sum(passed(r[a]) > passed(r[b]) for r in reached)
        rb = sum(passed(r[a]) < passed(r[b]) for r in reached)
        discordance.append((only_a + only_b) / len(complete))
        print(f"| {a[3:]} vs {b[3:]} | {len(complete)} | {only_a} | {only_b} | {mcnemar_exact(only_a, only_b):.2f} | "
              f"{len(reached)} | {ra} | {rb} | {mcnemar_exact(ra, rb):.2f} |")
    return statistics.mean(discordance)


def section(title, trials, sizes):
    scored = [t for t in trials if t["location"] == "harbor-job"]
    valid = [t for t in scored if t["valid"]]
    canaries = [t for t in trials if t["location"] == "canary-job"]
    arms = sorted({t["arm"] for t in valid})
    complete = matrix(valid, arms)
    print(f"## {title}\n")
    print(f"Bundles: {len({t['block'] for t in trials})}. Scored trials: {len(scored)}, valid {len(valid)}. "
          f"Canaries: {len(canaries)}, scored 1.0: {sum(t['reward'] == 1.0 for t in canaries)}. "
          f"Complete blocks: {len(complete)}.\n")
    labels = collections.Counter((t["arm"][3:], label) for t in valid for label in (t["labels"] or []))
    print(f"Trial labels (version, label): {dict(sorted(labels.items()))}.\n")
    version_table(valid, arms)
    print()
    task_table(valid, arms)
    print()
    mean_disc = comparisons(complete, arms)
    print(f"\nMean discordance between two versions: {mean_disc:.2f}.\n")
    print("| True gap | " + " | ".join(f"{n} blocks" for n in sizes) + " |")
    print("|---|" + "---|" * len(sizes))
    for gap in (0.05, 0.10, 0.15, 0.20):
        print(f"| {gap:.0%} | " + " | ".join(f"{power(n, mean_disc, gap):.0%}" for n in sizes) + " |")
    print()


def main():
    wave2 = Path(sys.argv[1] if len(sys.argv) > 1 else "evidence/wave-2")
    wave1 = Path(sys.argv[2] if len(sys.argv) > 2 else "evidence/wave-1")
    trials, requests, events = load(wave2)
    section("Wave 2", trials, (75, 120, 180, 400))
    status = collections.Counter(r.get("upstream_status") for r in requests if r.get("type") == "request_start")
    served = collections.Counter(r.get("served_model") for r in requests if r.get("type") == "request_start")
    set_aside = collections.Counter(e.get("reason") for e in events if e.get("type") == "set_aside")
    print(f"Wave 2 requests: {dict(status)}. Served model: {dict(served)}. Set-aside trials in kept runs: {dict(set_aside) or 'none'}.\n")
    section("Waves 1 and 2 pooled", trials + load(wave1)[0], (120, 180, 400))


if __name__ == "__main__":
    main()
