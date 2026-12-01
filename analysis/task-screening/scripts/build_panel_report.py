#!/usr/bin/env python3
"""Charts, Markdown report and self-contained HTML dashboard for the 50-task panel."""

import base64
import html
import json
import os
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

D = "analysis/task-screening/data"
C = "analysis/task-screening/charts"
R = "analysis/task-screening/reports"
os.makedirs(C, exist_ok=True)
os.makedirs(R, exist_ok=True)

TIER_COLOR = {"1-measured": "#2f6f9f", "2-provisional": "#c0582b", "3-sanity": "#8a8a8a"}

# Panel benchmark slug -> registry display name. Used only for coverage counts.
REGISTRY_MATCH = {
    "terminal-bench": "Terminal-Bench 2.1",
    "terminal-bench-science": "Terminal-Bench-Science",
    "deep-swe": "DeepSWE",
    "swebench-verified": "SWE-bench Verified",
    "swebench-pro": "SWE-bench Pro",
    "swe-smith": "SWE-smith",
    "swt-bench": "SWT-Bench",
    "bixbench": "BixBench",
    "codepde": "CodePDE",
    "replicationbench": "ReplicationBench",
    "featurebench": "FeatureBench",
    "algotune": "AlgoTune",
    "gso": "GSO",
    "spider2-dbt": "Spider 2.0-DBT",
    "da-code": "DA-Code",
    "skillsbench": "SkillsBench",
}
DOMAIN_ORDER = ["repo-swe", "terminal-systems", "scientific-computing", "data-sql",
                "ml-engineering", "numerical-optimization", "security", "algorithms"]

plt.rcParams.update({
    "figure.dpi": 120, "savefig.dpi": 200, "font.size": 10,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.labelsize": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6,
    "figure.facecolor": "white", "axes.facecolor": "white",
})


def short(s, n=44):
    return s if len(s) <= n else s[: n - 1] + "…"


# ---------------------------------------------------------------------------
# charts
# ---------------------------------------------------------------------------

def chart_ranking(p):
    d = p.sort_values("rank")
    fig, ax = plt.subplots(figsize=(11, 15))
    colors = [TIER_COLOR[t] for t in d.tier]
    ax.barh(np.arange(len(d)), d.priority, color=colors, height=0.82)
    ax.set_yticks(np.arange(len(d)), [short(t) for t in d.task_id], fontsize=6.8)
    ax.invert_yaxis()
    ax.set_xlim(0, 105)
    ax.set_xlabel("Panel priority (measured suitability or documented prior)")
    ax.set_title("50-task panel, ranked by importance")
    # tier separators + labels
    for tier in ["1-measured", "2-provisional", "3-sanity"]:
        idx = np.where(d.tier.values == tier)[0]
        if len(idx):
            ax.text(102, idx.mean(), tier.replace("-", " "), rotation=90,
                    va="center", ha="left", fontsize=8, color=TIER_COLOR[tier])
    ax.axhline((d.tier == "1-measured").sum() - 0.5, color="black", lw=0.8)
    ax.axhline((d.tier != "3-sanity").sum() - 0.5, color="black", lw=0.8)
    # annotate measured evidence
    for i, r in d.reset_index(drop=True).iterrows():
        if r.evidence == "measured" and pd.notna(r.pass_rate):
            ax.text(r.priority + 0.7, i, f"p={100*r.pass_rate:.0f}%  sd={r.harness_sd_adj:.2f}",
                    va="center", fontsize=5.8, color="#222222")
    ax.grid(axis="y", alpha=0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=TIER_COLOR[t]) for t in TIER_COLOR]
    ax.legend(handles, ["measured", "provisional", "sanity"], frameon=False,
              fontsize=8, loc="lower right")
    fig.tight_layout(); fig.savefig(f"{C}/01_panel_ranking.png"); plt.close(fig)


def chart_composition(p):
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    ax = axes[0]
    dom = [d for d in DOMAIN_ORDER if d in set(p.domain)]
    tiers = ["1-measured", "2-provisional", "3-sanity"]
    left = np.zeros(len(dom))
    for t in tiers:
        vals = np.array([((p.domain == d) & (p.tier == t)).sum() for d in dom])
        ax.barh(dom, vals, left=left, color=TIER_COLOR[t],
                label={"1-measured": "measured", "2-provisional": "provisional",
                       "3-sanity": "sanity"}[t])
        left += vals
    ax.set_xlabel("Tasks")
    ax.set_title("Panel composition by domain and evidence")
    ax.legend(frameon=False, fontsize=8)
    ax.grid(axis="y", alpha=0)
    ax.invert_yaxis()

    ax = axes[1]
    bc = p.groupby(["benchmark", "domain"]).size().reset_index(name="n")
    bc = bc.sort_values("n", ascending=False)
    top = bc.head(12)
    rest = bc.iloc[12:]
    if len(rest):
        other = pd.DataFrame([{"benchmark": f"other ({len(rest)} families)",
                               "domain": "other", "n": int(rest.n.sum())}])
        bc = pd.concat([top, other], ignore_index=True)
    else:
        bc = top
    bc = bc.sort_values("n")
    dom_color = {d: c for d, c in zip(DOMAIN_ORDER,
                 ["#3b6ea5", "#c0582b", "#5b8c5a", "#8c6bb1",
                  "#d4a017", "#4a9b9b", "#a34d6b", "#777777"])}
    dom_color["other"] = "#bbbbbb"
    ax.barh(bc.benchmark, bc.n, color=[dom_color.get(d, "#bbbbbb") for d in bc.domain])
    ax.set_xlabel("Tasks")
    ax.set_title("Tasks per benchmark family (top 12 + other)")
    ax.grid(axis="y", alpha=0)
    for i, (_, r) in enumerate(bc.iterrows()):
        ax.text(r.n + 0.08, i, str(int(r.n)), va="center", fontsize=7.5)
    fig.tight_layout(); fig.savefig(f"{C}/02_panel_composition.png"); plt.close(fig)


def chart_coverage(p):
    # benchmark rows x domain columns is easier to read than a sparse domain-first grid
    mat = p.pivot_table(index="benchmark", columns="domain", values="task_id",
                        aggfunc="count", fill_value=0)
    mat = mat.loc[mat.sum(axis=1).sort_values(ascending=False).index]
    mat = mat.reindex(columns=[d for d in DOMAIN_ORDER if d in mat.columns], fill_value=0)
    fig, ax = plt.subplots(figsize=(11, 7.6))
    cmap = LinearSegmentedColormap.from_list("cov", ["#ffffff", "#c9dced", "#2f6f9f"])
    im = ax.imshow(mat.values, aspect="auto", cmap=cmap, vmin=0, vmax=max(1, mat.values.max()))
    ax.set_xticks(range(mat.shape[1]), mat.columns, rotation=30, ha="right", fontsize=8.5)
    ax.set_yticks(range(mat.shape[0]), mat.index, fontsize=8.2)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            v = mat.values[i, j]
            if v:
                ax.text(j, i, str(v), ha="center", va="center", fontsize=8,
                        color="white" if v >= 2 else "#1b1b1b")
    ax.set_xticks(np.arange(-.5, mat.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-.5, mat.shape[0], 1), minor=True)
    ax.grid(which="minor", color="#e5e5e5", linewidth=0.6)
    ax.tick_params(which="minor", length=0)
    ax.set_title("Benchmark × domain coverage")
    cb = fig.colorbar(im, ax=ax, fraction=0.02, pad=0.01)
    cb.set_label("tasks")
    fig.tight_layout(); fig.savefig(f"{C}/03_domain_benchmark_coverage.png"); plt.close(fig)


def chart_measured(ts, p):
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.scatter(ts.pass_rate, ts.harness_sd_adj, s=18, color="#c9c9c9",
               edgecolor="white", linewidth=0.3, label="all measured tasks")
    for b, c in [("deep-swe", "#3b6ea5"), ("terminal-bench-2.1", "#c0582b")]:
        sub = ts[(ts.benchmark == b)]
        ax.scatter(sub.pass_rate, sub.harness_sd_adj, s=22, color=c, alpha=0.55,
                   edgecolor="white", linewidth=0.3, label=b)
    sel = ts[ts.task.isin(p[p.evidence == "measured"].task_id)]
    ax.scatter(sel.pass_rate, sel.harness_sd_adj, s=110, facecolors="none",
               edgecolors="#111111", linewidths=1.4, label="selected panel")
    ax.axvspan(0.35, 0.65, color="#888888", alpha=0.10)
    ax.set_xlabel("Pooled pass rate (difficulty)")
    ax.set_ylabel("Noise-adjusted between-harness SD")
    ax.set_title("Measured harness discrimination — selected tasks ringed")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(f"{C}/04_measured_variance.png"); plt.close(fig)


def chart_harness(ho):
    d = ho.sort_values("pass_rate")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    y = np.arange(len(d))
    err = np.vstack([d.pass_rate - d.ci_low, d.ci_high - d.pass_rate])
    ax.errorbar(d.pass_rate, y, xerr=err, fmt="o", color="#2b2b2b",
                ecolor="#888888", elinewidth=1.2, capsize=3, ms=6)
    ax.set_yticks(y, d.harness)
    ax.set_xlabel("Pass rate (198 tasks, low+high effort), 95% Wilson CI")
    ax.set_title("Harness outcomes — DeepSeek V4.1 Flash")
    ax.set_xlim(0.55, 0.78)
    ax.grid(axis="y", alpha=0)
    fig.tight_layout(); fig.savefig(f"{C}/05_harness_pass_rates.png"); plt.close(fig)


def chart_registry(reg, p):
    cats = ["General terminal and computer engineering",
            "Repository-level software engineering",
            "Scientific research and machine learning",
            "Numerical computing and optimisation",
            "Data science and data engineering"]
    h = [((reg.category == c) & (reg.integration == "H")).sum() for c in cats]
    a = [((reg.category == c) & (reg.integration == "A")).sum() for c in cats]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    y = np.arange(len(cats))
    ax.barh(y, h, color="#2f6f9f", label="H (Harbor adapter)")
    ax.barh(y, a, left=h, color="#c9dced", label="A (needs integration)")
    ax.set_yticks(y, [c.replace(" and ", " & ") for c in cats], fontsize=8.5)
    ax.set_xlabel("Benchmarks in the 50-benchmark registry")
    ax.set_title("Registry coverage by category and integration status")
    ax.legend(frameon=False, fontsize=8)
    for i, (hh, aa) in enumerate(zip(h, a)):
        ax.text(hh + aa + 0.15, i, f"{hh}H / {aa}A", va="center", fontsize=8)
    ax.grid(axis="y", alpha=0)
    ax.invert_yaxis()
    fig.tight_layout(); fig.savefig(f"{C}/06_registry_coverage.png"); plt.close(fig)


# ---------------------------------------------------------------------------
# block renderer
# ---------------------------------------------------------------------------

def H(level, text): return {"t": "h", "level": level, "text": text}
def P(text): return {"t": "p", "text": text}
def UL(items): return {"t": "ul", "items": items}
def IMG(path, alt, caption=None): return {"t": "img", "path": path, "alt": alt, "caption": caption}
def TABLE(caption, headers, rows, align=None, note=None):
    return {"t": "table", "caption": caption, "headers": headers, "rows": rows,
            "align": align or ["l"] * len(headers), "note": note}


def md_table(b):
    out = [f"**{b['caption']}**", ""]
    out.append("| " + " | ".join(b["headers"]) + " |")
    out.append("| " + " | ".join({"l": ":---", "r": "---:", "c": ":---:"}[a] for a in b["align"]) + " |")
    for row in b["rows"]:
        out.append("| " + " | ".join(str(x) for x in row) + " |")
    if b.get("note"):
        out += ["", f"*{b['note']}*"]
    out.append("")
    return "\n".join(out)


def render_md(blocks, title):
    out = [f"# {title}", ""]
    for b in blocks:
        if b["t"] == "h":
            out.append("#" * b["level"] + " " + b["text"] + "\n")
        elif b["t"] == "p":
            out.append(b["text"] + "\n")
        elif b["t"] == "ul":
            out += [f"- {x}" for x in b["items"]]; out.append("")
        elif b["t"] == "img":
            rel = b["path"].replace("analysis/task-screening/", "../")
            out.append(f"![{b['alt']}]({rel})")
            if b.get("caption"): out.append(f"*{b['caption']}*\n")
        elif b["t"] == "table":
            out.append(md_table(b))
    return "\n".join(out)


def b64(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


CSS = """
:root{--ink:#1b1b1b;--muted:#5b5b5b;--line:#d9d9d9;--accent:#3b6ea5;--bg:#fff}
*{box-sizing:border-box}body{margin:0;background:#f5f6f8;color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}
.wrap{max-width:1120px;margin:0 auto;padding:48px 28px 80px;background:var(--bg)}
h1{font-size:30px;line-height:1.2;margin:0 0 6px}h2{font-size:21px;margin:44px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line)}h3{font-size:16px;margin:26px 0 8px}
.sub{color:var(--muted);font-size:14px;margin-bottom:26px}p{margin:10px 0}ul{margin:10px 0 10px 20px}li{margin:4px 0}
figure{margin:20px 0 26px}img{width:100%;border:1px solid var(--line);border-radius:4px}figcaption{color:var(--muted);font-size:12.5px;margin-top:6px}
table{border-collapse:collapse;width:100%;font-size:12px;margin:10px 0 8px}th,td{border-bottom:1px solid var(--line);padding:5px 7px;text-align:left}th{background:#f0f2f5;font-weight:600}
tr:hover td{background:#fafbfc}.num{text-align:right;font-variant-numeric:tabular-nums}.caption{font-weight:600;font-size:13px;margin:18px 0 4px}.note{color:var(--muted);font-size:12px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0 8px}.kpi{background:#f7f8fa;border:1px solid var(--line);border-radius:6px;padding:12px 14px}.kpi .v{font-size:22px;font-weight:700}.kpi .l{font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.badge{display:inline-block;border-radius:3px;padding:1px 6px;font-size:10.5px;font-weight:600}.m{background:#e6eef6;color:#2f6f9f}.p{background:#f8e9df;color:#a34a20}.s{background:#eeeeee;color:#666}
@media(max-width:760px){.kpis{grid-template-columns:repeat(2,1fr)}.wrap{padding:28px 14px}}
"""


def render_html(blocks, title, subtitle, kpis):
    out = [f"<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class='wrap'>"]
    out.append(f"<h1>{html.escape(title)}</h1><div class='sub'>{subtitle}</div><div class='kpis'>")
    for v, l in kpis:
        out.append(f"<div class='kpi'><div class='v'>{v}</div><div class='l'>{l}</div></div>")
    out.append("</div>")
    for b in blocks:
        if b["t"] == "h":
            out.append(f"<h{b['level']}>{html.escape(b['text'])}</h{b['level']}>")
        elif b["t"] == "p":
            out.append(f"<p>{b['text']}</p>")
        elif b["t"] == "ul":
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in b["items"]) + "</ul>")
        elif b["t"] == "img":
            out.append(f"<figure><img src='{b64(b['path'])}' alt='{html.escape(b['alt'])}'>")
            if b.get("caption"): out.append(f"<figcaption>{b['caption']}</figcaption>")
            out.append("</figure>")
        elif b["t"] == "table":
            out.append(f"<div class='caption'>{html.escape(b['caption'])}</div><table><thead><tr>")
            for h in b["headers"]: out.append(f"<th>{h}</th>")
            out.append("</tr></thead><tbody>")
            for row in b["rows"]:
                out.append("<tr>")
                for i, cell in enumerate(row):
                    out.append(f"<td class='num'>{cell}</td>" if b["align"][i] == "r" else f"<td>{cell}</td>")
                out.append("</tr>")
            out.append("</tbody></table>")
            if b.get("note"): out.append(f"<div class='note'>{b['note']}</div>")
    out.append("</div></body></html>")
    return "".join(out)


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    p = pd.read_csv(f"{D}/panel-50.csv")
    ts = pd.read_csv(f"{D}/leaderboard_task_stats.csv")
    ho = pd.read_csv(f"{D}/leaderboard_harness_stats.csv")
    reg = pd.read_csv(f"{D}/benchmark_registry.csv")
    alloc = pd.read_csv(f"{D}/panel-50-allocation.csv")
    bc = pd.read_csv(f"{D}/panel-50-benchmarks.csv")
    lineage = pd.read_csv(f"{D}/panel-50-lineage.csv")

    chart_ranking(p)
    chart_composition(p)
    chart_coverage(p)
    chart_measured(ts, p)
    chart_harness(ho)
    chart_registry(reg, p)

    n_meas = int((p.evidence == "measured").sum())
    n_cat = int((p.evidence == "catalog").sum())
    n_disc = int((p.tier == "1-measured").sum())
    n_prov = int((p.tier == "2-provisional").sum())
    n_san = int((p.tier == "3-sanity").sum())
    n_promoted = int(p.lineage.fillna("").str.startswith("measured TB2.1").sum())
    n_catalog_selected = n_prov + n_promoted
    n_fam = p.benchmark.nunique()
    n_dom = p.domain.nunique()
    reg_h = int((reg.integration == "H").sum())
    reg_a = int((reg.integration == "A").sum())

    def rank_range(tier):
        sub = p[p.tier == tier]["rank"]
        return int(sub.min()), int(sub.max())

    r_disc = rank_range("1-measured")
    r_prov = rank_range("2-provisional")
    r_san = rank_range("3-sanity")
    meas_tok = p[p.evidence == "measured"].tokens_median.sum()
    per_attempt = meas_tok + 2e6 * n_prov
    campaign = per_attempt * 20

    kpis = [(f"{len(p)}", "tasks"), (f"{n_fam}", "benchmark families"),
            (f"{n_dom}", "capability domains"), (f"{n_meas}", "tasks with measured harness variance")]

    blocks = []
    blocks += [
        H(2, "Executive summary"),
        P("This is the first concrete panel proposal for the longitudinal OpenCode study. "
          "It expands the protocol's 20-task default to <b>50 tasks</b>, ordered by evidence quality: "
          f"{n_disc} tasks with measured multi-harness variance, {n_prov} audited cross-benchmark tasks with a "
          f"documented prior, and {n_san} ceiling/floor anchors. The panel spans {n_fam} benchmark families and "
          f"{n_dom} capability domains."),
        UL([
            f"<b>Empirical core.</b> The Harness Leaderboard v0.1.12 gives per-task results for DeepSeek V4.1 Flash "
            f"across 14 harnesses on Terminal-Bench 2.1 and DeepSWE. It supplies the only measured harness-variance "
            f"signal in this study; the top {n_disc} are ranked on it.",
            f"<b>Breadth.</b> Harbor-Index 1.4 contributes 80 audited, Harbor-native tasks. After applying the "
            f"study's coding-agent definition, 51 are code/files/execution tasks; {n_catalog_selected} are selected "
            f"here ({n_prov} provisional plus {n_promoted} promoted with measured TB2.1 lineage) across repo-level "
            f"SWE, science, ML, numerical optimisation, data/SQL, security and algorithms.",
            f"<b>Coverage.</b> {n_disc} measured discriminators + {n_prov} provisional + {n_san} anchors "
            f"({n_meas} measured tasks including the anchors). Repo-level SWE and terminal/systems carry most of "
            f"the measured evidence; science and ML have one measured task each, and data, numerical, security "
            f"and algorithms are wholly provisional until the Stage 1 calibration run.",
            f"<b>Ordering.</b> Ranks {r_disc[0]}–{r_disc[1]} are measured discriminators, "
            f"{r_prov[0]}–{r_prov[1]} are provisional coverage, {r_san[0]}–{r_san[1]} are sanity anchors. "
            f"The three tiers are not statistically interchangeable and are labelled in every table.",
            f"<b>Power.</b> 50 tasks × 5 repetitions gives an illustrative fixed-panel SE of ~4.5 pp, versus ~7.1 pp "
            f"for the 20-task default; the approximate 80% minimum detectable difference falls from ~20 pp to ~12.5 pp.",
        ]),
    ]

    # Why 50
    blocks += [
        H(2, "Why 50 tasks"),
        P("The 20-task default was sized for a feasibility pilot. A 50-task panel costs 2.5× the attempts "
          "but buys materially better precision, enough domain coverage to detect capability-specific regressions, "
          "and a reserve for replacing tasks that calibrate poorly."),
        TABLE("Illustrative precision (independent Bernoulli runs, p≈0.5; block correlation will widen these)",
              ["Tasks", "Reps", "Attempts per release", "Approx. SE", "Approx. 80% MDE"],
              [["20", "5", "100", "7.1 pp", "~20 pp"],
               ["50", "5", "250", "4.5 pp", "~12.5 pp"],
               ["50", "10", "500", "3.2 pp", "~9 pp"]],
              align=["r", "r", "r", "r", "r"],
              note="SE = sqrt(2·p(1−p)/(T·R)); MDE ≈ 2.8·SE. These are planning figures, not guarantees."),
        P(f"At the measured token rates, one attempt over the 50 tasks is ≈{per_attempt/1e6:.0f}M tokens "
          f"({n_meas} measured tasks contribute {meas_tok/1e6:.0f}M; the {n_prov} provisional tasks are "
          f"provisioned at 2M each). A 4-release × 5-repetition campaign is therefore ≈{campaign/1e9:.2f}B "
          f"tokens, or ≈{campaign*1.3/1e9:.2f}B at the high-effort multiplier. The measured tasks dominate "
          f"because DeepSWE trials are ~10M tokens each. This is a planning estimate; the Stage 1 pilot must "
          f"replace it with measured Go-plan spend and quota throughput."),
    ]

    # Panel tables by tier
    def rows_for(sub, n=50):
        out = []
        for _, r in sub.head(n).iterrows():
            badge = {"1-measured": "<span class='badge m'>measured</span>",
                     "2-provisional": "<span class='badge p'>provisional</span>",
                     "3-sanity": "<span class='badge s'>sanity</span>"}[r.tier]
            pv = "—" if pd.isna(r.pass_rate) else f"{100*r.pass_rate:.0f}%"
            sd = "—" if pd.isna(r.harness_sd_adj) else f"{r.harness_sd_adj:.2f}"
            out.append([str(int(r["rank"])), badge, f"<code>{r.task_id}</code>", r.benchmark,
                        r.domain, f"{r.priority:.1f}", pv, sd])
        return out

    meas = p[p.tier == "1-measured"].sort_values("rank")
    prov = p[p.tier == "2-provisional"].sort_values("rank")
    san = p[p.tier == "3-sanity"].sort_values("rank")

    blocks += [
        H(2, "The 50-task panel"),
        IMG(f"{C}/01_panel_ranking.png", "Panel ranking",
            "Each bar is a task. Blue = measured cross-harness evidence; orange = audited benchmark task with a documented prior; grey = sanity anchor."),
        P("<b>Reading the order.</b> Tier order is evidence-first: a measured task can rank above a provisional "
          "task with a higher prior. The <code>priority</code> column is the within-tier score; compare tasks "
          "inside a tier, not across tiers."),
        H(3, f"Tier 1 — measured discriminators (ranks {r_disc[0]}–{r_disc[1]})"),
        P("These tasks have trial-level DeepSeek V4.1 Flash results across the 14 harnesses. The priority is the "
          "measured suitability score; `sd` is the noise-adjusted between-harness standard deviation, and `p` is "
          "the pooled pass rate over 84 trials."),
        TABLE("Measured discriminators", ["#", "Evidence", "Task", "Benchmark", "Domain", "Priority", "p", "sd"],
              rows_for(meas), align=["r", "l", "l", "l", "l", "r", "r", "r"]),
        H(3, "Lineage audit and floor-task replacement"),
        P("Because the measured export and Harbor-Index use different task-id conventions, every "
          "cross-benchmark task was normalized and fuzzy-matched against the 198 measured tasks. "
          "Exactly three true matches exist; the other fuzzy hits were noise. The audit also showed that "
          "<code>tb-dna-insert</code> is a Terminal-Bench task, not Terminal-Bench Science."),
        TABLE("Catalog tasks with a measured Terminal-Bench lineage",
              ["Harbor-Index task", "Measured task", "p", "adj. SD", "Suitability", "Med. tokens", "Action", "Replacement"],
              [[f"<code>{r.catalog_task}</code>", f"<code>{r.measured_task}</code>",
                f"{100*r.pass_rate:.1f}%", f"{r.harness_sd_adj:.3f}", f"{r.suitability_score:.3f}",
                f"{r.tokens_median/1e6:.2f}M", r.action,
                f"<code>{r.replacement}</code>" if pd.notna(r.replacement) and str(r.replacement).strip() else "—"]
               for _, r in lineage.iterrows()],
              align=["l", "l", "r", "r", "r", "r", "l", "l"],
              note="Only the first row was promoted. The two floor tasks were replaced by their closest measured domain relatives."),
        P("The replacements are <code>build-pov-ray</code> (p=86.9%, adj. SD 0.214, suitability 0.864) for the "
          "cross-compilation floor task and <code>torch-tensor-parallelism</code> (p=84.5%, adj. SD 0.137, "
          "suitability 0.849) for the model-training floor task. Both are measured TB 2.1 tasks; the old floor "
          "tasks remain in <code>candidate_pool.csv</code> with their measured baselines so the decision is auditable."),
        P("The promoted baseline is a <b>TB 2.1 proxy</b>: the Harbor-Index task is the Terminal-Bench adaptation "
          "at revision <code>d28711d0</code>, not a rerun in the exact Harbor-Index container. Treat it as strong "
          "prior evidence, not an identical-environment measurement."),
        H(3, f"Tier 2 — provisional coverage (ranks {r_prov[0]}–{r_prov[1]})"),
        P("These are audited Harbor-Index tasks with no DeepSeek/harness measurement yet. Priority is a transparent "
          "prior: 65% domain harness-sensitivity, 25% intrinsic difficulty (all tasks passed Harbor-Index's ≤33% "
          "filter), 10% benchmark scarcity. Ties prefer the more widely used benchmark family. They are the "
          "calibration targets for Stage 1, not confirmed discriminators."),
        TABLE("Provisional coverage tasks", ["#", "Evidence", "Task", "Benchmark", "Domain", "Priority", "p", "sd"],
              rows_for(prov), align=["r", "l", "l", "l", "l", "r", "r", "r"]),
        H(3, f"Tier 3 — sanity anchors (ranks {r_san[0]}–{r_san[1]})"),
        P("Anchors are deliberately outside the informative difficulty band. A ceiling anchor catches a release that "
          "breaks basic operation; a floor anchor catches a collapse. They are not discrimination signal and should "
          "not be pooled into the headline accuracy estimate without a pre-declared rule."),
        TABLE("Sanity anchors", ["#", "Evidence", "Task", "Benchmark", "Domain", "Priority", "p", "sd"],
              rows_for(san), align=["r", "l", "l", "l", "l", "r", "r", "r"]),
    ]

    # Composition
    blocks += [
        H(2, "Domain and benchmark composition"),
        IMG(f"{C}/02_panel_composition.png", "Panel composition",
            "Left: tasks per domain, split by evidence tier. Right: tasks per benchmark family."),
        IMG(f"{C}/03_domain_benchmark_coverage.png", "Coverage matrix",
            "Benchmark × domain coverage. Every domain has at least two tasks; repo-level SWE and terminal/systems carry the measured evidence."),
        P("Domain tags follow the benchmark stratum for measured Terminal-Bench tasks. "
          "<code>dna-insert</code> is explicitly re-tagged to scientific-computing and "
          "<code>torch-tensor-parallelism</code> to ML to preserve capability coverage."),
        TABLE("Allocation", list(alloc.columns),
              [[str(x) for x in row] for row in alloc.values.tolist()],
              align=["l"] + ["r"] * (len(alloc.columns) - 1),
              note="measured = trial-level cross-harness evidence; catalog = audited task with a prior."),
    ]

    # Measured evidence
    blocks += [
        H(2, "What the measured evidence says"),
        P("Across the full 198-task export, harness pass rates span 60.9%–70.3% (9.4 pp; χ² p < 10⁻¹⁰), "
          "but only 13 tasks individually survive Benjamini–Hochberg correction. The measured tier is built from "
          "those survivors plus high-variance near-survivors. Terminal-Bench supplies 12 of the 13 significant tasks; "
          "DeepSWE supplies one. DeepSWE nevertheless contributes most of the high-suitability tasks once difficulty, "
          "reliability and token cost are folded in. The provisional tier is what supplies domain breadth."),
        IMG(f"{C}/04_measured_variance.png", "Measured variance",
            "Difficulty vs noise-adjusted between-harness SD. Ringed tasks are in the panel. The 0.35–0.65 band is shaded."),
        IMG(f"{C}/05_harness_pass_rates.png", "Harness pass rates",
            "All 14 harnesses on the 198-task export, low and high effort pooled, with 95% Wilson intervals."),
        P("The measured core deliberately includes tasks that are easy on average but still discriminate — "
          "<code>nginx-request-logging</code> (86%) is in the panel, and <code>git-multibranch</code>, "
          "<code>headless-terminal</code> and <code>mailman</code> sit in the wider candidate pool. "
          "They leave room for a release to move without sitting at the floor."),
    ]

    # Provisional / calibration
    blocks += [
        H(2, "Provisional tier and calibration"),
        P("Only Terminal-Bench 2.1 and DeepSWE have public, per-task, multi-harness results for DeepSeek V4.1 Flash. "
          "For every other family, published difficulty is not harness sensitivity: a task can be hard for every "
          "harness (no signal) or easy for every harness (no signal). The provisional tier is therefore a set of "
          "<i>calibration candidates</i>, not a claim about which tasks will discriminate."),
        UL([
            f"<b>Step 1 — oracle and do-nothing.</b> Run <code>hrr check-machine --with-do-nothing</code> on all {n_prov} provisional tasks. Reject environment failures, answer leakage and nondeterministic verifiers.",
            "<b>Step 2 — 3-arm pilot.</b> Run OpenCode 2.4.3, Codex 0.162.1 and mini-swe-agent 2.4.6, 3 attempts each, on the 50 tasks plus a 10-task reserve. Use the same model route and high effort.",
            "<b>Step 3 — replace.</b> Drop tasks with pilot p<0.10 or p>0.90, infra exclusion >10%, or flip rate >60%. Replace from the reserve, matched on domain and difficulty.",
            "<b>Step 4 — re-rank.</b> Recompute the measured between-harness SD on the surviving 50 and promote the strongest provisional tasks into Tier 1. Freeze the final panel only after this pass.",
            "<b>Step 5 — power.</b> Re-run the fixed-panel SE calculation with the observed task-level variance; do not reuse the Bernoulli illustration.",
        ]),
        P("The panel is deliberately overweighted toward measured tasks in terminal and repo-level SWE. "
          "That is a feature for the first campaign: it maximizes the chance of detecting a release effect. "
          "The provisional tier protects against the opposite failure — concluding that a harness change is "
          "domain-general when it only moved shell tasks."),
    ]

    # Registry coverage
    n_reg = len(set(p.benchmark.unique()) & set(REGISTRY_MATCH))
    blocks += [
        H(2, "Registry coverage and gaps"),
        P(f"The supplied 50-benchmark registry contains {reg_h} Harbor-integrated (H) and {reg_a} integration-required (A) "
          f"families. The panel represents {n_reg} of them directly, "
          f"plus {n_fam - n_reg} audited Harbor-Index families that fill security, algorithms, quantum and ML-pipeline gaps. "
          f"The remaining families are expansion candidates, not omissions by accident."),
        IMG(f"{C}/06_registry_coverage.png", "Registry coverage",
            "The 50-benchmark registry by category and integration status. The panel draws the H families first."),
        TABLE("Represented registry families and known gaps",
              ["Area", "Represented in panel", "Gap / next candidate"],
              [["Terminal & systems", "Terminal-Bench 2.1", "Terminal-Bench Science, CompileBench, ProgramBench, Android Bench"],
               ["Repo-level SWE", "DeepSWE, SWE-bench Verified, SWE-bench Pro, SWE-smith, SWT-Bench, FeatureBench", "SWE-bench Multilingual, Multi-SWE-bench, SWE-Lancer, DevEval"],
               ["Science & ML", "SciCode, BixBench, CodePDE, ReplicationBench, SLDBench, FeatureBench ML, build-word2vec", "Terminal-Bench Science, ScienceAgentBench Cat A, MLGym-Bench, ResearchCodeBench"],
               ["Numerical optimisation", "AlgoTune, GSO", "KernelBench (GPU; out of scope)"],
               ["Data & SQL", "Spider 2.0-DBT, DA-Code, SkillsBench (OCR)", "ADE-Bench, SpreadsheetBench Verified, BIRD-SQL"],
               ["Security", "CyberGym", "CyberSecEval (no Harbor adapter)"],
               ["Algorithms", "USACO, QCircuitBench", "LiveCodeBench / BigCodeBench (saturated; reserve only)"],
               ["Frontend / web", "—", "WebGen-Bench (LLM judge) or a SWE-bench Multimodal adapter"],
               ["DevOps / infra", "—", "DevOps-Gym (license unclear)"],
               ["Mobile / compilers", "—", "Android Bench, CompileBench, ProgramBench"],
              ], align=["l", "l", "l"],
              note="Gap rows are proposed expansion, not commitments. Each needs an adapter, license and oracle check before it enters the panel."),
    ]

    # Sources / reproduction
    blocks += [
        H(2, "Sources and reproducibility"),
        UL([
            "<b>Harness Leaderboard v0.1.12</b> — <code>cells.csv</code>, <code>trials.csv.gz</code>, <code>index.json</code>, <code>README.md</code>. SHA-256 verified against <code>index.json</code>. Filter: <code>deepseek-ai/DeepSeek-V4.1-Flash</code>; 18,632 attempted, 16,632 scored, 2,000 infra-excluded.",
            "<b>Harbor-Index 1.4</b> — tag <code>harbor-index-1.4</code>; 80 tasks, 80 task digests. Only metadata is retained in this repository; task content and images are not copied.",
            "<b>Benchmark registry</b> — the 50-family list supplied for the panel review, with H/A integration status.",
            "<b>Scripts</b> — <code>fetch_sources.py</code> (download + hash), <code>analyze_leaderboard.py</code> (measured stats), <code>parse_harbor_index.py</code> (catalog metadata), <code>select_panel.py</code> (composition + ranking), <code>build_panel_report.py</code> (this report).",
            "<b>Reproduce</b> — <code>analysis/task-screening/scripts/run_all.sh</code>. Raw sources land in <code>.cache/</code> and are gitignored.",
        ]),
    ]

    # Limitations
    blocks += [
        H(2, "Limitations"),
        UL([
            f"Only 2 of {n_fam} benchmark families have measured harness variance for this model. The measured tier is strong evidence; the provisional tier is a prior, not a measurement.",
            "The measured export is cross-sectional (one build per harness). It screens tasks but does not estimate OpenCode release effects.",
            "Harbor-Index tasks were curated for frontier models (≤33% pass). Some may be at or below the DeepSeek V4.1 Flash floor; the Stage 1 pilot must drop floor tasks.",
            "AlgoTune and GSO score speedups, which are host-sensitive. Pin the host and declare a binary threshold before the campaign.",
            "SWE-bench Pro's license metadata is inconsistent across the HF card, repo and adapter. USACO has no OSI license. Resolve both before redistributing task content.",
            "The 50-task panel is a proposal. It has not been oracle-checked, port-checked or calibrated on the four OpenCode arms.",
            "The priority scores are not probabilities. They order tasks for calibration; they do not estimate the probability that a task will discriminate.",
        ]),
    ]

    title = "A 50-task diagnostic panel for longitudinal harness evaluation"
    subtitle = (f"DeepSeek V4.1 Flash · {n_fam} benchmark families · {n_dom} domains · "
                f"generated {date.today().isoformat()}")
    md = render_md(blocks, title)
    open(f"{R}/panel-50.md", "w").write(md)
    open(f"{R}/panel-50.html", "w").write(render_html(blocks, title, subtitle, kpis))
    print("wrote", f"{R}/panel-50.md", "and", f"{R}/panel-50.html")


if __name__ == "__main__":
    main()
