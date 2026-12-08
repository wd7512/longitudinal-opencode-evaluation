"use strict";
const COLOR = { 1: "var(--s1)", 2: "var(--s2)" };
const HEAT = ["#eef4fd", "#dbe8fb", "#c5daf7", "#aecbf3", "#97bcef", "#7fade9"];
const NO_REQUEST_CAUSE = { "1.19.6": "On the large featurebench codebases its startup git snapshot used the whole 30-minute limit." };
const $ = (id) => document.getElementById(id);
const pct = (x) => `${Math.round(x * 100)}%`;
const pv = (p) => (p < 0.001 ? "<0.001" : p.toFixed(p < 0.01 ? 3 : 2));
const date = (iso, opts) => new Date(iso).toLocaleDateString("en-GB", { timeZone: "UTC", ...opts });
const color = (version) => COLOR[version.split(".")[0]];
const sum = (xs, f) => xs.reduce((a, x) => a + f(x), 0);
const median = (xs) => { const s = [...xs].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const choose = (n, k) => { let r = 1; for (let i = 1; i <= k; i++) r = (r * (n - k + i)) / i; return r; };
const mcnemar = (a, b) => (a + b ? Math.min(1, (2 * sum([...Array(Math.min(a, b) + 1).keys()], (i) => choose(a + b, i))) / 2 ** (a + b)) : 1);
function bootstrap(rows, resamples = 2000) {
  let seed = 20261208;
  const random = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t ^= t + Math.imul(t ^ (t >>> 7), 61 | t); return ((t ^ (t >>> 14)) >>> 0) / 2 ** 32; };
  const tasks = Object.values(Object.groupBy(rows, (t) => t.task)).map((ts) => [sum(ts, (t) => t.pass), ts.length]);
  const rates = Array.from({ length: resamples }, () => {
    let k = 0, n = 0;
    tasks.forEach(() => { const [tk, tn] = tasks[Math.floor(random() * tasks.length)]; k += tk; n += tn; });
    return k / n;
  }).sort((a, b) => a - b);
  return [rates[Math.floor(0.025 * resamples)], rates[Math.ceil(0.975 * resamples) - 1]];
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
  const tr = (cells, tag) => { const r = el("tr"); cells.forEach((c) => r.append(c instanceof Node ? c : el(tag, c))); return r; };
  $(id).replaceChildren(tr(head, "th"), ...rows.map((cells) => tr(cells, "td")));
}
function swatch(version) {
  const td = el("td"), dot = el("span", undefined, { class: "dot" });
  dot.style.background = color(version);
  td.append(dot, version);
  return td;
}

let data, wave = "all", mode = "all";
function render() {
  const trials = data.trials.filter((t) => wave === "all" || t.wave === wave);
  const versions = data.releases.map((r) => r.version);
  const stats = Object.fromEntries(data.releases.map((r) => {
    const rows = trials.filter((t) => t.version === r.version), kept = rows.filter((t) => mode === "all" || !t.no_request);
    const k = sum(kept, (t) => t.pass);
    return [r.version, { ...r, rows, k, n: kept.length, rate: k / kept.length, ci: bootstrap(kept) }];
  }));
  const tasks = [...new Set(trials.map((t) => t.task))].sort();
  const blocks = Object.values(Object.groupBy(trials, (t) => `${t.wave}/${t.block}`)).map((b) => Object.fromEntries(b.map((t) => [t.version, t])));
  $("subtitle").textContent = `${wave === "all" ? "All waves" : wave.replace("wave-", "Wave ")}: ${tasks.length} tasks, ${blocks.length} blocks, ` +
    `${trials.length} trials. Dot: pass rate; line: 95% bootstrap interval (2,000 resamples of whole tasks). Releases in order of release date.`;
  const silent = versions.filter((v) => stats[v].rows.some((t) => t.no_request));
  $("note").textContent = silent.map((v) => `OpenCode ${v}: ${sum(stats[v].rows, (t) => t.no_request)} trials never reached the model. ${NO_REQUEST_CAUSE[v] || ""}`).join(" ") +
    (silent.length ? (mode === "all" ? " They count as fails here." : " They are left out here.") : "");

  const W = 800, H = 320, L = 44, T = 16, B = 52, band = (W - L) / versions.length;
  const x = (i) => L + band * (i + 0.5), y = (v) => T + (H - T - B) * (1 - v);
  const chart = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Pass rate by release" });
  [0, 0.25, 0.5, 0.75, 1].forEach((v) => chart.append(svg("line", { x1: L, x2: W, y1: y(v), y2: y(v), class: v ? "grid" : "axis" }), svg("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end" }, pct(v))));
  versions.forEach((v, i) => {
    const s = stats[v], g = svg("g", { tabindex: 0 });
    g.append(svg("title", {}, `OpenCode ${v}: ${s.k} of ${s.n} passed (${pct(s.rate)}, 95% ${pct(s.ci[0])}–${pct(s.ci[1])})`),
      svg("rect", { x: x(i) - 40, width: 80, y: T, height: H - T - B, fill: "transparent" }),
      svg("line", { x1: x(i), x2: x(i), y1: y(s.ci[0]), y2: y(s.ci[1]), stroke: color(v), class: "whisker" }),
      svg("circle", { cx: x(i), cy: y(s.rate), r: 6, fill: color(v), class: "mark" }),
      svg("text", { x: x(i) + 12, y: y(s.rate) + 4, class: "value" }, pct(s.rate)),
      svg("text", { x: x(i), y: H - B + 22, "text-anchor": "middle", class: "value" }, v),
      svg("text", { x: x(i), y: H - B + 40, "text-anchor": "middle" }, date(s.date, { month: "short", year: "numeric" })));
    chart.append(g);
  });
  $("chart").replaceChildren(chart);

  table("versions", ["Release", "Released", "Passed", "Rate", "95% interval", "Never reached model", "Timed out", "Median agent min", "Est. cost"],
    versions.map((v) => { const s = stats[v]; return [swatch(v), date(s.date, { dateStyle: "medium" }), `${s.k}/${s.n}`, pct(s.rate), `${pct(s.ci[0])}–${pct(s.ci[1])}`,
      `${sum(s.rows, (t) => t.no_request)}`, `${sum(s.rows, (t) => t.timed_out)}`, median(s.rows.map((t) => t.minutes)).toFixed(1), `$${sum(s.rows, (t) => t.cost).toFixed(2)}`]; }));

  const pairs = versions.flatMap((a, i) => versions.slice(i + 1).map((b) => {
    const kept = blocks.filter((r) => r[a] && r[b] && (mode === "all" || (!r[a].no_request && !r[b].no_request)));
    const byTask = Object.groupBy(kept, (r) => r[a].task), net = Object.values(byTask).map((rs) => sum(rs, (r) => r[a].pass - r[b].pass));
    const onlyA = sum(kept, (r) => r[a].pass > r[b].pass), onlyB = sum(kept, (r) => r[b].pass > r[a].pass);
    return { a, b, n: kept.length, onlyA, onlyB, p: mcnemar(onlyA, onlyB), tasks: `${net.filter((d) => d > 0).length} / ${net.filter((d) => d < 0).length}` };
  }));
  const adjusted = holm(pairs.map((r) => r.p));
  table("pairs", ["Comparison", "Blocks", "Only first passed", "Only second passed", "p", "Holm p", "Tasks favouring first / second"],
    pairs.map((r, i) => [`${r.a} vs ${r.b}`, `${r.n}`, `${r.onlyA}`, `${r.onlyB}`, pv(r.p), el("td", pv(adjusted[i]), { class: adjusted[i] < 0.05 ? "strong" : "muted" }), r.tasks]));

  table("tasks", ["Task", ...versions], tasks.map((task) => [task, ...versions.map((v) => {
    const rows = stats[v].rows.filter((t) => t.task === task), k = sum(rows, (t) => t.pass), nr = sum(rows, (t) => t.no_request);
    const step = Math.round((k / rows.length) * (HEAT.length - 1)), td = el("td", undefined, { class: "cell" });
    const cell = el("span", `${k}/${rows.length}${nr ? ` NR ${nr}` : ""}`);
    Object.assign(cell.style, { background: HEAT[step], color: "#1b2333" });
    td.append(cell);
    return td;
  })]));
}

fetch("data.json").then((r) => r.json()).then((d) => {
  data = d;
  $("model").textContent = `${d.model}, variant ${d.variant}`;
  ["all", ...new Set(d.trials.map((t) => t.wave))].forEach((w) =>
    $("wave").append(el("option", w === "all" ? "All waves" : w.replace("wave-", "Wave "), { value: w })));
  $("wave").onchange = (e) => { wave = e.target.value; render(); };
  $("mode").onchange = (e) => { mode = e.target.value; render(); };
  render();
});
