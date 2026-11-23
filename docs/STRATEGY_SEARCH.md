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

### Step 1: development period, 2020–2024 (recorded 2026-11-23, before any 2025 run)

Run `config/runs/strategy_search_dev.json`, result SHA-256 `f7e48e42…b316`. Evidence in `evidence/strategy-search/dev_*`. Net return and Sharpe at 1× costs, ranked by average net return:

| Strategy | BTC return | ETH return | Avg Sharpe | Worst drawdown (BTC / ETH) | Fills |
|---|---:|---:|---:|---|---:|
| momentum_30d_daily | +1,534.9% | +2,285.8% | 1.40 | −48.2% / −52.8% | 260 |
| **buy_and_hold** | **+1,202.0%** | **+2,486.2%** | **1.16** | **−77.2% / −81.3%** | 2 |
| above_sma_200d_daily | +793.1% | +2,260.3% | 1.26 | −64.2% / −60.1% | 52 |
| momentum_90d_daily | +928.9% | +1,271.2% | 1.19 | −57.8% / −69.0% | 128 |
| above_sma_50d_daily | +1,333.0% | +733.8% | 1.21 | −59.8% / −59.2% | 188 |
| momentum_180d_daily | +675.5% | +1,244.6% | 1.11 | −67.6% / −60.1% | 92 |
| above_sma_100d_daily | +1,193.8% | +681.6% | 1.16 | −40.1% / −76.8% | 138 |
| donchian_20d_10d_daily | +622.2% | +1,136.7% | 1.18 | −55.8% / −47.2% | 122 |
| sma_cross_50d_200d_daily | +771.7% | +951.0% | 1.10 | −58.2% / −60.1% | 18 |
| sma_cross_20d_50d_daily | +518.5% | +825.0% | 1.02 | −60.1% / −65.0% | 76 |
| donchian_55d_20d_daily | +751.5% | +488.6% | 1.10 | −43.4% / −57.6% | 58 |
| indicator_ma_cross | +180.6% | +575.7% | 0.83 | −66.4% / −76.6% | 1,803 |
| dashboard_composite_uncorrected | +26.0% | +650.5% | 0.66 | −84.3% / −80.9% | 2,753 |
| indicator_volume | +130.3% | +404.9% | 0.72 | −64.2% / −68.8% | 1,274 |
| indicator_obv | +12.2% | +478.3% | 0.59 | −86.3% / −68.9% | 4,045 |
| moving_average_crossover | +61.6% | +423.9% | 0.66 | −71.0% / −78.0% | 2,093 |
| dashboard_composite | −52.9% | +0.3% | 0.11 | −87.0% / −89.9% | 4,237 |
| indicator_ichimoku | −58.3% | +0.0% | 0.06 | −86.0% / −89.7% | 4,354 |
| indicator_bollinger | −47.8% | −22.9% | 0.12 | −72.1% / −74.9% | 2,134 |
| indicator_fibonacci | −71.1% | −63.7% | −0.05 | −87.8% / −90.1% | 2,554 |
| indicator_rsi | −76.7% | −79.7% | −0.30 | −84.3% / −86.2% | 1,942 |
| indicator_macd | −95.7% | −86.7% | −0.83 | −97.6% / −94.6% | 6,714 |
| indicator_stochastic | −88.3% | −98.5% | −0.87 | −92.8% / −99.1% | 4,048 |

**Development finding.** No strategy beat buy-and-hold on net return on both coins. 30-day momentum beat it on BTC (+1,535% against +1,202%) but not on ETH (+2,286% against +2,486%). It had a higher Sharpe ratio and a much smaller worst drawdown on both coins. The hourly dashboard-indicator strategies traded hundreds to thousands of times; at 2× costs most of them lost most of their value (the exceptions were MA cross alone and volume alone, which lost on BTC and gained on ETH).

*Correction, 2026-11-23:* the first version of this paragraph said that every hourly indicator strategy lost most of its value at 2× costs. That was wrong for MA cross alone and volume alone. The selection below was not affected.

**Selection (applying the rules above, unchanged):**
- **S1, most profitable:** `momentum_30d_daily` (average +1,910.4%).
- **S2, best Sharpe:** `momentum_30d_daily` again (1.40), so the next-highest average Sharpe is also taken: `above_sma_200d_daily` (1.26).

The held-out run tests `momentum_30d_daily`, `above_sma_200d_daily`, `buy_and_hold` and `dashboard_composite`.

### Step 2: held-out year, 2025 (run once, 2026-11-23, after the selection above was pushed in commit `ae20a2c`)

Run `config/runs/strategy_search_holdout.json`, result SHA-256 `318a1208…89d8`, reproduced with `--verify`. Evidence in `evidence/strategy-search/holdout_*`.

| Strategy | Costs | BTC 2025 | ETH 2025 | Sharpe (BTC / ETH) | Worst drawdown (BTC / ETH) | Fills |
|---|---|---:|---:|---|---|---:|
| momentum_30d_daily (S1) | 1× | −2.7% | **+98.5%** | 0.02 / 1.91 | −23.3% / −26.3% | 52 |
| momentum_30d_daily (S1) | 2× | −7.6% | +93.2% | −0.18 / 1.85 | −25.4% / −27.2% | 52 |
| above_sma_200d_daily (S2) | 1× | −17.7% | +2.3% | −0.36 / 0.27 | −34.5% / −37.2% | 28 |
| **buy_and_hold** | 1× | **−6.3%** | **−11.0%** | 0.08 / 0.20 | −34.8% / −61.8% | 0 |
| dashboard_composite | 1× | −57.2% | −51.8% | −2.32 / −1.10 | −60.4% / −61.1% | 878 |

**Result.** By the pre-registered test, **30-day momentum (daily) beat buy-and-hold in the held-out year on both coins at 1× costs**: −2.7% against −6.3% on BTC, and +98.5% against −11.0% on ETH, with a smaller worst drawdown on both. The 200-day trend filter did not: it lost more than buy-and-hold on BTC.

Over the whole of 2020–2025 at 1× costs, 30-day momentum returned +1,490% on BTC (buy-and-hold +1,120%) and +4,635% on ETH (+2,203%). Its worst drawdown was about half of buy-and-hold's (−48% / −53% against −77% / −81%), and it was in the market about 54% of the time.

## How much to trust this

- **The BTC margin is small and depends on costs.** At 2× costs, momentum lost 7.6% on BTC in 2025 against buy-and-hold's 6.3%, so it no longer beat it there. Its BTC Sharpe ratio in 2025 (0.02) was also below buy-and-hold's (0.08).
- **One held-out year, two coins.** Most of the held-out advantage comes from ETH in a single year. That is far too little to show the edge will continue.
- **Development results were mixed.** In 2020–2024 momentum lost to buy-and-hold on ETH; it was chosen for its average, not for beating the benchmark everywhere.
- **Multiple testing.** 22 strategies were compared. The held-out year reduces, but does not remove, the chance that the winner was lucky.
- **What it reliably did** in every period on both coins was cut the worst drawdown sharply: it stays out of the market during long declines.

**Conclusion.** Among the 23 strategies, a simple once-a-day 30-day momentum rule was the only one that was more profitable than buy-and-hold over 2020–2025 and also in the untouched 2025 year (at normal costs). The evidence is suggestive, not conclusive. It is a research result from a simulation, not investment advice.
