# Evaluation report: v2_ml_holdout

Period 2020-01 to 2025-12, 1h candles. Costs per side: fee 10 bps, slippage 5 bps (1x). Simulation only; not investment advice.

Config SHA-256 `fbedac149ca63e15863af6706f22f6f7e5e97c123acbe83ddb80bc674b08ee5d`  
Result SHA-256 `82c1a992f98be2d0dc4e1071629f7d4f841648a5b79208996970b294b258e210`

## BTCUSDT

52577 candles, data SHA-256 `6f675eecee977ddc…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -100.0% | -4.92 | -100.0% | 52.2% | 7825 | 41% |
| ml_logreg_hourly | 2x | -100.0% | -10.31 | -100.0% | 52.2% | 7825 | 41% |
| ml_lgbm_hourly | 1x | -100.0% | -7.66 | -100.0% | 52.4% | 11501 | 40% |
| ml_lgbm_hourly | 2x | -100.0% | -15.36 | -100.0% | 52.4% | 11501 | 40% |
| ml_logreg_daily | 1x | -63.8% | -0.30 | -76.2% | 49.7% | 686 | 41% |
| ml_logreg_daily | 2x | -87.1% | -0.79 | -89.4% | 49.7% | 686 | 41% |
| ml_lgbm_daily | 1x | -65.8% | -0.34 | -75.0% | 49.8% | 658 | 41% |
| ml_lgbm_daily | 2x | -87.3% | -0.81 | -90.2% | 49.8% | 658 | 41% |
| buy_and_hold | 1x | +1119.5% | 0.98 | -77.2% | 50.8% | 1 | 100% |
| buy_and_hold | 2x | +1117.7% | 0.98 | -77.2% | 50.8% | 1 | 100% |
| moving_average_crossover | 1x | -20.7% | 0.11 | -76.4% | 49.7% | 1267 | 53% |
| moving_average_crossover | 2x | -88.2% | -0.65 | -94.9% | 49.7% | 1267 | 53% |
| dashboard_composite | 1x | -79.8% | -0.36 | -92.6% | 49.2% | 2552 | 60% |
| dashboard_composite | 2x | -99.6% | -1.75 | -99.7% | 49.2% | 2552 | 60% |
| momentum_30d_daily | 1x | +1490.3% | 1.29 | -48.2% | 50.4% | 164 | 54% |
| momentum_30d_daily | 2x | +1143.2% | 1.19 | -51.0% | 50.4% | 164 | 54% |

### BTCUSDT: development (2020-01-01 00:00+00:00 to 2024-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -100.0% | -4.31 | -100.0% | 5855 |
| ml_logreg_hourly | 2x | -100.0% | -9.16 | -100.0% | 5855 |
| ml_lgbm_hourly | 1x | -100.0% | -6.90 | -100.0% | 8665 |
| ml_lgbm_hourly | 2x | -100.0% | -13.86 | -100.0% | 8665 |
| ml_logreg_daily | 1x | -49.5% | -0.21 | -76.2% | 515 |
| ml_logreg_daily | 2x | -76.7% | -0.65 | -83.4% | 515 |
| ml_lgbm_daily | 1x | -59.7% | -0.34 | -74.3% | 491 |
| ml_lgbm_daily | 2x | -80.7% | -0.75 | -86.1% | 491 |
| buy_and_hold | 1x | +1202.0% | 1.11 | -77.2% | 1 |
| buy_and_hold | 2x | +1200.0% | 1.11 | -77.2% | 1 |
| moving_average_crossover | 1x | +61.6% | 0.44 | -71.0% | 1065 |
| moving_average_crossover | 2x | -67.3% | -0.30 | -88.3% | 1065 |
| dashboard_composite | 1x | -52.9% | -0.08 | -87.0% | 2103 |
| dashboard_composite | 2x | -98.0% | -1.40 | -98.5% | 2103 |
| momentum_30d_daily | 1x | +1534.9% | 1.45 | -48.2% | 130 |
| momentum_30d_daily | 2x | +1245.0% | 1.37 | -51.0% | 130 |

### BTCUSDT: holdout (2025-01-01 00:00+00:00 to 2025-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -93.7% | -8.06 | -93.8% | 1970 |
| ml_logreg_hourly | 2x | -99.7% | -16.14 | -99.7% | 1970 |
| ml_lgbm_hourly | 1x | -98.1% | -11.60 | -98.1% | 2836 |
| ml_lgbm_hourly | 2x | -100.0% | -22.99 | -100.0% | 2836 |
| ml_logreg_daily | 1x | -28.2% | -0.75 | -37.3% | 171 |
| ml_logreg_daily | 2x | -44.4% | -1.47 | -49.6% | 171 |
| ml_lgbm_daily | 1x | -15.2% | -0.35 | -32.1% | 167 |
| ml_lgbm_daily | 2x | -34.0% | -1.11 | -37.7% | 167 |
| buy_and_hold | 1x | -6.3% | 0.08 | -34.8% | 0 |
| buy_and_hold | 2x | -6.3% | 0.08 | -34.8% | 0 |
| moving_average_crossover | 1x | -50.9% | -2.22 | -54.4% | 202 |
| moving_average_crossover | 2x | -63.8% | -3.21 | -66.2% | 202 |
| dashboard_composite | 1x | -57.2% | -2.32 | -60.4% | 449 |
| dashboard_composite | 2x | -78.2% | -4.24 | -79.5% | 449 |
| momentum_30d_daily | 1x | -2.7% | 0.02 | -23.3% | 34 |
| momentum_30d_daily | 2x | -7.6% | -0.18 | -25.4% | 34 |

## ETHUSDT

52577 candles, data SHA-256 `c41ed7d7c14e88d3…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -100.0% | -3.98 | -100.0% | 51.9% | 7487 | 38% |
| ml_logreg_hourly | 2x | -100.0% | -8.03 | -100.0% | 51.9% | 7487 | 38% |
| ml_lgbm_hourly | 1x | -100.0% | -6.38 | -100.0% | 52.3% | 11957 | 40% |
| ml_lgbm_hourly | 2x | -100.0% | -12.61 | -100.0% | 52.3% | 11957 | 40% |
| ml_logreg_daily | 1x | -56.4% | -0.02 | -83.7% | 49.8% | 656 | 46% |
| ml_logreg_daily | 2x | -83.7% | -0.35 | -89.9% | 49.8% | 656 | 46% |
| ml_lgbm_daily | 1x | -55.6% | -0.05 | -78.8% | 49.7% | 671 | 41% |
| ml_lgbm_daily | 2x | -83.8% | -0.40 | -90.5% | 49.7% | 671 | 41% |
| buy_and_hold | 1x | +2202.5% | 1.05 | -81.3% | 50.7% | 1 | 100% |
| buy_and_hold | 2x | +2199.0% | 1.05 | -81.3% | 50.7% | 1 | 100% |
| moving_average_crossover | 1x | +185.6% | 0.59 | -80.2% | 49.7% | 1237 | 53% |
| moving_average_crossover | 2x | -55.4% | 0.02 | -94.4% | 49.7% | 1237 | 53% |
| dashboard_composite | 1x | -51.6% | 0.08 | -94.5% | 49.0% | 2563 | 59% |
| dashboard_composite | 2x | -99.0% | -1.02 | -99.7% | 49.0% | 2563 | 59% |
| momentum_30d_daily | 1x | +4634.7% | 1.40 | -52.8% | 50.5% | 148 | 53% |
| momentum_30d_daily | 2x | +3691.3% | 1.33 | -53.1% | 50.5% | 148 | 53% |

### ETHUSDT: development (2020-01-01 00:00+00:00 to 2024-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -100.0% | -3.66 | -100.0% | 5613 |
| ml_logreg_hourly | 2x | -100.0% | -7.48 | -100.0% | 5613 |
| ml_lgbm_hourly | 1x | -100.0% | -5.91 | -100.0% | 9019 |
| ml_lgbm_hourly | 2x | -100.0% | -11.81 | -100.0% | 9019 |
| ml_logreg_daily | 1x | -54.2% | -0.08 | -83.7% | 479 |
| ml_logreg_daily | 2x | -77.7% | -0.38 | -87.4% | 479 |
| ml_lgbm_daily | 1x | -62.3% | -0.20 | -76.6% | 497 |
| ml_lgbm_daily | 2x | -82.1% | -0.53 | -88.8% | 497 |
| buy_and_hold | 1x | +2486.2% | 1.20 | -81.3% | 1 |
| buy_and_hold | 2x | +2482.3% | 1.20 | -81.3% | 1 |
| moving_average_crossover | 1x | +423.9% | 0.88 | -78.0% | 1028 |
| moving_average_crossover | 2x | +11.9% | 0.32 | -87.8% | 1028 |
| dashboard_composite | 1x | +0.3% | 0.29 | -89.9% | 2134 |
| dashboard_composite | 2x | -95.9% | -0.79 | -99.1% | 2134 |
| momentum_30d_daily | 1x | +2285.8% | 1.34 | -52.8% | 130 |
| momentum_30d_daily | 2x | +1862.7% | 1.28 | -53.1% | 130 |

### ETHUSDT: holdout (2025-01-01 00:00+00:00 to 2025-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| ml_logreg_hourly | 1x | -95.2% | -5.34 | -95.2% | 1874 |
| ml_logreg_hourly | 2x | -99.7% | -10.36 | -99.7% | 1874 |
| ml_lgbm_hourly | 1x | -99.1% | -8.38 | -99.1% | 2938 |
| ml_lgbm_hourly | 2x | -100.0% | -16.11 | -100.0% | 2938 |
| ml_logreg_daily | 1x | -4.9% | 0.21 | -42.8% | 177 |
| ml_logreg_daily | 2x | -27.1% | -0.23 | -44.1% | 177 |
| ml_lgbm_daily | 1x | +17.8% | 0.57 | -35.8% | 174 |
| ml_lgbm_daily | 2x | -9.3% | 0.11 | -39.5% | 174 |
| buy_and_hold | 1x | -11.0% | 0.20 | -61.8% | 0 |
| buy_and_hold | 2x | -11.0% | 0.20 | -61.8% | 0 |
| moving_average_crossover | 1x | -45.5% | -1.05 | -57.3% | 209 |
| moving_average_crossover | 2x | -60.2% | -1.70 | -63.1% | 209 |
| dashboard_composite | 1x | -51.8% | -1.10 | -61.1% | 429 |
| dashboard_composite | 2x | -74.7% | -2.30 | -76.4% | 429 |
| momentum_30d_daily | 1x | +98.5% | 1.91 | -26.3% | 18 |
| momentum_30d_daily | 2x | +93.2% | 1.85 | -27.2% | 18 |
