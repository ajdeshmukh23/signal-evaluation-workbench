"""Version 1 system test on real Binance data (2020-2025, BTCUSDT and ETHUSDT).

Runs only when the monthly CSVs are cached in data/raw (download them with
``python -m signal_eval.run ../config/runs/v1_system_test.json`` once). CI has no
data cache, so these tests are skipped there and run locally before a release.

Each check uses a method independent of the code under test.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import dashboard_oracle as oracle
from signal_eval import backtest as bt
from signal_eval import data as data_mod
from signal_eval import indicators as ind
from signal_eval import run

CONFIG = Path(__file__).resolve().parents[2] / "config" / "runs" / "v1_system_test.json"
CFG = run.validate_config(json.loads(CONFIG.read_text()))
CACHED = all((data_mod.RAW_DIR / f"{s}-1h-{m}.csv").exists() for s in CFG["symbols"] for m in run.months(CFG))
pytestmark = [pytest.mark.system, pytest.mark.skipif(not CACHED, reason="real data not cached in data/raw")]
NAME = {1.0: "BUY", -1.0: "SELL", 0.0: "NEUTRAL"}


@pytest.fixture(scope="module")
def result():
    return run.evaluate(CFG, offline=True)


@pytest.fixture(scope="module", params=CFG["symbols"])
def market(request):
    df = run.load(request.param, CFG, offline=True, raw_dir=data_mod.RAW_DIR)
    return request.param, df


def independent_equity(df, target, fee_bps, slip_bps):
    """Per-candle return product: a different formulation from the backtester's cash/units loop."""
    fee, slip = fee_bps / 1e4, slip_bps / 1e4
    held = target.shift(1).fillna(0.0).to_numpy()          # position during candle t
    prev = np.r_[0.0, held[:-1]]
    o, c = df["open"].to_numpy(), df["close"].to_numpy()
    c_prev = np.r_[np.nan, c[:-1]]
    growth = np.ones(len(df))
    enter = (held == 1) & (prev == 0)
    stay = (held == 1) & (prev == 1)
    leave = (held == 0) & (prev == 1)
    growth[enter] = (1 - fee) * c[enter] / (o[enter] * (1 + slip))
    growth[stay] = c[stay] / c_prev[stay]
    growth[leave] = (1 - fee) * o[leave] * (1 - slip) / c_prev[leave]
    return np.cumprod(growth)


def test_every_candle_passes_quality_with_only_listed_outages(result):
    for sym, s in result["symbols"].items():
        q = s["quality"]
        assert q["sorted"] and q["duplicates"] == 0 and q["bad_ohlc"] == 0
        assert q["unaccepted_missing"] == [] and q["accepted_missing"] == q["missing_candles"] == 31
        assert s["candles"] == 52577


def test_buy_and_hold_matches_raw_prices(market, result):
    sym, df = market
    for mult in CFG["cost_multipliers"]:
        fee, slip = CFG["fee_bps"] * mult / 1e4, CFG["slippage_bps"] * mult / 1e4
        expected = (1 - fee) * df["close"].iloc[-1] / (df["open"].iloc[1] * (1 + slip)) - 1
        got = result["symbols"][sym]["results"]["buy_and_hold"][f"{mult}x"]["net_return"]
        assert got == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize("strategy", bt.STRATEGIES)
def test_equity_matches_independent_formulation(market, strategy):
    sym, df = market
    tgt = bt.target_position(df, strategy, fib_window=CFG["fib_window"])
    for mult in CFG["cost_multipliers"]:
        f, s = CFG["fee_bps"] * mult, CFG["slippage_bps"] * mult
        engine = bt.run(df, tgt, f, s).equity.to_numpy()
        np.testing.assert_allclose(engine, independent_equity(df, tgt, f, s), rtol=1e-9)


def test_votes_match_dashboard_port_on_real_candles(market):
    sym, df = market
    rows = df.reset_index(drop=True).to_dict("records")
    v = ind.votes(df, fib_window=CFG["fib_window"])
    rng = np.random.default_rng(594)
    sample = np.sort(rng.choice(np.arange(400, len(df)), 40, replace=False))
    for t in sample:
        # dashboard MACD history from candle 0 is O(t^2); a 400-candle window gives the
        # same votes to within EMA convergence, so compare on the window and the engine on it too.
        lo = t + 1 - 400
        window = df.iloc[lo:t + 1]
        wv = ind.votes(window, fib_window=CFG["fib_window"]).iloc[-1]
        ref = oracle.votes(rows[lo:t + 1], fib_data=rows[max(lo, t + 1 - CFG["fib_window"]):t + 1])
        assert {k: NAME[x] for k, x in wv.items() if not np.isnan(x)} == ref, f"{sym} candle {t}"
        # and the full-history engine agrees with the windowed engine on every non-MACD vote
        full = v.iloc[t].drop("macd")
        assert full.equals(wv.drop("macd")), f"{sym} candle {t}"


def test_no_look_ahead_on_real_data(market):
    sym, df = market
    cut = 30000
    for strategy in bt.STRATEGIES:
        full = bt.target_position(df, strategy)
        part = bt.target_position(df.iloc[:cut], strategy)
        pd.testing.assert_series_equal(part, full.iloc[:cut], check_freq=False)


def test_fills_never_precede_signals(market):
    sym, df = market
    for strategy in bt.STRATEGIES:
        res = bt.run(df, bt.target_position(df, strategy), CFG["fee_bps"], CFG["slippage_bps"])
        assert (res.ledger["fill_time"] > res.ledger["signal_time"]).all()
        assert ((res.ledger["fill_time"] - res.ledger["signal_time"]) >= pd.Timedelta("1h")).all()


def test_double_costs_never_improve_active_strategies(result):
    for sym, s in result["symbols"].items():
        for strategy, per in s["results"].items():
            assert per["2x"]["net_return"] <= per["1x"]["net_return"], (sym, strategy)


def test_macd_fix_changes_trades(result):
    for sym, s in result["symbols"].items():
        fixed = s["results"]["dashboard_composite"]["1x"]
        old = s["results"]["dashboard_composite_uncorrected"]["1x"]
        assert fixed["fills"] != old["fills"]


def test_rerun_reproduces_hash(result):
    again = run.evaluate(CFG, offline=True)
    assert again["result_sha256"] == result["result_sha256"]
    assert [s["data_sha256"] for s in again["symbols"].values()] == \
           [s["data_sha256"] for s in result["symbols"].values()]


def test_removing_a_listed_outage_aborts():
    cfg = dict(CFG, accepted_gaps=CFG["accepted_gaps"][1:])
    with pytest.raises(run.DataQualityError) as err:
        run.evaluate(cfg, offline=True)
    assert err.value.report["unaccepted_missing"] == ["2020-02-09 02:00:00+00:00"]
