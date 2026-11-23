"""Long-only backtester with next-candle execution and per-fill costs.

Execution model (requirements FR-2.1, FR-2.3, FR-4.1):
- A strategy produces a target position (1 = long, 0 = flat) at the close of
  candle t, using only candles 0..t.
- A change in target is filled at the open of candle t+1. A target set on the
  last candle is never filled.
- Every fill pays slippage (price moved against the trade by ``slippage_bps``)
  and a fee of ``fee_bps`` on the traded value.
- Equity starts at 1.0 in cash and is marked to market at each close. An open
  position at the end is valued at the last close without an exit cost.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from . import indicators as ind

HOURS_PER_YEAR = 24 * 365
DAY = 24                       # candles per day for 1-hour data

# Original Version 1 strategies; their results must stay unchanged.
V1_STRATEGIES = ("dashboard_composite", "dashboard_composite_uncorrected", "moving_average_crossover", "buy_and_hold")
INDICATORS = ("rsi", "ma_cross", "macd", "bollinger", "volume", "stochastic", "fibonacci", "ichimoku", "obv")


def hold_signal(sig: pd.Series) -> pd.Series:
    """+1 -> long, -1 -> flat, 0 -> keep the current position; flat before the first signal."""
    pos = sig.replace({ind.NEUTRAL: np.nan}).map({ind.BUY: 1.0, ind.SELL: 0.0})
    return pos.ffill().fillna(0.0)


def once_a_day(pos: pd.Series) -> pd.Series:
    """Only act on the target set at the last candle of each UTC day (23:00); hold it until the next one."""
    return pos.where(pos.index.hour == 23).ffill().fillna(0.0)


def _composite(df, fw, defect=False):
    return hold_signal(ind.composite(ind.votes(df, fib_window=fw, macd_baseline_defect=defect)))


def _indicator(name):
    return lambda df, fw: hold_signal(ind.votes(df, fib_window=fw)[name])


def _sma_cross(fast, slow):
    def f(df, fw):
        a, b = df["close"].rolling(fast).mean(), df["close"].rolling(slow).mean()
        return (a > b).astype(float).where(b.notna(), 0.0)
    return f


def _above_sma(n):
    def f(df, fw):
        m = df["close"].rolling(n).mean()
        return (df["close"] > m).astype(float).where(m.notna(), 0.0)
    return f


def _donchian(entry, exit_):
    def f(df, fw):
        hi = df["high"].shift(1).rolling(entry).max()       # previous candles only
        lo = df["low"].shift(1).rolling(exit_).min()
        sig = pd.Series(ind.NEUTRAL, index=df.index)
        sig[df["close"] < lo] = ind.SELL
        sig[df["close"] > hi] = ind.BUY
        return hold_signal(sig.where(hi.notna() & lo.notna(), ind.NEUTRAL))
    return f


def _tsmom(n):
    def f(df, fw):
        past = df["close"].shift(n)
        return (df["close"] > past).astype(float).where(past.notna(), 0.0)
    return f


def _daily(fn):
    return lambda df, fw: once_a_day(fn(df, fw))


# name -> function(df, fib_window) returning the target position at each close.
REGISTRY = {
    "dashboard_composite": lambda df, fw: _composite(df, fw),
    "dashboard_composite_uncorrected": lambda df, fw: _composite(df, fw, defect=True),
    "moving_average_crossover": lambda df, fw: _sma_cross(20, 50)(df, fw),
    "buy_and_hold": lambda df, fw: pd.Series(1.0, index=df.index),
    **{f"indicator_{n}": _indicator(n) for n in INDICATORS},
    "sma_cross_20d_50d_daily": _daily(_sma_cross(20 * DAY, 50 * DAY)),
    "sma_cross_50d_200d_daily": _daily(_sma_cross(50 * DAY, 200 * DAY)),
    "above_sma_50d_daily": _daily(_above_sma(50 * DAY)),
    "above_sma_100d_daily": _daily(_above_sma(100 * DAY)),
    "above_sma_200d_daily": _daily(_above_sma(200 * DAY)),
    "donchian_20d_10d_daily": _daily(_donchian(20 * DAY, 10 * DAY)),
    "donchian_55d_20d_daily": _daily(_donchian(55 * DAY, 20 * DAY)),
    "momentum_30d_daily": _daily(_tsmom(30 * DAY)),
    "momentum_90d_daily": _daily(_tsmom(90 * DAY)),
    "momentum_180d_daily": _daily(_tsmom(180 * DAY)),
}


def _ml(model, kind):
    def f(df, fw):
        from . import ml          # scikit-learn and LightGBM are only needed for these strategies
        return ml.target(df, model, kind)
    return f


# Version 2: machine-learning signals with walk-forward training (signal_eval/ml.py).
ML_STRATEGIES = ("ml_logreg_daily", "ml_lgbm_daily", "ml_logreg_hourly", "ml_lgbm_hourly")
REGISTRY.update({name: _ml(name.split("_")[1], name.split("_")[2]) for name in ML_STRATEGIES})
RULE_STRATEGIES = tuple(k for k in REGISTRY if k not in ML_STRATEGIES)
STRATEGIES = tuple(REGISTRY)


def target_position(df: pd.DataFrame, strategy: str, fib_window: int = ind.DEFAULT_FIB_WINDOW) -> pd.Series:
    """Target position decided at each candle's close, from candles 0..t only."""
    if strategy not in REGISTRY:
        raise ValueError(f"unknown strategy {strategy!r}; expected one of {STRATEGIES}")
    return REGISTRY[strategy](df, fib_window)


@dataclass
class Result:
    equity: pd.Series          # marked to market at each close
    position: pd.Series        # position held during each candle
    target: pd.Series          # target decided at each close
    ledger: pd.DataFrame       # one row per fill


def run(df: pd.DataFrame, target: pd.Series, fee_bps: float, slippage_bps: float) -> Result:
    if fee_bps < 0 or slippage_bps < 0:
        raise ValueError("fee_bps and slippage_bps must be non-negative")
    fee, slip = fee_bps / 1e4, slippage_bps / 1e4
    opens, closes = df["open"].to_numpy(float), df["close"].to_numpy(float)
    tgt = target.reindex(df.index).fillna(0.0).to_numpy(float)
    times = df.index

    cash, units, held = 1.0, 0.0, 0.0
    equity = np.empty(len(df))
    position = np.zeros(len(df))
    fills = []
    for t in range(len(df)):
        if t > 0 and tgt[t - 1] != held:                # decided at close t-1, filled at open t
            if tgt[t - 1] == 1.0:
                price = opens[t] * (1 + slip)
                cost = cash * fee
                units, cash = (cash - cost) / price, 0.0
                side = "BUY"
            else:
                price = opens[t] * (1 - slip)
                gross = units * price
                cost = gross * fee
                cash, units = gross - cost, 0.0
                side = "SELL"
            held = tgt[t - 1]
            fills.append({"signal_time": times[t - 1], "fill_time": times[t], "side": side,
                          "price": price, "fee": cost, "units": units, "cash": cash})
        position[t] = held
        equity[t] = cash + units * closes[t]

    ledger = pd.DataFrame(fills, columns=["signal_time", "fill_time", "side", "price", "fee", "units", "cash"])
    if ledger.empty:                                   # keep column types usable when nothing traded
        ledger = ledger.astype({"signal_time": times.dtype, "fill_time": times.dtype, "price": float,
                                "fee": float, "units": float, "cash": float})
    check_fills(ledger)
    return Result(pd.Series(equity, index=times), pd.Series(position, index=times), target, ledger)


def check_fills(ledger: pd.DataFrame) -> None:
    """FR-2.3: every fill must happen strictly after the candle that produced its signal."""
    bad = ledger[ledger["fill_time"] <= ledger["signal_time"]]
    if len(bad):
        row = bad.iloc[0]
        raise ValueError(f"look-ahead: fill at {row.fill_time} is not after its signal at {row.signal_time}")


def metrics(df: pd.DataFrame, res: Result, start=None, end=None) -> dict:
    """Metrics over the whole run, or over candles start..end (inclusive).

    For a window, equity is rescaled to 1.0 at the close before the window, the
    position held going in is kept, and only fills inside the window count.
    """
    t = df.index

    def utc(x):
        ts = pd.Timestamp(x)
        return ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")
    mask = np.ones(len(df), bool) if start is None and end is None else (t >= utc(start)) & (t <= utc(end))
    rows = np.flatnonzero(mask)
    if not len(rows):
        raise ValueError(f"no candles between {start} and {end}")
    i0 = rows[0]
    base = float(res.equity.iloc[i0 - 1]) if i0 > 0 else 1.0
    eq = res.equity.iloc[rows] / base
    rets = (eq.pct_change() if i0 == 0 else res.equity.iloc[np.r_[i0 - 1, rows]].pct_change()).dropna()
    sd = rets.std(ddof=1)
    sharpe = float(rets.mean() / sd * np.sqrt(HOURS_PER_YEAR)) if sd > 0 else float("nan")
    drawdown = float((eq / np.maximum(eq.cummax(), 1.0 if i0 > 0 else 0.0) - 1).min())
    # Directional accuracy: does the target at close t match the direction of
    # candle t+1 (the candle the position is held through)?
    up_next = (df["close"] > df["open"]).shift(-1)
    called_rows = rows[rows < len(df) - 1]
    called = res.target.iloc[called_rows]
    accuracy = float(((called == 1.0).to_numpy() == up_next.iloc[called_rows].astype(bool).to_numpy()).mean())
    led = res.ledger[(res.ledger["fill_time"] >= t[i0]) & (res.ledger["fill_time"] <= t[rows[-1]])]
    return {
        "net_return": float(eq.iloc[-1] - 1.0),
        "sharpe": sharpe,
        "max_drawdown": drawdown,
        "directional_accuracy": accuracy,
        "fills": int(len(led)),
        "exposure": float(res.position.iloc[rows].mean()),
        "fees_paid": float(led["fee"].sum() / base) if len(led) else 0.0,
    }
