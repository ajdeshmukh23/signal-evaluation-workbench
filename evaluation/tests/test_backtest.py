"""Backtester tests (risks R-02, R-04; requirements FR-2.1, FR-2.3, FR-4.1)."""
import numpy as np
import pandas as pd
import pytest

from signal_eval import backtest as bt
from test_indicators import candles


def frame(opens, closes, start="2024-01-01"):
    idx = pd.date_range(start, periods=len(opens), freq="1h", tz="UTC")
    o, c = np.array(opens, float), np.array(closes, float)
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + 1, "low": np.minimum(o, c) - 1,
                         "close": c, "volume": 100.0}, index=idx)


DF = frame([100, 110, 120, 130, 140], [105, 115, 125, 135, 145])
TARGET = pd.Series([1.0, 1, 0, 0, 1], index=DF.index)


def test_hand_calculated_ledger_with_costs():
    res = bt.run(DF, TARGET, fee_bps=10, slippage_bps=5)
    buy_price = 110 * 1.0005                  # filled at the NEXT open, slipped up
    units = 0.999 / buy_price                 # 10 bps fee on the cash spent
    sell_price = 130 * 0.9995                 # slipped down
    final = units * sell_price * 0.999
    assert res.ledger["side"].tolist() == ["BUY", "SELL"]
    assert res.ledger["price"].tolist() == pytest.approx([buy_price, sell_price])
    assert res.ledger["fill_time"].tolist() == [DF.index[1], DF.index[3]]
    assert res.ledger["fee"].tolist() == pytest.approx([0.001, units * sell_price * 0.001])
    assert res.equity.tolist() == pytest.approx([1.0, units * 115, units * 125, final, final])
    assert res.position.tolist() == [0, 1, 1, 0, 0]


def test_signal_filled_at_next_open_not_same_candle():
    res = bt.run(DF, TARGET, 0, 0)
    first = res.ledger.iloc[0]
    assert first.signal_time == DF.index[0] and first.fill_time == DF.index[1]
    assert first.price == DF["open"].iloc[1]


def test_target_on_last_candle_is_never_filled():
    res = bt.run(DF, pd.Series([0.0, 0, 0, 0, 1], index=DF.index), 10, 5)
    assert res.ledger.empty and res.equity.iloc[-1] == 1.0


def test_zero_cost_equals_price_ratio():
    res = bt.run(DF, TARGET, 0, 0)
    assert res.equity.iloc[-1] == pytest.approx(130 / 110)


def test_costs_reduce_returns_and_double_costs_reduce_more():
    df = candles(400)
    tgt = bt.target_position(df, "dashboard_composite")
    r0, r1, r2 = (bt.run(df, tgt, f, s).equity.iloc[-1] for f, s in [(0, 0), (10, 5), (20, 10)])
    assert r0 > r1 > r2


def test_buy_and_hold_hand_calculated():
    res = bt.run(DF, bt.target_position(DF, "buy_and_hold"), 10, 5)
    assert res.equity.iloc[-1] == pytest.approx(0.999 / (110 * 1.0005) * 145)
    assert len(res.ledger) == 1


def test_negative_costs_rejected():
    with pytest.raises(ValueError):
        bt.run(DF, TARGET, -1, 0)
    with pytest.raises(ValueError):
        bt.run(DF, TARGET, 0, -1)


def test_fill_not_after_signal_is_rejected():
    # duplicate timestamps would let a fill share its signal's timestamp
    df = DF.copy()
    df.index = pd.DatetimeIndex([df.index[0]] * 2 + list(df.index[2:]))
    with pytest.raises(ValueError, match="look-ahead"):
        bt.run(df, TARGET, 0, 0)


def test_equity_is_prefix_invariant():
    df = candles(400)
    for strategy in bt.STRATEGIES:
        full = bt.run(df, bt.target_position(df, strategy), 10, 5).equity
        part = bt.run(df.iloc[:250], bt.target_position(df.iloc[:250], strategy), 10, 5).equity
        pd.testing.assert_series_equal(part, full.iloc[:250], check_freq=False)


def test_composite_strategy_holds_on_neutral():
    df = candles(400)
    from signal_eval import indicators as ind
    sig = ind.composite(ind.votes(df))
    pos = bt.target_position(df, "dashboard_composite")
    assert (pos[sig == ind.BUY] == 1).all() and (pos[sig == ind.SELL] == 0).all()
    neutral = sig.index[(sig == ind.NEUTRAL)]
    prev = pos.shift(1)
    assert (pos[neutral] == prev[neutral].fillna(0)).all()
    assert (pos[sig.isna()] == 0).all()


def test_uncorrected_strategy_differs_from_corrected():
    df = candles(600)
    a = bt.target_position(df, "dashboard_composite")
    b = bt.target_position(df, "dashboard_composite_uncorrected")
    assert not a.equals(b)


def test_unknown_strategy_rejected():
    with pytest.raises(ValueError, match="unknown strategy"):
        bt.target_position(DF, "magic")


def test_metrics_hand_calculated():
    res = bt.run(DF, TARGET, 0, 0)
    m = bt.metrics(DF, res)
    eq = res.equity
    assert m["net_return"] == pytest.approx(130 / 110 - 1)
    assert m["max_drawdown"] == pytest.approx(min(0.0, (eq / eq.cummax() - 1).min()))
    assert m["fills"] == 2 and m["exposure"] == pytest.approx(2 / 5)
    # every candle closes up; targets for candles 0..3 are 1,1,0,0 -> 2 of 4 calls right
    assert m["directional_accuracy"] == pytest.approx(0.5)


def test_drawdown_known_path():
    df = frame([100, 100, 100, 100], [100, 120, 90, 110])
    res = bt.run(df, pd.Series(1.0, index=df.index), 0, 0)
    # long from open of candle 1 (100): equity 1.2, 0.9, 1.1 -> drawdown 0.9/1.2 - 1
    assert bt.metrics(df, res)["max_drawdown"] == pytest.approx(0.9 / 1.2 - 1)


def test_sharpe_undefined_when_flat():
    res = bt.run(DF, pd.Series(0.0, index=DF.index), 0, 0)
    assert np.isnan(bt.metrics(DF, res)["sharpe"])
