"""Three-way charts for OpenCode 2.4.3: DeepSeek 1017, DeepSeek 1214 and Muse Ember 1.1.

Reuses the sibling hrr-studies figure code (hrr_analysis.plots, hrr_analysis.bootstrap,
hrr_analysis.figures.task_heatmap, and the planning-modes boxplot/caption helpers) so the
new charts keep the old post's visual language.

Usage (from the repository root):
    uv run --python 3.12 --with matplotlib python analysis/deepseek-1214-oc-2.4.3/scripts/charts.py
Writes PNG + SVG into analysis/deepseek-1214-oc-2.4.3/charts/.
"""

import collections
import importlib.util
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "analysis" / "deepseek-1214-oc-2.4.3" / "charts"
SEED, RESAMPLES = 20261211, 10_000

HRR_STUDIES = ROOT.parent / "hrr-studies"
LIB = HRR_STUDIES / "lib"
ANALYSE = HRR_STUDIES / "comparisons" / "2026-11-planning-modes" / "analyse.py"
if not (LIB / "hrr_analysis" / "plots.py").is_file() or not ANALYSE.is_file():
    raise SystemExit(f"hrr-studies figure code not found at {HRR_STUDIES}")

sys.path.insert(0, str(LIB))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402,F401
from matplotlib.ticker import MultipleLocator, StrMethodFormatter  # noqa: E402

from hrr_analysis import figures, plots  # noqa: E402
from hrr_analysis.bootstrap import arm_ci, paired_diff_ci, ratio_ci  # noqa: E402
from hrr_analysis.bundles import METRICS, Metric  # noqa: E402

_spec = importlib.util.spec_from_file_location("planning_modes_analyse", ANALYSE)
analyse = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analyse)

# Completion tokens and recorded output rate are not in hrr_analysis.bundles.METRICS by default.
if "completion_tokens" not in METRICS:
    METRICS["completion_tokens"] = Metric(
        "Output tokens", "tokens", lambda r: float(r["completion_tokens"] or 0)
    )
if "output_rate" not in METRICS:
    METRICS["output_rate"] = Metric(
        "Output rate", "tokens/s", lambda r: float(r["output_rate_tokens_per_s"] or 0)
    )

DS1017 = "DeepSeek 1017"
DS1214 = "DeepSeek 1214"
EMBER = "Muse Ember 1.1"
ARMS = (DS1017, DS1214, EMBER)
# Muted pastels: the old post's blue (1017) and orange (Ember), plus a soft green for 1214.
COLORS = {DS1017: analyse.COLORS[0], DS1214: "#8fc3a8", EMBER: analyse.COLORS[1]}
TICK_LABELS = {
    DS1017: "DeepSeek\n1017 (high)",
    DS1214: "DeepSeek\n1214 (high)",
    EMBER: "Muse Ember\n1.1 (max)",
}

NOTE = (
    "Between-run comparison, not interleaved: DeepSeek 1017 on OpenCode 2.4.3 from waves 1-2, 4-8 Dec 2026; "
    "Muse Ember 1.1 (max) on 2.4.3, 9-11 Dec 2026; DeepSeek 1214 on 2.4.3, 15-16 Dec 2026. "
    f"Same 20 tasks x 5 repetitions. Whole-task bootstrap, {RESAMPLES:,} resamples, seed {SEED}: resample tasks, not trials. "
    "DeepSeek cost = recorded list-price estimate. Ember cost = list-price what-if ($0.07/$0.002/$0.35 per 1M); it was served free."
)
SHORT_NOTE = (
    "Between-run, not interleaved: DeepSeek 1017 (4-8 Dec), Ember (9-11 Dec), DeepSeek 1214 (15-16 Dec) "
    "on OpenCode 2.4.3, same 20 tasks x 5."
)


def ember_list_cost(t):
    """Ember tokens priced at Meta's post-free list card: $0.07/$0.002/$0.35 per 1M."""
    prompt, cached, output = t["prompt_tokens"] or 0, t["cached_read_tokens"] or 0, t["completion_tokens"] or 0
    return ((prompt - cached) * 0.07 + cached * 0.002 + output * 0.35) / 1_000_000


def load(study):
    out = []
    for bundle in sorted((ROOT / "evidence" / study).glob("block-*/*/")):
        if not bundle.is_dir():
            continue
        for line in (bundle / "trials.jsonl").read_text().splitlines():
            t = json.loads(line)
            t["_block"] = bundle.parent.name
            out.append(t)
    return out


def scored_rows():
    # Use the 20 tasks of the new study's include list.
    import tomllib

    tasks = set(tomllib.load(open(ROOT / "inputs/studies/deepseek-1214-oc-2.4.3/study.toml", "rb"))["tasks"]["include"])
    raw = {DS1017: [], DS1214: [], EMBER: []}
    for wave in ("wave-1", "wave-2"):
        raw[DS1017] += [
            t for t in load(wave)
            if t["arm"] == "oc-2.4.3" and t["location"] == "harbor-job" and t["valid"] and t["task"] in tasks
        ]
    raw[DS1214] += [
        t for t in load("deepseek-1214-oc-2.4.3")
        if t["arm"] == "oc-2.4.3" and t["location"] == "harbor-job" and t["valid"] and t["task"] in tasks
    ]
    raw[EMBER] += [
        t for t in load("ember-2.4.3")
        if t["location"] == "harbor-job" and t["valid"] and t["task"] in tasks
    ]
    assert {k: len(v) for k, v in raw.items()} == {DS1017: 100, DS1214: 100, EMBER: 100}
    rows = []
    for arm, trials in raw.items():
        for t in trials:
            r = dict(t, arm=arm)
            if arm == EMBER:
                # Replace the served $0 with the list-price what-if used in the old post's cost comparison.
                r["cost_usd_estimate"] = ember_list_cost(t)
            rows.append(r)
    return rows


def main():
    rows = scored_rows()
    kw = {"seed": SEED, "resamples": RESAMPLES}
    print("arms:", collections.Counter(r["arm"] for r in rows))
    for arm in ARMS:
        rs = [r for r in rows if r["arm"] == arm]
        print(arm, "pass", sum(r["reward"] == 1.0 for r in rs),
              "median cost", round(statistics.median(r["cost_usd_estimate"] for r in rs), 4))

    # 1. Six-panel workflow summary: solve rate + cost + time/requests/output/rate distributions.
    fig, grid = plt.subplots(4, 3, figsize=(15, 13.5), height_ratios=(5, 1.8, 5, 1.8), layout="constrained")
    axes = list(grid[0]) + list(grid[2])
    caption_axes = list(grid[1]) + list(grid[3])
    panels3 = [
        ("Solve rate", "reward", "{x:.0%}", None),
        ("Cost per trial", "cost", "${x:.3f}", (0.15, 0.05)),
        ("Agent wall time per trial", "agent_wall_s", "{x:,.0f} s", (1800, 600)),
        ("Model requests per trial", "requests", "{x:.0f}", (100, 20)),
        ("Output tokens per trial", "completion_tokens", "{x:,.0f}", (150000, 30000)),
        ("tok/s per trial", "output_rate", "{x:.0f} tok/s", (300, 50)),
    ]

    def ratio_labels(ax, values, y):
        """Red hovering ratio labels, relative to the DeepSeek 1017 base (always x1.00)."""
        for x, value in enumerate(values):
            ratio = value / values[0]
            ax.text(
                x, y, f"×{ratio:.2f}", ha="center", va="center", fontsize=9,
                color=plots.SLOTS[7], fontweight="bold", zorder=7,
                bbox=dict(boxstyle="round,pad=0.18", facecolor=plots.SURFACE, alpha=0.75, edgecolor="none"),
            )

    for ax, (title, metric, tick_fmt, box) in zip(axes, panels3, strict=True):
        ax.set_title(title, loc="center", fontsize=13, pad=19)
        ax.set_axisbelow(True)
        ax.grid(axis="y")
        if box is None:
            ivs = [arm_ci(rows, arm, metric, **kw) for arm in ARMS]
            ax.bar(
                range(len(ARMS)), [iv.point for iv in ivs], width=0.60,
                color=[COLORS[arm] for arm in ARMS],
                yerr=[[iv.point - iv.lo for iv in ivs], [iv.hi - iv.point for iv in ivs]],
                error_kw={"capsize": 5, "ecolor": plots.TEXT, "elinewidth": 1.3, "capthick": 1.3},
            )
            ax.set_ylim(0, 1)
            ax.yaxis.set_major_locator(MultipleLocator(0.2))
            for x, iv in enumerate(ivs):
                ax.annotate(f"{iv.point:.1%}", (x, iv.lo * 0.78), ha="center", va="center",
                            fontsize=11, fontweight="bold")
            ratio_labels(ax, [iv.point for iv in ivs], 0.93)
        else:
            cap, step = box
            groups = [
                [METRICS[metric].value(r) for r in rows if r["arm"] == arm and r["valid"]]
                for arm in ARMS
            ]
            analyse.trial_boxplots(ax, groups, colors=[COLORS[arm] for arm in ARMS], cap=cap, tick_step=step)
            ratio_labels(ax, [statistics.median(group) for group in groups], cap * 0.93)
        ax.set_xlabel("")
        ax.set_xlim(-0.48, len(ARMS) - 1 + 0.48)
        ax.yaxis.set_major_formatter(StrMethodFormatter(tick_fmt))
        ax.set_xticks(range(len(ARMS)), [TICK_LABELS[arm] for arm in ARMS], fontsize=8.5)
        ax.tick_params(axis="x", length=0, pad=8)
    analyse.panel_captions(
        fig, caption_axes,
        (
            "95% whole-task bootstrap CI; red × = ratio to DeepSeek 1017",
            "Ember cost = list-price what-if ($0.07/$0.002/$0.35 per 1M), served free.",
            "Between-run, not interleaved.",
            "DeepSeek 1214: 15-16 Dec; Ember: 9-11 Dec; 1017: 4-8 Dec 2026.",
            "Output tokens = completion tokens (not reasoning tokens).",
            "Rate = completion tokens / total request duration, TTFT included.",
        ),
    )
    fig.text(0.5, 0.05, "For box plots: " + analyse.BOXPLOT_CAPTION[0].lower() + analyse.BOXPLOT_CAPTION[1:],
             ha="center", va="top", fontsize=8.5, color=plots.TEXT_2)
    plots.save(fig, OUT / "workflow-summary")

    # 2. Pass-rate dot-whisker with whole-task bootstrap intervals.
    plots.dot_whisker(
        [
            plots.Item(f"{DS1017} (high)", arm_ci(rows, DS1017, "reward", **kw), COLORS[DS1017]),
            plots.Item(f"{DS1214} (high)", arm_ci(rows, DS1214, "reward", **kw), COLORS[DS1214]),
            plots.Item(f"{EMBER} (max)", arm_ci(rows, EMBER, "reward", **kw), COLORS[EMBER]),
        ],
        title="Pass rate by model (mean of per-task pass rates, 95% task-bootstrap CI)",
        xlabel="",
        stem=OUT / "pass-rate",
        fmt=lambda v: f"{v:.0%}",
        note=SHORT_NOTE + f" Whole-task bootstrap, {RESAMPLES:,} resamples, seed {SEED}.",
    )

    # 3. Task heatmap (passes out of 5).
    figures.task_heatmap(
        rows, list(ARMS), OUT,
        note="Cell = passes out of 5. Tasks sorted by DeepSeek 1017 passes, then name. " + SHORT_NOTE,
    )

    # 4. Pairwise comparison forest by task: pass-rate difference and ratio of per-task means.
    comparisons = [(DS1214, DS1017), (DS1214, EMBER), (DS1017, EMBER)]
    panels = []
    for metric in ("reward", "cost", "agent_wall_s", "requests", "completion_tokens", "output_rate"):
        ratio = metric != "reward"
        compute = ratio_ci if ratio else paired_diff_ci
        items = [
            plots.Item(f"{a} vs {b}", compute(rows, a, b, metric, **kw), COLORS[a])
            for a, b in comparisons
        ]
        fmt = (lambda v: f"{v:.2f}×") if ratio else (lambda v: f"{v + 0.0:+.3f}".replace("-0.000", "0.000"))
        panels.append(
            plots.Panel(
                f"{METRICS[metric].label} ({'ratio, first / second' if ratio else 'difference, first − second'})",
                items,
                1.0 if ratio else 0.0,
                ratio,
                fmt,
            )
        )
        print(metric, [iv.interval for iv in items])
    plots.forest(
        panels,
        title="Comparison by task (95% task-bootstrap CI)",
        stem=OUT / "paired-forest",
        note=NOTE,
    )
    print("wrote charts to", OUT)


if __name__ == "__main__":
    main()
