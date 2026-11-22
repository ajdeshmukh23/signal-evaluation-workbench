"""Technical indicators and BUY/SELL votes ported from the GRAD 695 dashboard.

Source: baseline/crypto-dashboard/frontend/src/components/TradingIndicators.tsx.
The dashboard evaluates each indicator once, on the candles currently loaded.
Here every indicator is computed for every candle t using only candles 0..t,
so a backtest sees exactly what the dashboard would have shown at that time.

Votes are +1 (BUY), -1 (SELL), 0 (NEUTRAL) and NaN where the dashboard would
not show the indicator (not enough data).

One deliberate change from the baseline: the MACD signal line. The dashboard
computes it as ``calculateEMA([macd], 9) || 0``, an EMA over a single value,
which returns null, so the signal line is always 0. Here the signal line is the
EMA(9) of the MACD series. ``macd(..., baseline_defect=True)`` reproduces the
old behaviour so its effect can be measured.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BUY, SELL, NEUTRAL = 1.0, -1.0, 0.0

# The dashboard's default 1D view loads 288 candles (App.tsx). Fibonacci levels
# use the high/low of all loaded candles, so the port uses this lookback.
DEFAULT_FIB_WINDOW = 288
# MACD(12, 26) first exists at candle index 25; its EMA(9) signal line needs
# 9 MACD values, so the first signal value is at index 33 (33 warm-up candles).
MACD_WARMUP = (26 - 1) + (9 - 1)


def ema(values: pd.Series, period: int) -> pd.Series:
    """EMA seeded with the SMA of the first ``period`` values, as in the dashboard.

    Leading NaNs are skipped, so the EMA of a series that starts later (such as
    MACD) is seeded from its own first ``period`` values.
    """
    out = pd.Series(np.nan, index=values.index, dtype=float)
    arr = values.to_numpy(dtype=float)
    valid = np.flatnonzero(~np.isnan(arr))
    if len(valid) < period:
        return out
    start = valid[0]
    k = 2.0 / (period + 1)
    prev = arr[start:start + period].mean()
    res = np.full(len(arr), np.nan)
    res[start + period - 1] = prev
    for i in range(start + period, len(arr)):
        prev = (arr[i] - prev) * k + prev
        res[i] = prev
    out[:] = res
    return out


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Simple-average RSI over the last ``period`` changes (dashboard definition)."""
    change = close.diff()
    gain = change.clip(lower=0).rolling(period).mean()
    loss = (-change.clip(upper=0)).rolling(period).mean()
    out = 100 - 100 / (1 + gain / loss)
    return out.where(loss != 0, 100.0).where(gain.notna())


def macd(close: pd.Series, baseline_defect: bool = False) -> pd.DataFrame:
    """MACD line, signal line and histogram.

    With ``baseline_defect=True`` the signal line is 0, reproducing the dashboard.
    """
    line = ema(close, 12) - ema(close, 26)
    if baseline_defect:
        signal = pd.Series(0.0, index=close.index).where(line.notna())
    else:
        signal = ema(line, 9)
    return pd.DataFrame({"macd": line, "signal": signal, "hist": line - signal})


def _vote(buy: pd.Series, sell: pd.Series, available: pd.Series) -> pd.Series:
    """BUY is checked first, as in the dashboard's ``cond ? 'BUY' : cond ? 'SELL' : ...``."""
    v = pd.Series(NEUTRAL, index=buy.index)
    v[sell.fillna(False).astype(bool)] = SELL
    v[buy.fillna(False).astype(bool)] = BUY
    return v.where(available)


def votes(df: pd.DataFrame, fib_window: int = DEFAULT_FIB_WINDOW,
          macd_baseline_defect: bool = False) -> pd.DataFrame:
    """Per-candle votes for each dashboard indicator (columns), NaN where unavailable."""
    c, h, l, v = df["close"], df["high"], df["low"], df["volume"]
    n = pd.Series(np.arange(1, len(df) + 1), index=df.index)   # candles loaded at t
    out = {}

    r = rsi(c, 14)
    out["rsi"] = _vote(r < 30, r > 70, r.notna())

    ma20, ma50 = c.rolling(20).mean(), c.rolling(50).mean()
    out["ma_cross"] = _vote((ma20 > ma50) & (c > ma20), (ma20 < ma50) & (c < ma20), ma50.notna())

    m = macd(c, baseline_defect=macd_baseline_defect)
    ok = m["hist"].notna()
    out["macd"] = _vote((m["hist"] > 0) & (m["macd"] > m["signal"]),
                        (m["hist"] < 0) & (m["macd"] < m["signal"]), ok)

    mid = c.rolling(20).mean()
    sd = c.rolling(20).std(ddof=0)                      # dashboard divides by period
    out["bollinger"] = _vote(c < mid - 2 * sd, c > mid + 2 * sd, mid.notna())

    ratio = v.rolling(5).mean() / v.rolling(20).mean()
    pc5 = (c / c.shift(4) - 1) * 100                    # data[len-5] is 4 candles back
    out["volume"] = _vote((ratio > 1.5) & (pc5 > 1), (ratio > 1.5) & (pc5 < -1), n >= 20)

    hh, ll = h.rolling(14).max(), l.rolling(14).min()
    k = (c - ll) / (hh - ll) * 100
    out["stochastic"] = _vote(k < 20, k > 80, (n >= 17) & (hh != ll))

    out["atr"] = pd.Series(NEUTRAL, index=df.index).where(n >= 15)   # always NEUTRAL

    fh = h.rolling(fib_window, min_periods=1).max()
    fl = l.rolling(fib_window, min_periods=1).min()
    diff = fh - fl
    out["fibonacci"] = _vote(c <= fh - 0.236 * diff, c >= fh - 0.618 * diff, n >= 20)

    def midpoint(w):
        return (h.rolling(w).max() + l.rolling(w).min()) / 2
    sa = (midpoint(9) + midpoint(26)) / 2
    sb = midpoint(52)
    out["ichimoku"] = _vote((c > sa) & (c > sb), (c < sa) & (c < sb), n >= 52)

    step = np.sign(c.diff()).fillna(0)
    obv = (step * v).cumsum()                           # OBV level; offsets cancel below
    recent, old = obv.rolling(10).mean(), obv.shift(10).rolling(10).mean()
    pc10 = c / c.shift(9) - 1
    out["obv"] = _vote((recent > old) & (pc10 > 0), (recent < old) & (pc10 < 0), n >= 21)

    res = pd.DataFrame(out)
    # The dashboard shows no indicators at all until 50 candles are loaded.
    return res.where(n >= 50)


def composite(vote_frame: pd.DataFrame) -> pd.Series:
    """Dashboard overall sentiment: BUY if BUY votes exceed SELL votes by 2+, and vice versa."""
    buys = (vote_frame == BUY).sum(axis=1)
    sells = (vote_frame == SELL).sum(axis=1)
    out = pd.Series(NEUTRAL, index=vote_frame.index)
    out[buys > sells + 1] = BUY
    out[sells > buys + 1] = SELL
    return out.where(vote_frame.notna().any(axis=1))


def check_indicators(m: pd.DataFrame) -> None:
    """FR-1.3: stop when an indicator is missing or non-finite after its warm-up period."""
    after = m.iloc[MACD_WARMUP:]
    bad = after[~np.isfinite(after[["macd", "signal"]]).all(axis=1)]
    if len(bad):
        raise ValueError(f"MACD missing or non-finite after warm-up at {bad.index[0]}")
