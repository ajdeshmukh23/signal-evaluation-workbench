"""Build a self-contained HTML dashboard from a run's results.json and series.json.

Usage (from evaluation/):
    python -m signal_eval.dashboard ../results/v1_system_test      # writes dashboard.html there

The page embeds its data and uses no external scripts, so it opens offline from
disk. All figures in the metrics table come straight from results.json.
"""
from __future__ import annotations

import html
import json
import math
import sys
from pathlib import Path

LABELS = {
    "dashboard_composite": "Dashboard composite (MACD fixed)",
    "dashboard_composite_uncorrected": "Dashboard composite (baseline MACD)",
    "moving_average_crossover": "MA crossover 20/50",
    "buy_and_hold": "Buy and hold",
}


def clean(obj):
    """Replace NaN/inf with None so the embedded data is valid JSON."""
    if isinstance(obj, float) and not math.isfinite(obj):
        return None
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [clean(v) for v in obj]
    return obj


def payload(result: dict, series: dict) -> dict:
    cfg = result["config"]
    return clean({
        "name": cfg["name"], "period": [cfg["start_month"], cfg["end_month"]], "interval": cfg["interval"],
        "fee_bps": cfg["fee_bps"], "slippage_bps": cfg["slippage_bps"],
        "config_sha256": result["config_sha256"], "result_sha256": result["result_sha256"],
        "labels": {k: LABELS.get(k, k) for k in cfg["strategies"]},
        "symbols": {s: {"candles": v["candles"], "data_sha256": v["data_sha256"], "quality": v["quality"],
                        "results": v["results"]} for s, v in result["symbols"].items()},
        "series": series,
    })


def build(result: dict, series: dict) -> str:
    data = json.dumps(payload(result, series), separators=(",", ":"), allow_nan=False)
    data = data.replace("</", "<\\/")
    title = html.escape(f"Signal Evaluation: {result['config']['name']}")
    return TEMPLATE.replace("__TITLE__", title).replace("__DATA__", data)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python -m signal_eval.dashboard <results directory>", file=sys.stderr)
        return 2
    d = Path(argv[0])
    try:
        result = json.loads((d / "results.json").read_text())
        series = json.loads((d / "series.json").read_text())
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}. Run the evaluation first.", file=sys.stderr)
        return 2
    (d / "dashboard.html").write_text(build(result, series))
    print(f"Wrote {d / 'dashboard.html'}")
    return 0


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root {
  --bg: #f7f7f5; --panel: #ffffff; --text: #1c1c1a; --muted: #6b6b66; --line: #e3e3de; --grid: #ececE8;
  --s0: #2563eb; --s1: #9333ea; --s2: #d9620c; --s3: #15803d; --neg: #b42318; --pos: #15803d;
  --accent-bg: #eef2ff;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #141413; --panel: #1d1d1b; --text: #ecebe6; --muted: #a3a29b; --line: #34332f; --grid: #2a2a27;
    --s0: #6b9bff; --s1: #c084fc; --s2: #fb923c; --s3: #4ade80; --neg: #f87171; --pos: #4ade80;
    --accent-bg: #23263a;
  }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--text);
  font: 14px/1.45 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
main { max-width: 1180px; margin: 0 auto; padding: 24px 16px 48px; }
h1 { font-size: 22px; margin: 0 0 4px; }
h2 { font-size: 15px; margin: 0 0 12px; }
.sub { color: var(--muted); margin: 0 0 18px; }
.bar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 16px; }
.seg { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--panel); }
.seg button { border: 0; background: none; color: var(--text); padding: 6px 12px; font: inherit; cursor: pointer; }
.seg button + button { border-left: 1px solid var(--line); }
.seg button[aria-pressed="true"] { background: var(--accent-bg); font-weight: 600; }
.label { color: var(--muted); font-size: 12px; margin-right: 2px; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }
.card { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; }
.kpi .name { color: var(--muted); font-size: 12px; display: flex; align-items: center; gap: 6px; }
.kpi .val { font-size: 22px; font-weight: 650; margin-top: 4px; font-variant-numeric: tabular-nums; }
.kpi .meta { color: var(--muted); font-size: 12px; font-variant-numeric: tabular-nums; }
.dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; flex: none; }
.panel { margin-bottom: 16px; }
.chart { position: relative; width: 100%; }
.chart svg { display: block; width: 100%; }
.chart text { fill: var(--muted); font-size: 11px; }
.tip { position: absolute; pointer-events: none; background: var(--panel); border: 1px solid var(--line);
  border-radius: 8px; padding: 8px 10px; font-size: 12px; box-shadow: 0 4px 16px rgba(0,0,0,.12); display: none;
  white-space: nowrap; font-variant-numeric: tabular-nums; }
.legend { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 8px; color: var(--muted); font-size: 12px; }
.legend span { display: inline-flex; align-items: center; gap: 6px; }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, td { padding: 8px 10px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }
th:first-child, td:first-child { text-align: left; }
th { color: var(--muted); font-weight: 600; font-size: 12px; }
.neg { color: var(--neg); } .pos { color: var(--pos); }
.scroll { overflow-x: auto; }
.two { display: grid; grid-template-columns: 1.6fr 1fr; gap: 12px; }
dl { display: grid; grid-template-columns: auto 1fr; gap: 6px 14px; margin: 0; }
dt { color: var(--muted); white-space: nowrap; } dd { margin: 0; font-variant-numeric: tabular-nums; }
.hash { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }
.note { color: var(--muted); font-size: 12px; margin-top: 18px; }
@media (max-width: 860px) { .grid { grid-template-columns: repeat(2, 1fr); } .two { grid-template-columns: 1fr; } }
@media (max-width: 420px) { .grid { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<main>
  <h1>Signal Evaluation Workbench</h1>
  <p class="sub" id="sub"></p>
  <div class="bar">
    <span class="label">Market</span><div class="seg" id="symSeg"></div>
    <span class="label">Costs</span><div class="seg" id="costSeg"></div>
    <span class="label">Scale</span><div class="seg" id="scaleSeg"></div>
  </div>
  <div class="grid" id="kpis"></div>
  <section class="card panel"><h2>Equity (starting value 1.0)</h2><div class="chart" id="equity"></div><div class="legend" id="legend"></div></section>
  <section class="card panel"><h2>Drawdown from previous peak</h2><div class="chart" id="drawdown"></div></section>
  <div class="two">
    <section class="card panel"><h2>Metrics at <span id="costName"></span> costs</h2><div class="scroll"><table id="metrics"></table></div></section>
    <section class="card panel"><h2>Data and reproducibility</h2><dl id="quality"></dl></section>
  </div>
  <section class="card panel"><h2>Price (daily close)</h2><div class="chart" id="price"></div></section>
  <p class="note">Simulation only; not investment advice. Signals at a candle's close are filled at the next candle's open. Every fill pays the fee and slippage shown above. Charts use daily closing values; the metrics use every hourly candle.</p>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
const KEYS = Object.keys(D.labels);
const COLORS = KEYS.map((_, i) => `var(--s${i % 4})`);
const state = { sym: Object.keys(D.symbols)[0], cost: "1x", log: true };

const pct = v => v == null ? "–" : (v >= 0 ? "+" : "") + (v * 100).toFixed(1) + "%";
const num = (v, d = 2) => v == null ? "–" : v.toFixed(d);
const cls = v => v == null ? "" : v < 0 ? "neg" : "pos";
const el = (tag, attrs = {}, text) => { const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; };

function seg(id, options, key) {
  const box = document.getElementById(id); box.innerHTML = "";
  for (const [value, text] of options) {
    const b = document.createElement("button"); b.textContent = text;
    b.setAttribute("aria-pressed", String(state[key] === value));
    b.onclick = () => { state[key] = value; render(); }; box.appendChild(b);
  }
}

function chart(id, dates, lines, { log = false, fmt = v => v.toFixed(2), tick = null, height = 300, zero = false } = {}) {
  tick = tick || fmt;
  const box = document.getElementById(id); box.innerHTML = "";
  const W = Math.max(320, box.clientWidth), H = height, L = 56, R = 12, T = 10, B = 26;
  const tf = v => log ? Math.log10(v) : v;
  let lo = Infinity, hi = -Infinity;
  for (const l of lines) for (const v of l.values) if (v != null && (!log || v > 0)) { lo = Math.min(lo, tf(v)); hi = Math.max(hi, tf(v)); }
  if (zero) hi = Math.max(hi, 0);
  if (lo === hi) { lo -= 1; hi += 1; }
  const pad = (hi - lo) * 0.05; lo -= zero ? pad : pad; hi += zero ? 0 : pad;
  const n = dates.length, x = i => L + (W - L - R) * i / Math.max(1, n - 1), y = v => T + (H - T - B) * (hi - tf(v)) / (hi - lo);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, height: H, role: "img" });
  // y grid
  const ticks = [];
  if (log) { for (let e = Math.floor(lo); e <= Math.ceil(hi); e++) for (const m of [1, 2, 5]) { const t = Math.log10(m) + e; if (t >= lo && t <= hi) ticks.push(Math.pow(10, t)); } }
  else { const step = niceStep((hi - lo) / 5); for (let t = Math.ceil(lo / step) * step; t <= hi; t += step) ticks.push(t); }
  for (const t of ticks) { const yy = y(t); svg.appendChild(el("line", { x1: L, x2: W - R, y1: yy, y2: yy, stroke: "var(--grid)" }));
    svg.appendChild(el("text", { x: L - 6, y: yy + 4, "text-anchor": "end" }, tick(t))); }
  // x grid: one tick per year
  let lastYear = null;
  dates.forEach((d, i) => { const yr = d.slice(0, 4); if (yr !== lastYear) { lastYear = yr; const xx = x(i);
    svg.appendChild(el("line", { x1: xx, x2: xx, y1: T, y2: H - B, stroke: "var(--grid)" }));
    svg.appendChild(el("text", { x: xx + 3, y: H - 8 }, yr)); } });
  for (const l of lines) {
    let dstr = "", pen = false;
    l.values.forEach((v, i) => { if (v == null || (log && v <= 0)) { pen = false; return; }
      dstr += (pen ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); pen = true; });
    svg.appendChild(el("path", { d: dstr, fill: "none", stroke: l.color, "stroke-width": l.width || 1.6,
      "stroke-dasharray": l.dash || "", "stroke-linejoin": "round" }));
  }
  const cross = el("line", { y1: T, y2: H - B, stroke: "var(--muted)", "stroke-dasharray": "3 3", visibility: "hidden" });
  svg.appendChild(cross); box.appendChild(svg);
  const tip = document.createElement("div"); tip.className = "tip"; box.appendChild(tip);
  svg.addEventListener("mousemove", ev => {
    const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * W / r.width;
    const i = Math.min(n - 1, Math.max(0, Math.round((px - L) / (W - L - R) * (n - 1))));
    cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i)); cross.setAttribute("visibility", "visible");
    tip.innerHTML = `<b>${dates[i]}</b><br>` + lines.map(l => `<span class="dot" style="background:${l.color}"></span> ${l.name}: ${l.values[i] == null ? "–" : fmt(l.values[i])}`).join("<br>");
    tip.style.display = "block";
    const tx = (ev.clientX - r.left) + 14; tip.style.left = Math.min(tx, r.width - tip.offsetWidth - 4) + "px"; tip.style.top = "8px";
  });
  svg.addEventListener("mouseleave", () => { cross.setAttribute("visibility", "hidden"); tip.style.display = "none"; });
}

function niceStep(raw) { const p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p; return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * p; }
function drawdown(v) { let peak = -Infinity; return v.map(x => { peak = Math.max(peak, x); return x / peak - 1; }); }

function render() {
  const S = D.symbols[state.sym], ser = D.series[state.sym];
  document.getElementById("sub").textContent =
    `${D.name} · ${D.period[0]} to ${D.period[1]} · ${D.interval} candles · fee ${D.fee_bps} bps + slippage ${D.slippage_bps} bps per side at 1× costs`;
  seg("symSeg", Object.keys(D.symbols).map(s => [s, s.replace("USDT", "")]), "sym");
  seg("costSeg", [["1x", "1×"], ["2x", "2×"]], "cost");
  seg("scaleSeg", [[true, "Log"], [false, "Linear"]], "log");
  document.getElementById("costName").textContent = state.cost.replace("x", "×");

  const kp = document.getElementById("kpis"); kp.innerHTML = "";
  KEYS.forEach((k, i) => { const m = S.results[k][state.cost];
    kp.insertAdjacentHTML("beforeend", `<div class="card kpi"><div class="name"><span class="dot" style="background:${COLORS[i]}"></span>${D.labels[k]}</div>
      <div class="val ${cls(m.net_return)}">${pct(m.net_return)}</div>
      <div class="meta">Sharpe ${num(m.sharpe)} · max drawdown ${pct(m.max_drawdown)}</div></div>`); });

  const lines = KEYS.map((k, i) => ({ name: D.labels[k], color: COLORS[i], values: ser.equity[k][state.cost],
    dash: k.endsWith("uncorrected") ? "5 4" : "", width: k === "buy_and_hold" ? 2.2 : 1.6 }));
  chart("equity", ser.dates, lines, { log: state.log, fmt: v => v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(1) : v.toFixed(3),
    tick: v => String(Number(v.toPrecision(2))) });
  const ddFmt = v => Math.abs(v) < 5e-4 ? "0%" : (v * 100).toFixed(Math.abs(v) < 0.1 ? 1 : 0) + "%";
  chart("drawdown", ser.dates, lines.map(l => ({ ...l, values: drawdown(l.values) })), { fmt: ddFmt, height: 200, zero: true });
  chart("price", ser.dates, [{ name: state.sym, color: "var(--text)", values: ser.close, width: 1.2 }], { log: state.log, fmt: v => v >= 1000 ? (v / 1000).toFixed(0) + "k" : v.toFixed(0), height: 180 });
  document.getElementById("legend").innerHTML = lines.map(l => `<span><span class="dot" style="background:${l.color}"></span>${l.name}</span>`).join("");

  let t = "<tr><th>Strategy</th><th>Net return</th><th>Sharpe</th><th>Max drawdown</th><th>Dir. accuracy</th><th>Fills</th><th>Exposure</th><th title='Total fees as a multiple of the starting balance of 1.0'>Fees (×start)</th></tr>";
  KEYS.forEach(k => { const m = S.results[k][state.cost];
    t += `<tr><td>${D.labels[k]}</td><td class="${cls(m.net_return)}">${pct(m.net_return)}</td><td>${num(m.sharpe)}</td>
      <td>${pct(m.max_drawdown)}</td><td>${(m.directional_accuracy * 100).toFixed(1)}%</td><td>${m.fills.toLocaleString("en-US")}</td>
      <td>${(m.exposure * 100).toFixed(0)}%</td><td>${num(m.fees_paid, 3)}</td></tr>`; });
  document.getElementById("metrics").innerHTML = t;

  const q = S.quality;
  document.getElementById("quality").innerHTML = [
    ["Candles", S.candles.toLocaleString("en-US")], ["Range", `${q.start.slice(0, 10)} → ${q.end.slice(0, 10)}`],
    ["Sorted", q.sorted ? "yes" : "NO"], ["Duplicates", q.duplicates], ["Invalid OHLC", q.bad_ohlc],
    ["Missing hours", `${q.missing_candles}` + (q.missing_candles ? (q.unaccepted_missing.length ? ` (${q.unaccepted_missing.length} NOT listed)` : " (all listed outages)") : "")],
    ["Data SHA-256", `<span class="hash" title="${S.data_sha256}">${S.data_sha256.slice(0, 12)}…</span>`],
    ["Config SHA-256", `<span class="hash" title="${D.config_sha256}">${D.config_sha256.slice(0, 12)}…</span>`],
    ["Result SHA-256", `<span class="hash" title="${D.result_sha256}">${D.result_sha256.slice(0, 12)}…</span>`],
  ].map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join("");
}
render();
let rt; window.addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(render, 120); });
</script>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
