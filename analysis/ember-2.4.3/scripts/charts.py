"""Generate the Muse Ember vs DeepSeek charts for this study, reusing the existing
hrr-studies figure code rather than a local reimplementation:

- ``hrr_analysis.plots`` (sibling repo ``../hrr-studies/lib``): ``dot_whisker``, ``forest``,
  ``heatmap`` via ``hrr_analysis.figures.task_heatmap``, ``save``, and the style constants.
- ``hrr_analysis.bootstrap``: whole-task bootstrap intervals (``arm_ci``, ``paired_diff_ci``,
  ``ratio_ci``) — resample tasks, not trials.
- ``comparisons/2026-11-planning-modes/analyse.py``: ``trial_boxplots`` and ``panel_captions``
  (the code behind its ``workflow_summary`` figure, ``figures/workflow-summary.png``).

That sibling checkout must exist next to this repository (``../../hrr-studies`` relative to
this file's ``analysis/ember-2.4.3/scripts/`` folder); the script exits if it does not.
Colours are passed explicitly to ``plots.Item`` because ``plots.arm_color`` hashes unknown
arm names to a palette slot and both model names would hash to the same slot.
The workflow-summary cost panel prices Muse Ember at its list price (see
``EMBER_LIST_*`` below) rather than the $0 it was served at on the free route: a what-if,
computed with HRR's own cost formula (``statistics/cost.py`` in harbor-research-runner).

Usage (from the repository root):
    uv run --python 3.12 --with matplotlib python analysis/ember-2.4.3/scripts/charts.py
Writes PNG + SVG for each figure into ``analysis/ember-2.4.3/charts/``.
"""

import collections
import csv
import gzip
import importlib.util
import json
import random
import statistics
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "analysis" / "ember-2.4.3" / "charts"
SEED, RESAMPLES = 20261211, 10_000

HRR_STUDIES = ROOT.parent / "hrr-studies"
LIB = HRR_STUDIES / "lib"
ANALYSE = HRR_STUDIES / "comparisons" / "2026-11-planning-modes" / "analyse.py"
if not (LIB / "hrr_analysis" / "plots.py").is_file() or not ANALYSE.is_file():
    raise SystemExit(f"hrr-studies figure code not found at {HRR_STUDIES} (expected lib/hrr_analysis and the planning-modes analyse.py)")
sys.path.insert(0, str(LIB))

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MultipleLocator, StrMethodFormatter  # noqa: E402

from hrr_analysis import figures, plots  # noqa: E402
from hrr_analysis.bootstrap import arm_ci, paired_diff_ci, ratio_ci, task_bootstrap  # noqa: E402
from hrr_analysis.bundles import METRICS, Metric  # noqa: E402

# The planning-modes comparison code, imported from its file (its main() is guarded).
_spec = importlib.util.spec_from_file_location("planning_modes_analyse", ANALYSE)
analyse = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analyse)

# Completion tokens have no entry in bundles.METRICS (which has total "tokens"); add one so
# ratio_ci can use it exactly like the built-in metrics.
METRICS["completion_tokens"] = Metric(
    "Completion tokens", "tokens", lambda r: float(r["completion_tokens"] or 0)
)
# HRR's recorded output_rate_tokens_per_s: ok completion tokens / total request duration
# (sum of duration_s over ok requests, TTFT included) — see evidence_bundle/trials.py in
# harbor-research-runner. Distinct from the drift monitor's generation-only speed, which
# excludes first_chunk_s.
METRICS["output_rate"] = Metric(
    "Output rate", "tokens/s", lambda r: float(r["output_rate_tokens_per_s"] or 0)
)

NOTE = (
    "Between-run comparison, not interleaved: Muse Ember 1.1 (max) on OpenCode 2.4.3, 9–11 Dec 2026; "
    "DeepSeek V4.1 Flash (high) on OpenCode 2.4.3 from waves 1–2, 4–8 Dec 2026. "
    f"Same 20 tasks × 5. Whole-task bootstrap, {RESAMPLES:,} resamples, seed {SEED}: resample tasks, not trials."
)
SHORT_NOTE = (
    "Between-run, not interleaved: Ember 9–11 Dec 2026; DeepSeek from waves 1–2, 4–8 Dec 2026. "
    "Same 20 tasks × 5 on OpenCode 2.4.3."
)
EMBER, DEEPSEEK = "Ember", "DeepSeek"  # arm names in the adapted rows below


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


def main():
    ember_raw = [t for t in load("ember-2.4.3") if t["location"] == "harbor-job" and t["valid"]]
    tasks = sorted({t["task"] for t in ember_raw})
    deep_raw = []
    for wave in ("wave-1", "wave-2"):
        deep_raw += [
            t for t in load(wave)
            if t["arm"] == "oc-2.4.3" and t["location"] == "harbor-job" and t["valid"] and t["task"] in tasks
        ]
    assert len(ember_raw) == 100 and len(deep_raw) == 100
    kw = {"seed": SEED, "resamples": RESAMPLES}
    # Rows in the shape hrr_analysis expects: arm/task/valid plus the METRICS fields.
    # Muse Ember was served free (cost_usd_estimate = 0); for the cost panel, price its
    # exact token counts at the default list price instead (what it would have cost):
    # $0.07/M input, $0.002/M cached input, $0.35/M output (Meta list, post-free-period),
    # with HRR's cost formula. DeepSeek keeps its recorded estimate (same formula, card
    # pricing $0.15/$0.003/$0.60 — verified to reproduce its recorded costs exactly).
    def ember_list_cost(t):
        prompt = t["prompt_tokens"] or 0
        cached = t["cached_read_tokens"] or 0
        return ((prompt - cached) * 0.07 + cached * 0.002 + (t["completion_tokens"] or 0) * 0.35) / 1_000_000

    rows = [{**t, "arm": EMBER, "cost_usd_estimate": ember_list_cost(t)} for t in ember_raw] + [
        {**t, "arm": DEEPSEEK} for t in deep_raw
    ]
    ember_cost_total = sum(r["cost_usd_estimate"] for r in rows if r["arm"] == EMBER)
    deep_cost_total = sum(r["cost_usd_estimate"] or 0 for r in rows if r["arm"] == DEEPSEEK)
    print(f"cost per trial: Ember at list total ${ember_cost_total:.2f} (100 trials), DeepSeek recorded total ${deep_cost_total:.2f}")
    by_arm = {EMBER: [r for r in rows if r["arm"] == EMBER], DEEPSEEK: [r for r in rows if r["arm"] == DEEPSEEK]}

    # Pass rate by model: plots.dot_whisker with arm_ci intervals (whole-task bootstrap).
    plots.dot_whisker(
        [
            plots.Item("Muse Ember 1.1 (max)", arm_ci(rows, EMBER, "reward", **kw), plots.SLOTS[1]),
            plots.Item("DeepSeek V4.1 Flash (high)", arm_ci(rows, DEEPSEEK, "reward", **kw), plots.SLOTS[0]),
        ],
        title="Pass rate by model (mean of per-task pass rates, 95% task-bootstrap CI)",
        # No xlabel: at two items plots.dot_whisker's footer would collide with it (the
        # three-arm original is tall enough that it does not); the title carries the name.
        xlabel="",
        stem=OUT / "pass-rate",
        fmt=lambda v: f"{v:.0%}",
        note=SHORT_NOTE + f" Whole-task bootstrap, {RESAMPLES:,} resamples, seed {SEED}.",
    )

    # Paired forest: plots.forest panels, built as in hrr_analysis.figures.paired_forest.
    panels = []
    for metric, ratio in [
        ("reward", False),
        ("agent_wall_s", True),
        ("requests", True),
        ("tokens", True),
        ("completion_tokens", True),
    ]:
        compute = ratio_ci if ratio else paired_diff_ci
        iv = compute(rows, EMBER, DEEPSEEK, metric, **kw)
        fmt = (lambda v: f"{v:.2f}×") if ratio else (lambda v: f"{v + 0.0:+.3f}".replace("-0.000", "0.000"))
        panels.append(
            plots.Panel(
                f"{METRICS[metric].label} ({'ratio, first / second' if ratio else 'difference, first − second'})",
                [plots.Item(f"{EMBER} vs {DEEPSEEK}", iv, plots.SLOTS[1])],
                1.0 if ratio else 0.0,
                ratio,
                fmt,
            )
        )
        print(metric, iv)
    plots.forest(
        panels,
        title="Paired comparison by task (95% task-bootstrap CI)",
        stem=OUT / "paired-forest",
        note=f"Solve rate: difference of per-task means. Other metrics: ratio of per-task means. {NOTE}",
    )

    # Workflow summary: analyse.py's workflow_summary structure (bars + trial_boxplots +
    # panel_captions), six panels. The cost panel prices Ember at list (see above);
    # every per-trial panel says so in its title.
    # Two rows of three panels: solve rates and cost on top, time/requests/throughput below.
    # Square total: with three columns and two panel rows, each panel ends up taller
    # than wide (portrait), unlike the previous landscape single-row layout.
    fig, grid = plt.subplots(4, 3, figsize=(14, 14), height_ratios=(5, 1.8, 5, 1.8), layout="constrained")
    axes = list(grid[0]) + list(grid[2])
    caption_axes = list(grid[1]) + list(grid[3])
    order = [(DEEPSEEK, "DeepSeek\n(high)", analyse.COLORS[0]), (EMBER, "Muse Ember\n(max)", analyse.COLORS[1])]
    # Conditional pass rates (answer produced), for the sixth panel: whole-task bootstrap
    # over tasks of (passes / answer-producing trials), fresh seed per model.
    fc_rows_early = list(csv.DictReader((ROOT / "analysis/ember-2.4.3/failure-classes.csv").open()))
    cond_ivs = []
    for arm, csv_model in [(DEEPSEEK, "deepseek-v4.1-flash-high"), (EMBER, "muse-ember-1.1-free")]:
        passes_t = {t: sum(r["reward"] == 1.0 for r in by_arm[arm] if r["task"] == t) for t in tasks}
        wrong_t = collections.Counter(r["task"] for r in fc_rows_early if r["model"] == csv_model and r["answer"] == "wrong answer")
        ans_t = {t: passes_t[t] + wrong_t.get(t, 0) for t in tasks}
        iv = task_bootstrap(
            tasks,
            lambda ts, p=passes_t, a=ans_t: sum(p[t] for t in ts) / sum(a[t] for t in ts),
            seed=SEED, resamples=RESAMPLES,
        )
        print("conditional pass rate (workflow panel)", arm, iv, f"({sum(passes_t.values())}/{sum(ans_t.values())})")
        cond_ivs.append(iv)
    # Caps sit above the boxplot whisker tops (requests 86, cost $0.117, output rate 273)
    # so the top of each boxplot is visible instead of clipped at the axis edge; dots
    # above the cap are counted by trial_boxplots' "↑ N more".
    panels3 = [
        ("Solve rate", "reward", "{x:.0%}", None),
        ("Solve rate when answer returned", "conditional", "{x:.0%}", None),
        ("Cost per trial", "cost", "${x:.3f}", (0.15, 0.05)),
        ("Agent wall time per trial", "agent_wall_s", "{x:,.0f} s", (1800, 600)),
        ("Model requests per trial", "requests", "{x:.0f}", (100, 20)),
        ("tok/s per trial", "output_rate", "{x:.0f} tok/s", (300, 50)),
    ]
    def median_arrow(ax, y_deepseek, y_ember):
        """Tiny red arrow between the DeepSeek (left) and Muse Ember (right)
        bars/boxes, labelled with Ember / DeepSeek. It spans only the gap between
        them (bars end at |x|<=0.30, boxes at |x|<=0.275, trial dots jitter within
        ±0.21 of each centre), so it touches no bar, box, whisker or dot. Its angle
        is the display slope between the two centres snapped to the nearest 5°."""
        import math

        ratio = y_ember / y_deepseek
        y_mid = (y_deepseek + y_ember) / 2
        fig = ax.figure
        fig.canvas.draw()
        pos = ax.get_position()
        w_in = pos.width * fig.get_figwidth()
        h_in = pos.height * fig.get_figheight()
        x0, x1 = ax.get_xlim()
        y0, y1 = ax.get_ylim()
        dx_in = w_in / (x1 - x0)  # centres are at x=0 and x=1
        dy_in = (y_ember - y_deepseek) / (y1 - y0) * h_in
        angle = round(math.degrees(math.atan2(dy_in, dx_in)) / 5) * 5
        gap_dx_in = 0.32 / (x1 - x0) * w_in  # arrow spans x=0.34..0.66, centred on 0.5
        gap_dy = math.tan(math.radians(angle)) * gap_dx_in / h_in * (y1 - y0)
        ax.annotate(
            "", xy=(0.66, y_mid + gap_dy / 2), xytext=(0.34, y_mid - gap_dy / 2),
            arrowprops=dict(arrowstyle="-|>", color=plots.SLOTS[7], linewidth=1.3, shrinkA=0, shrinkB=0, zorder=5),
            zorder=5,
        )
        # Label offset along the arrow's upward normal, so it clears the slanted
        # segment at both ends of the text rather than sitting on the midpoint.
        nx, ny = -math.sin(math.radians(angle)), math.cos(math.radians(angle))
        ax.annotate(
            f"×{ratio:.2f}", xy=(0.5, y_mid), xytext=(nx * 10, ny * 10), textcoords="offset points",
            ha="center", va="bottom", fontsize=8.5, color=plots.SLOTS[7], fontweight="bold", zorder=6,
            bbox=dict(boxstyle="round,pad=0.18", facecolor=plots.SURFACE, alpha=0.65, edgecolor="none"),
        )

    for ax, (title, metric, tick_fmt, box) in zip(axes, panels3, strict=True):
        ax.set_title(title, loc="center", fontsize=13, pad=19)
        ax.set_axisbelow(True)
        ax.grid(axis="y")
        if box is None:
            ivs = cond_ivs if metric == "conditional" else [arm_ci(rows, arm, metric, **kw) for arm, _label, _color in order]
            ax.bar(
                range(len(order)), [iv.point for iv in ivs], width=0.60,
                color=[c for _a, _l, c in order],
                yerr=[[iv.point - iv.lo for iv in ivs], [iv.hi - iv.point for iv in ivs]],
                error_kw={"capsize": 5, "ecolor": plots.TEXT, "elinewidth": 1.3, "capthick": 1.3},
            )
            ax.set_ylim(0, 1)
            ax.yaxis.set_major_locator(MultipleLocator(0.2))
            for x, iv in enumerate(ivs):
                ax.annotate(f"{iv.point:.1%}", (x, iv.lo * 0.78), ha="center", va="center", fontsize=12, fontweight="bold")
            median_arrow(ax, ivs[0].point, ivs[1].point)

        else:
            cap, step = box
            groups = [
                [METRICS[metric].value(r) for r in rows if r["arm"] == arm and r["valid"]]
                for arm, _label, _color in order
            ]
            analyse.trial_boxplots(ax, groups, colors=[c for _a, _l, c in order], cap=cap, tick_step=step)
            median_arrow(ax, statistics.median(groups[0]), statistics.median(groups[1]))
        ax.set_xlabel("")  # as in analyse.workflow_summary: trial_boxplots sets one, the caption row replaces it
        ax.set_xlim(-0.48, len(order) - 1 + 0.48)
        ax.yaxis.set_major_formatter(StrMethodFormatter(tick_fmt))
        ax.set_xticks(range(len(order)), [label for _a, label, _c in order], fontsize=9)
        ax.tick_params(axis="x", length=0, pad=8)
    # Direct per-panel captions only; the generic boxplot caption goes below the
    # whole figure (after a gap) so it is stated once, not repeated per panel.
    analyse.panel_captions(
        fig, caption_axes,
        (
            "95% whole-task bootstrap CI",
            "Answer produced only: Ember 48/75, DeepSeek 63/98 — self-selected subset, not like-for-like.",
            "Muse Ember at list price (\\$0.07/\\$0.002/\\$0.35 per 1M), not its served \\$0.",
            "",
            "",
            "Rate = completion tokens / total request duration, TTFT included.",
        ),
    )
    fig.text(0.5, 0.05, "For box plots: " + analyse.BOXPLOT_CAPTION[0].lower() + analyse.BOXPLOT_CAPTION[1:],
             ha="center", va="top", fontsize=8.5, color=plots.TEXT_2)
    plots.save(fig, OUT / "workflow-summary")

    # Task heatmap: hrr_analysis.figures.task_heatmap verbatim (sorted by first arm's passes).
    figures.task_heatmap(
        rows, [EMBER, DEEPSEEK], OUT,
        note="Cell = passes out of 5. Tasks sorted by Ember passes, then name. " + SHORT_NOTE,
    )

    # Sensitivity of the paired pass-rate difference: dot_whisker over row subsets.
    self_killed = {"block-01-06-kv-store-grpc", "block-03-05-kv-store-grpc"}

    def sens(label, drop_tasks=(), drop_blocks=()):
        kept = [r for r in rows if r["task"] not in drop_tasks and r["_block"] not in drop_blocks]
        iv = paired_diff_ci(kept, EMBER, DEEPSEEK, "reward", **kw)
        print("sensitivity", label, iv)
        return plots.Item(label, iv, plots.SLOTS[1])

    plots.dot_whisker(
        [
            sens("All 100 trials"),
            sens("Excl. 2 self-killed kv trials (#299)", drop_blocks=self_killed),
            sens("Excl. kv-store task entirely", drop_tasks=("kv-store-grpc",)),
            sens("Excl. build-word2vec task", drop_tasks=("build-word2vec-pipeline",)),
            sens("Excl. word2vec + self-killed", drop_tasks=("build-word2vec-pipeline",), drop_blocks=self_killed),
        ],
        title="Sensitivity: pass-rate difference, Ember − DeepSeek (95% task-bootstrap CI)",
        xlabel="Difference (Ember − DeepSeek)",
        stem=OUT / "sensitivity",
        fmt=lambda v: f"{v + 0.0:+.3f}".replace("-0.000", "0.000"),
        reference=0.0,
        note=NOTE,
    )

    # Failure classes: composition of all 100 trials per model, the pass rate conditional
    # on producing an answer, and agent minutes by class. Classes come from the committed
    # failure-classes.csv (written on Isambard by scripts/classify_failures.py from the
    # tests' own output; no agent text). No existing primitive for panel A/C, so they use
    # plots' style constants and save(); panel B reuses plots._whiskers with intervals
    # from bootstrap.task_bootstrap.
    fc_path = ROOT / "analysis" / "ember-2.4.3" / "failure-classes.csv"
    fc_rows = list(csv.DictReader(fc_path.open()))
    print("failure classes:", collections.Counter(
        ("Ember" if r["model"].startswith("muse") else "DeepSeek", r["answer"], r["ended"]) for r in fc_rows))

    def fc_category(r):
        if r["answer"] == "wrong answer":
            return "Wrong answer"
        return {
            "agent ended its turn": "No answer — agent ended its turn",
            "time limit": "No answer — time limit",
        }.get(r["ended"], "No answer — crash/kill")

    # Segment order left→right: Passed, the no-answer classes by how the trial ended,
    # then Wrong answer on the right. Colours are muted/pastel versions of the semantic
    # scheme (green pass, orange/amber/grey no-answer, brick-red wrong answer), tuned
    # to sit with the workflow-summary pastels while keeping white segment labels legible.
    cats = ["Passed", "No answer — agent ended its turn", "No answer — time limit", "No answer — crash/kill", "Wrong answer"]
    cat_cols = ["#5da88a", "#e08a5a", "#d9a441", plots.REFERENCE, "#c75146"]
    fc_counts = {}
    for arm, csv_model in [(EMBER, "muse-ember-1.1-free"), (DEEPSEEK, "deepseek-v4.1-flash-high")]:
        cnt = collections.Counter(fc_category(r) for r in fc_rows if r["model"] == csv_model)
        cnt["Passed"] = sum(t["reward"] == 1.0 for t in by_arm[arm])
        fc_counts[arm] = cnt
        assert sum(cnt.values()) == 100, (arm, cnt)

    fig = plt.figure(figsize=(11, 6.2))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.4, 1], height_ratios=[1, 1.6], hspace=0.85, wspace=0.55)
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])

    def draw_outcome_bars(ax):
        """The two sideways bars: all 100 trials per model, split by outcome class."""
        for yi, arm in enumerate([DEEPSEEK, EMBER]):
            left = 0
            for c, col in zip(cats, cat_cols, strict=True):
                n = fc_counts[arm].get(c, 0)
                if n:
                    ax.barh(yi, n, left=left, color=col, edgecolor=plots.SURFACE, height=0.52)
                    if left + n >= 100 and n < 4:
                        # Final sliver(s) at the bar end: label just outside, in text colour.
                        ax.text(left + n + 0.8, yi, str(n), ha="left", va="center", color=plots.TEXT_2,
                                  fontweight="bold", fontsize=9)
                    else:
                        ax.text(left + n / 2, yi, str(n), ha="center", va="center", color="white",
                                  fontweight="bold", fontsize=10 if n >= 4 else 9)
                    left += n
        ax.set_yticks([0, 1], [f"DeepSeek\n({fc_counts[DEEPSEEK]['Passed']} passed)", f"Muse Ember\n({fc_counts[EMBER]['Passed']} passed)"])
        ax.set_xlim(0, 104)
        ax.set_xlabel("Trials (of 100)")
        ax.set_title("All 100 trials per model, by outcome class")
        ax.grid(axis="x")
        ax.set_axisbelow(True)
        for spine in ("top", "right", "left"):
            ax.spines[spine].set_visible(False)
        ax.tick_params(axis="y", length=0)

    draw_outcome_bars(ax_a)
    from matplotlib.patches import Patch

    ax_a.legend(
        handles=[Patch(color=c, label=l) for c, l in zip(cat_cols, cats, strict=True)],
        loc="upper center", bbox_to_anchor=(0.5, -0.42), fontsize=8.5, ncols=3, frameon=False,
    )

    # Conditional pass rate among answer-producing trials, per model.
    cond_items = []
    for arm, csv_model, col in [(EMBER, "muse-ember-1.1-free", plots.SLOTS[1]), (DEEPSEEK, "deepseek-v4.1-flash-high", plots.SLOTS[0])]:
        passes = {t: sum(r["reward"] == 1.0 for r in by_arm[arm] if r["task"] == t) for t in tasks}
        wrong = collections.Counter(r["task"] for r in fc_rows if r["model"] == csv_model and r["answer"] == "wrong answer")
        answer_trials = {t: passes[t] + wrong.get(t, 0) for t in tasks}
        iv = task_bootstrap(
            tasks,
            lambda ts, p=passes, a=answer_trials: sum(p[t] for t in ts) / sum(a[t] for t in ts),
            seed=SEED, resamples=RESAMPLES,
        )
        print("conditional pass rate", arm, iv, f"({sum(passes.values())}/{sum(answer_trials.values())})")
        cond_items.append(plots.Item(f"{arm} ({sum(passes.values())}/{sum(answer_trials.values())})", iv, col))
    plots._whiskers(ax_b, cond_items, lambda v: f"{v:.0%}", None)
    ax_b.set_title("Pass rate where an answer was produced", fontsize=9)
    ax_b.set_xlabel("Pass rate")

    # Agent minutes in failed trials, by model × answer class (log scale: times span 0.3–60 min).
    strip_rows = [
        (EMBER, "wrong answer", plots.SLOTS[1], "Ember wrong"),
        (EMBER, "no answer", plots.SLOTS[1], "Ember none"),
        (DEEPSEEK, "wrong answer", plots.SLOTS[0], "DeepSeek wrong"),
        (DEEPSEEK, "no answer", plots.SLOTS[0], "DeepSeek none"),
    ]
    csv_model_of = {EMBER: "muse-ember-1.1-free", DEEPSEEK: "deepseek-v4.1-flash-high"}
    rng = random.Random(0)
    ys = list(range(len(strip_rows)))[::-1]
    for y, (arm, answer, col, label) in zip(ys, strip_rows, strict=True):
        vals = [float(r["agent_min"]) for r in fc_rows if r["model"] == csv_model_of[arm] and r["answer"] == answer]
        ax_c.scatter(vals, [y + rng.uniform(-0.22, 0.22) for _ in vals], s=30, color=col, alpha=0.55, linewidths=0, zorder=3)
        ax_c.annotate(f"median {statistics.median(vals):.1f} min (n={len(vals)})", (1.0, y), xycoords=("axes fraction", "data"),
                      xytext=(6, 0), textcoords="offset points", va="center", fontsize=8, color=plots.TEXT_2)
    ax_c.set_yticks(ys, [label for _a, _an, _c, label in strip_rows])
    ax_c.set_ylim(-0.6, len(strip_rows) - 0.4)
    ax_c.tick_params(axis="y", length=0)
    ax_c.set_xscale("log")
    ax_c.set_xticks([0.5, 1, 2, 5, 10, 20, 60], ["0.5", "1", "2", "5", "10", "20", "60"])
    ax_c.set_xlim(0.35, 80)
    ax_c.set_xlabel("Agent minutes per failed trial (log scale)")
    ax_c.set_title("Agent minutes in failed trials, by class", fontsize=9)
    ax_c.grid(axis="x")
    ax_c.set_axisbelow(True)
    for spine in ("top", "right"):
        ax_c.spines[spine].set_visible(False)

    plots._footer(fig, "Conditional pass rates are on a self-selected subset — tasks where the model produced output — not a like-for-like accuracy comparison. Whole-task bootstrap, 10,000 resamples, seed 20261211.")
    plots.save(fig, OUT / "failure-classes")

    # The same two sideways outcome-class bars on their own, for use without the
    # conditional-rate and agent-minutes panels.
    fig, ax = plt.subplots(figsize=(11, 3.8))
    draw_outcome_bars(ax)
    from matplotlib.patches import Patch

    ax.legend(
        handles=[Patch(color=c, label=l) for c, l in zip(cat_cols, cats, strict=True)],
        loc="upper center", bbox_to_anchor=(0.5, -0.34), fontsize=9, ncols=3, frameon=False,
    )
    fig.subplots_adjust(bottom=0.38)
    plots._footer(fig, "No answer = required output absent when the tests ran.")
    plots.save(fig, OUT / "outcome-classes")

    # Drift monitor: daily say-hello probe medians for DeepSeek on 2.4.3 (same definition as
    # scripts/build_site_data.py's monitor on main), axes from zero.
    days = collections.defaultdict(list)
    for study in ("pilot-log-summary", "wave-1", "wave-2"):
        for bundle in sorted((ROOT / "evidence" / study).glob("block-*/*/")):
            if not bundle.is_dir():
                continue
            arms = {}
            for line in (bundle / "trials.jsonl").read_text().splitlines():
                t = json.loads(line)
                arms[t["trial"]] = t["arm"]
            with gzip.open(bundle / "proxy-requests.jsonl.gz", "rt") as f:
                for line in f:
                    r = json.loads(line)
                    if r["type"] != "request_start" or r["trial"] not in arms or arms[r["trial"]] != "oc-2.4.3":
                        continue
                    if r["upstream_status"] != "ok" or r.get("completion_tokens") is None:
                        continue
                    if not r["trial"].startswith("say-hello"):
                        continue
                    days[datetime.fromtimestamp(r["t"], UTC).date().isoformat()].append(r)
    xs = sorted(days)
    ns = [len(days[d]) for d in xs]

    def medians(fn):
        return [statistics.median(v for v in (fn(r) for r in days[d]) if v is not None) for d in xs]

    series = [
        ("Median time to first token (s)", medians(lambda r: r.get("first_chunk_s")), 1.7, lambda v: f"{v:.2f}"),
        ("Median output speed (tok/s)",
         medians(lambda r: r["completion_tokens"] / (r["duration_s"] - r["first_chunk_s"])
                 if r.get("first_chunk_s") is not None and r["duration_s"] - r["first_chunk_s"] >= 1 else None),
         145, lambda v: f"{v:.0f}"),
        ("Median completion tokens", medians(lambda r: float(r["completion_tokens"])), 65, lambda v: f"{v:.0f}"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.4), sharex=True)
    for ax, (title, vals, ymax, fmt) in zip(axes, series, strict=True):
        ax.plot(range(len(xs)), vals, marker="o", color=plots.SLOTS[0], linewidth=2, markersize=6,
                markeredgecolor=plots.SURFACE, markeredgewidth=1.5, zorder=3)
        for i, v in enumerate(vals):
            ax.annotate(fmt(v), (i, v), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8, color=plots.TEXT_2)
        ax.set_title(title, fontsize=9)
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        ax.set_ylim(0, ymax)
        ax.set_xticks(range(len(xs)), [d[5:] for d in xs])
        ax.set_xlim(-0.35, len(xs) - 0.65)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    fig.suptitle("Drift monitor: DeepSeek probe medians, 2–8 Dec 2026 — fluctuation, no trend (no data 3 Dec)",
                 x=0.01, ha="left", fontweight="bold", fontsize=10)
    fig.tight_layout()
    plots._footer(fig, f"Say-hello probe requests on OpenCode 2.4.3 (pilot + waves 1–2 evidence). Daily medians of successful requests; n per day (left→right): {', '.join(map(str, ns))}. Covers the DeepSeek wave dates only; Muse Ember ran 9–11 Dec.")
    plots.save(fig, OUT / "drift-monitor")
    print("wrote charts to", OUT)


if __name__ == "__main__":
    main()
