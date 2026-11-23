"""Additional strategies and period metrics (issue #18)."""
import numpy as np
import pandas as pd
import pytest

from signal_eval import backtest as bt
from signal_eval import indicators as ind
from test_indicators import candles


def closes(values, start="2024-01-01"):
    c = np.array(values, float)
    idx = pd.date_range(start, periods=len(c), freq="1h", tz="UTC")
    return pd.DataFrame({"open": c, "high": c + 0.5, "low": c - 0.5, "close": c, "volume": 1.0}, index=idx)


def test_registry_has_v1_and_new_strategies():
    assert set(bt.V1_STRATEGIES) <= set(bt.STRATEGIES)
    assert len(bt.RULE_STRATEGIES) == 23 and len(bt.ML_STRATEGIES) == 4 and len(bt.STRATEGIES) == 27
    assert all(f"indicator_{n}" in bt.STRATEGIES for n in bt.INDICATORS)


def test_hold_signal():
    sig = pd.Series([np.nan, 0, 1, 0, 0, -1, 0, 1])
    assert bt.hold_signal(sig).tolist() == [0, 0, 1, 1, 1, 0, 0, 1]


def test_indicator_strategy_trades_that_vote():
    df = candles(400)
    v = ind.votes(df)
    for name in bt.INDICATORS:
        pd.testing.assert_series_equal(bt.target_position(df, f"indicator_{name}"), bt.hold_signal(v[name]),
                                       check_names=False)


def test_sma_cross_hand_example():
    df = closes([1, 2, 3, 2, 1, 1, 1])
    # fast = 2-candle mean, slow = 3-candle mean
    assert bt._sma_cross(2, 3)(df, 0).tolist() == [0, 0, 1, 1, 0, 0, 0]


def test_above_sma_hand_example():
    df = closes([3, 3, 3, 4, 2, 5])
    assert bt._above_sma(3)(df, 0).tolist() == [0, 0, 0, 1, 0, 1]


def test_donchian_hand_example():
    # entry: close above the highest high of the previous 3 candles; exit: below the lowest low of the previous 2
    df = closes([10, 10, 10, 12, 13, 12.8, 11, 10, 10.2, 13.5])
    pos = bt._donchian(3, 2)(df, 0)
    # t=3: 12 > max(10.5,10.5,10.5) -> long; t=6: 11 < min(12.5,12.3)=12.3 -> flat;
    # t=9: 13.5 > max(11.5,10.5,10.7)=11.5 -> long
    assert pos.tolist() == [0, 0, 0, 1, 1, 1, 0, 0, 0, 1]


def test_momentum_hand_example():
    df = closes([5, 6, 4, 7, 3])
    assert bt._tsmom(2)(df, 0).tolist() == [0, 0, 0, 1, 0]


def test_once_a_day_only_changes_after_2300():
    idx = pd.date_range("2024-01-01 20:00", periods=8, freq="1h", tz="UTC")
    pos = pd.Series([1.0, 0, 1, 0, 1, 1, 0, 0], index=idx)
    # decisions only at 23:00 (index 3 -> 0.0); before that flat
    assert bt.once_a_day(pos).tolist() == [0, 0, 0, 0, 0, 0, 0, 0]
    pos.iloc[3] = 1.0
    assert bt.once_a_day(pos).tolist() == [0, 0, 0, 1, 1, 1, 1, 1]


def test_daily_strategies_fill_only_at_midnight():
    df = candles(24 * 260, seed=11)
    for name in bt.STRATEGIES:
        if name.endswith("_daily"):
            res = bt.run(df, bt.target_position(df, name), 10, 5)
            assert (res.ledger["fill_time"].dt.hour == 0).all(), name
            assert (res.ledger["signal_time"].dt.hour == 23).all(), name


def test_every_strategy_is_prefix_invariant_on_long_series():
    df = candles(24 * 230, seed=5)
    cut = 24 * 170
    for name in bt.STRATEGIES:
        full = bt.target_position(df, name)
        part = bt.target_position(df.iloc[:cut], name)
        pd.testing.assert_series_equal(part, full.iloc[:cut], check_freq=False, obj=name)


def cycling(days=600, period_days=240, seed=2):
    """Hourly prices following a slow up-and-down cycle plus noise, so long trend rules must switch."""
    n = 24 * days
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    close = 100 * np.exp(0.6 * np.sin(2 * np.pi * t / (24 * period_days)) + np.cumsum(rng.normal(0, 0.002, n)))
    open_ = np.r_[close[0], close[:-1]]
    idx = pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC")
    return pd.DataFrame({"open": open_, "high": np.maximum(open_, close) * 1.001,
                         "low": np.minimum(open_, close) * 0.999, "close": close, "volume": 1.0}, index=idx)


def test_long_window_strategies_actually_trade_on_long_data():
    df = cycling()
    for name in ["sma_cross_50d_200d_daily", "above_sma_200d_daily", "donchian_55d_20d_daily", "momentum_180d_daily"]:
        assert len(bt.run(df, bt.target_position(df, name), 10, 5).ledger) > 0, name


# ---------- period metrics ----------

@pytest.fixture(scope="module")
def run_result():
    df = candles(24 * 120, seed=9)
    return df, bt.run(df, bt.target_position(df, "dashboard_composite"), 10, 5)


def test_full_window_equals_whole_run(run_result):
    df, res = run_result
    assert bt.metrics(df, res, df.index[0], df.index[-1]) == bt.metrics(df, res)


def test_windows_compound_to_full_return(run_result):
    df, res = run_result
    cut = df.index[24 * 60]
    a = bt.metrics(df, res, df.index[0], cut - pd.Timedelta("1h"))
    b = bt.metrics(df, res, cut, df.index[-1])
    full = bt.metrics(df, res)
    assert (1 + a["net_return"]) * (1 + b["net_return"]) == pytest.approx(1 + full["net_return"], rel=1e-12)
    assert a["fills"] + b["fills"] == full["fills"]


def test_window_rescales_and_keeps_open_position(run_result):
    df, res = run_result
    cut = 24 * 60
    m = bt.metrics(df, res, df.index[cut], df.index[-1])
    assert m["net_return"] == pytest.approx(res.equity.iloc[-1] / res.equity.iloc[cut - 1] - 1)
    assert m["exposure"] == pytest.approx(res.position.iloc[cut:].mean())


def test_empty_window_rejected(run_result):
    df, res = run_result
    with pytest.raises(ValueError, match="no candles"):
        bt.metrics(df, res, "2030-01-01", "2030-02-01")


# ---------- periods in run configurations ----------

def test_run_config_periods(tmp_path):
    from signal_eval import run
    from test_run import SYM, config, write_cache
    write_cache(tmp_path)
    periods = {"jan": {"start": "2024-01-01", "end": "2024-01-31 23:00"}, "feb": {"start": "2024-02-01", "end": "2024-02-29 23:00"}}
    out = run.evaluate(config(periods=periods), offline=True, raw_dir=tmp_path)
    for strategy, per in out["symbols"][SYM]["results"].items():
        m = per["1x"]
        jan, feb = m["periods"]["jan"], m["periods"]["feb"]
        assert (1 + jan["net_return"]) * (1 + feb["net_return"]) == pytest.approx(1 + m["net_return"], rel=1e-12), strategy
        assert jan["fills"] + feb["fills"] == m["fills"], strategy
    assert "jan" in run.report_markdown(out)


@pytest.mark.parametrize("periods, message", [
    ({"a": {"start": "2024-01-01"}}, "map a name"),
    ({"a": "2024"}, "map a name"),
    ({"a": {"start": "2024-02-01", "end": "2024-01-01"}}, "starts after"),
    ({"a": {"start": "not a date", "end": "2024-01-01"}}, "invalid date"),
])
def test_invalid_periods_rejected(periods, message):
    from signal_eval import run
    from test_run import config
    with pytest.raises(run.ConfigError, match=message):
        run.validate_config(config(periods=periods))
