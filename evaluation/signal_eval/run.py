"""Run a saved evaluation configuration and write a reproducible performance report.

Usage (from evaluation/):
    python -m signal_eval.run ../config/runs/v1_system_test.json            # run and write results
    python -m signal_eval.run ../config/runs/v1_system_test.json --verify   # rerun and compare hashes
    add --offline to use only cached data in data/raw

Requirements: FR-3.1, FR-3.3, FR-4.2, FR-4.3, FR-5.1, FR-5.2, FR-5.3.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import backtest as bt
from . import data as data_mod
from . import indicators as ind

REPO = Path(__file__).resolve().parents[2]
RESULTS_DIR = REPO / "results"
REQUIRED = {"name": str, "symbols": list, "interval": str, "start_month": str, "end_month": str,
            "strategies": list, "fee_bps": (int, float), "slippage_bps": (int, float)}
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class ConfigError(ValueError):
    pass


class DataQualityError(RuntimeError):
    def __init__(self, symbol, report):
        super().__init__(f"{symbol}: data quality check failed: {report}")
        self.symbol, self.report = symbol, report


class ReproducibilityError(RuntimeError):
    pass


def validate_config(cfg: dict) -> dict:
    """FR-4.2: reject incomplete or invalid configurations before any data is read."""
    for key, typ in REQUIRED.items():
        if key not in cfg:
            raise ConfigError(f"missing required field {key!r}")
        if not isinstance(cfg[key], typ) or isinstance(cfg[key], bool):
            raise ConfigError(f"field {key!r} has the wrong type")
    for key in ("fee_bps", "slippage_bps"):
        if not np.isfinite(cfg[key]) or cfg[key] < 0:
            raise ConfigError(f"{key} must be a non-negative number")
    for key in ("start_month", "end_month"):
        if not MONTH.match(cfg[key]):
            raise ConfigError(f"{key} must look like YYYY-MM")
    if cfg["start_month"] > cfg["end_month"]:
        raise ConfigError("start_month is after end_month")
    if not cfg["symbols"] or not all(isinstance(s, str) and s.isalnum() for s in cfg["symbols"]):
        raise ConfigError("symbols must be a non-empty list of exchange symbols")
    unknown = [s for s in cfg["strategies"] if s not in bt.STRATEGIES]
    if not cfg["strategies"] or unknown:
        raise ConfigError(f"unknown strategies {unknown}; expected some of {list(bt.STRATEGIES)}")
    mult = cfg.setdefault("cost_multipliers", [1, 2])
    if not mult or any((not isinstance(m, (int, float))) or m < 0 for m in mult):
        raise ConfigError("cost_multipliers must be non-negative numbers")
    if 1 not in mult or 2 not in mult:
        raise ConfigError("cost_multipliers must include 1 and 2 (FR-4.3)")
    fw = cfg.setdefault("fib_window", ind.DEFAULT_FIB_WINDOW)
    if not isinstance(fw, int) or isinstance(fw, bool) or fw < 20:
        raise ConfigError("fib_window must be an integer >= 20")
    periods = cfg.get("periods", {})
    if not isinstance(periods, dict) or any(not isinstance(v, dict) or not {"start", "end"} <= set(v) for v in periods.values()):
        raise ConfigError("periods must map a name to {start, end}")
    for name, v in periods.items():
        try:
            if pd.Timestamp(v["start"]) > pd.Timestamp(v["end"]):
                raise ConfigError(f"period {name!r} starts after it ends")
        except (ValueError, TypeError) as exc:
            raise ConfigError(f"period {name!r} has an invalid date: {exc}") from exc
    hs = cfg.get("holdout_start")
    if hs is not None:
        try:
            hs_month = pd.Timestamp(hs).strftime("%Y-%m")
        except (ValueError, TypeError) as exc:
            raise ConfigError(f"holdout_start is not a date: {exc}") from exc
        if cfg["end_month"] >= hs_month and cfg.get("protocol_frozen") is not True:
            raise ConfigError(f"this run would load held-out data from {hs} but protocol_frozen is not true (FR-6.2)")
    for g in cfg.setdefault("accepted_gaps", []):
        if not {"start", "end", "reason"} <= set(g):
            raise ConfigError("each accepted gap needs start, end and reason")
        if pd.Timestamp(g["start"]) > pd.Timestamp(g["end"]):
            raise ConfigError(f"accepted gap starts after it ends: {g}")
    return cfg


def months(cfg: dict) -> list[str]:
    return [p.strftime("%Y-%m") for p in pd.period_range(cfg["start_month"], cfg["end_month"], freq="M")]


def load(symbol: str, cfg: dict, offline: bool, raw_dir: Path) -> pd.DataFrame:
    """FR-3.1: candles for the configured months, oldest first, from cache or the archive."""
    frames = []
    for m in months(cfg):
        path = raw_dir / f"{symbol}-{cfg['interval']}-{m}.csv"
        if path.exists():
            frames.append(pd.read_csv(path, index_col=0, parse_dates=True))
        elif offline:
            raise FileNotFoundError(f"{path.name} is not cached and --offline was given")
        else:
            frames.append(data_mod.download_month(symbol, cfg["interval"], m))
    df = pd.concat(frames)
    df.index = pd.DatetimeIndex(df.index).tz_convert("UTC") if df.index.tz else pd.DatetimeIndex(df.index).tz_localize("UTC")
    return df[["open", "high", "low", "close", "volume"]].astype(float)


def quality_check(symbol: str, df: pd.DataFrame, cfg: dict) -> dict:
    """FR-3.2/FR-3.3: abort on unsorted data, duplicates, bad OHLC or gaps not accepted in the config."""
    rep = data_mod.validate(df, freq=cfg["interval"])
    expected = pd.date_range(df.index.min(), df.index.max(), freq=cfg["interval"])
    missing = expected.difference(df.index)
    accepted = pd.Series(False, index=missing)
    for g in cfg["accepted_gaps"]:
        accepted |= (missing >= pd.Timestamp(g["start"])) & (missing <= pd.Timestamp(g["end"]))
    rep["accepted_missing"] = int(accepted.sum())
    rep["unaccepted_missing"] = [str(t) for t in missing[~accepted.to_numpy()]]
    if not rep["sorted"] or rep["duplicates"] or rep["bad_ohlc"] or rep["unaccepted_missing"]:
        raise DataQualityError(symbol, rep)
    return rep


def frame_hash(df: pd.DataFrame) -> str:
    """SHA-256 of a canonical CSV rendering (FR-5.2)."""
    return hashlib.sha256(df.to_csv(float_format="%.10g").encode()).hexdigest()


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=True)


def daily(series: pd.Series) -> list:
    """Last value of each UTC day, rounded for display (dashboard series only, not hashed)."""
    return [float(f"{v:.6g}") for v in series.resample("1D").last().dropna()]


def evaluate(cfg: dict, offline: bool = False, raw_dir: Path | None = None, keep_series: bool = False) -> dict:
    """Run every strategy at every cost level. With ``keep_series`` the result also holds
    daily close and equity series under ``series``; they are excluded from the result hash."""
    raw_dir = raw_dir or data_mod.RAW_DIR
    cfg = validate_config(dict(cfg))
    out = {"config": cfg, "config_sha256": hashlib.sha256(canonical(cfg).encode()).hexdigest(),
           "symbols": {}, "environment": {"python": platform.python_version(), "pandas": pd.__version__,
                                          "numpy": np.__version__}}
    for sym in cfg["symbols"]:
        df = load(sym, cfg, offline, raw_dir)
        rep = quality_check(sym, df, cfg)
        ind.check_indicators(ind.macd(df["close"]))
        sym_out = {"data_sha256": frame_hash(df), "quality": rep, "candles": len(df), "results": {}}
        if keep_series:
            days = df["close"].resample("1D").last().dropna().index
            series = {"dates": [d.strftime("%Y-%m-%d") for d in days], "close": daily(df["close"]), "equity": {}}
        for strategy in cfg["strategies"]:
            tgt = bt.target_position(df, strategy, fib_window=cfg["fib_window"])
            per_cost = {}
            for mult in cfg["cost_multipliers"]:
                res = bt.run(df, tgt, cfg["fee_bps"] * mult, cfg["slippage_bps"] * mult)
                m = bt.metrics(df, res)
                pred = tgt.attrs.get("predictions")
                if pred is not None:
                    from . import ml
                    m["model_accuracy"] = ml.accuracy(pred)
                if cfg.get("periods"):
                    m["periods"] = {name: bt.metrics(df, res, v["start"], v["end"]) for name, v in cfg["periods"].items()}
                    if pred is not None:
                        for name, v in cfg["periods"].items():
                            m["periods"][name]["model_accuracy"] = ml.accuracy(pred, v["start"], v["end"])
                per_cost[f"{mult}x"] = m
                if keep_series:
                    series["equity"].setdefault(strategy, {})[f"{mult}x"] = daily(res.equity)
            sym_out["results"][strategy] = per_cost
        out["symbols"][sym] = sym_out
        if keep_series:
            out.setdefault("series", {})[sym] = series
    out["result_sha256"] = hashlib.sha256(canonical({s: v["results"] for s, v in out["symbols"].items()}).encode()).hexdigest()
    return out


def report_markdown(result: dict) -> str:
    cfg = result["config"]
    lines = [f"# Evaluation report: {cfg['name']}", "",
             f"Period {cfg['start_month']} to {cfg['end_month']}, {cfg['interval']} candles. "
             f"Costs per side: fee {cfg['fee_bps']} bps, slippage {cfg['slippage_bps']} bps (1x). "
             "Simulation only; not investment advice.", "",
             f"Config SHA-256 `{result['config_sha256']}`  ", f"Result SHA-256 `{result['result_sha256']}`", ""]
    for sym, s in result["symbols"].items():
        q = s["quality"]
        lines += [f"## {sym}", "",
                  f"{s['candles']} candles, data SHA-256 `{s['data_sha256'][:16]}…`. Quality: sorted={q['sorted']}, "
                  f"duplicates={q['duplicates']}, bad OHLC={q['bad_ohlc']}, missing={q['missing_candles']} "
                  f"(all {q['accepted_missing']} accepted as listed exchange outages).", "",
                  "| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"]
        for strategy, per in s["results"].items():
            for cost, m in per.items():
                lines.append(f"| {strategy} | {cost} | {m['net_return']:+.1%} | {m['sharpe']:.2f} | "
                             f"{m['max_drawdown']:.1%} | {m['directional_accuracy']:.1%} | {m['fills']} | "
                             f"{m['exposure']:.0%} |")
        lines.append("")
        for period, rng in result["config"].get("periods", {}).items():
            lines += [f"### {sym}: {period} ({rng['start']} to {rng['end']})", "",
                      "| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |", "|---|---|---:|---:|---:|---:|"]
            for strategy, per in s["results"].items():
                for cost, m in per.items():
                    p = m["periods"][period]
                    lines.append(f"| {strategy} | {cost} | {p['net_return']:+.1%} | {p['sharpe']:.2f} | "
                                 f"{p['max_drawdown']:.1%} | {p['fills']} |")
            lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("config", type=Path)
    ap.add_argument("--verify", action="store_true", help="rerun and compare with the recorded result hash")
    ap.add_argument("--offline", action="store_true", help="use cached data only")
    ap.add_argument("--out", type=Path, default=None, help="output directory (default results/<name>)")
    ap.add_argument("--data-dir", type=Path, default=data_mod.RAW_DIR, help="cache of monthly candle CSVs")
    args = ap.parse_args(argv)

    try:
        cfg = json.loads(args.config.read_text())
        out_dir = args.out or RESULTS_DIR / str(cfg.get("name", "unnamed"))
        result = evaluate(cfg, offline=args.offline, raw_dir=args.data_dir, keep_series=not args.verify)
    except DataQualityError as exc:
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"data_quality_{exc.symbol}.json"
        path.write_text(json.dumps(exc.report, indent=2))
        print(f"ERROR: {exc}\nData-quality report written to {path}", file=sys.stderr)
        return 2
    except (ConfigError, FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    recorded = out_dir / "results.json"
    if args.verify:
        if not recorded.exists():
            print(f"ERROR: nothing to verify, {recorded} does not exist", file=sys.stderr)
            return 2
        old = json.loads(recorded.read_text())
        if old["result_sha256"] != result["result_sha256"] or old["config_sha256"] != result["config_sha256"]:
            print(f"REPRODUCIBILITY FAILURE: result hash {result['result_sha256']} "
                  f"differs from recorded {old['result_sha256']}", file=sys.stderr)
            return 3
        print(f"Reproduced: result SHA-256 {result['result_sha256']} matches {recorded}")
        return 0

    from . import dashboard
    out_dir.mkdir(parents=True, exist_ok=True)
    series = result.pop("series")
    recorded.write_text(json.dumps(result, indent=2, sort_keys=True))
    (out_dir / "series.json").write_text(json.dumps(series, separators=(",", ":")))
    (out_dir / "report.md").write_text(report_markdown(result))
    (out_dir / "dashboard.html").write_text(dashboard.build(result, series))
    print(f"Wrote {recorded}, series.json, report.md and dashboard.html (result SHA-256 {result['result_sha256']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
