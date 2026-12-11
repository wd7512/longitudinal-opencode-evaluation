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
import gzip
import importlib.util
import json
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
from hrr_analysis.bootstrap import arm_ci, paired_diff_ci, ratio_ci  # noqa: E402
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
    "Between-run comparison, not interleaved: Muse Ember 1.1 (default reasoning level) on OpenCode 2.4.3, 9–11 Dec 2026; "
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
            plots.Item("Muse Ember 1.1 (default reasoning level)", arm_ci(rows, EMBER, "reward", **kw), plots.SLOTS[1]),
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
    # panel_captions), five panels. The cost panel prices Ember at list (see above);
    # every per-trial panel says so in its title.
    fig, (axes, caption_axes) = plt.subplots(2, 5, figsize=(20, 5.6), height_ratios=(5, 1.3), layout="constrained")
    order = [(DEEPSEEK, "DeepSeek\n(high)", analyse.COLORS[0]), (EMBER, "Muse Ember\n(default reasoning level)", analyse.COLORS[1])]
    # Caps sit above the boxplot whisker tops (requests 86, cost $0.117, output rate 273)
    # so the top of each boxplot is visible instead of clipped at the axis edge; dots
    # above the cap are counted by trial_boxplots' "↑ N more".
    panels3 = [
        ("Solve rate", "reward", "{x:.0%}", None),
        ("Agent wall time per trial", "agent_wall_s", "{x:,.0f} s", (1800, 600)),
        ("Model requests per trial", "requests", "{x:.0f}", (100, 20)),
        ("Cost per trial", "cost", "${x:.3f}", (0.15, 0.05)),
        ("tok/s per trial", "output_rate", "{x:.0f} tok/s", (300, 50)),
    ]
    for ax, (title, metric, tick_fmt, box) in zip(axes, panels3, strict=True):
        ax.set_title(title, loc="center", fontsize=13, pad=19)
        ax.set_axisbelow(True)
        ax.grid(axis="y")
        if box is None:
            ivs = [arm_ci(rows, arm, metric, **kw) for arm, _label, _color in order]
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
        else:
            cap, step = box
            groups = [
                [METRICS[metric].value(r) for r in rows if r["arm"] == arm and r["valid"]]
                for arm, _label, _color in order
            ]
            analyse.trial_boxplots(ax, groups, colors=[c for _a, _l, c in order], cap=cap, tick_step=step)
        ax.set_xlabel("")  # as in analyse.workflow_summary: trial_boxplots sets one, the caption row replaces it
        ax.set_xlim(-0.48, len(order) - 1 + 0.48)
        ax.yaxis.set_major_formatter(StrMethodFormatter(tick_fmt))
        ax.set_xticks(range(len(order)), [label for _a, label, _c in order], fontsize=9)
        ax.tick_params(axis="x", length=0, pad=8)
    analyse.panel_captions(
        fig, caption_axes,
        (
            "95% whole-task bootstrap CI",
            analyse.BOXPLOT_CAPTION,
            analyse.BOXPLOT_CAPTION,
            analyse.BOXPLOT_CAPTION + " Muse Ember at list price (\\$0.07/\\$0.002/\\$0.35 per 1M), not its served \\$0.",
            analyse.BOXPLOT_CAPTION + " Rate = completion tokens / total request duration, TTFT included (HRR output_rate_tokens_per_s).",
        ),
    )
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

    # Failure modes (no existing primitive; style constants from hrr_analysis.plots).
    def kind(t):
        labels = t["labels"] or []
        if "timed_out" in labels:
            return "Timed out"
        if "oom_killed" in labels or t["oom_source"]:
            return "OOM-killed"
        if "exit_nonzero" in labels:
            return "Exit non-zero"
        return "Finished, wrong result"

    cats = ["Finished, wrong result", "Timed out", "Exit non-zero", "OOM-killed"]
    cat_cols = [plots.REFERENCE, plots.SLOTS[3], plots.SLOTS[7], plots.SLOTS[7]]
    fig, ax = plt.subplots(figsize=(8.5, 2.9))
    for yi, (name, arm_rows) in enumerate([(DEEPSEEK, by_arm[DEEPSEEK]), (EMBER, by_arm[EMBER])]):
        fails = [t for t in arm_rows if t["reward"] != 1.0]
        cnt = collections.Counter(kind(t) for t in fails)
        left = 0
        for c, col in zip(cats, cat_cols, strict=True):
            n = cnt.get(c, 0)
            if n:
                ax.barh(yi, n, left=left, color=col, edgecolor=plots.SURFACE, height=0.52)
                ax.text(left + n / 2, yi, str(n), ha="center", va="center", color="white", fontweight="bold", fontsize=10)
                left += n
        med = statistics.median(t["agent_wall_s"] for t in fails) / 60
        ax.text(left + 0.7, yi, f"median failed trial {med:.1f} min", va="center", fontsize=9, color=plots.TEXT_2)
    ax.set_yticks([0, 1], ["DeepSeek\n(37 failures)", "Muse Ember\n(52 failures)"])
    ax.set_xlim(0, 64)
    ax.set_xlabel("Failed trials (of 100)")
    ax.set_title("How each model fails (labels from trials.jsonl)")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="y", length=0)
    from matplotlib.patches import Patch

    ax.legend(
        handles=[Patch(color=c, label=l) for c, l in zip(cat_cols, cats, strict=True)],
        loc="center right", bbox_to_anchor=(0.99, 0.42), fontsize=8.5, ncols=2, frameon=False,
    )
    plots._footer(fig, "Finished wrong = no timed_out / exit_nonzero / oom_killed label. Ember's 2 exit-nonzero are the kv-store #299 self-kills; DeepSeek's 1 OOM-killed is the wave-2 dacode watchdog kill.")
    plots.save(fig, OUT / "failure-modes")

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
