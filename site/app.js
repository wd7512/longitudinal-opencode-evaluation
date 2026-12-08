"use strict";
const SERIES = { 1: { fill: "var(--s1)", edge: "var(--e1)", shape: "circle" }, 2: { fill: "var(--s2)", edge: "var(--e2)", shape: "diamond" } };
const HEAT = ["#ffffff", "#efe8fc", "#dccdf7", "#bfa6ef", "#9673dd", "#5b2fa8"];
const NO_REQUEST_CAUSE = { "1.19.6": "On the large featurebench codebases its startup git snapshot used the whole 30-minute limit." };
const $ = (id) => document.getElementById(id);
const pct = (x) => `${Math.round(x * 100)}%`;
const pv = (p) => (p < 0.001 ? "<0.001" : p.toFixed(p < 0.01 ? 3 : 2));
const date = (iso, opts) => new Date(iso).toLocaleDateString("en-GB", { timeZone: "UTC", ...opts });
const series = (version) => SERIES[version.split(".")[0]];
const sum = (xs, f) => xs.reduce((a, x) => a + f(x), 0);
const median = (xs) => { const s = [...xs].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const choose = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = (r * (n - k + i)) / i; return r; };
const mcnemar = (a, b) => (a + b ? Math.min(1, (2 * sum([...Array(Math.min(a, b) + 1).keys()], (i) => choose(a + b, i))) / 2 ** (a + b)) : 1);
function bootstrap(rows, stat, resamples = 2000) {
  let seed = 20261208;
  const random = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32; };
  const tasks = Object.values(Object.groupBy(rows, (t) => t.task));
  const draws = Array.from({ length: resamples }, () => stat(tasks.flatMap(() => tasks[Math.floor(random() * tasks.length)]))).sort((a, b) => a - b);
  return [draws[Math.floor(0.025 * resamples)], draws[Math.ceil(0.975 * resamples) - 1]];
}
function holm(ps) {
  const order = ps.map((p, i) => i).sort((a, b) => ps[a] - ps[b]), out = [];
  order.reduce((run, i, rank) => (out[i] = Math.max(run, Math.min(1, (ps.length - rank) * ps[i]))), 0);
  return out;
}
function el(tag, text, attrs = {}, ns) {
  const node = ns ? document.createElementNS("http://www.w3.org/2000/svg", tag) : document.createElement(tag);
  Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, v));
  if (text !== undefined) node.textContent = text;
  return node;
}
const svg = (tag, attrs, text) => el(tag, text, attrs, true);
function table(id, head, rows) {
  const tr = (cells, tag) => {
    const r = el("tr");
    cells.forEach((c, i) => r.append(c instanceof Node ? c : tag === "th" ? el("th", c, { scope: "col" }) : i ? el("td", c) : el("th", c, { scope: "row" })));
    return r;
  };
  $(id).replaceChildren(el("thead"), el("tbody"));
  $(id).tHead.append(tr(head, "th"));
  $(id).tBodies[0].append(...rows.map((cells) => tr(cells, "td")));
}
function marker(version, cx, cy, r) {
  const { fill, edge, shape } = series(version);
  const attrs = { fill, stroke: edge, "stroke-width": 1.5 };
  return shape === "circle" ? svg("circle", { cx, cy, r, ...attrs })
    : svg("polygon", { points: `${cx},${cy - r * 1.3} ${cx + r * 1.3},${cy} ${cx},${cy + r * 1.3} ${cx - r * 1.3},${cy}`, ...attrs });
}
function key(version) {
  const icon = svg("svg", { width: 14, height: 14, viewBox: "0 0 14 14", "aria-hidden": "true", class: "key" });
  icon.append(marker(version, 7, 7, 5));
  return icon;
}
function versionCell(version) {
  const th = el("th", undefined, { scope: "row" });
  th.append(key(version), version);
  return th;
}

function frame(id, H, label) {
  const W = Math.max(280, $(id).clientWidth);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": label });
  $(id).replaceChildren(root);
  return [root, W];
}
function niceStep(max) { return [0.5, 1, 2, 5, 10, 20, 50].find((s) => max / s <= 5); }
const money = (x) => `$${x < 0.1 ? x.toFixed(3) : x.toFixed(2)}`;

function pareto(stats, versions, axis) {
  const xv = (v) => stats[v][axis], xci = (v) => stats[v][`${axis}Ci`], log = axis === "cost";
  const lo = Math.min(...versions.map((v) => xci(v)[0])), hi = Math.max(...versions.map((v) => xci(v)[1]));
  const fmt = (n) => (log ? money(n) : `${n.toFixed(1)} min`);
  const dom = log ? [lo / 1.3, hi * 1.3] : [0, hi * 1.08];
  const frontier = [...versions].sort((a, b) => xv(a) - xv(b)).reduce((f, v) => (!f.length || stats[v].rate > stats[f.at(-1)].rate ? [...f, v] : f), []);
  const label = `Pass rate against ${axis === "cost" ? "estimated cost per trial" : "median agent time"}. ` +
    versions.map((v) => `OpenCode ${v}: ${pct(stats[v].rate)} at ${fmt(xv(v))} (95% ${fmt(xci(v)[0])}–${fmt(xci(v)[1])})${frontier.includes(v) ? ", on the frontier" : ""}.`).join(" ");
  const H = 320, L = 44, R = 24, T = 16, B = 48, [root, W] = frame("chart", H, label);
  const t = (x) => (log ? Math.log(x) : x), x = (v) => L + ((t(v) - t(dom[0])) / (t(dom[1]) - t(dom[0]))) * (W - L - R), y = (r) => T + (H - T - B) * (1 - r);
  const ticks = log ? [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2].filter((v) => v >= dom[0] && v <= dom[1])
    : Array.from({ length: Math.floor(dom[1] / niceStep(dom[1])) + 1 }, (_, i) => i * niceStep(dom[1]));
  [0, 0.25, 0.5, 0.75, 1].forEach((r) => root.append(svg("line", { x1: L, x2: W - R, y1: y(r), y2: y(r), class: r ? "grid" : "axis" }), svg("text", { x: L - 8, y: y(r) + 4, "text-anchor": "end" }, pct(r))));
  ticks.forEach((v) => root.append(svg("text", { x: x(v), y: H - B + 20, "text-anchor": "middle" }, log ? `$${v}` : `${v}`)));
  root.append(svg("text", { x: L + (W - L - R) / 2, y: H - 8, "text-anchor": "middle" }, log ? "Estimated cost per trial (log scale) →" : "Median agent time per trial (minutes) →"));
  const pts = versions.map((v) => ({ v, px: x(xv(v)), py: y(stats[v].rate) })).sort((a, b) => a.px - b.px);
  pts.forEach((p, i) => { const prev = pts[i - 1]; if (prev && Math.abs(p.px - prev.px) < 12) { prev.px -= 6; p.px += 6; } });
  pts.forEach((p) => { const shift = p.px - x(xv(p.v)); [p.x0, p.x1] = xci(p.v).map((c) => x(c) + shift); });
  const at = Object.fromEntries(pts.map((p) => [p.v, p]));
  const placed = pts.flatMap((p) => [[p.px - 9, p.px + 9, p.py - 9, p.py + 9], [p.px - 3, p.px + 3, y(stats[p.v].ci[1]), y(stats[p.v].ci[0])], [p.x0, p.x1, p.py - 3, p.py + 3]]);
  root.append(svg("polyline", { points: frontier.map((v) => `${at[v].px},${at[v].py}`).join(" "), class: "frontier" }));
  const labels = svg("g", { "aria-hidden": "true" }), marks = svg("g", { "aria-hidden": "true" });
  pts.forEach(({ v, px, py, x0, x1 }) => {
    const s = stats[v], spots = [[px + 12, py + 4, "start"], [px - 14, py + 4, "end"], [px + 12, py - 12, "start"], [px - 14, py - 12, "end"], [px + 12, py + 20, "start"], [px - 14, py + 20, "end"], [px + 6, py - 22, "start"], [px + 6, py + 30, "start"]];
    const free = (w) => ([lx, ly, a]) => { const x0 = a === "start" ? lx : lx - w; return !placed.some((b) => x0 < b[1] && b[0] < x0 + w && ly - 11 < b[3] && b[2] < ly + 4); };
    const [text, spot] = [`${v} · ${pct(s.rate)}`, v].map((t) => [t, spots.find(free(t.length * 7.5))]).find(([, sp]) => sp) || [v, spots[0]];
    const w = text.length * 7.5, [lx, ly, anchor] = spot;
    placed.push([anchor === "start" ? lx : lx - w, anchor === "start" ? lx + w : lx, ly - 11, ly + 4]);
    const g = svg("g");
    g.append(svg("title", {}, `OpenCode ${v}: ${s.k} of ${s.n} passed (${pct(s.rate)}, 95% ${pct(s.ci[0])}–${pct(s.ci[1])}); ${money(s.cost)} per trial (95% ${money(s.costCi[0])}–${money(s.costCi[1])}); median ${s.minutes.toFixed(1)} min (95% ${s.minutesCi[0].toFixed(1)}–${s.minutesCi[1].toFixed(1)})`),
      svg("line", { x1: px, x2: px, y1: y(s.ci[0]), y2: y(s.ci[1]), stroke: series(v).edge, class: "whisker" }),
      svg("line", { x1: x0, x2: x1, y1: py, y2: py, stroke: series(v).edge, class: "whisker" }),
);
    root.append(g);
    marks.append(marker(v, px, py, 6));
    labels.append(svg("rect", { x: (anchor === "start" ? lx : lx - w) - 3, y: ly - 12, width: w + 6, height: 16, rx: 4, fill: "var(--page)", opacity: 0.9 }),
      svg("text", { x: lx, y: ly, "text-anchor": anchor, class: "value" }, text));
  });
  root.append(labels, marks);
}

function bars(id, versions, values, cis, fmt, label, ceiling) {
  const H = 107, T = 12, B = 22, L = ceiling ? 40 : 8, [root, W] = frame(id, H, `${label}. ` + versions.map((v, i) => `OpenCode ${v}: ${fmt(values[i])} (95% ${fmt(cis[i][0])}–${fmt(cis[i][1])}).`).join(" "));
  const band = (W - L - 8) / versions.length, max = ceiling || Math.max(...cis.map((c) => c[1])), y = (v) => T + (H - T - B) * (1 - v / max), base = H - B;
  if (ceiling) [0.5, 1].forEach((r) => root.append(svg("line", { x1: L, x2: W - 8, y1: y(r), y2: y(r), class: "grid" }), svg("text", { x: L - 8, y: y(r) + 4, "text-anchor": "end" }, fmt(r))));
  root.append(svg("line", { x1: L, x2: W - 8, y1: base, y2: base, class: "axis" }), ...(ceiling ? [svg("text", { x: L - 8, y: base + 4, "text-anchor": "end" }, fmt(0))] : []));
  versions.forEach((v, i) => {
    const cx = L + band * (i + 0.5), top = y(values[i]), w = Math.min(56, band * 0.35), r = Math.min(4, base - top), x0 = cx - w / 2;
    const g = svg("g"), [lo, hi] = cis[i].map(y);
    g.append(svg("title", {}, `OpenCode ${v}: ${fmt(values[i])}, 95% interval ${fmt(cis[i][0])}–${fmt(cis[i][1])}`), svg("path", { d: `M${x0},${base} V${top + r} Q${x0},${top} ${x0 + r},${top} H${x0 + w - r} Q${x0 + w},${top} ${x0 + w},${top + r} V${base} Z`,
      fill: series(v).fill, stroke: series(v).edge, "stroke-width": 1.5 }),
      ...[[cx, cx, lo, hi], [cx - 5, cx + 5, lo, lo], [cx - 5, cx + 5, hi, hi]].map(([x1, x2, y1, y2]) => svg("line", { x1, x2, y1, y2, stroke: "var(--ink)", class: "whisker" })),
      svg("text", { x: cx + w / 2 + 6, y: Math.min(base - 3, Math.max(top + 12, T + 10)), class: "value" }, fmt(values[i])),
      svg("text", { x: cx, y: H - 6, "text-anchor": "middle" }, v));
    root.append(g);
  });
}

let data, wave = "all", mode = "all", axis = "cost", pick = [];
function render() {
  const trials = data.trials.filter((t) => wave === "all" || t.wave === wave);
  const versions = data.releases.map((r) => r.version);
  const stats = Object.fromEntries(data.releases.map((r) => {
    const rows = trials.filter((t) => t.version === r.version), kept = rows.filter((t) => mode === "all" || !t.no_request);
    const k = sum(kept, (t) => t.pass);
    return [r.version, { ...r, rows, k, n: kept.length, rate: k / kept.length, ci: bootstrap(kept, (ts) => sum(ts, (t) => t.pass) / ts.length),
      cost: sum(kept, (t) => t.cost) / kept.length, costCi: bootstrap(kept, (ts) => sum(ts, (t) => t.cost) / ts.length),
      minutes: median(kept.map((t) => t.minutes)), minutesCi: bootstrap(kept, (ts) => median(ts.map((t) => t.minutes))) }];
  }));
  const tasks = [...new Set(trials.map((t) => t.task))].sort();
  const blocks = Object.values(Object.groupBy(trials, (t) => `${t.wave}/${t.block}`)).map((b) => Object.fromEntries(b.map((t) => [t.version, t])));
  $("subtitle").textContent = `${wave === "all" ? "All waves" : wave.replace("wave-", "Wave ")}: ${tasks.length} tasks, ${blocks.length} blocks, ` +
    `${trials.length} trials. Marker: pass rate; vertical line: 95% bootstrap interval (2,000 resamples of whole tasks). ` +
    "Horizontal line: the same kind of interval for " + (axis === "cost" ? "cost" : "time") + ". Grey line: the frontier, releases that no other release beats on both pass rate and " + (axis === "cost" ? "cost." : "time.");
  const silent = versions.filter((v) => stats[v].rows.some((t) => t.no_request));
  $("note").textContent = silent.map((v) => `OpenCode ${v}: ${sum(stats[v].rows, (t) => t.no_request)} trials never reached the model. ${NO_REQUEST_CAUSE[v] || ""}`).join(" ") +
    (silent.length ? (mode === "all" ? " They count as fails here." : " They are left out here.") : "");

  $("chart-title").textContent = `Pass rate against ${axis === "cost" ? "cost" : "time"}`;
  pareto(stats, versions, axis);
  bars("rate", versions, versions.map((v) => stats[v].rate), versions.map((v) => stats[v].ci), pct, "Pass rate by release", 1);
  bars("time", versions, versions.map((v) => stats[v].minutes), versions.map((v) => stats[v].minutesCi), (m) => `${m.toFixed(1)} min`, "Median agent time per trial");
  bars("cost", versions, versions.map((v) => stats[v].cost), versions.map((v) => stats[v].costCi), money, "Estimated cost per trial");

  table("versions", ["Release", "Released", "Passed", "Rate", "95% interval", "Never reached model", "Timed out", "Median agent min", "Est. cost per trial"],
    versions.map((v) => { const s = stats[v]; return [versionCell(v), date(s.date, { dateStyle: "medium" }), `${s.k}/${s.n}`, pct(s.rate), `${pct(s.ci[0])}–${pct(s.ci[1])}`,
      `${sum(s.rows, (t) => t.no_request)}`, `${sum(s.rows, (t) => t.timed_out)}`, s.minutes.toFixed(1), money(s.cost)]; }));

  const pairs = versions.flatMap((a, i) => versions.slice(i + 1).map((b) => {
    const kept = blocks.filter((r) => r[a] && r[b] && (mode === "all" || (!r[a].no_request && !r[b].no_request)));
    const net = Object.values(Object.groupBy(kept, (r) => r[a].task)).map((rs) => sum(rs, (r) => r[a].pass - r[b].pass));
    const count = (f) => sum(kept, (r) => +f(r[a].pass, r[b].pass)), onlyA = count((p, q) => p > q), onlyB = count((p, q) => q > p);
    return { a, b, n: kept.length, both: count((p, q) => p && q), neither: count((p, q) => !p && !q), onlyA, onlyB, p: mcnemar(onlyA, onlyB),
      tasksA: net.filter((d) => d > 0).length, tasksB: net.filter((d) => d < 0).length };
  }));
  holm(pairs.map((r) => r.p)).forEach((h, i) => (pairs[i].holm = h));
  const [A, B] = pick, flip = versions.indexOf(A) > versions.indexOf(B), r = pairs.find((q) => [q.a, q.b].sort().join() === [A, B].sort().join());
  if (!r) {
    $("pair").replaceChildren();
    $("verdict").replaceChildren(el("p", "Pick two different releases.", { class: "muted" }));
  } else {
    const [oA, oB, tA, tB] = flip ? [r.onlyB, r.onlyA, r.tasksB, r.tasksA] : [r.onlyA, r.onlyB, r.tasksA, r.tasksB];
    const head = (v) => { const th = el("th", undefined, { scope: "col" }); th.append(key(v), v); return th; };
    const shared = (n) => el("td", `${n}`, { colspan: 2, class: "shared" });
    const [a, b] = [stats[A], stats[B]];
    table("pair", ["", head(A), head(B)], [
      ["Pass rate", pct(a.rate), pct(b.rate)],
      ["95% interval", `${pct(a.ci[0])}–${pct(a.ci[1])}`, `${pct(b.ci[0])}–${pct(b.ci[1])}`],
      ["Blocks only this release passed", `${oA}`, `${oB}`],
      ["Tasks where this release passed more", `${tA}`, `${tB}`],
      ["Blocks both passed", shared(r.both)],
      ["Blocks neither passed", shared(r.neither)],
      ["Median agent time", `${a.minutes.toFixed(1)} min`, `${b.minutes.toFixed(1)} min`],
      ["Est. cost per trial", money(a.cost), money(b.cost)],
    ]);
    const better = oA > oB ? A : B;
    const verdict = r.holm < 0.05 ? `${better} passes more often, and the difference holds after correcting for all six pairs.`
      : oA === oB ? "No difference: each passed alone equally often." : `${better} passed alone more often, but the difference is not clear after correcting for all six pairs.`;
    $("verdict").replaceChildren(el("p", verdict, { class: "verdict" }),
      el("p", `${r.n} blocks. Exact McNemar p = ${pv(r.p)}; Holm-adjusted over the six pairs p = ${pv(r.holm)}.`, { class: "muted" }));
  }

  table("tasks", ["Task", ...versions], tasks.map((task) => [task, ...versions.map((v) => {
    const rows = stats[v].rows.filter((t) => t.task === task), k = sum(rows, (t) => t.pass), nr = sum(rows, (t) => t.no_request);
    const step = Math.round((k / rows.length) * (HEAT.length - 1)), td = el("td", undefined, { class: "cell" });
    const cell = el("span", `${k}/${rows.length}`);
    if (nr) cell.append(" ", el("abbr", `NR ${nr}`, { title: `${nr} never reached the model` }));
    Object.assign(cell.style, { background: HEAT[step], color: step === HEAT.length - 1 ? "#ffffff" : "#1f1f1f" });
    td.append(cell);
    return td;
  })]));
}

fetch("data.json").then((r) => r.json()).then((d) => {
  data = d;
  const versions = d.releases.map((r) => r.version);
  pick = [versions[0], versions.at(-1)];
  $("model").textContent = `${d.model}, variant ${d.variant}`;
  ["all", ...new Set(d.trials.map((t) => t.wave))].forEach((w) =>
    $("wave").append(el("option", w === "all" ? "All waves" : w.replace("wave-", "Wave "), { value: w })));
  ["pa", "pb"].forEach((id, i) => {
    versions.forEach((v) => $(id).append(el("option", v, { value: v })));
    $(id).value = pick[i];
    $(id).onchange = (e) => { pick[i] = e.target.value; render(); };
  });
  $("wave").onchange = (e) => { wave = e.target.value; render(); };
  $("mode").onchange = (e) => { mode = e.target.value; render(); };
  $("axis").onchange = (e) => { axis = e.target.value; render(); };
  let pending;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
  render();
});
