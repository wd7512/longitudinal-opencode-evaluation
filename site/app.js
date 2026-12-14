"use strict";
const SERIES = { 1: { fill: "var(--s1)", edge: "var(--e1)" }, 2: { fill: "var(--s2)", edge: "var(--e2)" } };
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
  const { fill, edge } = series(version);
  return svg("circle", { cx, cy, r, fill: paint || fill, stroke: paint || edge, "stroke-width": 1.5 });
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
  const W = Math.max(240, $("chart").clientWidth), L = 42, R = 18, B = 48, plotRight = W - R;
  const vals = versions.map(xv), left = Math.min(...vals) / 1.25, right = Math.max(...vals) * 1.25;
  const x = isCost ? (v) => L + (Math.log(v / left) / Math.log(right / left)) * (W - L - R) : (v) => L + (v / hi) * (W - L - R);
  const T = 34, D = 220, H = T + D + 36 + B, rowY = [13, T + D + 22];
  const [root] = frame("chart", H, label);
  const rates = versions.map((v) => stats[v].rate), yLo = Math.max(0, Math.floor((Math.min(...rates) - 0.05) * 10) / 10), yHi = Math.min(1, Math.ceil((Math.max(...rates) + 0.05) * 10) / 10);
  const y = (r) => T + D * (1 - (r - yLo) / (yHi - yLo)), yStep = yHi - yLo > 0.3 ? 0.1 : 0.05;
  const yTicks = Array.from({ length: Math.round((yHi - yLo) / yStep) + 1 }, (_, i) => +(yLo + i * yStep).toFixed(2));
  const step = niceStep(hi, Math.max(2, Math.min(5, Math.floor((plotRight - L) / 53))));
  const decades = Array.from({ length: Math.floor(Math.log10(right)) - Math.floor(Math.log10(left)) + 1 }, (_, i) => 10 ** (Math.floor(Math.log10(left)) + i));
  const within = (ks) => decades.flatMap((d) => ks.map((k) => +(k * d).toPrecision(2))).filter((t) => t >= left && t <= right && x(t) <= W - R - 16);
  const spaced = (ts) => ts.length > 1 && ts.every((t, i) => !i || x(t) - x(ts[i - 1]) >= 56);
  const tiers = [[1, 2, 5], [1, 2, 3, 5, 7], [1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8]].map(within);
  const ticks = isCost ? tiers.filter(spaced).at(-1) || tiers[0]
    : Array.from({ length: Math.floor(hi / step + 1e-9) + 1 }, (_, i) => i * step);
  if (isCost) ticks.forEach((v) => root.append(svg("line", { x1: x(v), x2: x(v), y1: T, y2: H - B, class: "grid" })));
  root.append(svg("line", { x1: L, x2: W - R, y1: H - B, y2: H - B, class: "axis" }));
  yTicks.forEach((r) => root.append(svg("line", { x1: L, x2: W - R, y1: y(r), y2: y(r), class: "grid" }), svg("text", { x: L - 8, y: y(r) + 4, "text-anchor": "end" }, pct(r))));
  ticks.forEach((v) => root.append(svg("text", { x: x(v), y: H - B + 20, "text-anchor": "middle" }, isCost ? `$${v}` : `${v}`)));
  root.append(svg("text", { x: (L + plotRight) / 2, y: H - 8, "text-anchor": "middle" }, isCost ? "Cost per trial (log scale)" : "Median time (min)"));
  const families = [...new Set(versions.map((v) => v.split(".")[0]))];
  $("plot-key").hidden = families.length < 2;
  $("plot-key").replaceChildren(...families.map((f) => { const li = el("li"); li.append(key(`${f}.0`), `${f}.x releases`); return li; }));
  const at = Object.fromEntries(versions.map((v) => [v, { px: x(xv(v)), py: y(stats[v].rate) }]));
  root.append(svg("polyline", { points: frontier.map((v) => at[v].px + "," + at[v].py).join(" "), class: "frontier" }));
  const defs = svg("defs"), head = svg("marker", { id: "arrow", viewBox: "0 0 8 8", refX: 7, refY: 4, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" });
  head.append(svg("path", { d: "M0,0 L8,4 L0,8 z", class: "leader-head" }));
  defs.append(head);
  root.append(defs);
  const r = 6, gap = 8, width = (t) => t.length * 7 + 10;
  const cross = ([a, b], [c, d]) => {
    const o = (p, q, s) => Math.sign((q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0]));
    return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0;
  };
  const near = ([a, b], p) => {
    const [dx, dy] = [b[0] - a[0], b[1] - a[1]], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)));
    return Math.hypot(a[0] + t * dx - p[0], a[1] + t * dy - p[1]) < r + 2;
  };
  const edges = frontier.slice(1).map((v, i) => [[at[frontier[i]].px, at[frontier[i]].py], [at[v].px, at[v].py]]);
  const place = (bands, text) => bands.flatMap((band, k) => {
    const groups = [];
    for (const v of band) {
      groups.push({ items: [{ v, w: width(text(v)), c: at[v].px }] });
      for (;;) {
        const g = groups.at(-1);
        g.span = sum(g.items, (o) => o.w) + gap * (g.items.length - 1);
        g.l = Math.max(L, Math.min(plotRight - g.span, sum(g.items, (o) => o.c) / g.items.length - g.span / 2));
        const prev = groups.at(-2);
        if (!prev || prev.l + prev.span + gap <= g.l) break;
        prev.items.push(...groups.pop().items);
      }
    }
    return groups.flatMap((g) => g.items.map((o, i) => {
      const l = g.l + sum(g.items.slice(0, i), (q) => q.w + gap), lx = l + o.w / 2, ly = rowY[k] + (k ? -9 : 9), { px, py } = at[o.v], d = Math.hypot(px - lx, py - ly);
      return { ...o, k, l, seg: [[lx, ly], [px - ((px - lx) / d) * (r + 3), py - ((py - ly) / d) * (r + 3)]], over: Math.max(0, L - l, l + o.w - plotRight) };
    }));
  });
  const score = (tags) => {
    let bad = 0;
    tags.forEach((a, i) => {
      bad += tags.slice(i + 1).filter((b) => cross(a.seg, b.seg)).length + edges.filter((e) => cross(a.seg, e)).length;
      bad += versions.filter((v) => v !== a.v && near(a.seg, [at[v].px, at[v].py])).length;
    });
    return bad * 1e6 + sum(tags, (t) => t.over) * 1e4 + sum(tags, (t) => Math.hypot(t.seg[1][0] - t.seg[0][0], t.seg[1][1] - t.seg[0][1]));
  };
  const byX = (a, b) => at[a].px - at[b].px;
  const search = (text) => {
    let bands = [versions.filter((v) => frontier.includes(v)).sort(byX), versions.filter((v) => !frontier.includes(v)).sort(byX)], best = score(place(bands, text));
    for (let improved = true, n = 0; improved && n < 60; n++) {
      improved = false;
      const moves = [
        ...versions.map((v) => bands.map((band, k) => (band.includes(v) ? band.filter((u) => u !== v) : [...band, v].sort(byX)))),
        ...bands.flatMap((band, k) => band.slice(1).map((_, i) => bands.map((o, j) => (j === k ? [...o.slice(0, i), o[i + 1], o[i], ...o.slice(i + 2)] : o)))),
      ];
      for (const m of moves) {
        const c = score(place(m, text));
        if (c < best - 1e-6) [bands, best, improved] = [m, c, true];
      }
    }
    return [place(bands, text), best];
  };
  const full = (v) => `${v} · ${pct(stats[v].rate)}`, [wide, wideScore] = search(full);
  const [tags, text] = wideScore < 1e4 ? [wide, full] : [search((v) => v)[0], (v) => v];
  for (const t of tags) root.append(svg("line", { x1: t.seg[0][0], y1: t.seg[0][1], x2: t.seg[1][0], y2: t.seg[1][1], class: "leader", "marker-end": "url(#arrow)" }));
  for (const t of tags) {
    const g = svg("g", { class: "pareto-tag" });
    g.append(svg("rect", { x: t.l, y: rowY[t.k] - 9, width: t.w, height: 18, rx: 4, class: "label-bg" }),
      svg("text", { x: t.l + t.w / 2, y: rowY[t.k] + 4, "text-anchor": "middle", class: "value pareto-label" }, text(t.v)));
    root.append(g);
  }
  for (const v of versions) {
    const s = stats[v], mark = marker(v, at[v].px, at[v].py, r);
    mark.setAttribute("data-version", v);
    mark.setAttribute("class", "pareto-dot");
    mark.append(svg("title", {}, v + ": " + s.k + "/" + s.n + " passed (" + pct(s.rate) + ", 95% " + pct(s.ci[0]) + "–" + pct(s.ci[1]) + "); " +
      money(s.cost) + " per trial (95% " + money(s.costCi[0]) + "–" + money(s.costCi[1]) + "); median " + s.minutes.toFixed(1) +
      " min (95% " + s.minutesCi[0].toFixed(1) + "–" + s.minutesCi[1].toFixed(1) + ")."));
    root.append(mark);
  }
}
const mb = (x) => (Number.isFinite(x) ? `${Math.round(x)} MB` : "–");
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
  const all = shown().map((r) => r.version), versions = [...new Set(data.monitor.days.map((r) => r.version))].filter((v) => all.includes(v)).sort((a, b) => all.indexOf(a) - all.indexOf(b));
  const rows = data.monitor.days.filter((r) => r.kind === kind && m.value(r) !== null && versions.includes(r.version));
  const span = data.monitor.days.map((r) => Date.parse(r.day)), first = Math.min(...span), last = Math.max(...span);
  const short = (d) => date(d, { day: "numeric", month: "short" });
  const label = `${m.label} by release; within each release, one point per day in date order. ` + versions.map((v) => `OpenCode ${v}: ` +
    rows.filter((r) => r.version === v).map((r) => `${short(r.day)} ${m.fmt(m.value(r))}`).join(", ") + ".").join(" ");
  const W0 = Math.max(240, $("drift").clientWidth), tilt = (W0 - 64) / versions.length < 60;
  const H = tilt ? 300 : 280, L = 56, R = 8, T = 14, B = tilt ? 72 : 52, [root, W] = frame("drift", H, label);
  const hi = Math.max(...rows.map(m.value), 1e-9) * 1.15, step = niceStep(hi, 4);
  const band = (W - L - R) / versions.length, pad = Math.min(band * 0.2, 24);
  const x = (v, d) => L + versions.indexOf(v) * band + pad + (last > first ? (Date.parse(d) - first) / (last - first) : 0.5) * (band - 2 * pad);
  const y = (val) => T + (H - T - B) * (1 - val / hi);
  for (let val = 0; val <= hi + 1e-12; val += step) root.append(svg("line", { x1: L, x2: W - R, y1: y(val), y2: y(val), class: val ? "grid" : "axis" }), svg("text", { x: L - 8, y: y(val) + 4, "text-anchor": "end" }, m.fmt(val)));
  versions.forEach((v, i) => {
    const mid = L + (i + 0.5) * band, pts = rows.filter((r) => r.version === v).sort((a, b) => a.day.localeCompare(b.day));
    if (i) root.append(svg("line", { x1: L + i * band, x2: L + i * band, y1: T, y2: H - B, class: "grid" }));
    root.append(tilt ? svg("text", { x: mid, y: H - B + 16, "text-anchor": "end", class: "value", transform: `rotate(-40 ${mid} ${H - B + 16})` }, v)
      : svg("text", { x: mid, y: H - B + 20, "text-anchor": "middle", class: "value" }, v));
    if (pts.length && band >= 96) root.append(svg("text", { x: mid, y: H - B + 38, "text-anchor": "middle", class: "drift-dates" },
      pts[0].day === pts.at(-1).day ? short(pts[0].day) : `${short(pts[0].day)}–${short(pts.at(-1).day)}`));
    root.append(svg("path", { d: pts.map((r, j) => `${j ? "L" : "M"}${x(v, r.day)},${y(m.value(r))}`).join(""), class: "drift-line", stroke: series(v).edge }));
    pts.forEach((r) => {
      const g = svg("g");
      g.append(svg("title", {}, `OpenCode ${v}, ${date(r.day, { dateStyle: "medium" })}: ${m.fmt(m.value(r))} (${r.n} requests)`), marker(v, x(v, r.day), y(m.value(r)), 4));
      root.append(g);
    });
  });
  table("drift-runs", ["Run", "Dates", "Requests", "Failed", "Model reported", "First token", "Speed", "Tokens out"],
    data.monitor.runs.map((r) => [r.run, r.first === r.last ? date(r.first, { day: "numeric", month: "short" }) : `${date(r.first, { day: "numeric", month: "short" })}–${date(r.last, { day: "numeric", month: "short" })}`,
      `${r.n}`, `${r.errors} (${((r.errors / r.n) * 100).toFixed(1)}%)`,
      Object.keys(r.served).filter((k) => k !== "none").join(", "),
      `${r.ttft.toFixed(2)} s`, `${Math.round(r.speed)} tok/s`, `${Math.round(r.tokens)}`]));
}

let data, axis = "cost", pick = [], driftMetric = "probe:tokens", major = "all";
const shown = () => data.releases.filter((r) => major === "all" || r.version.split(".")[0] === major);
function picks() {
  const versions = shown().map((r) => r.version);
  if (!versions.includes(pick[0]) || !versions.includes(pick[1])) pick = [versions[0], versions.at(-1)];
  ["pa", "pb"].forEach((id, i) => { $(id).replaceChildren(...versions.map((v) => el("option", v, { value: v }))); $(id).value = pick[i]; });
}
function render() {
  if (data.monitor) drift(driftMetric);
  const versions = shown().map((r) => r.version);
  const grouped = Object.values(Object.groupBy(data.trials.filter((t) => versions.includes(t.version)), (t) => t.task + "/" + t.rep));
  const matched = grouped.filter((rows) => rows.length === versions.length && versions.every((v) => rows.some((t) => t.version === v && !t.no_request)));
  const trials = matched.flat();
  const blocks = matched.map((rows) => Object.fromEntries(rows.map((t) => [t.version, t])));
  if (!trials.length) {
    ["rate", "time", "cost", "memory", "probe-memory", "chart", "versions", "tasks", "pair", "verdict"].forEach((id) => $(id).replaceChildren());
    $("sample").textContent = "No complete blocks in which all releases reached the model.";
    return;
  }
  const stats = Object.fromEntries(shown().map((r) => {
    const kept = trials.filter((t) => t.version === r.version);
    const k = sum(kept, (t) => t.pass);
    return [r.version, { ...r, rows: kept, k, n: kept.length, rate: k / kept.length, ci: bootstrap(kept, (ts) => sum(ts, (t) => t.pass) / ts.length),
      cost: sum(kept, (t) => t.cost) / kept.length, costCi: bootstrap(kept, (ts) => sum(ts, (t) => t.cost) / ts.length),
      minutes: median(kept.map((t) => t.minutes)), minutesCi: bootstrap(kept, (ts) => median(ts.map((t) => t.minutes))) }];
  }));
  const keys = new Set(matched.map((rows) => rows[0].task + "/" + rows[0].rep));
  for (const v of versions) {
    const own = data.probes.filter((t) => t.version === v && keys.has(t.task + "/" + t.rep)).map((t) => t.memory);
    Object.assign(stats[v], { memory: median(stats[v].rows.map((t) => t.memory)), probe: own.length ? median(own) : NaN });
  }
  const tasks = [...new Set(trials.map((t) => t.task))].sort();
  $("sample").textContent = `${tasks.length} tasks · ${blocks.length} matched task repetitions · ${trials.length} trials`;
  $("subtitle").textContent = "Each dot is one release; hover for its 95% intervals, or see the release table. " +
    "Grey line: the frontier, releases that no other release beats on both pass rate and " + (axis === "cost" ? "cost." : "time.");
  $("chart-title").textContent = `Pass rate against ${axis === "cost" ? "cost" : "time"}`;
  pareto(stats, versions, axis);
  bars("rate", versions, versions.map((v) => stats[v].rate), pct, "Pass rate by release", 1);
  bars("time", versions, versions.map((v) => stats[v].minutes), (m) => `${m.toFixed(1)} min`, "Median agent time per trial");
  bars("cost", versions, versions.map((v) => stats[v].cost), money, "Estimated cost per trial");
  bars("memory", versions, versions.map((v) => stats[v].memory), mb, "Median peak memory per task trial");
  bars("probe-memory", versions, versions.map((v) => stats[v].probe), mb, "OpenCode's own memory: median peak in the say-hello probe");

  table("versions", ["Release", "Released", "Passed", "Rate", "95% interval", "Timed out", "Agent min", "Est. cost", "Task memory", "Own memory"],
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
      ["Median peak memory per task", mb(a.memory), mb(b.memory)],
      ["OpenCode's own memory", mb(a.probe), mb(b.probe)],
    ]);
    const better = oA > oB ? A : B, one = pairs.length === 1;
    const verdict = r.holm < 0.05 ? `${better} passes more often, per task repetition${one ? "" : `, after correcting for all ${pairs.length} pairs`}.`
      : oA === oB ? "No difference: each passed alone equally often." : `${better} passed alone more often, but the difference is not clear${one ? "" : ` after correcting for all ${pairs.length} pairs`}.`;
    $("verdict").replaceChildren(el("p", verdict, { class: "verdict" }),
      el("p", `Exact McNemar p = ${pv(r.p)}${one ? "" : `; Holm-adjusted over the ${pairs.length} pairs p = ${pv(r.holm)}`}. Repeats of the same task are not independent.`, { class: "muted" }));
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
  $("model").textContent = `${d.model}, variant ${d.variant}`;
  picks();
  ["pa", "pb"].forEach((id, i) => { $(id).onchange = (e) => { pick[i] = e.target.value; render(); }; });
  $("major").onchange = (e) => { major = e.target.value; picks(); render(); };
  $("axis").onchange = (e) => { axis = e.target.value; render(); };
  $("drift-metric").onchange = (e) => { driftMetric = e.target.value; render(); };
  let pending;
  window.addEventListener("resize", () => { clearTimeout(pending); pending = setTimeout(render, 150); });
  render();
});
