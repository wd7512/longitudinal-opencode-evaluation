#!/usr/bin/env python3
"""
Longitudinal harness research — task-screening analysis of the public
Harness Leaderboard export (v0.1.12) for DeepSeek V4.1 Flash.

Inputs : data/trials.csv, data/cells.csv
Outputs: data/*.csv (tables), charts/*.png, reports/*

Design note
-----------
Every task has 84 scored trials = 14 harnesses x 2 efforts (low/high) x 3 attempts.
Verdicts are pass / fail / infra-excluded. infra-excluded are dropped from rates
and reported separately.

"Variance across DS V4.1 Flash" is measured on two axes:
  * between-harness discrimination  (sd_adj, range, chi-square)
  * within-cell run-to-run flakiness (flip_rate: mixed pass/fail among 3 attempts)
Both are reported; only the first is used for harness-sensitivity ranking.
"""

import json
import hashlib
import numpy as np
import pandas as pd
from scipy import stats

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

MODEL = "deepseek-ai/DeepSeek-V4.1-Flash"
DATA = ".cache/leaderboard"
CHARTS = "analysis/task-screening/charts/measured"

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------

def wilson_ci(k, n, z=1.96):
    """Wilson score interval for a binomial proportion."""
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def pct(x):
    return f"{100*x:.1f}%"


def difficulty_band(p):
    """Full credit across a broad informative band, taper at floor/ceiling."""
    if 0.25 <= p <= 0.85:
        return 1.0
    if p < 0.25:
        return max(0.0, p / 0.25)
    return max(0.0, (1 - p) / 0.15)


def human_tokens(x):
    if pd.isna(x):
        return "—"
    for unit, div in (("B", 1e9), ("M", 1e6), ("k", 1e3)):
        if abs(x) >= div:
            return f"{x/div:.1f}{unit}"
    return f"{x:.0f}"


# ----------------------------------------------------------------------------
# load + validate
# ----------------------------------------------------------------------------

def load():
    import os
    src = f"{DATA}/trials.csv" if os.path.exists(f"{DATA}/trials.csv") else f"{DATA}/trials.csv.gz"
    trials = pd.read_csv(src, low_memory=False)
    cells = pd.read_csv(f"{DATA}/cells.csv", low_memory=False)
    return trials, cells


def build_scored(trials):
    d = trials[trials.model == MODEL].copy()
    d["passed"] = (d.verdict == "pass").astype(int)
    scored = d[d.verdict != "infra-excluded"].copy()
    return d, scored


# ----------------------------------------------------------------------------
# per-task statistics
# ----------------------------------------------------------------------------

def bh_fdr(pvals):
    """Benjamini-Hochberg adjusted q-values; NaN-safe."""
    p = np.asarray(pvals, dtype=float)
    q = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    pv = p[ok]
    n = len(pv)
    if n == 0:
        return q
    order = np.argsort(pv)
    ranked = pv[order]
    adj = ranked * n / np.arange(1, n + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    adj = np.clip(adj, 0, 1)
    out = np.empty(n)
    out[order] = adj
    q[ok] = out
    return q


def task_statistics(d, scored):
    rows = []
    for (bench, task), g in scored.groupby(["benchmark", "task"], sort=False):
        n = len(g)
        k = int(g.passed.sum())
        p = k / n
        lo, hi = wilson_ci(k, n)
        allg = d[(d.benchmark == bench) & (d.task == task)]
        n_att = len(allg)
        k_att = int(allg.passed.sum())

        # per-effort
        eff = g.groupby("effort").passed.agg(["size", "mean"])
        p_low = eff.loc["low", "mean"] if "low" in eff.index else np.nan
        p_high = eff.loc["high", "mean"] if "high" in eff.index else np.nan

        # per-harness pass rate (pooled over efforts; 6 trials each)
        hb = g.groupby("harness").passed.agg(["size", "sum", "mean"])
        n_h = len(hb)
        p_h = hb["mean"].values
        v_obs = np.var(p_h, ddof=1) if n_h > 1 else 0.0
        pbar = p_h.mean()
        v_null = pbar * (1 - pbar) / 6.0  # sampling variance of each 6-trial mean
        v_adj = max(0.0, v_obs - v_null)
        sd_adj = np.sqrt(v_adj)
        spread = float(p_h.max() - p_h.min()) if n_h else np.nan
        best_h = hb["mean"].idxmax() if n_h else None
        worst_h = hb["mean"].idxmin() if n_h else None

        # chi-square harness association (2 x H)
        table = np.vstack([hb["sum"].values, (hb["size"] - hb["sum"]).values])
        table = table[:, table.sum(axis=0) > 0]
        if table.shape[1] > 1 and 0 < k < n:
            chi2, pval, dof, _ = stats.chi2_contingency(table, correction=False)
            cramers_v = np.sqrt(chi2 / (n * (table.shape[1] - 1)))
        else:
            chi2, pval, cramers_v = np.nan, np.nan, 0.0

        # within-cell flakiness: cells of 3 attempts with mixed outcomes
        cell = g.groupby(["harness", "effort"]).passed.agg(["size", "sum"])
        mixed = ((cell["sum"] > 0) & (cell["sum"] < cell["size"])).mean()

        # task-level infra-exclusion
        inf = d[(d.benchmark == bench) & (d.task == task)]
        infra_rate = (inf.verdict == "infra-excluded").mean()

        toks = g.tokens.dropna()
        csts = g.cost_usd.dropna()
        times = g.trial_s.dropna()

        rows.append(dict(
            benchmark=bench, task=task,
            n_scored=n, n_pass=k, n_fail=n - k, pass_rate=p,
            n_attempted=n_att, pass_rate_infra_fail=k_att / n_att,
            ci_low=lo, ci_high=hi,
            pass_rate_low=p_low, pass_rate_high=p_high,
            effort_gap=(p_high - p_low) if pd.notna(p_high) and pd.notna(p_low) else np.nan,
            n_harnesses=n_h,
            harness_sd=float(np.std(p_h, ddof=1)),
            harness_sd_adj=sd_adj,
            harness_range=spread,
            best_harness=best_h, worst_harness=worst_h,
            chi2=chi2, chi2_p=pval, cramers_v=cramers_v,
            flip_rate=mixed,
            infra_rate=infra_rate,
            tokens_median=float(toks.median()) if len(toks) else np.nan,
            tokens_mean=float(toks.mean()) if len(toks) else np.nan,
            tokens_p90=float(toks.quantile(0.9)) if len(toks) else np.nan,
            tokens_total=float(toks.sum()) if len(toks) else np.nan,
            cost_median=float(csts.median()) if len(csts) else np.nan,
            cost_total=float(csts.sum()) if len(csts) else np.nan,
            trial_s_median=float(times.median()) if len(times) else np.nan,
            mid_score=1 - abs(p - 0.5) / 0.5,
            difficulty_band=difficulty_band(p),
        ))
    df = pd.DataFrame(rows)
    df["chi2_q"] = bh_fdr(df["chi2_p"].values)
    df["harness_significant"] = df["chi2_q"] < 0.05

    # ---- suitability composite (transparent components) ----
    def pct_rank(s):
        return s.rank(pct=True)

    df["c_discrimination"] = pct_rank(df["harness_sd_adj"])
    df["c_difficulty"] = df["difficulty_band"].clip(0, 1)
    df["c_reliability"] = 1 - df["infra_rate"]
    df["c_determinism"] = 1 - df["flip_rate"]
    # token feasibility relative to the task's own benchmark
    df["c_tokens"] = 1 - df.groupby("benchmark")["tokens_p90"].transform(pct_rank)

    W = dict(c_discrimination=0.45, c_difficulty=0.20,
             c_reliability=0.15, c_determinism=0.10, c_tokens=0.10)
    df["suitability_score"] = sum(df[k] * w for k, w in W.items())
    df["suitability_rank"] = df["suitability_score"].rank(ascending=False, method="min").astype(int)
    df = df.sort_values("suitability_score", ascending=False).reset_index(drop=True)
    return df


# ----------------------------------------------------------------------------
# per-harness statistics
# ----------------------------------------------------------------------------

def harness_statistics(d, scored):
    rows = []
    for (h, b, e), g in scored.groupby(["harness", "benchmark", "effort"]):
        n = len(g); k = int(g.passed.sum())
        lo, hi = wilson_ci(k, n)
        toks = g.tokens.dropna(); csts = g.cost_usd.dropna()
        allg = d[(d.harness == h) & (d.benchmark == b) & (d.effort == e)]
        inp = float(g.input_tokens.mean()); cac = float(g.cached_tokens.mean())
        out = float(g.output_tokens.mean())
        rows.append(dict(
            harness=h, benchmark=b, effort=e,
            n=n, n_pass=k, n_fail=n - k, pass_rate=k / n,
            ci_low=lo, ci_high=hi,
            tokens_mean=float(toks.mean()), tokens_median=float(toks.median()),
            tokens_p90=float(toks.quantile(0.9)),
            input_mean=inp, cached_mean=cac, uncached_mean=inp - cac, output_mean=out,
            cached_share=float(cac / inp) if inp else np.nan,
            output_share=float(out / (inp + out)) if (inp + out) else np.nan,
            cost_per_trial=float(csts.mean()),
            cost_per_pass=float(csts.sum() / k) if k else np.nan,
            calls_mean=float(g.calls.mean()),
            agent_s_mean=float(g.agent_s.mean()),
            trial_s_median=float(g.trial_s.median()),
            infra_rate=float((allg.verdict == "infra-excluded").mean()),
        ))
    return pd.DataFrame(rows)


def harness_overall(d, scored):
    rows = []
    for h, g in scored.groupby("harness"):
        n = len(g); k = int(g.passed.sum())
        lo, hi = wilson_ci(k, n)
        toks = g.tokens.dropna(); csts = g.cost_usd.dropna()
        allg = d[d.harness == h]
        inp = float(g.input_tokens.mean()); cac = float(g.cached_tokens.mean())
        out = float(g.output_tokens.mean())
        rows.append(dict(
            harness=h, harness_version=allg.harness_version.iloc[0],
            n=n, n_pass=k, n_fail=n - k, pass_rate=k / n,
            pass_rate_infra_fail=float(allg.passed.mean()),
            ci_low=lo, ci_high=hi,
            infra_rate=float((allg.verdict == "infra-excluded").mean()),
            tokens_mean=float(toks.mean()), tokens_median=float(toks.median()),
            tokens_p90=float(toks.quantile(0.9)), tokens_total=float(toks.sum()),
            input_mean=inp, cached_mean=cac, uncached_mean=inp - cac, output_mean=out,
            cached_share=float(cac / inp) if inp else np.nan,
            output_share=float(out / (inp + out)) if (inp + out) else np.nan,
            cost_per_trial=float(csts.mean()),
            cost_per_pass=float(csts.sum() / k) if k else np.nan,
            calls_mean=float(g.calls.mean()),
            agent_s_mean=float(g.agent_s.mean()),
            trial_s_median=float(g.trial_s.median()),
            passes_per_dollar=float(k / csts.sum()) if csts.sum() else np.nan,
        ))
    return pd.DataFrame(rows).sort_values("pass_rate", ascending=False).reset_index(drop=True)


def benchmark_summary(ts, scored):
    rows = []
    for b, g in ts.groupby("benchmark"):
        s = scored[scored.benchmark == b]
        inp = s.input_tokens.sum(); cac = s.cached_tokens.sum(); out = s.output_tokens.sum()
        rows.append(dict(
            benchmark=b, n_tasks=len(g),
            pass_rate_mean=float(g.pass_rate.mean()),
            pass_rate_median=float(g.pass_rate.median()),
            mid_band_tasks=int(g.pass_rate.between(0.35, 0.65).sum()),
            saturated_tasks=int(((g.pass_rate <= 0.01) | (g.pass_rate >= 0.99)).sum()),
            mean_harness_sd_adj=float(g.harness_sd_adj.mean()),
            significant_tasks=int(g.harness_significant.sum()),
            mean_flip_rate=float(g.flip_rate.mean()),
            mean_infra_rate=float(g.infra_rate.mean()),
            median_tokens=float(g.tokens_median.median()),
            p90_tokens=float(g.tokens_p90.median()),
            median_cost=float(g.cost_median.median()),
            median_trial_s=float(g.trial_s_median.median()),
            cached_share=float(cac / inp) if inp else np.nan,
            output_share=float(out / (inp + out)) if (inp + out) else np.nan,
            tokens_per_solve=float(s.tokens.sum() / s.passed.sum()) if s.passed.sum() else np.nan,
            cost_per_solve=float(s.cost_usd.sum() / s.passed.sum()) if s.passed.sum() else np.nan,
        ))
    return pd.DataFrame(rows)


def task_harness_matrix(scored, task_stats):
    """Pass rate per task x harness, plus pass/total counts."""
    rate = scored.pivot_table(index=["benchmark", "task"], columns="harness",
                              values="passed", aggfunc="mean")
    cnt = scored.pivot_table(index=["benchmark", "task"], columns="harness",
                             values="passed", aggfunc=["sum", "size"])
    order = task_stats.set_index(["benchmark", "task"]).index
    rate = rate.reindex(order)
    return rate, cnt


# ----------------------------------------------------------------------------
# effort comparison
# ----------------------------------------------------------------------------

def effort_table(scored):
    g = scored.groupby(["benchmark", "task", "effort"]).passed.agg(["size", "mean"]).reset_index()
    w = g.pivot(index=["benchmark", "task"], columns="effort", values="mean").reset_index()
    w.columns.name = None
    tok = scored.groupby(["benchmark", "task", "effort"]).tokens.median().reset_index()
    tw = (tok.pivot(index=["benchmark", "task"], columns="effort", values="tokens")
          .rename(columns={"low": "tokens_low", "high": "tokens_high"})
          .reset_index())
    w = w.merge(tw, on=["benchmark", "task"])
    w["effort_gap_pp"] = (w["high"] - w["low"]) * 100
    w["token_ratio_high_low"] = w["tokens_high"] / w["tokens_low"]
    return w


# ----------------------------------------------------------------------------
# recommended panel
# ----------------------------------------------------------------------------

def recommend(ts, n_ds=8, n_tb=8):
    core, sanity = [], []
    for b, n in (("deep-swe", n_ds), ("terminal-bench-2.1", n_tb)):
        full = ts[ts.benchmark == b]
        cand = full.sort_values("suitability_score", ascending=False)
        cand = cand[(cand.pass_rate.between(0.10, 0.95)) & (cand.infra_rate <= 0.25)]
        core += cand.head(n).task.tolist()
        clean = full[full.infra_rate <= 0.15]          # reliable anchors only
        ceil = clean[clean.pass_rate >= 0.95].nlargest(1, "pass_rate")
        floor = clean[clean.pass_rate <= 0.15].nsmallest(1, "pass_rate")
        if ceil.empty:
            ceil = clean.nlargest(1, "pass_rate")
        if floor.empty:
            floor = clean.nsmallest(1, "pass_rate")
        sanity += ceil.task.tolist() + floor.task.tolist()
    out = ts[ts.task.isin(core + sanity)].copy()
    out["panel_role"] = np.where(out.task.isin(sanity), "sanity", "core")
    return out.sort_values(["panel_role", "benchmark", "suitability_score"],
                           ascending=[True, True, False])


# ----------------------------------------------------------------------------
# charts
# ----------------------------------------------------------------------------

PALETTE = {"deep-swe": "#3b6ea5", "terminal-bench-2.1": "#c0582b"}
plt.rcParams.update({
    "figure.dpi": 120, "savefig.dpi": 200,
    "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.labelsize": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6,
    "figure.facecolor": "white", "axes.facecolor": "white",
})


def chart_passrate_distribution(ts):
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bins = np.linspace(0, 1, 21)
    for b in ts.benchmark.unique():
        ax.hist(ts[ts.benchmark == b].pass_rate, bins=bins, alpha=0.65,
                label=f"{b} (n={len(ts[ts.benchmark==b])})", color=PALETTE[b],
                edgecolor="white", linewidth=0.6)
    ax.axvspan(0.35, 0.65, color="#888888", alpha=0.10, zorder=0)
    ax.axvline(0.5, color="#444444", ls="--", lw=1)
    ax.set_xlabel("Pooled pass rate (84 scored trials per task)")
    ax.set_ylabel("Number of tasks")
    ax.set_title("Task difficulty distribution — DeepSeek V4.1 Flash, 14 harnesses")
    ax.legend(frameon=False, fontsize=8.5)
    ax.text(0.5, ax.get_ylim()[1]*0.94, "preferred band 0.35–0.65",
            ha="center", fontsize=8.5, color="#555555")
    fig.tight_layout(); fig.savefig(f"{CHARTS}/01_task_passrate_distribution.png"); plt.close(fig)


def chart_harness_passrate(ho):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ho = ho.sort_values("pass_rate")
    y = np.arange(len(ho))
    err = np.vstack([ho.pass_rate - ho.ci_low, ho.ci_high - ho.pass_rate])
    ax.errorbar(ho.pass_rate, y, xerr=err, fmt="o", color="#2b2b2b",
                ecolor="#888888", elinewidth=1.2, capsize=3, ms=6)
    for yi, (_, r) in zip(y, ho.iterrows()):
        ax.text(r.pass_rate, yi + 0.22, f"{100*r.pass_rate:.1f}",
                ha="center", va="bottom", fontsize=8)
    ax.set_yticks(y, ho.harness)
    ax.set_xlabel("Pass rate (all tasks, low+high effort pooled), 95% Wilson CI")
    ax.set_title("Harness pass rate — DeepSeek V4.1 Flash")
    ax.set_xlim(0.55, 0.78)
    ax.grid(axis="y", alpha=0)
    fig.tight_layout(); fig.savefig(f"{CHARTS}/02_harness_passrate_ci.png"); plt.close(fig)


def chart_heatmap(rate, ts, top_n=45):
    """Readable heatmap of the most discriminative tasks + full appendix view."""
    cmap = LinearSegmentedColormap.from_list("rg", ["#7a1f1f", "#f2f2f2", "#1f5c7a"])

    # --- readable: top discriminative tasks ---
    top = ts.sort_values("harness_sd_adj", ascending=False).head(top_n)
    order = top[["benchmark", "task"]].apply(tuple, axis=1).tolist()
    mat = rate.reindex(order)
    horder = rate.mean().sort_values(ascending=False).index
    mat = mat[horder]
    fig, ax = plt.subplots(figsize=(9.5, 12))
    im = ax.imshow(mat.values, aspect="auto", cmap=cmap, vmin=0, vmax=1)
    ax.set_xticks(range(mat.shape[1]), mat.columns, rotation=45, ha="left", fontsize=8.5)
    labels = [f"{t}  ({b.split('-')[0]})" for b, t in mat.index]
    ax.set_yticks(range(mat.shape[0]), labels, fontsize=7.2)
    ax.set_title(f"Task × harness pass rate — {top_n} most discriminative tasks")
    ax.set_xticks(np.arange(-.5, mat.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-.5, mat.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=0.6)
    ax.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("pass rate")
    fig.tight_layout(); fig.savefig(f"{CHARTS}/03_task_harness_heatmap_top.png"); plt.close(fig)

    # --- appendix: all tasks, ordered, no readable labels ---
    order = ts.sort_values(["benchmark", "pass_rate"], ascending=[True, True])[
        ["benchmark", "task"]].apply(tuple, axis=1).tolist()
    full = rate.reindex(order)[horder]
    fig, ax = plt.subplots(figsize=(8, 14))
    im = ax.imshow(full.values, aspect="auto", cmap=cmap, vmin=0, vmax=1)
    ax.set_xticks(range(full.shape[1]), full.columns, rotation=45, ha="left", fontsize=8)
    ax.set_yticks([])
    ax.set_ylabel(f"{len(full)} tasks, sorted by pooled difficulty "
                  "(deep-swe top, terminal-bench bottom)")
    ax.set_title("Full task × harness pass-rate matrix")
    ds_n = sum(1 for b, _ in full.index if b == "deep-swe")
    ax.axhline(ds_n - 0.5, color="black", lw=1.2)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("pass rate")
    fig.tight_layout(); fig.savefig(f"{CHARTS}/03b_task_harness_heatmap_full.png"); plt.close(fig)


def chart_variance_scatter(ts, rec_tasks):
    fig, ax = plt.subplots(figsize=(9, 5.4))
    for b in ts.benchmark.unique():
        sub = ts[ts.benchmark == b]
        sizes = 18 + 70 * (sub.tokens_p90 / ts.tokens_p90.max()) ** 0.5
        ax.scatter(sub.pass_rate, sub.harness_sd_adj, s=sizes, alpha=0.6,
                   color=PALETTE[b], edgecolor="white", linewidth=0.5, label=b)
    r = ts[ts.task.isin(rec_tasks)]
    ax.scatter(r.pass_rate, r.harness_sd_adj, s=90, facecolors="none",
               edgecolors="#111111", linewidths=1.4, label="recommended panel")
    ax.axvspan(0.35, 0.65, color="#888888", alpha=0.10, zorder=0)
    ax.set_xlabel("Pooled pass rate (difficulty)")
    ax.set_ylabel("Noise-adjusted between-harness SD of pass rate")
    ax.set_title("Which tasks discriminate between harnesses?")
    ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout(); fig.savefig(f"{CHARTS}/04_task_variance_scatter.png"); plt.close(fig)


def chart_tokens(ts):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=False)
    for ax, b in zip(axes, ["terminal-bench-2.1", "deep-swe"]):
        sub = ts[ts.benchmark == b]
        ax.hist(np.log10(sub.tokens_median), bins=18, color=PALETTE[b],
                alpha=0.8, edgecolor="white")
        ax.set_title(b)
        ax.set_xlabel("log10 median tokens per trial")
        ax.set_ylabel("Number of tasks")
        med = sub.tokens_median.median()
        ax.axvline(np.log10(med), color="black", ls="--", lw=1)
        ax.text(np.log10(med), ax.get_ylim()[1]*0.92,
                f"median {human_tokens(med)}", fontsize=8, ha="center")
    fig.suptitle("Per-task token demand — DeepSeek V4.1 Flash", fontweight="bold")
    fig.tight_layout(); fig.savefig(f"{CHARTS}/05_task_token_demand.png"); plt.close(fig)


def chart_harness_tokens(hs):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for ax, b in zip(axes, ["terminal-bench-2.1", "deep-swe"]):
        sub = hs[hs.benchmark == b].pivot_table(index="harness", columns="effort",
                                                values="tokens_mean")
        sub = sub.sort_values("low")
        y = np.arange(len(sub)); h = 0.38
        ax.barh(y - h/2, sub["low"], height=h, color="#7fa8c9", label="low effort")
        ax.barh(y + h/2, sub["high"], height=h, color="#2f5f86", label="high effort")
        ax.set_yticks(y, sub.index, fontsize=8)
        ax.set_xscale("log")
        ax.set_xlabel("Mean tokens per trial (log scale)")
        ax.set_title(b)
        ax.grid(axis="y", alpha=0)
        if b == "terminal-bench-2.1":
            ax.legend(frameon=False, fontsize=8)
    fig.suptitle("Token expenditure by harness and reasoning effort", fontweight="bold")
    fig.tight_layout(); fig.savefig(f"{CHARTS}/06_harness_tokens.png"); plt.close(fig)


def chart_token_breakdown(hs):
    """100% composition is the only valid stacked view across orders of magnitude."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
    for ax, b in zip(axes, ["terminal-bench-2.1", "deep-swe"]):
        sub = hs[(hs.benchmark == b) & (hs.effort == "high")].set_index("harness")
        sub = sub.sort_values("tokens_mean")
        total = sub.input_mean + sub.output_mean
        unc = sub.uncached_mean / total
        cac = sub.cached_mean / total
        out = sub.output_mean / total
        ax.barh(sub.index, unc, color="#c9dced", label="uncached input")
        ax.barh(sub.index, cac, left=unc, color="#f0b46a", label="cached input")
        ax.barh(sub.index, out, left=unc + cac, color="#3b6ea5", label="output")
        ax.set_xlim(0, 1)
        ax.set_xlabel("Share of mean tokens per trial")
        ax.set_title(f"{b}\n(total: {human_tokens(sub.tokens_mean.median())} median)")
        ax.grid(axis="y", alpha=0)
        if b == "terminal-bench-2.1":
            ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.suptitle("Token composition (high effort)", fontweight="bold")
    fig.tight_layout(); fig.savefig(f"{CHARTS}/07_token_breakdown.png"); plt.close(fig)


def chart_cost_pareto(ho):
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    ax.scatter(ho.cost_per_pass, ho.pass_rate, s=60, color="#2b2b2b", zorder=3)
    # stagger labels to avoid collisions among near-identical points
    ho2 = ho.sort_values("pass_rate", ascending=False).reset_index(drop=True)
    for i, r in ho2.iterrows():
        dy = 9 if i % 2 == 0 else -13
        ha = "left" if r.cost_per_pass < ho.cost_per_pass.median() else "right"
        dx = 6 if ha == "left" else -6
        ax.annotate(r.harness, (r.cost_per_pass, r.pass_rate),
                    textcoords="offset points", xytext=(dx, dy),
                    ha=ha, fontsize=8)
    # Pareto frontier (min cost, max pass)
    s = ho.sort_values("cost_per_pass")
    best = -1; frontier = []
    for _, r in s.iterrows():
        if r.pass_rate > best:
            best = r.pass_rate; frontier.append(r)
    fx = [r.cost_per_pass for r in frontier]; fy = [r.pass_rate for r in frontier]
    ax.plot(fx, fy, "--", color="#c0582b", lw=1.4, label="Pareto frontier")
    ax.set_xlabel("Cost per successful trial (USD)")
    ax.set_ylabel("Pass rate")
    ax.set_title("Cost–quality frontier — DeepSeek V4.1 Flash")
    ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout(); fig.savefig(f"{CHARTS}/08_cost_pareto.png"); plt.close(fig)


def chart_infra(d):
    piv = (d.assign(infra=(d.verdict == "infra-excluded"))
             .groupby(["harness", "benchmark"]).infra.mean().unstack() * 100)
    piv = piv.sort_values("deep-swe", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5.2))
    y = np.arange(len(piv)); h = 0.38
    ax.barh(y - h/2, piv["deep-swe"], height=h, color=PALETTE["deep-swe"], label="deep-swe")
    ax.barh(y + h/2, piv["terminal-bench-2.1"], height=h,
            color=PALETTE["terminal-bench-2.1"], label="terminal-bench-2.1")
    ax.set_yticks(y, piv.index)
    ax.set_xlabel("Infra-excluded trials (% of all attempted)")
    ax.set_title("Infrastructure failure rate by harness")
    ax.legend(frameon=False, fontsize=8.5)
    ax.grid(axis="y", alpha=0)
    fig.tight_layout(); fig.savefig(f"{CHARTS}/09_infra_failure.png"); plt.close(fig)


def chart_effort(et):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    ax = axes[0]
    for b in et.benchmark.unique():
        sub = et[et.benchmark == b]
        ax.scatter(sub["low"], sub["high"], s=16, alpha=0.6, color=PALETTE[b], label=b)
    ax.plot([0, 1], [0, 1], ls="--", color="#555555", lw=1)
    ax.set_xlabel("Low-effort pass rate"); ax.set_ylabel("High-effort pass rate")
    ax.set_title("Effort effect on accuracy (per task)")
    ax.legend(frameon=False, fontsize=8)
    ax = axes[1]
    ax.hist(np.log10(et.token_ratio_high_low.dropna()), bins=25, color="#555555", alpha=0.8)
    ax.axvline(0, color="black", ls="--", lw=1)
    ax.set_xlabel("log10(high/low median tokens)")
    ax.set_ylabel("Tasks")
    ax.set_title("Effort effect on token demand")
    fig.tight_layout(); fig.savefig(f"{CHARTS}/10_effort_effect.png"); plt.close(fig)


def chart_pass_fail_all(ts):
    """Every task's pass / fail / infra composition, for the appendix."""
    d = ts.sort_values(["benchmark", "pass_rate"], ascending=[True, False]).reset_index(drop=True)
    n_infra = d.n_attempted - d.n_scored
    fig, ax = plt.subplots(figsize=(10, 28))
    y = np.arange(len(d))
    ax.barh(y, d.n_pass, color="#2f6f9f", height=0.82, label="pass")
    ax.barh(y, d.n_fail, left=d.n_pass, color="#b5483a", height=0.82, label="fail")
    ax.barh(y, n_infra, left=d.n_scored, color="#b9b9b9", height=0.82, label="infra-excluded")
    ax.set_yticks(y, d.task, fontsize=3.6)
    ax.invert_yaxis()
    ax.set_xlabel("Attempted trials per task")
    ax.set_title("Pass / fail / infra-excluded composition — all 198 tasks")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ds_n = int((d.benchmark == "deep-swe").sum())
    ax.axhline(ds_n - 0.5, color="black", lw=1.1)
    ax.text(ax.get_xlim()[1] * 0.99, ds_n / 2, "DeepSWE", rotation=90,
            va="center", ha="right", fontsize=11, alpha=0.5)
    ax.text(ax.get_xlim()[1] * 0.99, ds_n + (len(d) - ds_n) / 2, "Terminal-Bench 2.1",
            rotation=90, va="center", ha="right", fontsize=11, alpha=0.5)
    ax.grid(axis="y", alpha=0)
    fig.tight_layout(); fig.savefig(f"{CHARTS}/13_pass_fail_all_tasks.png"); plt.close(fig)


def chart_variance_decomposition(ts):
    """Between-harness signal vs within-cell run-to-run flakiness."""
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    for b in ts.benchmark.unique():
        sub = ts[ts.benchmark == b]
        ax.scatter(sub.flip_rate, sub.harness_sd_adj, s=26, alpha=0.6,
                   color=PALETTE[b], edgecolor="white", linewidth=0.4, label=b)
    ax.axhline(0.10, color="#555555", ls=":", lw=1)
    ax.axvline(0.33, color="#555555", ls=":", lw=1)
    ax.set_xlabel("Within-cell flakiness (share of 3-attempt cells with mixed outcomes)")
    ax.set_ylabel("Between-harness SD of pass rate (noise-adjusted)")
    ax.set_title("Two sources of task variance")
    ax.text(0.02, 0.10, "low flakiness / high discrimination", fontsize=8, va="bottom")
    ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout(); fig.savefig(f"{CHARTS}/12_variance_decomposition.png"); plt.close(fig)


def chart_recommended(rec):
    r = rec.copy().sort_values("suitability_score")
    fig, ax = plt.subplots(figsize=(9, 6.6))
    colors = [PALETTE[b] for b in r.benchmark]
    ax.barh(r.task, r.suitability_score, color=colors, alpha=0.85)
    for i, (_, row) in enumerate(r.iterrows()):
        ax.text(row.suitability_score + 0.005, i,
                f"p={100*row.pass_rate:.0f}%  sd={row.harness_sd_adj:.2f}",
                va="center", fontsize=7)
    ax.set_xlabel("Suitability score (0–1)")
    ax.set_title("Recommended diagnostic panel — top tasks")
    handles = [plt.Rectangle((0, 0), 1, 1, color=PALETTE[b]) for b in PALETTE]
    ax.legend(handles, list(PALETTE), frameon=False, fontsize=8, loc="lower right")
    ax.grid(axis="y", alpha=0)
    fig.tight_layout(); fig.savefig(f"{CHARTS}/11_recommended_panel.png"); plt.close(fig)


# ----------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------

def main():
    import os
    os.makedirs(CHARTS, exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    trials, cells = load()
    d, scored = build_scored(trials)
    print("DeepSeek trials:", len(d), "| scored:", len(scored))

    ts = task_statistics(d, scored)
    ho = harness_overall(d, scored)
    hs = harness_statistics(d, scored)
    rate, cnt = task_harness_matrix(scored, ts)
    et = effort_table(scored)
    rec = recommend(ts)
    bs = benchmark_summary(ts, scored)

    # tables
    ts.to_csv("analysis/task-screening/data/leaderboard_task_stats.csv", index=False)
    ho.to_csv("analysis/task-screening/data/leaderboard_harness_stats.csv", index=False)
    hs.to_csv("analysis/task-screening/data/leaderboard_harness_benchmark_effort.csv", index=False)
    rate.to_csv("analysis/task-screening/data/leaderboard_task_harness_matrix.csv")
    et.to_csv("analysis/task-screening/data/leaderboard_effort_comparison.csv", index=False)
    rec.to_csv("analysis/task-screening/data/leaderboard_recommended_20.csv", index=False)
    bs.to_csv("analysis/task-screening/data/leaderboard_benchmark_summary.csv", index=False)
    ts.nlargest(40, "harness_sd_adj").to_csv("analysis/task-screening/data/leaderboard_top_variance_tasks.csv", index=False)
    # long counts + token/cost table
    long = scored.groupby(["benchmark", "task", "harness"]).agg(
        n_trials=("passed", "size"), n_pass=("passed", "sum"),
        tokens_mean=("tokens", "mean"), tokens_median=("tokens", "median"),
        cost_mean=("cost_usd", "mean")).reset_index()
    long["n_fail"] = long.n_trials - long.n_pass
    long["pass_rate"] = long.n_pass / long.n_trials
    long.to_csv("analysis/task-screening/data/leaderboard_task_harness_long.csv", index=False)

    print("tasks:", len(ts), "| harnesses:", len(ho))
    print("\nTop 12 suitability:\n", ts.head(12)[
        ["benchmark", "task", "pass_rate", "harness_sd_adj", "flip_rate",
         "infra_rate", "suitability_score"]].to_string(index=False))
    print("\nHarness overall:\n", ho[[
        "harness", "pass_rate", "infra_rate", "tokens_mean", "cost_per_pass"]].to_string(index=False))
    print("\nRecommended panel:", len(rec))
    print(rec[["panel_role", "benchmark", "task", "pass_rate",
               "harness_sd_adj", "suitability_score"]].to_string(index=False))

    # charts
    chart_passrate_distribution(ts)
    chart_harness_passrate(ho)
    chart_heatmap(rate, ts)
    chart_variance_scatter(ts, set(rec.task))
    chart_tokens(ts)
    chart_harness_tokens(hs)
    chart_token_breakdown(hs)
    chart_cost_pareto(ho)
    chart_infra(d)
    chart_effort(et)
    chart_variance_decomposition(ts)
    chart_recommended(rec)
    chart_pass_fail_all(ts)
    print("\ncharts written")

    # ---- overall significance tests ----
    def harness_assoc(frame):
        tab = pd.crosstab(frame.harness, frame.passed)
        chi2, p, dof, _ = stats.chi2_contingency(tab.values, correction=False)
        return chi2, p, dof

    tests = {}
    for name, frame in [("pooled", scored)] + [
            (b, scored[scored.benchmark == b]) for b in scored.benchmark.unique()]:
        chi2, p, dof = harness_assoc(frame)
        tests[name] = {"chi2": float(chi2), "dof": int(dof), "p": float(p)}

    # effort: paired per task
    paired = et.dropna(subset=["low", "high"])
    wil = stats.wilcoxon(paired["high"], paired["low"], zero_method="zsplit")
    effort_delta = float((paired["high"] - paired["low"]).mean())

    # infra-as-fail ranking sensitivity
    ho["rank_valid"] = ho.pass_rate.rank(ascending=False, method="min").astype(int)
    ho["rank_infra_fail"] = ho.pass_rate_infra_fail.rank(ascending=False, method="min").astype(int)
    ho["rank_shift"] = ho.rank_infra_fail - ho.rank_valid
    ho.to_csv("analysis/task-screening/data/leaderboard_harness_stats.csv", index=False)

    print("\nHarness association tests:", json.dumps(tests, indent=2))
    print("Effort delta (high-low) pp: %.2f, Wilcoxon p=%.4g" % (100*effort_delta, wil.pvalue))
    print("Tasks with FDR-significant harness association: %d / %d"
          % (int(ts.harness_significant.sum()), len(ts)))

    # persist a compact JSON summary for the report builder
    summary = {
        "model": MODEL,
        "release": "0.1.12",
        "n_trials_total": int(len(d)),
        "n_trials_scored": int(len(scored)),
        "n_tasks": int(len(ts)),
        "n_harnesses": int(len(ho)),
        "n_deep_swe": int((ts.benchmark == "deep-swe").sum()),
        "n_terminal_bench": int((ts.benchmark == "terminal-bench-2.1").sum()),
        "pooled_pass_rate": float(scored.passed.mean()),
        "mean_infra_rate": float((d.verdict == "infra-excluded").mean()),
        "harness_best": ho.iloc[0].harness,
        "harness_best_rate": float(ho.iloc[0].pass_rate),
        "harness_worst": ho.iloc[-1].harness,
        "harness_worst_rate": float(ho.iloc[-1].pass_rate),
        "tokens_median_deep_swe": float(ts[ts.benchmark == "deep-swe"].tokens_median.median()),
        "tokens_median_terminal": float(ts[ts.benchmark == "terminal-bench-2.1"].tokens_median.median()),
        "harness_spread_pp": float(100 * (ho.pass_rate.max() - ho.pass_rate.min())),
        "n_tasks_harness_sig_fdr": int(ts.harness_significant.sum()),
        "n_tasks_mid_band": int(ts.pass_rate.between(0.35, 0.65).sum()),
        "n_tasks_saturated": int(((ts.pass_rate <= 0.01) | (ts.pass_rate >= 0.99)).sum()),
        "n_tasks_high_infra": int((ts.infra_rate > 0.20).sum()),
        "effort_delta_pp": 100 * effort_delta,
        "effort_wilcoxon_p": float(wil.pvalue),
        "tests": tests,
        "n_tasks_discriminating": int((ts.harness_sd_adj >= 0.10).sum()),
    }
    json.dump(summary, open("analysis/task-screening/data/leaderboard_summary.json", "w"), indent=2)
    print("\nsummary:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
