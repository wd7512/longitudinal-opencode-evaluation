"use strict";
const SERIES = { 1: { fill: "var(--s1)", edge: "var(--e1)", shape: "circle" }, 2: { fill: "var(--s2)", edge: "var(--e2)", shape: "diamond" } };
const HEAT = ["#ffffff", "#efe8fc", "#dccdf7", "#bfa6ef", "#9673dd", "#5b2fa8"];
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
function marker(version, cx, cy, r, paint) {
  const { fill, edge, shape } = series(version);
  const attrs = { fill: paint || fill, stroke: paint || edge, "stroke-width": 1.5 };
  return shape === "circle" ? svg("circle", { cx, cy, r, ...attrs })
    : svg("polygon", { points: `${cx},${cy - r * 1.3} ${cx + r * 1.3},${cy} ${cx},${cy + r * 1.3} ${cx - r * 1.3},${cy}`, ...attrs });
}
function key(version, paint) {
  const icon = svg("svg", { width: 14, height: 14, viewBox: "0 0 14 14", "aria-hidden": "true", class: "key" });
  icon.append(marker(version, 7, 7, 5, paint));
  return icon;
}
function versionCell(version) {
  const th = el("th", undefined, { scope: "row" });
  th.append(key(version), version);
  return th;
}

function frame(id, H, label) {
  const W = Math.max(240, $(id).clientWidth);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": label });
  $(id).replaceChildren(root);
  return [root, W];
}
function niceStep(max, intervals) { const m = 10 ** Math.floor(Math.log10(max / intervals)); return [1, 2, 5, 10].map((k) => k * m).find((s) => max / s <= intervals); }
const money = (x) => `$${x < 0.1 ? x.toFixed(3) : x.toFixed(2)}`;

function pareto(stats, versions, axis) {
  const xv = (v) => stats[v][axis], xci = (v) => stats[v][`${axis}Ci`], isCost = axis === "cost";
  const fmt = (n) => (isCost ? money(n) : `${n.toFixed(1)} min`), hi = Math.max(...versions.map(xv), 0.001) * 1.12;
  const frontier = [...versions].sort((a, b) => xv(a) - xv(b) || stats[b].rate - stats[a].rate).reduce((f, v) => (!f.length || stats[v].rate > stats[f.at(-1)].rate ? [...f, v] : f), []);
  const label = `Pass rate against ${axis === "cost" ? "estimated cost per trial" : "median agent time"}. ` +
    versions.map((v) => `OpenCode ${v}: ${pct(stats[v].rate)} at ${fmt(xv(v))} (95% ${fmt(xci(v)[0])}–${fmt(xci(v)[1])})${frontier.includes(v) ? ", on the frontier" : ""}.`).join(" ");
  const H = 320, L = 42, T = 16, B = 48, [root, W] = frame("chart", H, label);
  const compact = W < 540, R = 18;
  const plotRight = W - R;
  const step = niceStep(hi, Math.max(2, Math.min(5, Math.floor((plotRight - L) / 53))));
  const x = (v) => L + (v / hi) * (W - L - R), y = (r) => T + (H - T - B) * (1 - r);
  const ticks = Array.from({ length: Math.floor(hi / step + 1e-9) + 1 }, (_, i) => i * step);
  [0, 0.25, 0.5, 0.75, 1].forEach((r) => root.append(svg("line", { x1: L, x2: W - R, y1: y(r), y2: y(r), class: r ? "grid" : "axis" }), svg("text", { x: L - 8, y: y(r) + 4, "text-anchor": "end" }, pct(r))));
  ticks.forEach((v) => root.append(svg("text", { x: x(v), y: H - B + 20, "text-anchor": "middle" }, isCost ? `$${v.toFixed(Math.max(2, -Math.floor(Math.log10(step))))}` : `${v}`)));
  root.append(svg("text", { x: (L + plotRight) / 2, y: H - 8, "text-anchor": "middle" }, isCost ? "Cost per trial" : "Median time (min)"));
  const pts = versions.map((v, i) => ({ v, px: x(xv(v)), py: y(stats[v].rate), paint: `var(--plot-${i + 1}, ${series(v).edge})` }));
  // Use the full plotting width on phones; put precise values in a keyed list below.
  $("plot-key").hidden = !compact;
  $("plot-key").replaceChildren(...(compact ? pts.map(({ v, paint }) => {
    const row = el("li");
    row.append(key(v, paint), el("span", v), el("strong", pct(stats[v].rate)), el("span", fmt(xv(v))));
    return row;
  }) : []));
  const at = Object.fromEntries(pts.map((p) => [p.v, p]));
  root.append(svg("polyline", { points: frontier.map((v) => at[v].px + "," + at[v].py).join(" "), class: "frontier" }));
  const placed = pts.flatMap(({ v, px, py }) => [[px - 9, px + 9, py - 9, py + 9], [px - 3, px + 3, y(stats[v].ci[1]), y(stats[v].ci[0])]]);
  for (const { v, px, py, paint } of pts) {
    const s = stats[v];
    root.append(svg("line", { x1: px, x2: px, y1: y(s.ci[0]), y2: y(s.ci[1]), stroke: paint, class: "whisker" }));
  }
  if (!compact) for (const { v, px, py } of [...pts].sort((a, b) => a.px - b.px)) {
    const spots = [[12, 4], [-12, 4], [0, y(stats[v].ci[1]) - py - 6], [0, y(stats[v].ci[0]) - py + 16], [10, -12], [-10, -12], [10, 20], [-10, 20]];
    const box = (t, [dx, dy]) => { const w = t.length * 7.2, x0 = dx > 0 ? px + dx : dx < 0 ? px + dx - w : px - w / 2; return [x0, x0 + w, py + dy - 12, py + dy + 4]; };
    const free = (b) => b[0] >= L && b[1] <= W - 4 && b[2] >= 0 && b[3] <= H - B && !placed.some((o) => b[0] < o[1] && o[0] < b[1] && b[2] < o[3] && o[2] < b[3]);
    const [text, spot] = [v + " · " + pct(stats[v].rate), v].flatMap((t) => spots.map((sp) => [t, sp])).find(([t, sp]) => free(box(t, sp))) || [v, spots[0]];
    const b = box(text, spot);
    placed.push(b);
    root.append(svg("rect", { x: b[0] - 3, y: b[2], width: b[1] - b[0] + 6, height: 16, rx: 4, class: "label-bg" }),
      svg("text", { x: spot[0] > 0 ? b[0] : spot[0] < 0 ? b[1] : px, y: py + spot[1], "text-anchor": spot[0] > 0 ? "start" : spot[0] < 0 ? "end" : "middle", class: "value pareto-label" }, text));
  }
  for (const { v, px, py, paint } of pts) {
    // Shrink nearby markers rather than shifting the measured coordinates.
    const nearest = Math.min(...pts.filter((p) => p.v !== v).map((p) => Math.hypot(px - p.px, py - p.py)));
    const radius = Math.min(6, Math.max(1.25, (nearest - 2) / 2.6));
    const mark = marker(v, px, py, radius, paint);
    mark.setAttribute("data-version", v);
    const s = stats[v];
    mark.append(svg("title", {}, v + ": " + s.k + "/" + s.n + " passed (" + pct(s.rate) + ", 95% " + pct(s.ci[0]) + "–" + pct(s.ci[1]) + "); " +
      money(s.cost) + " per trial (95% " + money(s.costCi[0]) + "–" + money(s.costCi[1]) + "); median " + s.minutes.toFixed(1) +
      " min (95% " + s.minutesCi[0].toFixed(1) + "–" + s.minutesCi[1].toFixed(1) + ")."));
    root.append(mark);
  }
}

const mb = (x) => (!Number.isFinite(x) ? "–" : x >= 1024 ? `${(x / 1024).toFixed(1)} GB` : `${Math.round(x)} MB`);
function memoryBars(versions, stats) {
  const H = 170, T = 24, B = 40, L = 52;
  const [root, W] = frame("memory", H, "Highest peak memory of any matched task trial, with the say-hello baseline. " +
    versions.map((v) => `OpenCode ${v}: max ${mb(stats[v].memory)}, baseline ${mb(stats[v].probe)}.`).join(" "));
  const top = Math.max(...versions.map((v) => stats[v].memory)), step = top >= 1024 ? niceStep(top / 1024, 4) * 1024 : niceStep(top, 4), max = step * Math.ceil(top / step);
  const band = (W - L - 8) / versions.length, y = (v) => T + (H - T - B) * (1 - v / max), base = H - B;
  for (let g = step; g <= max; g += step) root.append(svg("line", { x1: L, x2: W - 8, y1: y(g), y2: y(g), class: "grid" }), svg("text", { x: L - 8, y: y(g) + 4, "text-anchor": "end" }, mb(g)));
  root.append(svg("line", { x1: L, x2: W - 8, y1: base, y2: base, class: "axis" }), svg("text", { x: L - 8, y: base + 4, "text-anchor": "end" }, "0"));
  versions.forEach((v, i) => {
    const s = stats[v], t = s.memoryTrial, cx = L + band * (i + 0.5), top = y(s.memory), w = Math.min(56, band * 0.35), r = Math.min(4, base - top), x0 = cx - w / 2;
    const g = svg("g");
    g.append(svg("title", {}, `OpenCode ${v}: max ${mb(s.memory)} (${t.task}, repetition ${t.rep}); say-hello baseline ${mb(s.probe)}`),
      svg("path", { d: `M${x0},${base} V${top + r} Q${x0},${top} ${x0 + r},${top} H${x0 + w - r} Q${x0 + w},${top} ${x0 + w},${top + r} V${base} Z`,
        fill: series(v).fill, stroke: series(v).edge, "stroke-width": 1.5 }),
      svg("line", { x1: x0 - 6, x2: x0 + w + 6, y1: y(s.probe), y2: y(s.probe), class: "baseline" }),
      svg("text", { x: cx, y: top - 6, "text-anchor": "middle", class: "value bar-value" }, mb(s.memory)),
      svg("text", { x: cx, y: H - 22, "text-anchor": "middle" }, v),
      svg("text", { x: cx, y: H - 6, "text-anchor": "middle", class: "baseline-label" }, `base ${mb(s.probe)}`));
    root.append(g);
  });
}
function bars(id, versions, values, fmt, label, ceiling) {
  const H = 117, T = 24, B = 22, L = ceiling ? 40 : 8, [root, W] = frame(id, H, `${label}. ` + versions.map((v, i) => `OpenCode ${v}: ${fmt(values[i])}.`).join(" "));
  const band = (W - L - 8) / versions.length, max = ceiling || Math.max(...values, 0.001), y = (v) => T + (H - T - B) * (1 - v / max), base = H - B;
  if (ceiling) [0.5, 1].forEach((r) => root.append(svg("line", { x1: L, x2: W - 8, y1: y(r), y2: y(r), class: "grid" }), svg("text", { x: L - 8, y: y(r) + 4, "text-anchor": "end" }, fmt(r))));
  root.append(svg("line", { x1: L, x2: W - 8, y1: base, y2: base, class: "axis" }), ...(ceiling ? [svg("text", { x: L - 8, y: base + 4, "text-anchor": "end" }, fmt(0))] : []));
  versions.forEach((v, i) => {
    const cx = L + band * (i + 0.5), top = y(values[i]), w = Math.min(56, band * 0.35), r = Math.min(4, base - top), x0 = cx - w / 2;
    const g = svg("g");
    g.append(svg("title", {}, `OpenCode ${v}: ${fmt(values[i])}`), svg("path", { d: `M${x0},${base} V${top + r} Q${x0},${top} ${x0 + r},${top} H${x0 + w - r} Q${x0 + w},${top} ${x0 + w},${top + r} V${base} Z`,
      fill: series(v).fill, stroke: series(v).edge, "stroke-width": 1.5 }),
      svg("text", { x: cx, y: top - 6, "text-anchor": "middle", class: "value bar-value" }, fmt(values[i])),
      svg("text", { x: cx, y: H - 6, "text-anchor": "middle" }, v));
    root.append(g);
  });
}

const DRIFT = {
  "probe:tokens": { label: "Say-hello probe: tokens out per request", value: (r) => r.tokens, fmt: (x) => `${Math.round(x)}` },
  "task:ttft": { label: "Task requests: median time to first token", value: (r) => r.ttft, fmt: (x) => `${x.toFixed(1)} s` },
  "task:speed": { label: "Task requests: median output speed", value: (r) => r.speed, fmt: (x) => `${Math.round(x)} tok/s` },
  "task:tokens": { label: "Task requests: median tokens out per request", value: (r) => r.tokens, fmt: (x) => `${Math.round(x)}` },
  "task:errors": { label: "Task requests: share that failed", value: (r) => r.errors / r.n, fmt: (x) => `${(x * 100).toFixed(1)}%` },
};
function drift(metric) {
  const m = DRIFT[metric], kind = metric.split(":")[0];
  const all = data.releases.map((r) => r.version), versions = [...new Set(data.monitor.days.map((r) => r.version))].sort((a, b) => all.indexOf(a) - all.indexOf(b));
  const paint = (v) => `var(--plot-${all.indexOf(v) + 1}, ${series(v).edge})`;
  const rows = data.monitor.days.filter((r) => r.kind === kind && m.value(r) !== null);
  const span = data.monitor.days.map((r) => Date.parse(r.day)), first = Math.min(...span), last = Math.max(...span), DAY = 864e5;
  const days = Array.from({ length: Math.round((last - first) / DAY) + 1 }, (_, i) => new Date(first + i * DAY).toISOString().slice(0, 10));
  const label = `${m.label} by day and release. ` + versions.map((v) => `OpenCode ${v}: ` +
    rows.filter((r) => r.version === v).map((r) => `${date(r.day, { day: "numeric", month: "short" })} ${m.fmt(m.value(r))}`).join(", ") + ".").join(" ");
  const H = 260, L = 56, R = 18, T = 14, B = 36, [root, W] = frame("drift", H, label);
  const hi = Math.max(...rows.map(m.value), 1e-9) * 1.15, step = niceStep(hi, 4);
  const x = (d) => L + (last > first ? ((Date.parse(d) - first) / (last - first)) * (W - L - R) : (W - L - R) / 2);
  const y = (v) => T + (H - T - B) * (1 - v / hi);
  for (let v = 0; v <= hi + 1e-12; v += step) root.append(svg("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: v ? "grid" : "axis" }), svg("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end" }, m.fmt(v)));
  const every = Math.ceil(days.length / Math.max(1, Math.floor((W - L - R) / 64)));
  days.forEach((d, i) => i % every || root.append(svg("text", { x: x(d), y: H - 12, "text-anchor": "middle" }, date(d, { day: "numeric", month: "short" }))));
  versions.forEach((v) => {
    const pts = rows.filter((r) => r.version === v).sort((a, b) => a.day.localeCompare(b.day));
    root.append(svg("path", { d: pts.map((r, i) => `${i ? "L" : "M"}${x(r.day)},${y(m.value(r))}`).join(""), class: "drift-line", stroke: paint(v) }));
    pts.forEach((r) => {
      const g = svg("g");
      g.append(svg("title", {}, `OpenCode ${v}, ${date(r.day, { dateStyle: "medium" })}: ${m.fmt(m.value(r))} (${r.n} requests)`), marker(v, x(r.day), y(m.value(r)), 4, paint(v)));
      root.append(g);
    });
  });
  $("drift-key").replaceChildren(...versions.map((v) => { const li = el("li"); li.append(key(v, paint(v)), v); return li; }));
  table("drift-runs", ["Run", "Dates", "Requests", "Failed", "Model reported", "First token", "Speed", "Tokens out"],
    data.monitor.runs.map((r) => [r.run, r.first === r.last ? date(r.first, { day: "numeric", month: "short" }) : `${date(r.first, { day: "numeric", month: "short" })}–${date(r.last, { day: "numeric", month: "short" })}`,
      `${r.n}`, `${r.errors} (${((r.errors / r.n) * 100).toFixed(1)}%)`,
      Object.keys(r.served).filter((k) => k !== "none").join(", "),
      `${r.ttft.toFixed(2)} s`, `${Math.round(r.speed)} tok/s`, `${Math.round(r.tokens)}`]));
}

let data, axis = "cost", pick = [], driftMetric = "probe:tokens";
function render() {
  if (data.monitor) drift(driftMetric);
  const versions = data.releases.map((r) => r.version);
  const grouped = Object.values(Object.groupBy(data.trials, (t) => t.task + "/" + t.rep));
  const matched = grouped.filter((rows) => rows.length === versions.length && versions.every((v) => rows.some((t) => t.version === v && !t.no_request)));
  const trials = matched.flat();
  const blocks = matched.map((rows) => Object.fromEntries(rows.map((t) => [t.version, t])));
  if (!trials.length) {
    ["rate", "time", "cost", "memory", "chart", "versions", "tasks", "pair", "verdict"].forEach((id) => $(id).replaceChildren());
    $("sample").textContent = "No complete blocks in which all releases reached the model.";
    return;
  }
  const stats = Object.fromEntries(data.releases.map((r) => {
    const kept = trials.filter((t) => t.version === r.version);
    const k = sum(kept, (t) => t.pass);
    return [r.version, { ...r, rows: kept, k, n: kept.length, rate: k / kept.length, ci: bootstrap(kept, (ts) => sum(ts, (t) => t.pass) / ts.length),
      cost: sum(kept, (t) => t.cost) / kept.length, costCi: bootstrap(kept, (ts) => sum(ts, (t) => t.cost) / ts.length),
      minutes: median(kept.map((t) => t.minutes)), minutesCi: bootstrap(kept, (ts) => median(ts.map((t) => t.minutes))) }];
  }));
  const keys = new Set(matched.map((rows) => rows[0].task + "/" + rows[0].rep));
  for (const v of versions) {
    const own = data.probes.filter((t) => t.version === v && keys.has(t.task + "/" + t.rep)).map((t) => t.memory);
    const top = stats[v].rows.reduce((a, t) => (t.memory > a.memory ? t : a));
    Object.assign(stats[v], { memory: top.memory, memoryTrial: top, probe: own.length ? median(own) : NaN });
  }
  const tasks = [...new Set(trials.map((t) => t.task))].sort();
  $("sample").textContent = `${tasks.length} tasks · ${blocks.length} matched task repetitions · ${trials.length} trials`;
  $("subtitle").textContent = "Vertical lines show 95% bootstrap intervals (2,000 resamples of whole tasks). " +
    "Grey line: the frontier, releases that no other release beats on both pass rate and " + (axis === "cost" ? "cost." : "time.");
  $("chart-title").textContent = `Pass rate against ${axis === "cost" ? "cost" : "time"}`;
  pareto(stats, versions, axis);
  bars("rate", versions, versions.map((v) => stats[v].rate), pct, "Pass rate by release", 1);
  bars("time", versions, versions.map((v) => stats[v].minutes), (m) => `${m.toFixed(1)} min`, "Median agent time per trial");
  bars("cost", versions, versions.map((v) => stats[v].cost), money, "Estimated cost per trial");
  memoryBars(versions, stats);

  table("versions", ["Release", "Released", "Passed", "Rate", "95% interval", "Timed out", "Agent min", "Est. cost", "Max memory", "Say-hello baseline"],
    versions.map((v) => { const s = stats[v]; return [versionCell(v), date(s.date, { dateStyle: "medium" }), `${s.k}/${s.n}`, pct(s.rate), `${pct(s.ci[0])}–${pct(s.ci[1])}`,
      `${sum(s.rows, (t) => t.timed_out)}`, s.minutes.toFixed(1), money(s.cost), mb(s.memory), mb(s.probe)]; }));

  const pairs = versions.flatMap((a, i) => versions.slice(i + 1).map((b) => {
    const kept = blocks;
    const net = Object.values(Object.groupBy(kept, (r) => r[a].task)).map((rs) => sum(rs, (r) => r[a].pass - r[b].pass));
    const count = (f) => sum(kept, (r) => +f(r[a].pass, r[b].pass)), onlyA = count((p, q) => p > q), onlyB = count((p, q) => q > p);
    return { a, b, both: count((p, q) => p && q), neither: count((p, q) => !p && !q), onlyA, onlyB, p: mcnemar(onlyA, onlyB),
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
      ["Passed", a.k + "/" + a.n + " (" + pct(a.rate) + ")", b.k + "/" + b.n + " (" + pct(b.rate) + ")"],
      ["95% interval", `${pct(a.ci[0])}–${pct(a.ci[1])}`, `${pct(b.ci[0])}–${pct(b.ci[1])}`],
      ["Repetitions only this release passed", `${oA}`, `${oB}`],
      ["Tasks where this release passed more", `${tA}`, `${tB}`],
      ["Repetitions both passed", shared(r.both)],
      ["Repetitions neither passed", shared(r.neither)],
      ["Median agent time", `${a.minutes.toFixed(1)} min`, `${b.minutes.toFixed(1)} min`],
      ["Est. cost per trial", money(a.cost), money(b.cost)],
      ["Max peak memory", mb(a.memory), mb(b.memory)],
      ["Say-hello baseline", mb(a.probe), mb(b.probe)],
    ]);
    const better = oA > oB ? A : B;
    const verdict = r.holm < 0.05 ? `${better} passes more often, per task repetition, after correcting for all ${pairs.length} pairs.`
      : oA === oB ? "No difference: each passed alone equally often." : `${better} passed alone more often, but the difference is not clear after correcting for all ${pairs.length} pairs.`;
    $("verdict").replaceChildren(el("p", verdict, { class: "verdict" }),
      el("p", `Exact McNemar p = ${pv(r.p)}; Holm-adjusted over the ${pairs.length} pairs p = ${pv(r.holm)}. Repeats of the same task are not independent.`, { class: "muted" }));
  }

  table("tasks", ["Task", ...versions], tasks.map((task) => [task, ...versions.map((v) => {
    const rows = stats[v].rows.filter((t) => t.task === task), k = sum(rows, (t) => t.pass);
    const step = Math.round((k / rows.length) * (HEAT.length - 1)), td = el("td", undefined, { class: "cell" });
    const cell = el("span", `${k}/${rows.length}`);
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
  ["pa", "pb"].forEach((id, i) => {
    versions.forEach((v) => $(id).append(el("option", v, { value: v })));
    $(id).value = pick[i];
    $(id).onchange = (e) => { pick[i] = e.target.value; render(); };
  });
  $("axis").onchange = (e) => { axis = e.target.value; render(); };
  $("drift-metric").onchange = (e) => { driftMetric = e.target.value; render(); };
  let pending;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
  render();
});
