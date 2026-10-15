"""Trend charts from data/history.jsonl -> reports/trend.html (self-contained, open in a browser).
  python chart.py      rebuild the page (run.py also does this after every analysed run)

Three views, each switchable Daily / Weekly / Monthly (weekly and monthly = mean of the days):
  mood lines per region, a proximity heatmap (theme x period), intensity small multiples."""
import json
from pathlib import Path

from config import THEMES

ROOT = Path(__file__).parent
HISTORY = ROOT / "data" / "history.jsonl"
OUT = ROOT / "reports" / "trend.html"


def build(rows):
    data = {"history": sorted(rows, key=lambda r: r["date"]),
            "themes": [{"key": t["key"], "label": t["label"].split(" (")[0]} for t in THEMES]}
    # json in a <script>: escape "</" so a stray headline-like string can't close the tag
    return PAGE.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))


def write(rows=None):
    if rows is None:
        rows = [json.loads(line) for line in HISTORY.read_text(encoding="utf-8").splitlines() if line]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(build(rows), encoding="utf-8")
    return OUT


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>World Pulse Trends</title>
<style>
:root {
  color-scheme: light;
  --page: #f9f9f7; --surface: #fcfcfb; --ink: #0b0b0b; --ink2: #52514e; --muted: #898781;
  --grid: #e1e0d9; --axis: #c3c2b7; --ring: rgba(11,11,11,0.10);
  --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a;
  --h1: #b7d3f6; --h2: #86b6ef; --h3: #5598e7; --h4: #256abf; --h5: #104281;
  --h-ink-lo: #0b0b0b; --h-ink-hi: #ffffff;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --page: #0d0d0d; --surface: #1a1a19; --ink: #f0efec; --ink2: #c3c2b7; --muted: #898781;
    --grid: #2c2c2a; --axis: #383835; --ring: rgba(255,255,255,0.10);
    --s1: #3987e5; --s2: #d95926; --s3: #199e70;
    --h1: #184f95; --h2: #1c5cab; --h3: #2a78d6; --h4: #5598e7; --h5: #9ec5f4;
    --h-ink-lo: #ffffff; --h-ink-hi: #0b0b0b;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --page: #0d0d0d; --surface: #1a1a19; --ink: #f0efec; --ink2: #c3c2b7; --muted: #898781;
  --grid: #2c2c2a; --axis: #383835; --ring: rgba(255,255,255,0.10);
  --s1: #3987e5; --s2: #d95926; --s3: #199e70;
  --h1: #184f95; --h2: #1c5cab; --h3: #2a78d6; --h4: #5598e7; --h5: #9ec5f4;
  --h-ink-lo: #ffffff; --h-ink-hi: #0b0b0b;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--ink);
  font: 14px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 1040px; margin: 0 auto; padding: 24px 16px 48px; }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 16px; margin: 0 0 2px; }
.sub { color: var(--ink2); margin: 0 0 12px; }
.note { color: var(--ink2); background: var(--surface); border: 1px solid var(--ring);
  border-radius: 8px; padding: 8px 12px; margin: 0 0 16px; }
.controls { display: flex; gap: 4px; margin: 0 0 16px; }
.controls button { font: inherit; color: var(--ink2); background: transparent; border: 1px solid var(--ring);
  border-radius: 6px; padding: 4px 12px; cursor: pointer; }
.controls button[aria-pressed="true"] { color: var(--ink); background: var(--surface); font-weight: 600; }
.card { background: var(--surface); border: 1px solid var(--ring); border-radius: 10px;
  padding: 16px; margin: 0 0 16px; }
.chart { position: relative; }
.chart svg { display: block; width: 100%; overflow: visible; }
.legend { display: flex; flex-wrap: wrap; gap: 4px 16px; color: var(--ink2); font-size: 12px; margin: 4px 0 8px; }
.legend span { display: inline-flex; align-items: center; gap: 6px; }
.sw { width: 12px; height: 3px; border-radius: 2px; display: inline-block; }
.swbox { width: 14px; height: 14px; border-radius: 3px; display: inline-block; }
.tick { fill: var(--muted); font-size: 11px; font-variant-numeric: tabular-nums; }
.dlabel { font-size: 12px; fill: var(--ink2); }
.tip { position: absolute; pointer-events: none; background: var(--surface); color: var(--ink);
  border: 1px solid var(--ring); border-radius: 6px; padding: 6px 8px; font-size: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,.12); white-space: nowrap; display: none; z-index: 2; }
.tip b { display: block; margin-bottom: 2px; }
.tip .row { display: flex; align-items: center; gap: 6px; }
.tip .v { margin-left: auto; padding-left: 12px; font-variant-numeric: tabular-nums; }
.grid9 { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; }
.mini h3 { font-size: 13px; font-weight: 600; margin: 0; }
.mini .latest { color: var(--ink2); font-size: 12px; margin: 0 0 4px; }
details { margin-top: 8px; }
summary { cursor: pointer; color: var(--ink2); }
.tablewrap { overflow-x: auto; }
table { border-collapse: collapse; font-size: 12px; font-variant-numeric: tabular-nums; margin-top: 8px; }
th, td { padding: 3px 8px; text-align: right; border-bottom: 1px solid var(--grid); white-space: nowrap; }
th:first-child, td:first-child { text-align: left; position: sticky; left: 0; background: var(--surface); }
</style>
</head>
<body>
<main>
  <h1>World Pulse trends</h1>
  <p class="sub" id="span"></p>
  <p class="note" id="note" hidden></p>
  <div class="controls" role="group" aria-label="Period">
    <button data-mode="day">Daily</button><button data-mode="week">Weekly</button><button data-mode="month">Monthly</button>
  </div>

  <section class="card">
    <h2>Mood by region</h2>
    <p class="sub">How the coverage feels, from −5 (very negative) to +5 (very positive).</p>
    <div class="legend" id="moodLegend"></div>
    <div class="chart" id="mood"></div>
  </section>

  <section class="card">
    <h2>Proximity to Singapore</h2>
    <p class="sub">1 distant · 2 via markets · 3 measurable in SG soon · 4 affecting SG now · 5 acute. Sorted by the latest period.</p>
    <div class="legend" id="heatLegend"></div>
    <div class="chart" id="heat"></div>
  </section>

  <section class="card">
    <h2>Global intensity by theme</h2>
    <p class="sub">How severe each situation is worldwide, 0–10.</p>
    <div class="grid9" id="minis"></div>
  </section>

  <section class="card">
    <details>
      <summary>Table view</summary>
      <div class="tablewrap" id="table"></div>
    </details>
  </section>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const DATA = JSON.parse(document.getElementById("data").textContent);
const ROWS = DATA.history, THEMES = DATA.themes;
const REGIONS = [{key: "mood_singapore", name: "Singapore", c: "--s1"},
                 {key: "mood_world", name: "World", c: "--s2"},
                 {key: "mood_china", name: "China", c: "--s3"}];
const PROX_WORD = ["", "distant", "via markets", "measurable soon", "affecting SG now", "acute"];
const NS = "http://www.w3.org/2000/svg";
const MON = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];

let mode = "day";
try { mode = localStorage.getItem("wp-mode") || "day"; } catch (e) {}

function parse(d) { const [y, m, dd] = d.split("-").map(Number); return new Date(Date.UTC(y, m - 1, dd)); }
function iso(dt) { return dt.toISOString().slice(0, 10); }
function bucketKey(date, m) {
  if (m === "day") return date;
  if (m === "month") return date.slice(0, 7);
  const dt = parse(date), dow = (dt.getUTCDay() + 6) % 7;  // Monday-start weeks
  dt.setUTCDate(dt.getUTCDate() - dow);
  return iso(dt);
}
function bucketLabel(k, m) {
  if (m === "month") { const [y, mm] = k.split("-"); return MON[+mm - 1] + " " + y; }
  const dt = parse(k), s = dt.getUTCDate() + " " + MON[dt.getUTCMonth()];
  return m === "week" ? "w/c " + s : s;
}

// Group rows into periods; every numeric field becomes the mean of its days.
function buckets(m) {
  const groups = new Map();
  for (const r of ROWS) {
    const k = bucketKey(r.date, m);
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(r);
  }
  return [...groups.keys()].sort().map(k => {
    const rs = groups.get(k), out = {key: k, label: bucketLabel(k, m), days: rs.length};
    for (const f of new Set(rs.flatMap(Object.keys))) {
      if (f === "date") continue;
      const vs = rs.map(r => r[f]).filter(v => typeof v === "number");
      if (vs.length) out[f] = vs.reduce((a, b) => a + b, 0) / vs.length;
    }
    return out;
  });
}

const fmt = v => v == null ? "–" : (Number.isInteger(v) ? String(v) : v.toFixed(1));
const signed = v => v == null ? "–" : (v > 0 ? "+" : v < 0 ? "−" : "") + fmt(Math.abs(v));

function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v);
  if (parent) parent.appendChild(e);
  return e;
}

// Which x labels to draw: evenly spaced by estimated label width, always ending on the latest period.
function labelIdx(B, step) {
  const n = B.length, need = Math.max(...B.map(b => b.label.length)) * 6.5 + 12;
  const every = Math.max(1, Math.ceil(need / Math.max(step, 1)));
  const idx = [];
  for (let i = 0; i < n; i += every) idx.push(i);
  if (idx[idx.length - 1] !== n - 1) {
    if (n - 1 - idx[idx.length - 1] < every * 0.7 && idx.length > 1) idx.pop();
    idx.push(n - 1);
  }
  return idx;
}

function placeTip(tip, box, x, y) {
  tip.style.display = "block";
  const w = tip.offsetWidth, h = tip.offsetHeight;
  let left = x + 12; if (left + w > box.clientWidth) left = x - w - 12;
  tip.style.left = Math.max(0, left) + "px";
  tip.style.top = Math.max(0, y - h / 2) + "px";
}

// Line chart with crosshair tooltip. series: [{name, cssVar, values}]
function lineChart(box, B, series, o) {
  box.innerHTML = "";
  const W = box.clientWidth, H = o.height;
  const m = {l: 28, r: o.directLabels ? 76 : 8, t: 8, b: 22};
  const iw = W - m.l - m.r, ih = H - m.t - m.b, n = B.length;
  const x = i => m.l + (n === 1 ? iw / 2 : i * iw / (n - 1));
  const y = v => m.t + (o.max - v) / (o.max - o.min) * ih;
  const svg = el("svg", {viewBox: `0 0 ${W} ${H}`, height: H, role: "img", "aria-label": o.aria}, box);

  for (const t of o.ticks) {
    el("line", {x1: m.l, x2: W - m.r, y1: y(t), y2: y(t),
      style: `stroke:var(${t === o.base ? "--axis" : "--grid"});stroke-width:1`}, svg);
    const tx = el("text", {x: m.l - 6, y: y(t) + 4, "text-anchor": "end", class: "tick"}, svg);
    tx.textContent = o.signedTicks ? signed(t) : t;
  }
  for (const i of labelIdx(B, n > 1 ? iw / (n - 1) : iw)) {
    const tx = el("text", {x: x(i), y: H - 6, "text-anchor": "middle", class: "tick"}, svg);
    tx.textContent = B[i].label;
  }

  for (const s of series) {
    let d = "", pen = false;
    s.values.forEach((v, i) => {
      if (v == null) { pen = false; return; }
      d += (pen ? "L" : "M") + x(i) + " " + y(v); pen = true;
    });
    el("path", {d, fill: "none", style: `stroke:var(${s.cssVar});stroke-width:2;stroke-linejoin:round;stroke-linecap:round`}, svg);
    if (n <= 60) s.values.forEach((v, i) => {
      if (v != null) el("circle", {cx: x(i), cy: y(v), r: 4,
        style: `fill:var(${s.cssVar});stroke:var(--surface);stroke-width:2`}, svg);
    });
  }

  if (o.directLabels) {  // label each series at its last value, nudged apart to avoid collisions
    const ends = series.map(s => {
      let i = s.values.length - 1; while (i >= 0 && s.values[i] == null) i--;
      return i < 0 ? null : {s, i, y: y(s.values[i])};
    }).filter(Boolean).sort((a, b) => a.y - b.y);
    for (let k = 1; k < ends.length; k++) ends[k].y = Math.max(ends[k].y, ends[k - 1].y + 14);
    for (const e of ends) {
      const tx = el("text", {x: x(n - 1) + 10, y: e.y + 4, class: "dlabel"}, svg);
      tx.textContent = `${e.s.name} ${signed(e.s.values[e.i])}`;
    }
  }

  const tip = document.createElement("div"); tip.className = "tip"; box.appendChild(tip);
  const cross = el("line", {y1: m.t, y2: m.t + ih, style: "stroke:var(--axis);stroke-width:1;display:none"}, svg);
  const hit = el("rect", {x: m.l - 10, y: 0, width: iw + 20, height: H, fill: "transparent"}, svg);
  hit.addEventListener("pointermove", ev => {
    const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * W / r.width;
    const i = n === 1 ? 0 : Math.max(0, Math.min(n - 1, Math.round((px - m.l) / iw * (n - 1))));
    cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i)); cross.style.display = "";
    const days = B[i].days > 1 ? ` <span style="color:var(--muted)">(mean of ${B[i].days} days)</span>` : "";
    tip.innerHTML = `<b>${B[i].label}${days}</b>` + series.map(s =>
      `<div class="row">${series.length > 1 ? `<span class="sw" style="background:var(${s.cssVar})"></span>` : ""}`
      + `${s.name}<span class="v">${o.signedTicks ? signed(s.values[i]) : fmt(s.values[i])}</span></div>`).join("");
    placeTip(tip, box, x(i), ev.clientY - r.top);
  });
  hit.addEventListener("pointerleave", () => { tip.style.display = "none"; cross.style.display = "none"; });
}

function heatmap(box, B) {
  box.innerHTML = "";
  const last = B[B.length - 1] || {};
  const themes = [...THEMES].sort((a, b) =>
    (last[b.key + "_proximity"] ?? 0) - (last[a.key + "_proximity"] ?? 0));
  const W = box.clientWidth, labelW = Math.min(170, W * 0.42), rowH = 26, n = B.length;
  const cellW = Math.min(56, (W - labelW) / Math.max(n, 1)), gap = cellW >= 6 ? 2 : 0;
  const H = themes.length * rowH + 22;
  const svg = el("svg", {viewBox: `0 0 ${W} ${H}`, height: H, role: "img",
    "aria-label": "Heatmap of proximity to Singapore by theme and period"}, box);
  const tip = document.createElement("div"); tip.className = "tip"; box.appendChild(tip);

  themes.forEach((t, r) => {
    const tx = el("text", {x: labelW - 8, y: r * rowH + rowH / 2 + 4, "text-anchor": "end", class: "dlabel"}, svg);
    tx.textContent = t.label;
    B.forEach((b, i) => {
      const v = b[t.key + "_proximity"];
      if (v == null) return;
      const step = Math.min(5, Math.max(1, Math.round(v)));
      const cx = labelW + i * cellW, cy = r * rowH;
      const cell = el("rect", {x: cx + gap / 2, y: cy + gap / 2, width: cellW - gap, height: rowH - gap, rx: 3,
        style: `fill:var(--h${step})`}, svg);
      if (cellW >= 24) {
        const ct = el("text", {x: cx + cellW / 2, y: cy + rowH / 2 + 4, "text-anchor": "middle",
          style: `font-size:11px;font-variant-numeric:tabular-nums;pointer-events:none;fill:var(${step >= 4 ? "--h-ink-hi" : "--h-ink-lo"})`}, svg);
        ct.textContent = fmt(v);
      }
      cell.addEventListener("pointermove", ev => {
        const rr = svg.getBoundingClientRect();
        tip.innerHTML = `<b>${t.label}</b>${b.label}: proximity ${fmt(v)} (${PROX_WORD[step]})`
          + (b.days > 1 ? `<br><span style="color:var(--muted)">mean of ${b.days} days</span>` : "");
        placeTip(tip, box, (ev.clientX - rr.left), ev.clientY - rr.top);
      });
      cell.addEventListener("pointerleave", () => { tip.style.display = "none"; });
    });
  });
  for (const i of labelIdx(B, cellW)) {
    const tx = el("text", {x: labelW + i * cellW + cellW / 2, y: H - 4, "text-anchor": "middle", class: "tick"}, svg);
    tx.textContent = B[i].label;
  }
}

function table(B) {
  const cols = [...REGIONS.map(r => [r.key, r.name + " mood"]),
    ...THEMES.flatMap(t => [[t.key + "_proximity", t.label + " prox."], [t.key + "_intensity", t.label + " int."]])];
  return `<table><thead><tr><th>Period</th><th>Days</th>${cols.map(c => `<th>${c[1]}</th>`).join("")}</tr></thead><tbody>`
    + B.map(b => `<tr><td>${b.label}</td><td>${b.days}</td>${cols.map(c => `<td>${fmt(b[c[0]])}</td>`).join("")}</tr>`).join("")
    + "</tbody></table>";
}

function render() {
  document.querySelectorAll(".controls button").forEach(b => b.setAttribute("aria-pressed", b.dataset.mode === mode));
  const B = buckets(mode);

  lineChart(document.getElementById("mood"), B,
    REGIONS.map(r => ({name: r.name, cssVar: r.c, values: B.map(b => b[r.key] ?? null)})),
    {height: 220, min: -5, max: 5, ticks: [-4, -2, 0, 2, 4], base: 0, signedTicks: true,
     directLabels: true, aria: "Line chart of mood by region"});

  heatmap(document.getElementById("heat"), B);

  const minis = document.getElementById("minis"); minis.innerHTML = "";
  for (const t of THEMES) {
    const wrap = document.createElement("div"); wrap.className = "mini";
    const vals = B.map(b => b[t.key + "_intensity"] ?? null), lastV = vals.filter(v => v != null).pop();
    wrap.innerHTML = `<h3>${t.label}</h3><p class="latest">Latest ${fmt(lastV)} / 10</p>`;
    const box = document.createElement("div"); box.className = "chart"; wrap.appendChild(box);
    minis.appendChild(wrap);
    lineChart(box, B, [{name: "Intensity", cssVar: "--s1", values: vals}],
      {height: 110, min: 0, max: 10, ticks: [0, 5, 10], base: 0, aria: `Intensity of ${t.label}`});
  }

  document.getElementById("table").innerHTML = table(B);
}

(function init() {
  const first = ROWS[0]?.date, lastD = ROWS[ROWS.length - 1]?.date;
  document.getElementById("span").textContent = ROWS.length
    ? `${ROWS.length} day${ROWS.length > 1 ? "s" : ""} logged, ${bucketLabel(first, "day")} – ${bucketLabel(lastD, "day")} ${lastD.slice(0, 4)}`
    : "No days logged yet.";
  if (ROWS.length < 21) {
    const note = document.getElementById("note"); note.hidden = false;
    note.textContent = `Only ${ROWS.length} day${ROWS.length === 1 ? "" : "s"} so far. Single days are noisy; `
      + "trends become readable after about 3 weeks, and the monthly view after 2–3 months.";
  }
  document.getElementById("moodLegend").innerHTML = REGIONS.map(r =>
    `<span><span class="sw" style="background:var(${r.c})"></span>${r.name}</span>`).join("");
  document.getElementById("heatLegend").innerHTML = [1, 2, 3, 4, 5].map(s =>
    `<span><span class="swbox" style="background:var(--h${s})"></span>${s} ${PROX_WORD[s]}</span>`).join("");
  document.querySelectorAll(".controls button").forEach(b => b.addEventListener("click", () => {
    mode = b.dataset.mode;
    try { localStorage.setItem("wp-mode", mode); } catch (e) {}
    render();
  }));
  let t; addEventListener("resize", () => { clearTimeout(t); t = setTimeout(render, 120); });
  render();
})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    print(f"Trend chart: {write()}")
