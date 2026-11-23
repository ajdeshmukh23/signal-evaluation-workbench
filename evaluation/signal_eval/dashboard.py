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


INDICATOR_NAMES = {"rsi": "RSI", "ma_cross": "MA cross", "macd": "MACD", "bollinger": "Bollinger", "volume": "Volume",
                   "stochastic": "Stochastic", "fibonacci": "Fibonacci", "ichimoku": "Ichimoku", "obv": "OBV"}


def label(key: str) -> str:
    """Readable name for a strategy key."""
    if key in LABELS:
        return LABELS[key]
    daily = key.endswith("_daily")
    k = key[:-6] if daily else key
    parts = k.split("_")
    if k.startswith("indicator_"):
        text = f"{INDICATOR_NAMES.get(k[10:], k[10:])} alone"
    elif k.startswith("sma_cross_"):
        text = f"SMA {parts[2]}/{parts[3]} cross"
    elif k.startswith("above_sma_"):
        text = f"Above {parts[2]} SMA"
    elif k.startswith("donchian_"):
        text = f"Donchian {parts[1]}/{parts[2]} breakout"
    elif k.startswith("momentum_"):
        text = f"{parts[1]} momentum"
    else:
        text = key
    return text + (" (daily)" if daily else "")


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
        "labels": {k: label(k) for k in cfg["strategies"]},
        "periods": cfg.get("periods", {}),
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
  --s0: #2563eb; --s1: #9333ea; --s2: #d9620c; --s3: #15803d; --s4: #0891b2; --s5: #db2777; --s6: #a16207;
  --s7: #4f46e5; --s8: #059669; --s9: #dc2626; --neg: #b42318; --pos: #15803d; --band: rgba(37,99,235,.07);
  --accent-bg: #eef2ff;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #141413; --panel: #1d1d1b; --text: #ecebe6; --muted: #a3a29b; --line: #34332f; --grid: #2a2a27;
    --s0: #6b9bff; --s1: #c084fc; --s2: #fb923c; --s3: #4ade80; --s4: #22d3ee; --s5: #f472b6; --s6: #facc15;
    --s7: #a5b4fc; --s8: #34d399; --s9: #f87171; --neg: #f87171; --pos: #4ade80; --band: rgba(107,155,255,.10);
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
.legend button { display: inline-flex; align-items: center; gap: 6px; border: 1px solid var(--line); background: var(--panel);
  color: var(--text); border-radius: 999px; padding: 3px 10px; font: inherit; font-size: 12px; cursor: pointer; }
.legend button[aria-pressed="false"] { opacity: .45; }
tr.bh td { font-weight: 650; background: var(--accent-bg); }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
th, td { padding: 8px 10px; border-bottom: 1px solid var(--line); text-align: right; white-space: nowrap; }
th:first-child, td:first-child { text-align: left; }
th { color: var(--muted); font-weight: 600; font-size: 12px; }
.neg { color: var(--neg); } .pos { color: var(--pos); }
.scroll { overflow-x: auto; }
.two { display: grid; grid-template-columns: 1fr; gap: 0; }
dl { grid-template-columns: repeat(2, auto 1fr) !important; }
@media (max-width: 700px) { dl { grid-template-columns: auto 1fr !important; } }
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
    <span class="label" id="periodLabel">Period</span><div class="seg" id="periodSeg"></div>
  </div>
  <div class="grid" id="kpis"></div>
  <section class="card panel"><h2>Equity (starting value 1.0) <span class="label" id="bandNote"></span></h2><div class="chart" id="equity"></div><div class="legend" id="legend"></div><p class="label" style="margin:8px 0 0">Click a name to show or hide it. Shown by default: buy and hold, the dashboard composite and the three best strategies for the selected period.</p></section>
  <section class="card panel"><h2>Drawdown from previous peak</h2><div class="chart" id="drawdown"></div></section>
  <div class="two">
    <section class="card panel"><h2>All strategies, <span id="periodName"></span>, <span id="costName"></span> costs (ranked by net return)</h2><div class="scroll"><table id="metrics"></table></div></section>
    <section class="card panel"><h2>Data and reproducibility</h2><dl id="quality"></dl></section>
  </div>
  <section class="card panel"><h2>Price (daily close)</h2><div class="chart" id="price"></div></section>
  <p class="note">Simulation only; not investment advice. Signals at a candle's close are filled at the next candle's open. Every fill pays the fee and slippage shown above. Charts use daily closing values; the metrics use every hourly candle.</p>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
const KEYS = Object.keys(D.labels);
const PALETTE = [0, 2, 1, 4, 5, 6, 7, 8, 9].map(i => `var(--s${i})`);
let COLOR = {};
function assignColors() {   // distinct colours for the strategies currently shown; buy and hold is always green
  COLOR = {}; let i = 0;
  for (const k of KEYS) COLOR[k] = k === "buy_and_hold" ? "var(--s3)" : state.visible.has(k) ? PALETTE[i++ % PALETTE.length] : "var(--line)";
}
const PERIODS = ["full", ...Object.keys(D.periods || {})];
const state = { sym: Object.keys(D.symbols)[0], cost: "1x", log: true, period: "full", visible: null };

const pct = v => v == null ? "–" : (v >= 0 ? "+" : "") + (v * 100).toFixed(1) + "%";
const num = (v, d = 2) => v == null ? "–" : v.toFixed(d);
const cls = v => v == null ? "" : v < 0 ? "neg" : "pos";
const el = (tag, attrs = {}, text) => { const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; };
const periodName = p => p === "full" ? "full period" : `${p} (${D.periods[p].start.slice(0, 10)} to ${D.periods[p].end.slice(0, 10)})`;
const M = (k, S) => { const m = S.results[k][state.cost]; return state.period === "full" ? m : m.periods[state.period]; };

function seg(id, options, key, after) {
  const box = document.getElementById(id); box.innerHTML = "";
  for (const [value, text] of options) {
    const b = document.createElement("button"); b.textContent = text;
    b.setAttribute("aria-pressed", String(state[key] === value));
    b.onclick = () => { state[key] = value; if (after) after(); render(); }; box.appendChild(b);
  }
}

function defaultVisible(S) {
  const ranked = KEYS.filter(k => k !== "buy_and_hold" && k !== "dashboard_composite")
    .sort((a, b) => (M(b, S).net_return ?? -1e9) - (M(a, S).net_return ?? -1e9));
  return new Set(["buy_and_hold", "dashboard_composite", ...ranked.slice(0, 3)].filter(k => KEYS.includes(k)));
}

function chart(id, dates, lines, { log = false, fmt = v => v.toFixed(2), tick = null, height = 300, zero = false, band = null } = {}) {
  tick = tick || fmt;
  const box = document.getElementById(id); box.innerHTML = "";
  const W = Math.max(320, box.clientWidth), H = height, L = 56, R = 12, T = 10, B = 26;
  const tf = v => log ? Math.log10(v) : v;
  let lo = Infinity, hi = -Infinity;
  for (const l of lines) for (const v of l.values) if (v != null && (!log || v > 0)) { lo = Math.min(lo, tf(v)); hi = Math.max(hi, tf(v)); }
  if (!isFinite(lo)) { lo = 0; hi = 1; }
  if (zero) hi = Math.max(hi, 0);
  if (lo === hi) { lo -= 1; hi += 1; }
  const pad = (hi - lo) * 0.05; lo -= pad; hi += zero ? 0 : pad;
  const n = dates.length, x = i => L + (W - L - R) * i / Math.max(1, n - 1), y = v => T + (H - T - B) * (hi - tf(v)) / (hi - lo);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, height: H, role: "img" });
  if (band) { const a = dates.findIndex(d => d >= band[0]), b0 = dates.findLastIndex(d => d <= band[1]);
    if (a >= 0 && b0 >= a) svg.appendChild(el("rect", { x: x(a), y: T, width: Math.max(1, x(b0) - x(a)), height: H - T - B, fill: "var(--band)" })); }
  const ticks = [];
  if (log) { for (let e = Math.floor(lo); e <= Math.ceil(hi); e++) for (const m of [1, 2, 5]) { const t = Math.log10(m) + e; if (t >= lo && t <= hi) ticks.push(Math.pow(10, t)); } }
  else { const step = niceStep((hi - lo) / 5); for (let t = Math.ceil(lo / step) * step; t <= hi; t += step) ticks.push(t); }
  for (const t of ticks) { const yy = y(t); svg.appendChild(el("line", { x1: L, x2: W - R, y1: yy, y2: yy, stroke: "var(--grid)" }));
    svg.appendChild(el("text", { x: L - 6, y: yy + 4, "text-anchor": "end" }, tick(t))); }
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
    const tx = (ev.clientX - r.left) + 14; tip.style.left = Math.max(0, Math.min(tx, r.width - tip.offsetWidth - 4)) + "px"; tip.style.top = "8px";
  });
  svg.addEventListener("mouseleave", () => { cross.setAttribute("visibility", "hidden"); tip.style.display = "none"; });
}

function niceStep(raw) { const p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p; return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * p; }
function drawdown(v) { let peak = -Infinity; return v.map(x => { peak = Math.max(peak, x); return x / peak - 1; }); }

function render() {
  const S = D.symbols[state.sym], ser = D.series[state.sym];
  if (!state.visible) state.visible = defaultVisible(S);
  assignColors();
  document.getElementById("sub").textContent =
    `${D.name} · ${D.period[0]} to ${D.period[1]} · ${D.interval} candles · ${KEYS.length} strategies · fee ${D.fee_bps} bps + slippage ${D.slippage_bps} bps per side at 1× costs`;
  const reset = () => { state.visible = null; };
  seg("symSeg", Object.keys(D.symbols).map(s => [s, s.replace("USDT", "")]), "sym", reset);
  seg("costSeg", [["1x", "1×"], ["2x", "2×"]], "cost", reset);
  seg("scaleSeg", [[true, "Log"], [false, "Linear"]], "log");
  const showPeriods = PERIODS.length > 1;
  document.getElementById("periodLabel").style.display = document.getElementById("periodSeg").style.display = showPeriods ? "" : "none";
  if (showPeriods) seg("periodSeg", PERIODS.map(p => [p, p === "full" ? "Full" : p[0].toUpperCase() + p.slice(1)]), "period", reset);
  document.getElementById("costName").textContent = state.cost.replace("x", "×");
  document.getElementById("periodName").textContent = periodName(state.period);

  const bh = M("buy_and_hold", S);
  const others = KEYS.filter(k => k !== "buy_and_hold");
  const best = (f) => others.reduce((a, k) => (f(M(k, S)) ?? -1e9) > (f(M(a, S)) ?? -1e9) ? k : a, others[0]);
  const bestRet = best(m => m.net_return), bestSh = best(m => m.sharpe);
  const beat = others.filter(k => M(k, S).net_return > bh.net_return).length;
  const card = (title, k, extra) => { const m = M(k, S); return `<div class="card kpi"><div class="name"><span class="dot" style="background:${COLOR[k]}"></span>${title}</div>
      <div class="val ${cls(m.net_return)}">${pct(m.net_return)}</div><div class="meta">${extra || D.labels[k]}<br>Sharpe ${num(m.sharpe)} · max drawdown ${pct(m.max_drawdown)}</div></div>`; };
  document.getElementById("kpis").innerHTML =
    card("Buy and hold", "buy_and_hold", "benchmark") + card("Best net return", bestRet) + card("Best Sharpe ratio", bestSh) +
    `<div class="card kpi"><div class="name">Strategies beating buy and hold</div><div class="val">${beat} of ${others.length}</div>
      <div class="meta">on net return, ${periodName(state.period)}, ${state.cost.replace("x", "×")} costs</div></div>`;

  const band = state.period === "full" ? null : [D.periods[state.period].start.slice(0, 10), D.periods[state.period].end.slice(0, 10)];
  document.getElementById("bandNote").textContent = band ? `· shaded: ${state.period}` : "";
  const shown = KEYS.filter(k => state.visible.has(k));
  const lines = shown.map(k => ({ name: D.labels[k], color: COLOR[k], values: ser.equity[k][state.cost],
    dash: k.endsWith("uncorrected") ? "5 4" : "", width: k === "buy_and_hold" ? 2.4 : 1.6 }));
  chart("equity", ser.dates, lines, { log: state.log, band, fmt: v => v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(1) : v.toFixed(3),
    tick: v => String(Number(v.toPrecision(2))) });
  const ddFmt = v => Math.abs(v) < 5e-4 ? "0%" : (v * 100).toFixed(Math.abs(v) < 0.1 ? 1 : 0) + "%";
  chart("drawdown", ser.dates, lines.map(l => ({ ...l, values: drawdown(l.values) })), { fmt: ddFmt, height: 200, zero: true, band });
  chart("price", ser.dates, [{ name: state.sym, color: "var(--text)", values: ser.close, width: 1.2 }], { log: state.log, band, fmt: v => v >= 1000 ? (v / 1000).toFixed(0) + "k" : v.toFixed(0), height: 180 });
  const leg = document.getElementById("legend"); leg.innerHTML = "";
  for (const k of KEYS) { const b = document.createElement("button"); b.setAttribute("aria-pressed", String(state.visible.has(k)));
    b.innerHTML = `<span class="dot" style="background:${COLOR[k]}"></span>${D.labels[k]}`;
    b.onclick = () => { state.visible.has(k) ? state.visible.delete(k) : state.visible.add(k); render(); }; leg.appendChild(b); }

  let t = "<tr><th>#</th><th style='text-align:left'>Strategy</th><th>Net return</th><th title='Net return minus buy and hold, in percentage points'>vs buy and hold</th><th>Sharpe</th><th>Max drawdown</th><th>Dir. accuracy</th><th>Fills</th><th>Exposure</th><th title='Total fees as a multiple of the starting balance of 1.0'>Fees (×start)</th></tr>";
  KEYS.slice().sort((a, b) => (M(b, S).net_return ?? -1e9) - (M(a, S).net_return ?? -1e9)).forEach((k, i) => { const m = M(k, S);
    const diff = m.net_return == null || bh.net_return == null ? null : m.net_return - bh.net_return;
    t += `<tr class="${k === "buy_and_hold" ? "bh" : ""}"><td>${i + 1}</td><td style="text-align:left"><span class="dot" style="background:${COLOR[k]}"></span> ${D.labels[k]}</td>
      <td class="${cls(m.net_return)}">${pct(m.net_return)}</td><td class="${cls(diff)}">${k === "buy_and_hold" || diff == null ? "–" : (diff >= 0 ? "+" : "") + (diff * 100).toFixed(1) + " pp"}</td>
      <td>${num(m.sharpe)}</td><td>${pct(m.max_drawdown)}</td><td>${(m.directional_accuracy * 100).toFixed(1)}%</td>
      <td>${m.fills.toLocaleString("en-US")}</td><td>${(m.exposure * 100).toFixed(0)}%</td><td>${num(m.fees_paid, 3)}</td></tr>`; });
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
