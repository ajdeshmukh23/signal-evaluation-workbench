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
STRATEGIES = ("dashboard_composite", "dashboard_composite_uncorrected", "moving_average_crossover", "buy_and_hold")


def target_position(df: pd.DataFrame, strategy: str, fib_window: int = ind.DEFAULT_FIB_WINDOW) -> pd.Series:
    """Target position decided at each candle's close, from candles 0..t only."""
    if strategy in ("dashboard_composite", "dashboard_composite_uncorrected"):
        defect = strategy == "dashboard_composite_uncorrected"
        sig = ind.composite(ind.votes(df, fib_window=fib_window, macd_baseline_defect=defect))
        # BUY -> long, SELL -> flat, NEUTRAL -> keep the current position.
        pos = sig.replace({ind.NEUTRAL: np.nan}).map({ind.BUY: 1.0, ind.SELL: 0.0})
        return pos.ffill().fillna(0.0)
    if strategy == "moving_average_crossover":
        ma20, ma50 = df["close"].rolling(20).mean(), df["close"].rolling(50).mean()
        return (ma20 > ma50).astype(float).where(ma50.notna(), 0.0)
    if strategy == "buy_and_hold":
        return pd.Series(1.0, index=df.index)
    raise ValueError(f"unknown strategy {strategy!r}; expected one of {STRATEGIES}")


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
    check_fills(ledger)
    return Result(pd.Series(equity, index=times), pd.Series(position, index=times), target, ledger)


def check_fills(ledger: pd.DataFrame) -> None:
    """FR-2.3: every fill must happen strictly after the candle that produced its signal."""
    bad = ledger[ledger["fill_time"] <= ledger["signal_time"]]
    if len(bad):
        row = bad.iloc[0]
        raise ValueError(f"look-ahead: fill at {row.fill_time} is not after its signal at {row.signal_time}")


def metrics(df: pd.DataFrame, res: Result) -> dict:
    eq = res.equity
    rets = eq.pct_change().dropna()
    sd = rets.std(ddof=1)
    sharpe = float(rets.mean() / sd * np.sqrt(HOURS_PER_YEAR)) if sd > 0 else float("nan")
    drawdown = float((eq / eq.cummax() - 1).min())
    # Directional accuracy: does the target at close t match the direction of
    # candle t+1 (the candle the position is held through)?
    up_next = (df["close"] > df["open"]).shift(-1)
    called = res.target.iloc[:-1]
    accuracy = float(((called == 1.0) == up_next.iloc[:-1].astype(bool)).mean())
    return {
        "net_return": float(eq.iloc[-1] - 1.0),
        "sharpe": sharpe,
        "max_drawdown": drawdown,
        "directional_accuracy": accuracy,
        "fills": int(len(res.ledger)),
        "exposure": float(res.position.mean()),
        "fees_paid": float(res.ledger["fee"].sum()) if len(res.ledger) else 0.0,
    }
