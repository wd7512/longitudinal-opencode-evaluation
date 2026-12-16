"""Three-way comparison on OpenCode 2.4.3: DeepSeek 1017, DeepSeek 1214 and Muse Ember 1.1.

Reads only the committed evidence. Run from the repository root:
    uv run python analysis/deepseek-1214-oc-2.4.3/scripts/compare.py

Cohorts (20 tasks x 5 repetitions = 100 scored trials each):
- 1017: waves 1-2, arm oc-2.4.3 (evidence/wave-*/), 2026-12-04 to 12-08.
- 1214: deepseek-1214-oc-2.4.3, arm oc-2.4.3, 2026-12-15 to 12-16.
- Ember: ember-2.4.3, arm oc-2.4.3, 2026-12-09 to 12-11.
Also prints the OpenCode 2.5.1 replication (1214 vs 1017), the partial Ember
repeat and the request-audit counts.

The summary table follows the old post's format (median (mean) per trial).
Ember's cost row is a list-price what-if, because it was served free on the Go
route; its recorded cost is $0. DeepSeek costs are the recorded estimates.
Standard library only.
"""

import collections
import glob
import json
import math
import random
import re
import statistics
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SEED, RESAMPLES = 20261211, 10_000
TASKS = set(
    tomllib.load(open(ROOT / "inputs/studies/deepseek-1214-oc-2.4.3/study.toml", "rb"))["tasks"]["include"]
)


def load(pattern, arm):
    """Scored trials keyed by (repetition from the block name, task)."""
    out = {}
    for path in sorted(glob.glob(str(ROOT / pattern), recursive=True)):
        m = re.search(r"block-(\d+)-\d+-", path)
        rep = int(m.group(1)) if m else None
        for line in open(path):
            r = json.loads(line)
            if r.get("type") != "trial" or r.get("arm") != arm or r.get("task") not in TASKS:
                continue
            if not (r.get("is_final") and r.get("valid") and r.get("location") == "harbor-job"):
                continue
            out[(rep, r["task"])] = r
    return out


def ember_list_cost(r):
    """Ember's tokens priced at Meta's post-free list card: $0.07/$0.002/$0.35 per 1M."""
    prompt, cached, output = r["prompt_tokens"] or 0, r["cached_read_tokens"] or 0, r["completion_tokens"] or 0
    return ((prompt - cached) * 0.07 + cached * 0.002 + output * 0.35) / 1_000_000


def mcnemar(a, b):
    """Exact two-sided McNemar on task x repetition pairs where a and b differ."""
    common = set(a) & set(b)
    wins = sum(a[c]["is_pass"] and not b[c]["is_pass"] for c in common)
    losses = sum(b[c]["is_pass"] and not a[c]["is_pass"] for c in common)
    n = wins + losses
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n) if n else 1.0
    return len(common), wins, losses, p


def sign_test(wins, losses):
    n = wins + losses
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(wins, losses) + 1)) / 2**n) if n else 1.0


def per_task(d):
    out = collections.defaultdict(list)
    for (_rep, task), r in d.items():
        out[task].append(bool(r["is_pass"]))
    return out


def boot_arm(vals, seed=SEED, draws=RESAMPLES):
    """Mean of per-task pass rates and 95% whole-task bootstrap percentile interval."""
    rng = random.Random(seed)
    keys = sorted(vals)
    rates = {t: sum(vals[t]) / len(vals[t]) for t in keys}
    draws_ = sorted(statistics.mean(rates[rng.choice(keys)] for _ in keys) for _ in range(draws))
    return statistics.mean(rates.values()), draws_[int(0.025 * draws)], draws_[int(0.975 * draws) - 1]


def boot_diff(a, b, seed=SEED, draws=RESAMPLES):
    """Difference in pass rate (a - b), whole-task bootstrap, plus task wins/losses."""
    rng = random.Random(seed)
    keys = sorted(a)
    ra = {t: sum(a[t]) / len(a[t]) for t in keys}
    rb = {t: sum(b[t]) / len(b[t]) for t in keys}
    point = statistics.mean(ra.values()) - statistics.mean(rb.values())
    # Resample whole tasks together for both arms (same task list), as in the old post's compare.py.
    ds = []
    for _ in range(draws):
        sample = [rng.choice(keys) for _ in keys]
        ds.append(statistics.mean(ra[t] for t in sample) - statistics.mean(rb[t] for t in sample))
    ds.sort()
    wins = sum(ra[t] > rb[t] for t in keys)
    losses = sum(ra[t] < rb[t] for t in keys)
    return point, ds[int(0.025 * draws)], ds[int(0.975 * draws) - 1], sum(d > 0 for d in ds) / draws, wins, losses


def kfmt(x):
    return f"{x / 1e6:.2f}M" if x >= 1e6 else f"{x / 1e3:.1f}k" if x < 1e5 else f"{x / 1e3:.0f}k"


def summary_table(sets, labels, cost_functions):
    """Old-post table: median (mean) per trial; pass rate as % (n/N)."""
    print("| Metric | " + " | ".join(labels) + " |")
    print("| --- | " + " | ".join("---" for _ in labels) + " |")
    print(
        "| Pass rate | "
        + " | ".join(
            f"{100 * sum(r['is_pass'] for r in d.values()) / len(d.values()):.1f}% "
            f"({sum(r['is_pass'] for r in d.values())}/{len(d.values())})"
            for d in sets.values()
        )
        + " |"
    )
    rows = [
        ("Model requests", lambda r: r["requests"], lambda x: f"{x:.1f}"),
        ("Total input tokens", lambda r: r["prompt_tokens"], kfmt),
        ("↳ Cached input tokens", lambda r: r["cached_read_tokens"], kfmt),
        ("↳ Uncached input tokens", lambda r: r["prompt_tokens"] - r["cached_read_tokens"], kfmt),
        ("Output tokens", lambda r: r["completion_tokens"], kfmt),
        ("Agent wall time (min)", lambda r: r["agent_wall_s"] / 60, lambda x: f"{x:.2f}"),
    ]
    for name, fn, fmt in rows:
        cells = []
        for d in sets.values():
            xs = [fn(r) for r in d.values()]
            cells.append(f"{fmt(statistics.median(xs))} ({fmt(statistics.mean(xs))})")
        print(f"| {name} | " + " | ".join(cells) + " |")
    cells = []
    for key, d in sets.items():
        xs = [cost_functions[key](r) for r in d.values()]
        cells.append(f"${statistics.median(xs):.4f} (${statistics.mean(xs):.4f})")
    print("| Estimated cost ($/trial) | " + " | ".join(cells) + " |")


def main():
    sets = {
        "1017": load("evidence/wave-*/**/trials.jsonl", "oc-2.4.3"),
        "1214": load("evidence/deepseek-1214-oc-2.4.3/**/trials.jsonl", "oc-2.4.3"),
        "ember": load("evidence/ember-2.4.3/**/trials.jsonl", "oc-2.4.3"),
    }
    for name, d in sets.items():
        assert len(d) == 100 and len({k[1] for k in d}) == 20, (name, len(d))
    print("Scored trials:", ", ".join(f"{k}={len(v)} (pass {sum(r['is_pass'] for r in v.values())})" for k, v in sets.items()))
    print()
    print("## Summary table (old-post format; median (mean) per trial)")
    print("Ember cost is a list-price what-if; its recorded cost was $0 (served free).")
    summary_table(
        sets,
        ("DeepSeek 1017 (high)", "DeepSeek 1214 (high)", "Muse Ember 1.1 (max)"),
        {"1017": lambda r: r["cost_usd_estimate"], "1214": lambda r: r["cost_usd_estimate"], "ember": ember_list_cost},
    )
    print()
    for name, d in sets.items():
        rs = list(d.values())
        cost = sum(ember_list_cost(r) if name == "ember" else r["cost_usd_estimate"] for r in rs)
        prompt = sum(r["prompt_tokens"] for r in rs)
        cached = sum(r["cached_read_tokens"] for r in rs)
        print(
            f"{name}: total cost ${cost:.2f}; prompt {prompt / 1e6:.2f}M, cached {cached / 1e6:.2f}M "
            f"({cached / prompt:.1%}); completion {sum(r['completion_tokens'] for r in rs) / 1e6:.2f}M; "
            f"timeouts {sum('timed_out' in (r['labels'] or []) for r in rs)}"
        )

    print("\n## Pass rates (whole-task bootstrap, 95% CI)")
    pt = {name: per_task(d) for name, d in sets.items()}
    for name in sets:
        point, lo, hi = boot_arm(pt[name])
        print(f"{name}: {point:.1%} [{lo:.1%}, {hi:.1%}]")
    for a, b in (("1214", "1017"), ("1214", "ember"), ("1017", "ember")):
        point, lo, hi, ahead, wins, losses = boot_diff(pt[a], pt[b])
        print(
            f"{a} - {b}: {point:+.1%} [{lo:+.1%}, {hi:+.1%}]; resamples where {a} ahead {ahead:.1%}; "
            f"tasks higher/lower/tied {wins}/{losses}/{20 - wins - losses}; sign-test p={sign_test(wins, losses):.3f}"
        )

    print("\n## Pairwise exact McNemar on task x repetition pairs")
    for a, b in (("1214", "1017"),):
        n, w, l, p = mcnemar(sets[a], sets[b])
        print(f"{a} vs {b}: n={n}, {a} wins {w}, losses {l}, exact two-sided p={p:.3f}")
    print("(1214 and Ember are different runs/dates; for them the table above uses the whole-task bootstrap and task sign test, not a paired McNemar test.)")

    print("\n## Tasks whose pass counts changed (1214 - 1017)")
    a, b = sets["1214"], sets["1017"]
    for task in sorted(TASKS):
        pa = sum(a[c]["is_pass"] for c in a if c[1] == task)
        pb = sum(b[c]["is_pass"] for c in b if c[1] == task)
        if pa != pb:
            print(f"  {task}: 1017 {pb}/5 -> 1214 {pa}/5 ({pa - pb:+d})")

    print("\n## OpenCode 2.5.1 replication")
    d251 = {
        "1017": load("evidence/oc-2.5.1/**/trials.jsonl", "oc-2.5.1"),
        "1214": load("evidence/deepseek-1214/**/trials.jsonl", "oc-2.5.1"),
    }
    for name, d in d251.items():
        assert len(d) == 100, (name, len(d))
    summary_table(
        d251,
        ("DeepSeek 1017 (high), 2.5.1", "DeepSeek 1214 (high), 2.5.1"),
        {"1017": lambda r: r["cost_usd_estimate"], "1214": lambda r: r["cost_usd_estimate"]},
    )
    for name, d in d251.items():
        print(f"2.5.1 {name} total cost ${sum(r['cost_usd_estimate'] for r in d.values()):.2f}")
    n, w, l, p = mcnemar(d251["1214"], d251["1017"])
    print(f"2.5.1 1214 vs 1017: n={n}, wins {w}, losses {l}, exact p={p:.3f} (pass {sum(r['is_pass'] for r in d251['1214'].values())} vs {sum(r['is_pass'] for r in d251['1017'].values())})")
    n, w, l, p = mcnemar(sets["1214"], d251["1214"])
    print(f"1214 2.4.3 vs 2.5.1: n={n}, 2.4.3 wins {w}, losses {l}, exact p={p:.3f} "
          f"(pass {sum(r['is_pass'] for r in sets['1214'].values())} vs {sum(r['is_pass'] for r in d251['1214'].values())})")

    print("\n## Ember repeat (partial; stopped when the free id was retired)")
    rep = load("evidence/ember-2.4.3-repeat/**/trials.jsonl", "oc-2.4.3")
    rep_paths = sorted((ROOT / "evidence/ember-2.4.3-repeat").glob("block-*/*/trials.jsonl"))
    positions = sorted({path.parent.parent.name.split("-")[2] for path in rep_paths})
    orig_same = sum(sets["ember"][k]["is_pass"] for k in rep if k in sets["ember"])
    print(f"completed blocks/trials: {len(rep)}/100 ({len(positions)} of 20 block positions x 5 repetitions, "
          f"covering all 20 tasks 1-4 times each); repeat passes "
          f"{sum(r['is_pass'] for r in rep.values())}/{len(rep)}; "
          f"original Ember on the same cells {orig_same}/{len(rep)}")
    print("block positions:", ", ".join(positions))

    print("\n## Request audit")
    for study in ("deepseek-1214-oc-2.4.3", "deepseek-1214", "ember-2.4.3", "ember-2.4.3-repeat", "oc-2.5.1"):
        statuses = collections.Counter()
        fails = []
        for path in sorted((ROOT / "evidence" / study).glob("block-*/audit.txt")):
            m = re.search(r"audit=(\w+)", path.read_text())
            result = m.group(1) if m else "missing"
            statuses[result] += 1
            if result != "pass":
                fails.append(path.parent.name)
        print(f"{study}: {dict(statuses)}" + (f"; failing blocks: {', '.join(fails)}" if fails else ""))


if __name__ == "__main__":
    main()
