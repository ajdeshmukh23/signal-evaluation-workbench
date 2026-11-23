# Evaluation report: strategy_search_dev

Period 2020-01 to 2024-12, 1h candles. Costs per side: fee 10 bps, slippage 5 bps (1x). Simulation only; not investment advice.

Config SHA-256 `575d917ab94179f67f9d903ab5a9722a57bf34230dc2760788a5804b15c41e7a`  
Result SHA-256 `f7e48e4204c11cb9acc5afed8c070e2dde08fc4c7b2634132ff27eec2258b316`

## BTCUSDT

43817 candles, data SHA-256 `3b7d588e1340768b…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| dashboard_composite | 1x | -52.9% | -0.08 | -87.0% | 49.3% | 2103 | 60% |
| dashboard_composite | 2x | -98.0% | -1.40 | -98.5% | 49.3% | 2103 | 60% |
| dashboard_composite_uncorrected | 1x | +26.0% | 0.33 | -84.3% | 49.6% | 1371 | 57% |
| dashboard_composite_uncorrected | 2x | -83.9% | -0.58 | -94.3% | 49.6% | 1371 | 57% |
| moving_average_crossover | 1x | +61.6% | 0.44 | -71.0% | 49.8% | 1065 | 53% |
| moving_average_crossover | 2x | -67.3% | -0.30 | -88.3% | 49.8% | 1065 | 53% |
| buy_and_hold | 1x | +1202.0% | 1.11 | -77.2% | 50.9% | 1 | 100% |
| buy_and_hold | 2x | +1200.0% | 1.11 | -77.2% | 50.9% | 1 | 100% |
| indicator_rsi | 1x | -76.7% | -0.36 | -84.3% | 50.4% | 952 | 45% |
| indicator_rsi | 2x | -94.4% | -0.96 | -95.2% | 50.4% | 952 | 45% |
| indicator_ma_cross | 1x | +180.6% | 0.69 | -66.4% | 49.8% | 889 | 53% |
| indicator_ma_cross | 2x | -26.2% | 0.08 | -80.3% | 49.8% | 889 | 53% |
| indicator_macd | 1x | -95.7% | -1.19 | -97.6% | 48.0% | 3326 | 49% |
| indicator_macd | 2x | -100.0% | -3.40 | -100.0% | 48.0% | 3326 | 49% |
| indicator_bollinger | 1x | -47.8% | -0.00 | -72.1% | 51.1% | 1056 | 48% |
| indicator_bollinger | 2x | -89.3% | -0.63 | -90.6% | 51.1% | 1056 | 48% |
| indicator_volume | 1x | +130.3% | 0.59 | -64.2% | 49.9% | 604 | 48% |
| indicator_volume | 2x | -7.0% | 0.20 | -74.8% | 49.9% | 604 | 48% |
| indicator_stochastic | 1x | -88.3% | -0.65 | -92.8% | 51.8% | 2053 | 45% |
| indicator_stochastic | 2x | -99.5% | -1.93 | -99.5% | 51.8% | 2053 | 45% |
| indicator_fibonacci | 1x | -71.1% | -0.16 | -87.8% | 50.6% | 1257 | 68% |
| indicator_fibonacci | 2x | -95.6% | -0.82 | -96.4% | 50.6% | 1257 | 68% |
| indicator_ichimoku | 1x | -58.3% | -0.16 | -86.0% | 48.5% | 2182 | 55% |
| indicator_ichimoku | 2x | -98.4% | -1.61 | -98.6% | 48.5% | 2182 | 55% |
| indicator_obv | 1x | +12.2% | 0.27 | -86.3% | 49.4% | 2031 | 51% |
| indicator_obv | 2x | -94.7% | -1.10 | -98.2% | 49.4% | 2031 | 51% |
| sma_cross_20d_50d_daily | 1x | +518.5% | 1.02 | -60.1% | 50.4% | 39 | 55% |
| sma_cross_20d_50d_daily | 2x | +483.3% | 0.99 | -61.4% | 50.4% | 39 | 55% |
| sma_cross_50d_200d_daily | 1x | +771.7% | 1.14 | -58.2% | 50.3% | 9 | 56% |
| sma_cross_50d_200d_daily | 2x | +760.0% | 1.14 | -58.5% | 50.3% | 9 | 56% |
| above_sma_50d_daily | 1x | +1333.0% | 1.41 | -59.8% | 50.4% | 82 | 54% |
| above_sma_50d_daily | 2x | +1167.0% | 1.35 | -61.1% | 50.4% | 82 | 54% |
| above_sma_100d_daily | 1x | +1193.8% | 1.34 | -40.1% | 50.4% | 59 | 59% |
| above_sma_100d_daily | 2x | +1084.1% | 1.30 | -41.0% | 50.4% | 59 | 59% |
| above_sma_200d_daily | 1x | +793.1% | 1.19 | -64.2% | 50.5% | 33 | 55% |
| above_sma_200d_daily | 2x | +749.9% | 1.17 | -65.2% | 50.5% | 33 | 55% |
| donchian_20d_10d_daily | 1x | +622.2% | 1.16 | -55.8% | 50.5% | 64 | 46% |
| donchian_20d_10d_daily | 2x | +556.1% | 1.12 | -57.0% | 50.5% | 64 | 46% |
| donchian_55d_20d_daily | 1x | +751.5% | 1.24 | -43.4% | 50.4% | 26 | 44% |
| donchian_55d_20d_daily | 2x | +718.9% | 1.22 | -44.2% | 50.4% | 26 | 44% |
| momentum_30d_daily | 1x | +1534.9% | 1.45 | -48.2% | 50.6% | 130 | 56% |
| momentum_30d_daily | 2x | +1245.0% | 1.37 | -51.0% | 50.6% | 130 | 56% |
| momentum_90d_daily | 1x | +928.9% | 1.25 | -57.8% | 50.4% | 67 | 59% |
| momentum_90d_daily | 2x | +830.5% | 1.20 | -59.1% | 50.4% | 67 | 59% |
| momentum_180d_daily | 1x | +675.5% | 1.08 | -67.6% | 50.4% | 33 | 61% |
| momentum_180d_daily | 2x | +638.0% | 1.06 | -68.7% | 50.4% | 33 | 61% |

## ETHUSDT

43817 candles, data SHA-256 `35ce4a86c37d93a0…`. Quality: sorted=True, duplicates=0, bad OHLC=0, missing=31 (all 31 accepted as listed exchange outages).

| Strategy | Costs | Net return | Sharpe | Max drawdown | Dir. accuracy | Fills | Exposure |
|---|---|---:|---:|---:|---:|---:|---:|
| dashboard_composite | 1x | +0.3% | 0.29 | -89.9% | 48.9% | 2134 | 59% |
| dashboard_composite | 2x | -95.9% | -0.79 | -99.1% | 48.9% | 2134 | 59% |
| dashboard_composite_uncorrected | 1x | +650.5% | 0.99 | -80.9% | 49.6% | 1382 | 57% |
| dashboard_composite_uncorrected | 2x | -5.8% | 0.26 | -94.7% | 49.6% | 1382 | 57% |
| moving_average_crossover | 1x | +423.9% | 0.88 | -78.0% | 49.9% | 1028 | 53% |
| moving_average_crossover | 2x | +11.9% | 0.32 | -87.8% | 49.9% | 1028 | 53% |
| buy_and_hold | 1x | +2486.2% | 1.20 | -81.3% | 50.7% | 1 | 100% |
| buy_and_hold | 2x | +2482.3% | 1.20 | -81.3% | 50.7% | 1 | 100% |
| indicator_rsi | 1x | -79.7% | -0.23 | -86.2% | 50.5% | 990 | 45% |
| indicator_rsi | 2x | -95.4% | -0.72 | -96.7% | 50.5% | 990 | 45% |
| indicator_ma_cross | 1x | +575.7% | 0.97 | -76.6% | 49.8% | 914 | 53% |
| indicator_ma_cross | 2x | +71.3% | 0.47 | -87.7% | 49.8% | 914 | 53% |
| indicator_macd | 1x | -86.7% | -0.46 | -94.6% | 48.0% | 3388 | 50% |
| indicator_macd | 2x | -99.9% | -2.30 | -99.9% | 48.0% | 3388 | 50% |
| indicator_bollinger | 1x | -22.9% | 0.24 | -74.9% | 51.3% | 1078 | 51% |
| indicator_bollinger | 2x | -84.7% | -0.26 | -91.1% | 51.3% | 1078 | 51% |
| indicator_volume | 1x | +404.9% | 0.84 | -68.8% | 50.1% | 670 | 53% |
| indicator_volume | 2x | +84.6% | 0.51 | -76.5% | 50.1% | 670 | 53% |
| indicator_stochastic | 1x | -98.5% | -1.09 | -99.1% | 51.5% | 1995 | 45% |
| indicator_stochastic | 2x | -99.9% | -2.08 | -99.9% | 51.5% | 1995 | 45% |
| indicator_fibonacci | 1x | -63.7% | 0.06 | -90.1% | 50.5% | 1297 | 68% |
| indicator_fibonacci | 2x | -94.8% | -0.49 | -96.8% | 50.5% | 1297 | 68% |
| indicator_ichimoku | 1x | +0.0% | 0.28 | -89.7% | 48.7% | 2172 | 56% |
| indicator_ichimoku | 2x | -96.2% | -0.86 | -99.0% | 48.7% | 2172 | 56% |
| indicator_obv | 1x | +478.3% | 0.91 | -68.9% | 49.1% | 2014 | 50% |
| indicator_obv | 2x | -71.9% | -0.19 | -95.9% | 49.1% | 2014 | 50% |
| sma_cross_20d_50d_daily | 1x | +825.0% | 1.02 | -65.0% | 50.4% | 37 | 55% |
| sma_cross_20d_50d_daily | 2x | +775.0% | 1.00 | -65.0% | 50.4% | 37 | 55% |
| sma_cross_50d_200d_daily | 1x | +951.0% | 1.06 | -60.1% | 50.5% | 9 | 57% |
| sma_cross_50d_200d_daily | 2x | +936.8% | 1.06 | -60.1% | 50.5% | 9 | 57% |
| above_sma_50d_daily | 1x | +733.8% | 1.02 | -59.2% | 50.4% | 106 | 55% |
| above_sma_50d_daily | 2x | +611.1% | 0.96 | -61.3% | 50.4% | 106 | 55% |
| above_sma_100d_daily | 1x | +681.6% | 0.97 | -76.8% | 50.6% | 79 | 62% |
| above_sma_100d_daily | 2x | +594.1% | 0.93 | -78.0% | 50.6% | 79 | 62% |
| above_sma_200d_daily | 1x | +2260.3% | 1.33 | -60.1% | 50.7% | 19 | 58% |
| above_sma_200d_daily | 2x | +2193.9% | 1.32 | -60.1% | 50.7% | 19 | 58% |
| donchian_20d_10d_daily | 1x | +1136.7% | 1.21 | -47.2% | 50.4% | 58 | 44% |
| donchian_20d_10d_daily | 2x | +1033.5% | 1.17 | -47.8% | 50.4% | 58 | 44% |
| donchian_55d_20d_daily | 1x | +488.6% | 0.96 | -57.6% | 50.3% | 32 | 37% |
| donchian_55d_20d_daily | 2x | +461.0% | 0.94 | -58.5% | 50.3% | 32 | 37% |
| momentum_30d_daily | 1x | +2285.8% | 1.34 | -52.8% | 50.6% | 130 | 57% |
| momentum_30d_daily | 2x | +1862.7% | 1.28 | -53.1% | 50.6% | 130 | 57% |
| momentum_90d_daily | 1x | +1271.2% | 1.14 | -69.0% | 50.5% | 61 | 61% |
| momentum_90d_daily | 2x | +1151.2% | 1.11 | -69.4% | 50.5% | 61 | 61% |
| momentum_180d_daily | 1x | +1244.6% | 1.14 | -60.1% | 50.7% | 59 | 62% |
| momentum_180d_daily | 2x | +1130.6% | 1.11 | -60.1% | 50.7% | 59 | 62% |
