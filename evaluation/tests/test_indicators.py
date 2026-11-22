"""Indicator engine tests (risk R-01; requirements FR-1.1, FR-1.2, FR-1.3, FR-2.2)."""
import numpy as np
import pandas as pd
import pytest

import dashboard_oracle as oracle
from signal_eval import indicators as ind

NAME = {1.0: "BUY", -1.0: "SELL", 0.0: "NEUTRAL"}


def candles(n=260, seed=7):
    """Synthetic hourly random walk with volume spikes, so every vote state occurs."""
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.012, n)))
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) * (1 + rng.uniform(0, 0.006, n))
    low = np.minimum(open_, close) * (1 - rng.uniform(0, 0.006, n))
    volume = rng.uniform(50, 150, n)
    volume[rng.choice(n, n // 8, replace=False)] *= 6
    idx = pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC")
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=idx)


def rows(df):
    return df.reset_index(drop=True).to_dict("records")


# ---------- EMA and MACD (FR-1.1) ----------

def test_ema_hand_calculated():
    s = pd.Series([1.0, 2, 3, 4, 5])
    # seed = mean(1,2,3) = 2; k = 0.5; then 3, 4
    assert ind.ema(s, 3).tolist()[2:] == [2.0, 3.0, 4.0]
    assert ind.ema(s, 3).iloc[:2].isna().all()


def test_ema_skips_leading_nans():
    s = pd.Series([np.nan, np.nan, 1.0, 2, 3, 4])
    out = ind.ema(s, 3)
    assert out.iloc[:4].isna().all() and out.iloc[4] == 2.0 and out.iloc[5] == 3.0


def test_macd_matches_dashboard_port_within_1e6():
    df = candles(120)
    m = ind.macd(df["close"])
    data = rows(df)
    for t in range(ind.MACD_WARMUP, len(df)):
        ref = oracle.macd(data[:t + 1])
        assert m["macd"].iloc[t] == pytest.approx(ref["macd"], abs=1e-6)
        assert m["signal"].iloc[t] == pytest.approx(ref["signal"], abs=1e-6)


def test_macd_signal_line_is_no_longer_zero():
    m = ind.macd(candles(120)["close"])
    assert (m["signal"].dropna().abs() > 0).all()


def test_baseline_defect_reproduces_zero_signal_line():
    m = ind.macd(candles(120)["close"], baseline_defect=True)
    assert (m["signal"].dropna() == 0).all()
    assert m["hist"].equals(m["macd"])


# ---------- Warm-up (FR-1.2) ----------

def test_macd_not_emitted_during_warmup():
    m = ind.macd(candles(60)["close"])
    assert ind.MACD_WARMUP == 33
    assert m["signal"].iloc[:33].isna().all()
    assert np.isfinite(m["signal"].iloc[33])


def test_no_votes_before_50_candles():
    v = ind.votes(candles(80))
    assert v.iloc[:49].isna().all().all()
    assert v.iloc[49].notna().any()


# ---------- Every vote matches the dashboard, candle by candle ----------

@pytest.mark.parametrize("seed", [1, 7, 42])
def test_votes_match_dashboard_port_on_every_candle(seed):
    df = candles(260, seed)
    v = ind.votes(df)
    comp = ind.composite(v)
    data = rows(df)
    seen = set()
    for t in range(49, len(df)):
        ref = oracle.votes(data[:t + 1], fib_data=data[max(0, t + 1 - ind.DEFAULT_FIB_WINDOW):t + 1])
        got = {k: NAME[x] for k, x in v.iloc[t].items() if not np.isnan(x)}
        assert got == ref, f"candle {t}"
        assert NAME[comp.iloc[t]] == oracle.overall(ref), f"candle {t}"
        seen.update((k, x) for k, x in ref.items())
    # the synthetic data exercises BUY and SELL for most indicators
    for name in ["rsi", "ma_cross", "macd", "volume", "stochastic", "ichimoku", "obv"]:
        assert (name, "BUY") in seen and (name, "SELL") in seen, name


def test_fibonacci_window_parameter():
    df = candles(200)
    v = ind.votes(df, fib_window=60)
    data = rows(df)
    for t in range(49, len(df)):
        ref = oracle.votes(data[:t + 1], fib_data=data[max(0, t + 1 - 60):t + 1])
        assert NAME[v["fibonacci"].iloc[t]] == ref["fibonacci"], f"candle {t}"


def test_baseline_defect_votes_match_dashboard_port():
    df = candles(150)
    v = ind.votes(df, macd_baseline_defect=True)
    data = rows(df)
    for t in range(49, len(df)):
        ref = oracle.votes(data[:t + 1], baseline_defect=True)
        assert NAME[v["macd"].iloc[t]] == ref["macd"], f"candle {t}"


def test_rsi_all_gains_is_100():
    s = pd.Series(np.arange(1.0, 30.0))
    assert ind.rsi(s).iloc[-1] == 100.0


def test_composite_rule():
    f = pd.DataFrame({"a": [1.0, 1, 1, -1], "b": [1.0, 1, -1, -1], "c": [0.0, -1, 0, -1], "d": [np.nan] * 4})
    # BUY needs buys > sells + 1
    assert ind.composite(f).tolist() == [1.0, 0.0, 0.0, -1.0]


# ---------- No look-ahead (FR-2.2) ----------

def test_votes_are_prefix_invariant():
    df = candles(260)
    full = ind.votes(df)
    for cut in [60, 120, 200]:
        part = ind.votes(df.iloc[:cut])
        pd.testing.assert_frame_equal(part, full.iloc[:cut])


def test_future_candle_change_does_not_change_past_votes():
    df = candles(200)
    changed = df.copy()
    changed.iloc[150:, :4] *= 1.5
    pd.testing.assert_frame_equal(ind.votes(df).iloc[:150], ind.votes(changed).iloc[:150])


# ---------- FR-1.3 ----------

def test_check_indicators_rejects_missing_value_after_warmup():
    m = ind.macd(candles(80)["close"])
    ind.check_indicators(m)
    m.iloc[40, m.columns.get_loc("signal")] = np.nan
    with pytest.raises(ValueError, match="after warm-up"):
        ind.check_indicators(m)
