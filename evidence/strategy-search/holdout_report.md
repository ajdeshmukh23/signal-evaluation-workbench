# Evaluation report: strategy_search_holdout

Period 2020-01 to 2025-12, 1h candles. Costs per side: fee 10 bps, slippage 5 bps (1x). Simulation only; not investment advice.

Config SHA-256 `de0bbbad7708498291d235655dd374486165b8ec4ee3416577750f54ea2ceac6`  
Result SHA-256 `318a1208bcd97b6b4e6005481e969b8984a73d1cec297c2471508999ab3389d8`

## BTCUSDT

52577 candles, data SHA-256 `6f675eecee977ddc…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| momentum_30d_daily | 1x | +1490.3% | 1.29 | -48.2% | 50.4% | 164 | 54% |
| momentum_30d_daily | 2x | +1143.2% | 1.19 | -51.0% | 50.4% | 164 | 54% |
| above_sma_200d_daily | 1x | +634.8% | 0.97 | -64.2% | 50.4% | 50 | 58% |
| above_sma_200d_daily | 2x | +581.6% | 0.94 | -65.2% | 50.4% | 50 | 58% |
| buy_and_hold | 1x | +1119.5% | 0.98 | -77.2% | 50.8% | 1 | 100% |
| buy_and_hold | 2x | +1117.7% | 0.98 | -77.2% | 50.8% | 1 | 100% |
| dashboard_composite | 1x | -79.8% | -0.36 | -92.6% | 49.2% | 2552 | 60% |
| dashboard_composite | 2x | -99.6% | -1.75 | -99.7% | 49.2% | 2552 | 60% |

### BTCUSDT: development (2020-01-01 00:00+00:00 to 2024-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| momentum_30d_daily | 1x | +1534.9% | 1.45 | -48.2% | 130 |
| momentum_30d_daily | 2x | +1245.0% | 1.37 | -51.0% | 130 |
| above_sma_200d_daily | 1x | +793.1% | 1.19 | -64.2% | 33 |
| above_sma_200d_daily | 2x | +749.9% | 1.17 | -65.2% | 33 |
| buy_and_hold | 1x | +1202.0% | 1.11 | -77.2% | 1 |
| buy_and_hold | 2x | +1200.0% | 1.11 | -77.2% | 1 |
| dashboard_composite | 1x | -52.9% | -0.08 | -87.0% | 2103 |
| dashboard_composite | 2x | -98.0% | -1.40 | -98.5% | 2103 |

### BTCUSDT: holdout (2025-01-01 00:00+00:00 to 2025-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| momentum_30d_daily | 1x | -2.7% | 0.02 | -23.3% | 34 |
| momentum_30d_daily | 2x | -7.6% | -0.18 | -25.4% | 34 |
| above_sma_200d_daily | 1x | -17.7% | -0.36 | -34.5% | 17 |
| above_sma_200d_daily | 2x | -19.8% | -0.43 | -35.4% | 17 |
| buy_and_hold | 1x | -6.3% | 0.08 | -34.8% | 0 |
| buy_and_hold | 2x | -6.3% | 0.08 | -34.8% | 0 |
| dashboard_composite | 1x | -57.2% | -2.32 | -60.4% | 449 |
| dashboard_composite | 2x | -78.2% | -4.24 | -79.5% | 449 |

## ETHUSDT

52577 candles, data SHA-256 `c41ed7d7c14e88d3…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| momentum_30d_daily | 1x | +4634.7% | 1.40 | -52.8% | 50.5% | 148 | 53% |
| momentum_30d_daily | 2x | +3691.3% | 1.33 | -53.1% | 50.5% | 148 | 53% |
| above_sma_200d_daily | 1x | +2315.6% | 1.19 | -60.1% | 50.5% | 30 | 56% |
| above_sma_200d_daily | 2x | +2209.2% | 1.18 | -60.1% | 50.5% | 30 | 56% |
| buy_and_hold | 1x | +2202.5% | 1.05 | -81.3% | 50.7% | 1 | 100% |
| buy_and_hold | 2x | +2199.0% | 1.05 | -81.3% | 50.7% | 1 | 100% |
| dashboard_composite | 1x | -51.6% | 0.08 | -94.5% | 49.0% | 2563 | 59% |
| dashboard_composite | 2x | -99.0% | -1.02 | -99.7% | 49.0% | 2563 | 59% |

### ETHUSDT: development (2020-01-01 00:00+00:00 to 2024-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| momentum_30d_daily | 1x | +2285.8% | 1.34 | -52.8% | 130 |
| momentum_30d_daily | 2x | +1862.7% | 1.28 | -53.1% | 130 |
| above_sma_200d_daily | 1x | +2260.3% | 1.33 | -60.1% | 19 |
| above_sma_200d_daily | 2x | +2193.9% | 1.32 | -60.1% | 19 |
| buy_and_hold | 1x | +2486.2% | 1.20 | -81.3% | 1 |
| buy_and_hold | 2x | +2482.3% | 1.20 | -81.3% | 1 |
| dashboard_composite | 1x | +0.3% | 0.29 | -89.9% | 2134 |
| dashboard_composite | 2x | -95.9% | -0.79 | -99.1% | 2134 |

### ETHUSDT: holdout (2025-01-01 00:00+00:00 to 2025-12-31 23:00+00:00)

| Strategy | Costs | Net return | Sharpe | Max drawdown | Fills |
|---|---|---:|---:|---:|---:|
| momentum_30d_daily | 1x | +98.5% | 1.91 | -26.3% | 18 |
| momentum_30d_daily | 2x | +93.2% | 1.85 | -27.2% | 18 |
| above_sma_200d_daily | 1x | +2.3% | 0.27 | -37.2% | 11 |
| above_sma_200d_daily | 2x | +0.7% | 0.23 | -37.5% | 11 |
| buy_and_hold | 1x | -11.0% | 0.20 | -61.8% | 0 |
| buy_and_hold | 2x | -11.0% | 0.20 | -61.8% | 0 |
| dashboard_composite | 1x | -51.8% | -1.10 | -61.1% | 429 |
| dashboard_composite | 2x | -74.7% | -2.30 | -76.4% | 429 |
