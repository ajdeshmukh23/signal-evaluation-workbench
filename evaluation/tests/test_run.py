"""Runner tests (risks R-03, R-04, R-05; requirements FR-3.1, FR-3.3, FR-4.2, FR-4.3, FR-5.1-5.3)."""
import json

import numpy as np
import pandas as pd
import pytest

from signal_eval import backtest as bt
from signal_eval import run

SYM = "TESTUSDT"


def write_cache(tmp_path, symbol=SYM, seed=3, mutate=None):
    """Two months of synthetic hourly candles saved like data.download_month does."""
    idx = pd.date_range("2024-01-01", "2024-02-29 23:00", freq="1h", tz="UTC", name="open_time")
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(idx))))
    open_ = np.r_[close[0], close[:-1]]
    df = pd.DataFrame({"open": open_, "high": np.maximum(open_, close) * 1.002,
                       "low": np.minimum(open_, close) * 0.998, "close": close,
                       "volume": rng.uniform(50, 300, len(idx))}, index=idx)
    if mutate:
        df = mutate(df)
    for month, part in df.groupby(df.index.strftime("%Y-%m")):
        part.to_csv(tmp_path / f"{symbol}-1h-{month}.csv")
    return df


def config(**over):
    cfg = {"name": "unit", "symbols": [SYM], "interval": "1h", "start_month": "2024-01",
           "end_month": "2024-02", "strategies": list(bt.STRATEGIES), "fee_bps": 10, "slippage_bps": 5}
    cfg.update(over)
    return cfg


# ---------- FR-4.2 configuration validation ----------

def test_valid_config_gets_defaults():
    cfg = run.validate_config(config())
    assert cfg["cost_multipliers"] == [1, 2] and cfg["fib_window"] == 288 and cfg["accepted_gaps"] == []


@pytest.mark.parametrize("change, message", [
    ({"fee_bps": -1}, "non-negative"),
    ({"slippage_bps": -0.5}, "non-negative"),
    ({"fee_bps": float("nan")}, "non-negative"),
    ({"fee_bps": True}, "wrong type"),
    ({"fee_bps": "10"}, "wrong type"),
    ({"start_month": "2024-13"}, "YYYY-MM"),
    ({"start_month": "2024-03"}, "after end_month"),
    ({"strategies": ["magic"]}, "unknown strategies"),
    ({"strategies": []}, "unknown strategies"),
    ({"symbols": []}, "symbols"),
    ({"symbols": ["../etc"]}, "symbols"),
    ({"cost_multipliers": [1]}, "include 1 and 2"),
    ({"fib_window": 5}, "fib_window"),
    ({"accepted_gaps": [{"start": "2024-01-02"}]}, "start, end and reason"),
    ({"accepted_gaps": [{"start": "2024-01-03", "end": "2024-01-02", "reason": "x"}]}, "starts after"),
])
def test_invalid_configs_rejected(change, message):
    with pytest.raises(run.ConfigError, match=message):
        run.validate_config(config(**change))


def test_missing_fee_rejected():
    cfg = config()
    del cfg["fee_bps"]
    with pytest.raises(run.ConfigError, match="fee_bps"):
        run.validate_config(cfg)


# ---------- FR-3.1 / FR-3.3 data loading and quality ----------

def test_loads_months_in_order(tmp_path):
    src = write_cache(tmp_path)
    df = run.load(SYM, run.validate_config(config()), offline=True, raw_dir=tmp_path)
    assert df.index.is_monotonic_increasing and len(df) == len(src) == 1440
    np.testing.assert_allclose(df["close"].to_numpy(), src["close"].to_numpy())


def test_offline_missing_month_fails(tmp_path):
    write_cache(tmp_path)
    with pytest.raises(FileNotFoundError, match="not cached"):
        run.evaluate(config(end_month="2024-03"), offline=True, raw_dir=tmp_path)


def test_gap_aborts_run(tmp_path):
    write_cache(tmp_path, mutate=lambda d: d.drop(d.index[100:103]))
    with pytest.raises(run.DataQualityError) as err:
        run.evaluate(config(), offline=True, raw_dir=tmp_path)
    assert len(err.value.report["unaccepted_missing"]) == 3


def test_listed_gap_is_accepted(tmp_path):
    df = write_cache(tmp_path, mutate=lambda d: d.drop(d.index[100:103]))
    gap = {"start": "2024-01-05 04:00+00:00", "end": "2024-01-05 06:00+00:00", "reason": "test outage"}
    out = run.evaluate(config(accepted_gaps=[gap]), offline=True, raw_dir=tmp_path)
    assert out["symbols"][SYM]["quality"]["accepted_missing"] == 3
    assert out["symbols"][SYM]["candles"] == len(df)


def test_partly_listed_gap_still_aborts(tmp_path):
    write_cache(tmp_path, mutate=lambda d: d.drop(d.index[100:103]))
    gap = {"start": "2024-01-05 04:00+00:00", "end": "2024-01-05 05:00+00:00", "reason": "too short"}
    with pytest.raises(run.DataQualityError) as err:
        run.evaluate(config(accepted_gaps=[gap]), offline=True, raw_dir=tmp_path)
    assert err.value.report["unaccepted_missing"] == ["2024-01-05 06:00:00+00:00"]


def test_duplicate_aborts_run(tmp_path):
    write_cache(tmp_path, mutate=lambda d: pd.concat([d.iloc[:10], d.iloc[9:]]))
    with pytest.raises(run.DataQualityError) as err:
        run.evaluate(config(), offline=True, raw_dir=tmp_path)
    assert err.value.report["duplicates"] == 1


def test_bad_ohlc_aborts_run(tmp_path):
    def bad(d):
        d = d.copy()
        d.iloc[50, d.columns.get_loc("high")] = d["low"].iloc[50] * 0.5
        return d
    write_cache(tmp_path, mutate=bad)
    with pytest.raises(run.DataQualityError) as err:
        run.evaluate(config(), offline=True, raw_dir=tmp_path)
    assert err.value.report["bad_ohlc"] == 1 and err.value.report["duplicates"] == 0


# ---------- FR-4.3 costs, FR-5.x reproducibility ----------

def test_evaluate_reports_every_strategy_at_1x_and_2x(tmp_path):
    write_cache(tmp_path)
    out = run.evaluate(config(), offline=True, raw_dir=tmp_path)
    res = out["symbols"][SYM]["results"]
    assert set(res) == set(bt.STRATEGIES)
    for strategy, per in res.items():
        assert set(per) == {"1x", "2x"}
        if per["1x"]["fills"]:
            assert per["2x"]["net_return"] < per["1x"]["net_return"], strategy


def test_rerun_is_identical(tmp_path):
    write_cache(tmp_path)
    a = run.evaluate(config(), offline=True, raw_dir=tmp_path)
    b = run.evaluate(config(), offline=True, raw_dir=tmp_path)
    assert a["result_sha256"] == b["result_sha256"]
    assert run.canonical(a["symbols"]) == run.canonical(b["symbols"])


def test_hashes_change_with_inputs(tmp_path):
    write_cache(tmp_path)
    base = run.evaluate(config(), offline=True, raw_dir=tmp_path)
    fee = run.evaluate(config(fee_bps=11), offline=True, raw_dir=tmp_path)
    assert fee["config_sha256"] != base["config_sha256"] and fee["result_sha256"] != base["result_sha256"]
    other = tmp_path / "other"
    other.mkdir()
    write_cache(other, seed=4)
    data = run.evaluate(config(), offline=True, raw_dir=other)
    assert data["symbols"][SYM]["data_sha256"] != base["symbols"][SYM]["data_sha256"]


def test_cli_run_verify_and_tamper(tmp_path, capsys):
    write_cache(tmp_path)
    cfg_path = tmp_path / "cfg.json"
    cfg_path.write_text(json.dumps(config()))
    out = tmp_path / "out"
    args = [str(cfg_path), "--offline", "--data-dir", str(tmp_path), "--out", str(out)]
    assert run.main(args) == 0
    assert (out / "results.json").exists() and "| dashboard_composite |" in (out / "report.md").read_text()
    assert run.main(args + ["--verify"]) == 0
    recorded = json.loads((out / "results.json").read_text())
    recorded["result_sha256"] = "0" * 64
    (out / "results.json").write_text(json.dumps(recorded))
    assert run.main(args + ["--verify"]) == 3
    assert "REPRODUCIBILITY FAILURE" in capsys.readouterr().err


def test_cli_verify_without_recorded_result(tmp_path):
    write_cache(tmp_path)
    cfg_path = tmp_path / "cfg.json"
    cfg_path.write_text(json.dumps(config()))
    args = [str(cfg_path), "--offline", "--data-dir", str(tmp_path), "--out", str(tmp_path / "none"), "--verify"]
    assert run.main(args) == 2


def test_cli_data_quality_abort_writes_report(tmp_path, capsys):
    write_cache(tmp_path, mutate=lambda d: d.drop(d.index[200]))
    cfg_path = tmp_path / "cfg.json"
    cfg_path.write_text(json.dumps(config()))
    out = tmp_path / "out"
    assert run.main([str(cfg_path), "--offline", "--data-dir", str(tmp_path), "--out", str(out)]) == 2
    report = json.loads((out / f"data_quality_{SYM}.json").read_text())
    assert report["unaccepted_missing"] and not (out / "results.json").exists()


def test_cli_bad_config_returns_error(tmp_path, capsys):
    cfg_path = tmp_path / "cfg.json"
    cfg_path.write_text(json.dumps(config(fee_bps=-5)))
    assert run.main([str(cfg_path), "--offline", "--data-dir", str(tmp_path)]) == 2
    assert "non-negative" in capsys.readouterr().err
