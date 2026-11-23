"""Version 2: machine-learning signals with walk-forward evaluation.

Risk R-06 (leakage, overfitting); requirements FR-6.1, FR-6.2, FR-6.3.

- Features at candle t use candles 0..t only (indicator values, returns,
  volatility, volume, calendar).
- Labels: ``hourly`` asks whether candle t+1 closes above its open;
  ``daily`` (decided at the 23:00 candle) asks whether the close 24 candles
  later is above the next open, i.e. whether holding for the next day gains.
- Walk-forward: test windows are calendar quarters. A model for a quarter is
  trained only on samples whose label is fully known before the quarter
  starts (so the last ``horizon`` candles before it are left out), then
  predicts that quarter. The first quarter tested is the first with at least
  ``min_train_days`` of training samples.
- Prediction p > 0.5 -> long, otherwise flat. Daily models act once a day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import indicators as ind

HORIZON = {"hourly": 1, "daily": 24}
MIN_TRAIN_DAYS = 365
SEED = 594


class LeakageError(RuntimeError):
    """A training sample's label is not known before its test window starts (FR-6.3)."""


def features(df: pd.DataFrame) -> pd.DataFrame:
    c, h, l, v = df["close"], df["high"], df["low"], df["volume"]
    f = {}
    for n in (1, 4, 24, 72, 168, 720):
        f[f"ret_{n}h"] = c / c.shift(n) - 1
    lr = np.log(c).diff()
    f["vol_24h"], f["vol_168h"] = lr.rolling(24).std(), lr.rolling(168).std()
    f["rsi"] = ind.rsi(c) / 100
    m = ind.macd(c)
    f["macd"], f["macd_hist"] = m["macd"] / c, m["hist"] / c
    mid, sd = c.rolling(20).mean(), c.rolling(20).std(ddof=0)
    f["bb_pctb"] = (c - (mid - 2 * sd)) / (4 * sd)
    hh, ll = h.rolling(14).max(), l.rolling(14).min()
    f["stoch_k"] = (c - ll) / (hh - ll)
    for n in (20, 50, 24 * 50, 24 * 200):
        f[f"dist_sma_{n}"] = c / c.rolling(n).mean() - 1
    f["sma20_50"] = c.rolling(20).mean() / c.rolling(50).mean() - 1
    f["volume_ratio"] = np.log(v.rolling(5).mean() / v.rolling(20).mean())
    sa = ((h.rolling(9).max() + l.rolling(9).min()) / 2 + (h.rolling(26).max() + l.rolling(26).min()) / 2) / 2
    f["ichimoku_a"] = c / sa - 1
    f["ichimoku_b"] = c / ((h.rolling(52).max() + l.rolling(52).min()) / 2) - 1
    hour, dow = df.index.hour, df.index.day_of_week
    f["hour_sin"], f["hour_cos"] = np.sin(2 * np.pi * hour / 24), np.cos(2 * np.pi * hour / 24)
    f["dow_sin"], f["dow_cos"] = np.sin(2 * np.pi * dow / 7), np.cos(2 * np.pi * dow / 7)
    out = pd.DataFrame(f, index=df.index)
    votes = ind.votes(df).add_prefix("vote_")
    return pd.concat([out, votes], axis=1).replace([np.inf, -np.inf], np.nan)


def labels(df: pd.DataFrame, kind: str) -> pd.DataFrame:
    """Label and the time at which it becomes known, for every candle."""
    hzn = HORIZON[kind]
    nxt_open = df["open"].shift(-1)
    end_close = df["close"].shift(-hzn)
    y = (end_close > nxt_open).astype(float).where(end_close.notna() & nxt_open.notna())
    known = pd.Series(df.index, index=df.index).shift(-hzn)
    return pd.DataFrame({"y": y, "known_at": known})


def make_model(name: str):
    if name == "logreg":
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    if name == "lgbm":
        from lightgbm import LGBMClassifier
        return LGBMClassifier(n_estimators=200, learning_rate=0.03, num_leaves=15, min_child_samples=50,
                              subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0,
                              random_state=SEED, deterministic=True, force_row_wise=True, n_jobs=1, verbose=-1)
    raise ValueError(f"unknown model {name!r}")


def quarter_starts(index: pd.DatetimeIndex) -> list[pd.Timestamp]:
    t0 = index[0].tz_convert("UTC")
    first = pd.Timestamp(year=t0.year, month=3 * ((t0.month - 1) // 3) + 1, day=1, tz="UTC")
    last = index[-1]
    out, q = [], first
    while q <= last:
        out.append(q)
        q = (q + pd.offsets.QuarterBegin(startingMonth=1)).normalize()
    return out


def check_fold(train_known: pd.Series, test_start: pd.Timestamp, train_times: pd.Index) -> None:
    """FR-6.1 / FR-6.3: every training label must be known before the test window starts."""
    if len(train_known) and (train_known >= test_start).any():
        raise LeakageError(f"training label known at {train_known.max()} is not before test start {test_start}")
    if len(train_times) and train_times.max() >= test_start:
        raise LeakageError(f"training sample at {train_times.max()} is not before test start {test_start}")


def walk_forward(df: pd.DataFrame, model: str, kind: str, min_train_days: int | None = None) -> pd.DataFrame:
    """Out-of-sample probability for each decision candle, from models trained only on the past."""
    min_train_days = MIN_TRAIN_DAYS if min_train_days is None else min_train_days
    X = features(df)
    lab = labels(df, kind)
    decide = df.index.hour == 23 if kind == "daily" else np.ones(len(df), bool)
    usable = X.notna().all(axis=1).to_numpy() & decide
    rows = []
    bounds = quarter_starts(df.index)
    for qs, qe in zip(bounds, bounds[1:] + [df.index[-1] + pd.Timedelta("1h")]):
        train = usable & lab["y"].notna().to_numpy() & (lab["known_at"] < qs).to_numpy()
        test = usable & (df.index >= qs) & (df.index < qe)
        if not test.any():
            continue
        tr_idx = df.index[train]
        if len(tr_idx) == 0 or (tr_idx[-1] - tr_idx[0]) < pd.Timedelta(days=min_train_days):
            continue
        y_tr = lab["y"][train].astype(int)
        if y_tr.nunique() < 2:
            continue
        check_fold(lab["known_at"][train], qs, tr_idx)
        m = make_model(model)
        m.fit(X[train].to_numpy(), y_tr.to_numpy())
        p = m.predict_proba(X[test].to_numpy())[:, 1]
        rows.append(pd.DataFrame({"p": p, "y": lab["y"][test].to_numpy(), "fold": qs}, index=df.index[test]))
    if not rows:
        return pd.DataFrame({"p": [], "y": [], "fold": []}, index=pd.DatetimeIndex([], tz="UTC"))
    return pd.concat(rows)


def target(df: pd.DataFrame, model: str, kind: str, min_train_days: int | None = None) -> pd.Series:
    """Target position from walk-forward predictions; predictions are kept in ``.attrs``."""
    pred = walk_forward(df, model, kind, min_train_days)
    pos = pd.Series(np.nan, index=df.index)
    pos[pred.index] = (pred["p"] > 0.5).astype(float)
    if kind == "daily":
        pos = pos.where(df.index.hour == 23)
    else:
        pos = pos.fillna(0.0)                # hourly: no prediction -> flat
    pos = pos.ffill().fillna(0.0)
    pos.attrs["predictions"] = pred
    return pos


def _utc(x):
    ts = pd.Timestamp(x)
    return ts.tz_localize("UTC") if ts.tzinfo is None else ts.tz_convert("UTC")


def accuracy(pred: pd.DataFrame, start=None, end=None) -> dict:
    """Share of known labels predicted correctly (p > 0.5 means 'up'), optionally within a window."""
    p = pred.dropna(subset=["y"])
    if start is not None:
        p = p[p.index >= _utc(start)]
    if end is not None:
        p = p[p.index <= _utc(end)]
    n = len(p)
    return {"predictions": n,
            "accuracy": float(((p["p"] > 0.5) == (p["y"] == 1)).mean()) if n else float("nan"),
            "share_up": float((p["y"] == 1).mean()) if n else float("nan")}
