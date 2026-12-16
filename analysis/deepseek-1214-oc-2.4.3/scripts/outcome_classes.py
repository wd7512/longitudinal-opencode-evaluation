"""Rebuild the old outcome-classes chart for the three-way 2.4.3 comparison.

Rows top-to-bottom: DeepSeek 1214, DeepSeek 1017, Muse Ember 1.1.
1017 and Ember classes come from analysis/ember-2.4.3/failure-classes.csv; DeepSeek 1214's
come from analysis/deepseek-1214-oc-2.4.3/failure-classes.csv, produced by
scripts/classify_failures.py from the verifier outputs on Isambard scratch with the same rules.

Usage (from the repository root):
    uv run --python 3.12 --with matplotlib python analysis/deepseek-1214-oc-2.4.3/scripts/outcome_classes.py
Writes PNG + SVG into analysis/deepseek-1214-oc-2.4.3/charts/.
"""

import collections
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "analysis" / "deepseek-1214-oc-2.4.3" / "charts"
HRR_STUDIES = ROOT.parent / "hrr-studies"
LIB = HRR_STUDIES / "lib"
if not (LIB / "hrr_analysis" / "plots.py").is_file():
    raise SystemExit(f"hrr-studies figure code not found at {HRR_STUDIES}")
sys.path.insert(0, str(LIB))

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from hrr_analysis import plots  # noqa: E402

CATS = [
    "Passed",
    "No answer — agent ended its turn",
    "No answer — time limit",
    "No answer — crash/kill",
    "Wrong answer",
]
CAT_COLS = [
    "#5da88a",             # Passed
    "#e08a5a",             # No answer — agent ended its turn
    "#d9a441",             # No answer — time limit
    plots.REFERENCE,       # No answer — crash/kill
    "#c75146",             # Wrong answer
]


def fc_category(row):
    if row["answer"] == "wrong answer":
        return "Wrong answer"
    return {
        "agent ended its turn": "No answer — agent ended its turn",
        "time limit": "No answer — time limit",
    }.get(row["ended"], "No answer — crash/kill")


def main():
    old_rows = list(csv.DictReader((ROOT / "analysis/ember-2.4.3/failure-classes.csv").open()))
    new_rows = list(csv.DictReader((ROOT / "analysis/deepseek-1214-oc-2.4.3/failure-classes.csv").open()))
    counts = {}
    for arm, csv_model, passed, source in [
        ("DeepSeek 1017", "deepseek-v4.1-flash-high", 63, old_rows),
        ("Muse Ember 1.1", "muse-ember-1.1-free", 48, old_rows),
        ("DeepSeek 1214", "deepseek-v4.1-flash-high", 67, new_rows),
    ]:
        cnt = collections.Counter(fc_category(r) for r in source if r["model"] == csv_model)
        cnt["Passed"] = passed
        assert sum(cnt.values()) == 100, (arm, cnt)
        counts[arm] = cnt

    # Draw order bottom-to-top: Ember (y=0), 1017 (y=1), 1214 (y=2) -> displayed top-to-bottom:
    # DeepSeek 1214, DeepSeek 1017, Muse Ember 1.1.
    rows = [
        ("Muse Ember 1.1", "Muse Ember 1.1\n(48 passed)", 0),
        ("DeepSeek 1017", "DeepSeek 1017\n(63 passed)", 1),
        ("DeepSeek 1214", "DeepSeek 1214\n(67 passed)", 2),
    ]

    fig, ax = plt.subplots(figsize=(11, 4.5))
    for arm, _label, yi in rows:
        left = 0
        small = 0
        for c, col in zip(CATS, CAT_COLS, strict=True):
            n = counts[arm].get(c, 0)
            if not n:
                continue
            ax.barh(yi, n, left=left, color=col, edgecolor=plots.SURFACE, height=0.52)
            if left + n >= 100 and n < 4:
                ax.text(left + n + 0.8, yi, str(n), ha="left", va="center", color=plots.TEXT_2,
                        fontweight="bold", fontsize=9)
            elif n < 4:
                # Avoid adjacent 1-trial slivers merging into an unreadable '11': stagger above/below.
                above = small % 2 == 0
                ax.annotate(
                    str(n), (left + n / 2, yi + (0.26 if above else -0.26)),
                    xytext=(0, 2 if above else -2), textcoords="offset points",
                    ha="center", va="bottom" if above else "top",
                    color=plots.TEXT_2, fontweight="bold", fontsize=8,
                )
                small += 1
            else:
                ax.text(left + n / 2, yi, str(n), ha="center", va="center", color="white",
                        fontweight="bold", fontsize=10 if n >= 4 else 9)
            left += n
    ax.set_yticks([r[2] for r in rows], [r[1] for r in rows])
    ax.set_ylim(-0.52, 2.56)
    ax.set_xlim(0, 104)
    ax.set_xlabel("Trials (of 100)")
    ax.set_title("All 100 trials per model, by outcome class")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(
        handles=[Patch(color=c, label=l) for c, l in zip(CAT_COLS, CATS, strict=True)],
        loc="upper center", bbox_to_anchor=(0.5, -0.30), fontsize=9, ncols=3, frameon=False,
    )
    fig.subplots_adjust(bottom=0.36)
    plots._footer(fig, "No answer = required output absent when the tests ran.")
    plots.save(fig, OUT / "outcome-classes")
    print("counts:", {arm: dict(cnt) for arm, cnt in counts.items()})
    print("wrote", OUT / "outcome-classes.png")


if __name__ == "__main__":
    main()
