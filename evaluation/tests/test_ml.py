"""Version 2 machine-learning signals (issue #15; risk R-06; FR-6.1, FR-6.2, FR-6.3)."""
import json

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("sklearn")
pytest.importorskip("lightgbm")

from signal_eval import ml, run  # noqa: E402

DAYS = 520          # 200-day features need ~200 days of warm-up, then a short training window


def market(days=DAYS, seed=1, planted=0.0):
    """Hourly candles. With ``planted`` > 0 the next candle tends to move in the direction of the last one."""
    n = 24 * days
    rng = np.random.default_rng(seed)
    r = np.zeros(n)
    noise = rng.normal(0, 0.004, n)
    for t in range(1, n):
        r[t] = planted * np.sign(r[t - 1]) + noise[t]
    close = 100 * np.exp(np.cumsum(r))
    open_ = np.r_[close[0], close[:-1]]
    idx = pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC")
    vol = rng.uniform(50, 150, n)
    return pd.DataFrame({"open": open_, "high": np.maximum(open_, close) * 1.001,
                         "low": np.minimum(open_, close) * 0.999, "close": close, "volume": vol}, index=idx)


def test_labels_hand_example():
    idx = pd.date_range("2024-01-01", periods=5, freq="1h", tz="UTC")
    df = pd.DataFrame({"open": [10, 11, 9, 12, 12.0], "close": [11, 9, 12, 12, 13.0],
                       "high": 13.0, "low": 8.0, "volume": 1.0}, index=idx)
    lab = ml.labels(df, "hourly")
    # y_t: does candle t+1 close above its open?  t+1 = (11->9) no, (9->12) yes, (12->12) no, (12->13) yes
    assert lab["y"].tolist()[:4] == [0, 1, 0, 1] and np.isnan(lab["y"].iloc[4])
    assert lab["known_at"].iloc[0] == idx[1]


def test_daily_label_spans_next_24_candles():
    df = market(3)
    lab = ml.labels(df, "daily")
    t = 23
    assert lab["known_at"].iloc[t] == df.index[t + 24]
    assert lab["y"].iloc[t] == float(df["close"].iloc[t + 24] > df["open"].iloc[t + 1])


def test_features_use_only_past_candles():
    df = market(260)
    full = ml.features(df)
    for cut in (24 * 100, 24 * 230):
        pd.testing.assert_frame_equal(ml.features(df.iloc[:cut]), full.iloc[:cut])


def test_quarter_boundaries():
    idx = pd.date_range("2020-02-15", "2021-01-10", freq="1h", tz="UTC")
    assert [str(q.date()) for q in ml.quarter_starts(idx)] == ["2020-01-01", "2020-04-01", "2020-07-01",
                                                              "2020-10-01", "2021-01-01"]


def test_check_fold_detects_leakage():
    start = pd.Timestamp("2024-04-01", tz="UTC")
    ok = pd.Series([pd.Timestamp("2024-03-31 23:00", tz="UTC")])
    ml.check_fold(ok, start, pd.DatetimeIndex([pd.Timestamp("2024-03-31 22:00", tz="UTC")]))
    with pytest.raises(ml.LeakageError, match="label"):
        ml.check_fold(pd.Series([start]), start, pd.DatetimeIndex([pd.Timestamp("2024-03-31", tz="UTC")]))
    with pytest.raises(ml.LeakageError, match="sample"):
        ml.check_fold(ok, start, pd.DatetimeIndex([start]))


@pytest.fixture(scope="module")
def planted_df():
    return market(seed=3, planted=0.003)


@pytest.mark.parametrize("model", ["logreg", "lgbm"])
def test_models_learn_a_planted_pattern(planted_df, model):
    pred = ml.walk_forward(planted_df, model, "hourly", min_train_days=30)
    acc = ml.accuracy(pred)
    assert acc["predictions"] > 1000 and acc["accuracy"] > 0.6, acc


@pytest.mark.parametrize("model", ["logreg", "lgbm"])
def test_no_skill_on_random_walk_leakage_canary(model):
    # If future information leaked into features or training, accuracy would be far above 50%.
    pred = ml.walk_forward(market(seed=4), model, "hourly", min_train_days=30)
    acc = ml.accuracy(pred)
    assert acc["predictions"] > 1000 and 0.45 < acc["accuracy"] < 0.55, acc


@pytest.mark.parametrize("model", ["logreg", "lgbm"])
@pytest.mark.parametrize("kind", ["hourly", "daily"])
def test_every_fold_trains_only_on_known_labels(planted_df, model, kind, monkeypatch):
    seen = []
    real = ml.check_fold

    def spy(known, start, times):
        seen.append((known.max(), times.max(), start))
        real(known, start, times)
    monkeypatch.setattr(ml, "check_fold", spy)
    pred = ml.walk_forward(planted_df, model, kind, min_train_days=30)
    assert len(seen) >= 3 and len(pred)          # several quarterly folds
    for known_max, time_max, start in seen:
        assert known_max < start and time_max < start
    for fold, part in pred.groupby("fold"):
        assert (part.index >= fold).all()


@pytest.mark.parametrize("name", ["logreg", "lgbm"])
def test_training_is_deterministic(planted_df, name):
    a = ml.walk_forward(planted_df, name, "daily", min_train_days=30)
    b = ml.walk_forward(planted_df, name, "daily", min_train_days=30)
    pd.testing.assert_frame_equal(a, b)


@pytest.mark.parametrize("model", ["logreg", "lgbm"])
@pytest.mark.parametrize("kind", ["hourly", "daily"])
def test_target_is_prefix_invariant(planted_df, model, kind):
    full = ml.target(planted_df, model, kind, min_train_days=30)
    cut = len(planted_df) - 24 * 40
    part = ml.target(planted_df.iloc[:cut], model, kind, min_train_days=30)
    pd.testing.assert_series_equal(part, full.iloc[:cut], check_freq=False)


def test_daily_target_changes_only_at_2300_and_is_flat_before_first_prediction(planted_df):
    pos = ml.target(planted_df, "lgbm", "daily", min_train_days=30)
    first = pos.attrs["predictions"].index[0]
    assert (pos[pos.index < first] == 0).all()
    changes = pos.index[pos.diff().fillna(0) != 0]
    assert len(changes) and (changes.hour == 23).all()


def test_accuracy_hand_example():
    idx = pd.date_range("2025-01-01", periods=4, freq="1h", tz="UTC")
    pred = pd.DataFrame({"p": [0.7, 0.2, 0.6, 0.9], "y": [1, 0, 0, np.nan]}, index=idx)
    assert ml.accuracy(pred) == {"predictions": 3, "accuracy": pytest.approx(2 / 3), "share_up": pytest.approx(1 / 3)}
    assert ml.accuracy(pred, "2025-01-01 01:00", "2025-01-01 02:00")["predictions"] == 2


# ---------- runner: held-out guard (FR-6.2) and reporting ----------

def test_runner_refuses_holdout_data_until_protocol_frozen():
    from test_run import config
    cfg = config(end_month="2025-02", holdout_start="2025-01-01")
    with pytest.raises(run.ConfigError, match="protocol_frozen"):
        run.validate_config(cfg)
    run.validate_config(config(end_month="2025-02", holdout_start="2025-01-01", protocol_frozen=True))
    run.validate_config(config(end_month="2024-12", holdout_start="2025-01-01"))


def test_runner_reports_model_accuracy(tmp_path, monkeypatch):
    from test_run import SYM, config, write_cache
    write_cache(tmp_path)
    monkeypatch.setattr(ml, "MIN_TRAIN_DAYS", 10)
    monkeypatch.setattr(ml, "quarter_starts", lambda idx: [pd.Timestamp("2024-01-01", tz="UTC"),
                                                          pd.Timestamp("2024-02-01", tz="UTC")])
    monkeypatch.setattr(ml, "features", lambda df: pd.DataFrame(
        {"ret": df["close"].pct_change(), "ret4": df["close"].pct_change(4)}, index=df.index))
    periods = {"feb": {"start": "2024-02-01", "end": "2024-02-29 23:00"}}
    out = run.evaluate(config(strategies=["ml_logreg_hourly", "buy_and_hold"], periods=periods),
                       offline=True, raw_dir=tmp_path)
    m = out["symbols"][SYM]["results"]["ml_logreg_hourly"]["1x"]
    assert m["model_accuracy"]["predictions"] > 0
    assert m["periods"]["feb"]["model_accuracy"]["predictions"] > 0
    assert "model_accuracy" not in out["symbols"][SYM]["results"]["buy_and_hold"]["1x"]
    json.dumps(out)
