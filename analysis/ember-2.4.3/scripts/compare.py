"""Compare Muse Ember 1.1 with DeepSeek V4.1 Flash (high) on OpenCode 2.4.3, from committed evidence.

Usage: python3 analysis/ember-2.4.3/scripts/compare.py
Muse Ember: evidence/ember-2.4.3 (100 blocks, 2026-12-09 to 12-11). DeepSeek: the oc-2.4.3 trials of
evidence/wave-1 and evidence/wave-2 on the same 20 tasks (2026-12-04 to 12-08). The two runs are on
different dates and blocks, so trials are not paired: intervals come from a bootstrap that
resamples whole tasks (all five repetitions of a task together, for both models), and the task-level
test counts tasks where one model passed more often. Standard library only.
"""

import collections
import csv
import gzip
import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load(study, arm):
    trials, requests = [], []
    for bundle in sorted(p for p in (ROOT / "evidence" / study).glob("block-*/*/") if p.is_dir()):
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
        if not bundle.is_dir():
            continue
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

    # Failure modes, medians by outcome, per-repetition stability, runaway output and the
    # word2vec sensitivity: the numbers quoted in analysis.md but not in the tables above.
    def failure_kind(t):
        labels = t["labels"] or []
        if "timed_out" in labels:
            return "timed_out"
        if "oom_killed" in labels or t["oom_source"]:
            return "oom_killed"
        if "exit_nonzero" in labels:
            return "exit_nonzero"
        return "finished"

    for m in names:
        fails = [t for t in scored[m] if not passed(t)]
        kinds = collections.Counter(failure_kind(t) for t in fails)
        print(f"\n{m} failures ({len(fails)}): finished wrong {kinds['finished']}, timed out {kinds['timed_out']}, "
              f"exit_nonzero {kinds['exit_nonzero']}, oom_killed {kinds['oom_killed']}; "
              f"median failed trial {statistics.median(t['agent_wall_s'] or 0 for t in fails) / 60:.1f} min, "
              f"median requests/trial {statistics.median(t['requests'] or 0 for t in scored[m]):.1f}.")

    # Failure classes from failure-classes.csv (written on Isambard by classify_failures.py
    # from verifier output; no agent text): answer produced or not, and how the trial ended.
    fc_rows = list(csv.DictReader((ROOT / "analysis/ember-2.4.3/failure-classes.csv").open()))
    for idx, (m, csv_model) in enumerate(((names[0], "muse-ember-1.1-free"), (names[1], "deepseek-v4.1-flash-high"))):
        mine = [r for r in fc_rows if r["model"] == csv_model]
        crosstab = collections.Counter((r["answer"], r["ended"]) for r in mine)
        print(f"\n{m} failure classes ({len(mine)}): " + "; ".join(f"{a} / {e}: {n}" for (a, e), n in sorted(crosstab.items())) + ".")
        passes_by_task = {t: sum(v[idx]) for t, v in per_task.items()}
        wrong_by_task = collections.Counter(r["task"] for r in mine if r["answer"] == "wrong answer")
        ans_by_task = {t: passes_by_task[t] + wrong_by_task.get(t, 0) for t in passes_by_task}
        # One resampled task list serves numerator and denominator together.
        rng = random.Random(20261211)
        keys = sorted(ans_by_task)
        draws = []
        for _ in range(10000):
            sample = [rng.choice(keys) for _ in keys]
            draws.append(sum(passes_by_task[t] for t in sample) / sum(ans_by_task[t] for t in sample))
        draws.sort()
        print(f"{m} pass rate where an answer was produced: {sum(passes_by_task.values())}/{sum(ans_by_task.values())} "
              f"({sum(passes_by_task.values()) / sum(ans_by_task.values()):.0%}) whole-task bootstrap 95% interval "
              f"[{draws[250]:.0%}, {draws[9749]:.0%}].")

    block_of = {trial: block for block, ids in trial_ids.items() for trial in ids}
    # block_of keys are "ember-2.4.3/block-NN-...": the repetition is the NN field of the block name.
    per_rep = [sum(passed(t) for t in scored[names[0]] if block_of[t["trial"]].split("/", 1)[1].split("-")[1] == rep)
               for rep in ("01", "02", "03", "04", "05")]
    print(f"\nMuse Ember passes per repetition (of 20): {per_rep}.")

    for m, reqs in ((names[0], ember_requests), (names[1], deepseek_requests)):
        ids = {t["trial"] for t in scored[m]}
        mine = [r for r in reqs if r["trial"] in ids]
        runaway = [r for r in mine if (r.get("completion_tokens") or 0) >= 256_000]
        over30k = [r for r in mine if (r.get("completion_tokens") or 0) > 30_000]
        print(f"{m} scored requests: {len(mine):,}; responses at the 256,000-token cap: {len(runaway)} in "
              f"{len({r['trial'] for r in runaway})} trials ({sum(r.get('duration_s') or 0 for r in runaway) / 60:.0f} min in all, "
              f"{sum(r.get('completion_tokens') or 0 for r in runaway):,} tokens); responses over 30,000 tokens: {len(over30k)}.")

    # Per-arm intervals by resampling whole tasks (the dashboard/hrr-studies convention), not
    # Wilson intervals over 100 trials: repetitions of a task are not independent, so the
    # task-bootstrap interval is the wider, honest one. Fresh seed per arm, as in hrr-studies.
    for idx, m in enumerate(names):
        rng = random.Random(20261211)
        rates = {task: sum(v[idx]) / len(v[idx]) for task, v in per_task.items()}
        keys = sorted(rates)
        draws = sorted(statistics.mean(rates[rng.choice(keys)] for _ in keys) for _ in range(10000))
        print(f"{m} pass rate (mean of per-task rates): {statistics.mean(rates.values()):.0%} "
              f"[{draws[250]:.0%}, {draws[9749]:.0%}] whole-task bootstrap 95% interval (10,000 resamples, seed 20261211).")

    kept = {task: v for task, v in per_task.items() if task != "build-word2vec-pipeline"}
    point, lo, hi, ahead, wins, losses = interval(kept)
    print(f"\nWithout build-word2vec-pipeline (Ember's +5 task): difference {point:+.0%}; whole-task bootstrap 95% interval "
          f"{lo:+.0%} to {hi:+.0%}; resamples with Ember ahead {ahead:.1%}; tasks higher/lower/tied: {wins}/{losses}/{len(kept) - wins - losses}.")


if __name__ == "__main__":
    main()
