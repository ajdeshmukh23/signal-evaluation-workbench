# Strategy search: is any strategy more profitable than buy-and-hold?

Issue #18. This protocol was written and committed **before** any of the new strategies were run on any data, and before any 2025 data was used for selection. Its git commit is the evidence of that order.

## Why a protocol

Trying many strategies on the same data and reporting the best one finds luck as often as skill (risk R-06, overfitting). To limit that:

1. All candidates and their parameters are fixed in advance. The parameters are standard textbook values; none were tuned.
2. Candidates are compared only on a **development period**.
3. The selected strategies are tested once on a **held-out period** that played no part in choosing them.
4. Every candidate's result is reported, not just the winner's.

## Candidates (23 strategies, `signal_eval/backtest.py`)

| Family | Strategies | Decisions |
|---|---|---|
| Version 1 | dashboard composite (MACD fixed and baseline), MA crossover 20/50 hours, buy-and-hold | hourly |
| Dashboard indicators alone | RSI, MA cross, MACD, Bollinger, volume, stochastic, Fibonacci, Ichimoku, OBV: BUY → long, SELL → flat, NEUTRAL → hold | hourly |
| Moving-average cross | SMA 20d/50d, SMA 50d/200d ("golden cross") | once a day |
| Trend filter | close above SMA 50d, 100d, 200d | once a day |
| Breakout | Donchian 20d/10d, 55d/20d (long above the prior N-day high, flat below the prior M-day low) | once a day |
| Time-series momentum | close above its level 30d, 90d, 180d ago | once a day |

"Once a day" means the target is decided at the 23:00 UTC candle and filled at the 00:00 open. Long-horizon rules otherwise flip back and forth around their threshold every hour and pay costs each time. All strategies are long-only or flat, with the same costs as Version 1 (10 bps fee + 5 bps slippage per side; 2× also reported).

## Periods

- **Development:** 2020-01-01 to 2024-12-31, BTCUSDT and ETHUSDT. Run configuration `config/runs/strategy_search_dev.json`, which loads no 2025 data.
- **Held-out:** 2025-01-01 to 2025-12-31. Used once, after the selection below has been committed.

## Selection rules (fixed before any results)

From the 22 candidates other than buy-and-hold, at 1× costs on the development period:

- **S1, most profitable:** the highest average net return across BTC and ETH.
- **S2, best risk-adjusted:** the highest average Sharpe ratio across BTC and ETH. If S2 is the same strategy as S1, the strategy with the next-highest average Sharpe is also taken.

A strategy **beats buy-and-hold** in a period if its net return is higher than buy-and-hold's on **both** coins at 1× costs. Sharpe ratio, maximum drawdown and 2× costs are reported alongside.

## Held-out test

Run `config/runs/strategy_search_holdout.json`, covering 2020-01 to 2025-12 with the development and held-out periods reported separately. The strategies are S1, S2, buy-and-hold and the dashboard composite. Indicators may warm up on earlier data, because every rule only uses past candles.

The search is a success only if a selected strategy beats buy-and-hold in the **held-out** period. A development-period win alone is not evidence: with 22 candidates, one of them beating the benchmark by chance is likely.

## Results

Recorded below after each step.
