# Evaluation report: v2_ml_dev

Period 2020-01 to 2024-12, 1h candles. Costs per side: fee 10 bps, slippage 5 bps (1x). Simulation only; not investment advice.

Config SHA-256 `5dd6dbaf3c9dbe89f79f1df176efed7342e8370c06b92f1a137da4adc87ca815`  
Result SHA-256 `d6b310ec6c9290d3bd0fef672fcbdb7e75809ce255f7c613b96498538b38b2c5`

## BTCUSDT

43817 candles, data SHA-256 `3b7d588e1340768b…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -100.0% | -4.31 | -100.0% | 52.1% | 5855 | 38% |
| ml_logreg_hourly | 2x | -100.0% | -9.16 | -100.0% | 52.1% | 5855 | 38% |
| ml_lgbm_hourly | 1x | -100.0% | -6.90 | -100.0% | 52.3% | 8665 | 38% |
| ml_lgbm_hourly | 2x | -100.0% | -13.86 | -100.0% | 52.3% | 8665 | 38% |
| ml_logreg_daily | 1x | -49.5% | -0.21 | -76.2% | 49.5% | 515 | 38% |
| ml_logreg_daily | 2x | -76.7% | -0.65 | -83.4% | 49.5% | 515 | 38% |
| ml_lgbm_daily | 1x | -59.7% | -0.34 | -74.3% | 49.7% | 491 | 38% |
| ml_lgbm_daily | 2x | -80.7% | -0.75 | -86.1% | 49.7% | 491 | 38% |
| buy_and_hold | 1x | +1202.0% | 1.11 | -77.2% | 50.9% | 1 | 100% |
| buy_and_hold | 2x | +1200.0% | 1.11 | -77.2% | 50.9% | 1 | 100% |
| moving_average_crossover | 1x | +61.6% | 0.44 | -71.0% | 49.8% | 1065 | 53% |
| moving_average_crossover | 2x | -67.3% | -0.30 | -88.3% | 49.8% | 1065 | 53% |
| dashboard_composite | 1x | -52.9% | -0.08 | -87.0% | 49.3% | 2103 | 60% |
| dashboard_composite | 2x | -98.0% | -1.40 | -98.5% | 49.3% | 2103 | 60% |
| momentum_30d_daily | 1x | +1534.9% | 1.45 | -48.2% | 50.6% | 130 | 56% |
| momentum_30d_daily | 2x | +1245.0% | 1.37 | -51.0% | 50.6% | 130 | 56% |

## ETHUSDT

43817 candles, data SHA-256 `35ce4a86c37d93a0…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -100.0% | -3.66 | -100.0% | 51.8% | 5613 | 35% |
| ml_logreg_hourly | 2x | -100.0% | -7.48 | -100.0% | 51.8% | 5613 | 35% |
| ml_lgbm_hourly | 1x | -100.0% | -5.91 | -100.0% | 52.1% | 9019 | 37% |
| ml_lgbm_hourly | 2x | -100.0% | -11.81 | -100.0% | 52.1% | 9019 | 37% |
| ml_logreg_daily | 1x | -54.2% | -0.08 | -83.7% | 49.6% | 479 | 44% |
| ml_logreg_daily | 2x | -77.7% | -0.38 | -87.4% | 49.6% | 479 | 44% |
| ml_lgbm_daily | 1x | -62.3% | -0.20 | -76.6% | 49.5% | 497 | 38% |
| ml_lgbm_daily | 2x | -82.1% | -0.53 | -88.8% | 49.5% | 497 | 38% |
| buy_and_hold | 1x | +2486.2% | 1.20 | -81.3% | 50.7% | 1 | 100% |
| buy_and_hold | 2x | +2482.3% | 1.20 | -81.3% | 50.7% | 1 | 100% |
| moving_average_crossover | 1x | +423.9% | 0.88 | -78.0% | 49.9% | 1028 | 53% |
| moving_average_crossover | 2x | +11.9% | 0.32 | -87.8% | 49.9% | 1028 | 53% |
| dashboard_composite | 1x | +0.3% | 0.29 | -89.9% | 48.9% | 2134 | 59% |
| dashboard_composite | 2x | -95.9% | -0.79 | -99.1% | 48.9% | 2134 | 59% |
| momentum_30d_daily | 1x | +2285.8% | 1.34 | -52.8% | 50.6% | 130 | 57% |
| momentum_30d_daily | 2x | +1862.7% | 1.28 | -53.1% | 50.6% | 130 | 57% |
