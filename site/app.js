"use strict";

const SVG = "http://www.w3.org/2000/svg";
const LINE_SERIES = { "1.x": "--series-1", "2.x": "--series-2" };
const NO_REQUEST_CAUSE = {
  "1.19.6": "On the large featurebench codebases its startup git snapshot used the whole 30-minute limit.",
};
const HEAT = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#0f4a96"];
const state = { data: null, view: "all", mode: "all" };

const pct = (x) => `${Math.round(x * 100)}%`;
const money = (x) => `$${x.toFixed(2)}`;
const compact = (x) => (x >= 1e6 ? `${(x / 1e6).toFixed(1)}M` : x >= 1e3 ? `${(x / 1e3).toFixed(1)}K` : `${x}`);
const pValue = (p) => (p < 0.001 ? "<0.001" : p < 0.01 ? p.toFixed(3) : p.toFixed(2));
const monthYear = (iso) => new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-GB", { month: "short", year: "numeric", timeZone: "UTC" });
const fullDate = (iso) => new Date(`${iso}T00:00:00Z`).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
const seriesVar = (release) => `var(${LINE_SERIES[release.line]})`;

function el(tag, attrs = {}, text) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag, attrs = {}, text) {
  const node = document.createElementNS(SVG, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function viewLabel(key) {
  return key === "all" ? "All waves" : key.replace("wave-", "Wave ");
}

function currentView() {
  return state.data.views[state.view];
}

function buildFilters() {
  const box = document.getElementById("view-filter");
  for (const key of Object.keys(state.data.views)) {
    const label = el("label");
    const input = el("input", { type: "radio", name: "view", value: key });
    if (key === state.view) input.checked = true;
    label.append(input, el("span", {}, viewLabel(key)));
    box.append(label);
  }
  document.querySelectorAll('input[name="view"], input[name="mode"]').forEach((input) =>
    input.addEventListener("change", () => {
      state[input.name] = input.value;
      render();
    }),
  );
}

function buildLegend() {
  const legend = document.getElementById("chart-legend");
  for (const [line, token] of Object.entries(LINE_SERIES)) {
    const item = el("li");
    const key = el("span", { class: "key" });
    key.style.background = `var(${token})`;
    item.append(key, document.createTextNode(`OpenCode ${line}`));
    legend.append(item);
  }
}

function renderChart() {
  const view = currentView();
  const releases = state.data.releases;
  const box = document.getElementById("chart");
  const width = Math.max(320, box.clientWidth || 800);
  const height = 340;
  const margin = { top: 16, right: 16, bottom: 52, left: 44 };
  const plotW = width - margin.left - margin.right;
  const plotH = height - margin.top - margin.bottom;
  const band = plotW / releases.length;
  const x = (i) => margin.left + band * (i + 0.5);
  const y = (v) => margin.top + plotH * (1 - v);

  const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, role: "img", "aria-labelledby": "chart-title chart-subtitle" });
  for (const tick of [0, 0.25, 0.5, 0.75, 1]) {
    root.append(svg("line", { class: tick === 0 ? "baseline" : "grid", x1: margin.left, x2: width - margin.right, y1: y(tick), y2: y(tick) }));
    root.append(svg("text", { x: margin.left - 8, y: y(tick) + 4, "text-anchor": "end" }, pct(tick)));
  }

  releases.forEach((release, i) => {
    const stats = view.versions[release.version];
    const r = stats[state.mode];
    const color = seriesVar(release);
    root.append(svg("text", { class: "tick-version", x: x(i), y: height - margin.bottom + 22, "text-anchor": "middle" }, release.version));
    root.append(svg("text", { x: x(i), y: height - margin.bottom + 40, "text-anchor": "middle" }, monthYear(release.date)));

    const hit = svg("rect", {
      class: "hit", x: x(i) - Math.min(band / 2, 60), width: Math.min(band, 120), y: margin.top, height: plotH, rx: 8,
      tabindex: 0, "aria-label": `OpenCode ${release.version}: ${pct(r.rate)} passed, ${r.pass} of ${r.n}`,
    });
    const mark = svg("g", { class: "mark" });
    const whisker = svg("line", { class: "whisker", x1: x(i), x2: x(i), y1: y(r.low), y2: y(r.high) });
    whisker.style.stroke = color;
    const dot = svg("circle", { class: "dot", cx: x(i), cy: y(r.rate), r: 6 });
    dot.style.fill = color;
    mark.append(whisker, dot, svg("text", { class: "value", x: x(i) + 12, y: y(r.rate) + 4 }, pct(r.rate)));
    for (const type of ["pointerenter", "pointermove", "focus"]) hit.addEventListener(type, (event) => showTooltip(release, stats, event, hit));
    for (const type of ["pointerleave", "blur"]) hit.addEventListener(type, hideTooltip);
    root.append(hit, mark);
  });
  box.replaceChildren(root);
}

function showTooltip(release, stats, event, target) {
  const tip = document.getElementById("tooltip");
  const r = stats[state.mode];
  const head = el("div", { class: "tt-head" });
  const key = el("span", { class: "tt-key" });
  key.style.background = seriesVar(release);
  head.append(key, document.createTextNode(`OpenCode ${release.version} · released ${fullDate(release.date)}`));
  const rows = [
    `${r.pass} of ${r.n} passed · 95% interval ${pct(r.low)}–${pct(r.high)}`,
    `${stats.no_request} never reached the model · ${stats.timed_out} timed out`,
    `Median agent time ${stats.median_agent_min.toFixed(1)} min · est. ${money(stats.cost_usd_estimate)}`,
  ];
  tip.replaceChildren(head, el("div", { class: "tt-value" }, pct(r.rate)), ...rows.map((text) => el("div", { class: "tt-row" }, text)));
  tip.hidden = false;
  const card = tip.parentElement.getBoundingClientRect();
  const anchor = event.clientX !== undefined && event.type !== "focus" ? { x: event.clientX, y: event.clientY } : (() => {
    const box = target.getBoundingClientRect();
    return { x: box.left + box.width / 2, y: box.top + box.height / 3 };
  })();
  const left = Math.min(anchor.x - card.left + 16, card.width - tip.offsetWidth - 8);
  tip.style.left = `${Math.max(8, left)}px`;
  tip.style.top = `${anchor.y - card.top + 16}px`;
}

function hideTooltip() {
  document.getElementById("tooltip").hidden = true;
}

function renderText() {
  const view = currentView();
  const modeText = state.mode === "all" ? "trials that never reached the model count as fails" : "trials that never reached the model left out";
  document.getElementById("chart-subtitle").textContent =
    `${viewLabel(state.view)}: ${view.tasks} tasks, ${view.blocks} blocks, ${view.trials} trials. ` +
    `Dot: pass rate; line: 95% Wilson interval; ${modeText}. Releases in order of release date.`;
  const silent = state.data.releases.filter((r) => view.versions[r.version].no_request > 0);
  const hint = state.mode === "all" ? "Switch the filter above to see the rate without them." : "They are left out of the rates shown.";
  document.getElementById("chart-note").textContent = silent.length
    ? silent.map((r) => `OpenCode ${r.version}: ${view.versions[r.version].no_request} trials never reached the model.${NO_REQUEST_CAUSE[r.version] ? ` ${NO_REQUEST_CAUSE[r.version]}` : ""}`).join(" ") + ` ${hint}`
    : "";
  document.getElementById("model").textContent = `${state.data.model}, variant ${state.data.variant}`;
}

function table(id, header, rows) {
  const node = document.getElementById(id);
  const thead = el("thead");
  const headRow = el("tr");
  header.forEach((text) => headRow.append(el("th", { scope: "col" }, text)));
  thead.append(headRow);
  const tbody = el("tbody");
  rows.forEach((cells) => {
    const tr = el("tr");
    cells.forEach((cell) => tr.append(cell instanceof Node ? cell : el("td", {}, cell)));
    tbody.append(tr);
  });
  node.replaceChildren(thead, tbody);
}

function versionCell(release) {
  const td = el("td");
  const swatch = el("span", { class: "swatch" });
  swatch.style.background = seriesVar(release);
  td.append(swatch, document.createTextNode(release.version));
  return td;
}

function renderVersions() {
  const view = currentView();
  table(
    "versions-table",
    ["Release", "Released", "Passed", "Rate", "95% interval", "Never reached model", "Timed out", "Median agent min", "Requests", "Prompt tokens", "Est. cost"],
    state.data.releases.map((release) => {
      const s = view.versions[release.version];
      const r = s[state.mode];
      return [versionCell(release), fullDate(release.date), `${r.pass}/${r.n}`, pct(r.rate), `${pct(r.low)}–${pct(r.high)}`,
        `${s.no_request}`, `${s.timed_out}`, s.median_agent_min.toFixed(1), s.requests.toLocaleString("en-GB"),
        compact(s.prompt_tokens), money(s.cost_usd_estimate)];
    }),
  );
}

function renderPairs() {
  const view = currentView();
  table(
    "pairs-table",
    ["Comparison", "Blocks", "Only first passed", "Only second passed", "p", "Holm p", "Tasks favouring first / second"],
    view.comparisons.map((c) => {
      const s = c[state.mode];
      const holm = el("td", { class: s.holm < 0.05 ? "strong" : "muted" }, pValue(s.holm));
      return [`${c.a} vs ${c.b}`, `${s.blocks}`, `${s.only_a}`, `${s.only_b}`, pValue(s.p), holm, `${s.tasks_a} / ${s.tasks_b}`];
    }),
  );
}

function renderTasks() {
  const view = currentView();
  const releases = state.data.releases;
  const header = ["Task", ...(state.view === "all" ? ["Wave"] : []), ...releases.map((r) => r.version)];
  table(
    "tasks-table",
    header,
    view.per_task.map((task) => {
      const cells = releases.map((release) => {
        const c = task.cells[release.version];
        const step = Math.round((c.pass / c.n) * (HEAT.length - 1));
        const td = el("td", { class: "cell" });
        const span = el("span", {}, `${c.pass}/${c.n}`);
        span.style.background = HEAT[step];
        span.style.color = step >= 3 ? "#ffffff" : "#0b0b0b";
        if (c.no_request) span.append(el("span", { class: "nr", title: `${c.no_request} never reached the model` }, `NR ${c.no_request}`));
        td.append(span);
        td.setAttribute("aria-label", `${release.version}: ${c.pass} of ${c.n} passed${c.no_request ? `, ${c.no_request} never reached the model` : ""}`);
        return td;
      });
      return [task.task, ...(state.view === "all" ? [task.wave.replace("wave-", "")] : []), ...cells];
    }),
  );
}

function render() {
  hideTooltip();
  renderText();
  renderChart();
  renderVersions();
  renderPairs();
  renderTasks();
}

fetch("data.json")
  .then((response) => {
    if (!response.ok) throw new Error(`data.json: HTTP ${response.status}`);
    return response.json();
  })
  .then((data) => {
    state.data = data;
    buildFilters();
    buildLegend();
    render();
    let pending;
    window.addEventListener("resize", () => {
      clearTimeout(pending);
      pending = setTimeout(renderChart, 100);
    });
  })
  .catch((error) => {
    document.getElementById("chart").textContent = `Could not load the data (${error.message}).`;
  });
