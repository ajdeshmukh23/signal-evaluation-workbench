# Evaluation report: v1_system_test

Period 2020-01 to 2025-12, 1h candles. Costs per side: fee 10 bps, slippage 5 bps (1x). Simulation only; not investment advice.

Config SHA-256 `ef997f806befc55c55a16303634f5064078ac71741f61e0a7af0546ff43c3d7c`  
Result SHA-256 `32c8673715097b0a1428fd6e647050cd3e50b559b80a8d370d8ae49f5e8f60a5`

## BTCUSDT

52577 candles, data SHA-256 `6f675eecee977ddc…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| dashboard_composite | 1x | -79.8% | -0.36 | -92.6% | 49.2% | 2552 | 60% |
| dashboard_composite | 2x | -99.6% | -1.75 | -99.7% | 49.2% | 2552 | 60% |
| dashboard_composite_uncorrected | 1x | -48.2% | -0.04 | -84.3% | 49.5% | 1658 | 57% |
| dashboard_composite_uncorrected | 2x | -95.7% | -0.99 | -98.0% | 49.5% | 1658 | 57% |
| moving_average_crossover | 1x | -20.7% | 0.11 | -76.4% | 49.7% | 1267 | 53% |
| moving_average_crossover | 2x | -88.2% | -0.65 | -94.9% | 49.7% | 1267 | 53% |
| buy_and_hold | 1x | +1119.5% | 0.98 | -77.2% | 50.8% | 1 | 100% |
| buy_and_hold | 2x | +1117.7% | 0.98 | -77.2% | 50.8% | 1 | 100% |

## ETHUSDT

52577 candles, data SHA-256 `c41ed7d7c14e88d3…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| dashboard_composite | 1x | -51.6% | 0.08 | -94.5% | 49.0% | 2563 | 59% |
| dashboard_composite | 2x | -99.0% | -1.02 | -99.7% | 49.0% | 2563 | 59% |
| dashboard_composite_uncorrected | 1x | +317.4% | 0.71 | -86.6% | 49.5% | 1663 | 57% |
| dashboard_composite_uncorrected | 2x | -65.6% | -0.04 | -97.6% | 49.5% | 1663 | 57% |
| moving_average_crossover | 1x | +185.6% | 0.59 | -80.2% | 49.7% | 1237 | 53% |
| moving_average_crossover | 2x | -55.4% | 0.02 | -94.4% | 49.7% | 1237 | 53% |
| buy_and_hold | 1x | +2202.5% | 1.05 | -81.3% | 50.7% | 1 | 100% |
| buy_and_hold | 2x | +2199.0% | 1.05 | -81.3% | 50.7% | 1 | 100% |
