# Version 2 evaluation protocol: machine-learning signals

Issues #15 and #16. Written and committed before the development-period evaluation and before any 2025 data is used. The git history shows the order.

## Disclosure

While building the module, one sanity run of the two **daily** models on **BTC, 2020–2024** was done to check timing and fold boundaries. It showed out-of-sample directional accuracy of about 52%. No model settings were changed after it.

The real-data system tests (`tests/test_system_v1.py`) run every registered strategy on the 2020–2025 data, and they now include the four ML strategies. They only assert pass/fail invariants: equity matches an independent formulation, there is no look-ahead, and fills come after signals. No ML performance figure for 2025 was printed or viewed before the held-out run.

## Models (fixed; no tuning)

| Strategy | Model | Predicts | Acts |
|---|---|---|---|
| `ml_logreg_hourly` | Standardised logistic regression (C = 1) | Does the next candle close above its open? | Every hour |
| `ml_lgbm_hourly` | LightGBM, 200 trees, learning rate 0.03, 15 leaves, at least 50 samples per leaf, row and feature sampling 0.8, L2 = 1, seed 594, deterministic | Same | Every hour |
| `ml_logreg_daily` | As above | Is the close 24 hours after the next open higher than that open? | Once a day (23:00 UTC decision, 00:00 fill) |
| `ml_lgbm_daily` | As above | Same | Once a day |

- **Features:** 35, all from past candles (`signal_eval/ml.py`): returns over 1 h to 30 days, volatility, RSI, MACD (corrected), Bollinger %B, stochastic, distances from 20 h, 50 h, 50 d and 200 d averages, volume ratio, Ichimoku distances, hour and weekday, and the 9 dashboard votes.
- **Positions:** probability above 0.5 means long, otherwise flat.
- **Costs and backtester:** as in Version 1.

## Walk-forward training (FR-6.1, FR-6.3)

- **Test windows:** calendar quarters.
- **Training data:** the model for a quarter is fitted only on samples whose label was fully known before the quarter starts, so the last 1 or 24 candles before it are excluded. A check raises `LeakageError` if any training sample or label time is not before the test window.
- **Retraining:** the model is retrained from scratch every quarter, on all earlier data (an expanding window).
- **First test window:** the first quarter with at least 365 days of usable training samples. The 200-day features need about 200 days of warm-up, so the first predictions are in late 2021.

## Periods (FR-6.2)

- **Development:** run `config/runs/v2_ml_dev.json`, covering 2020-01 to 2024-12. It loads no 2025 data.
- **Held-out:** run `config/runs/v2_ml_holdout.json` once, covering 2020-01 to 2025-12, with the development period and 2025 reported separately. It is committed only after the development results are recorded. The runner refuses to load candles from 2025 or later unless the configuration sets `protocol_frozen: true`.

## Success criteria (from the proposal), judged on the held-out year, at 1× costs unless stated

For each model and coin:

1. **Better than a coin flip:** directional accuracy of at least 53% on unseen data, using the model's own prediction target.
2. **Beats simple alternatives:** a higher Sharpe ratio after fees than both buy-and-hold and the MA crossover 20/50.
3. **Limits bad stretches:** a maximum drawdown at least 25% smaller than buy-and-hold's (for example −45% or better if buy-and-hold is −60%).
4. **Holds up:** a held-out Sharpe of at least half the development Sharpe, a positive net return at 2× costs, and identical results on rerun.

Every result is reported, including criteria not met. Version 1's conclusion applies here too: "ML did not help" is an acceptable finding if that is what the data shows.

## Results

### Step 1: development, 2020–2024 (recorded 2026-11-23, before any 2025 run)

Run `config/runs/v2_ml_dev.json`, result SHA-256 `d6b310ec…b2c5`. Evidence in `evidence/v2-ml/dev_*`. The first ML predictions are in October 2021. At 1× costs:

| Strategy | BTC return | ETH return | Sharpe (BTC / ETH) | Worst drawdown (BTC / ETH) | Fills | Model accuracy (BTC / ETH) |
|---|---:|---:|---|---|---:|---|
| ml_logreg_hourly | −100.0% | −100.0% | −4.31 / −3.66 | −100% / −100% | 11,468 | 54.1% / 53.6% (28,510 predictions each) |
| ml_lgbm_hourly | −100.0% | −100.0% | −6.90 / −5.91 | −100% / −100% | 17,684 | 54.3% / 54.1% |
| ml_logreg_daily | −49.5% | −54.2% | −0.21 / −0.08 | −76.2% / −83.7% | 994 | 51.6% / 50.6% (1,187 each) |
| ml_lgbm_daily | −59.7% | −62.3% | −0.34 / −0.20 | −74.3% / −76.6% | 988 | 51.8% / 50.0% |
| buy_and_hold | +1,202.0% | +2,486.2% | 1.11 / 1.20 | −77.2% / −81.3% | 2 | – |
| moving_average_crossover | +61.6% | +423.9% | 0.44 / 0.88 | −71.0% / −78.0% | 2,093 | – |
| momentum_30d_daily (reference) | +1,534.9% | +2,285.8% | 1.45 / 1.34 | −48.2% / −52.8% | 260 | – |

**Checks on the hourly accuracy.** 54% is above the proposal's 53% bar, so it was checked for leakage before recording:
- **Simple rule:** a trivial "next candle reverses the last one" rule scores 53.7% (BTC) and 53.5% (ETH) on the same predictions. The logistic model agrees with that rule on 63.6% / 62.2% of candles. It has mostly learned short-term reversal, a known microstructure effect, and adds a little.
- **Shuffled-label control:** a model trained on 2021–2022 with shuffled labels and tested on 2023 scores 51.3% / 50.4%, which is chance. No leakage is indicated.

**Development finding.** The hourly models predict slightly better than chance, but the edge is far smaller than the cost of trading every hour: 11,000–18,000 fills lose everything. The daily models are no better than chance. No ML model came close to buy-and-hold or to the rule-based 30-day momentum strategy.

As pre-registered, all four models go to the held-out run unchanged; there is nothing to select.
