# Version 1 system test

Date: 2026-11-22. Branch `release/v1.0.0`. Evidence: [`evidence/system-test-v1/`](../evidence/system-test-v1/).

## Scope

Version 1 is the historical evaluation of the GRAD 695 dashboard's rule-based signals:

| Capability | Module | Requirements |
|---|---|---|
| Compute technical indicators (MACD corrected) | `signal_eval/indicators.py` | FR-1.1, FR-1.2, FR-1.3, FR-2.2 |
| Replay signals on historical data | `signal_eval/backtest.py` | FR-2.1, FR-2.3, FR-4.1 |
| Download and validate market data | `signal_eval/data.py`, `signal_eval/run.py` | FR-3.1, FR-3.2, FR-3.3 |
| Generate performance report | `signal_eval/run.py` | FR-4.2, FR-4.3 |
| Reproduce evaluation run | `signal_eval/run.py` | FR-5.1, FR-5.2, FR-5.3 |

## Test levels

| Level | File | Tests | Data |
|---|---|---:|---|
| Unit: data validation | `tests/test_data.py` | 2 | synthetic |
| Unit: indicators | `tests/test_indicators.py` | 17 | synthetic |
| Unit: backtester and metrics | `tests/test_backtest.py` | 15 | hand-calculated |
| Integration: runner and CLI | `tests/test_run.py` | 31 | synthetic month files |
| System: full Version 1 run | `tests/test_system_v1.py` | 21 | real, 2020-01 to 2025-12 |
| **Total** | | **86** | |

The system tests run only when the real data is cached in `data/raw/` (144 monthly files, about 105,000 candles). CI has no data cache, so CI runs the 65 unit and integration tests and skips the 21 system tests. The system tests are run locally before each release.

## Independent oracles

Each important result is checked against something other than the code under test:

- **Indicators:** `tests/dashboard_oracle.py` is a literal Python port of the dashboard's `TradingIndicators.tsx`. For every candle t it runs the original logic on candles 0..t. The vectorised engine must give the same vote for every indicator on every candle, for three synthetic series and for 80 sampled real candles.
- **Backtester:** hand-calculated ledgers and equity on small series. On the real data, equity is recomputed with a separate per-candle return product (not the backtester's cash-and-units loop) for all 4 strategies × 2 coins × 2 cost levels, matching to 1e-9.
- **Buy-and-hold:** checked against a closed-form formula from the raw prices.
- **Look-ahead:** prefix-invariance tests show that adding or changing later candles never changes earlier votes, positions or equity. Every fill is at least one hour after its signal.
- **Reproducibility:** a rerun reproduces the recorded result SHA-256 (`--verify`, exit code 0).

### Mutation checks

To confirm the tests detect real defects, three faults were injected by hand, run, and then reverted:

| Injected fault | Tests that failed |
|---|---|
| MACD signal line set back to 0 (the baseline defect) | 6 indicator tests |
| Fill at the signal candle's close instead of the next open (look-ahead) | 5 backtester tests |
| No fee charged on sells | 6 system tests |

## Results

All 86 tests passed (`pytest_full.txt`). `--verify` reproduced result SHA-256 `32c86737…f60a5` (`verify.txt`). The full report is in `report.md`. Summary at 1× costs (10 bps fee + 5 bps slippage per side):

| Strategy | BTC net return | ETH net return | Fills (BTC) |
|---|---:|---:|---:|
| Dashboard composite (MACD corrected) | −79.8% | −51.6% | 2,552 |
| Dashboard composite (baseline MACD defect) | −48.2% | +317.4% | 1,658 |
| Moving-average crossover 20/50 | −20.7% | +185.6% | 1,267 |
| Buy-and-hold | +1,119.5% | +2,202.5% | 1 |

## Findings

1. **Data gaps (defect in requirement FR-3.3).** The real data has 31 missing hours in 15 Binance outages (2020-02 to 2023-03), identical for both coins. The original requirement, to abort on any gap, could never pass on real data. It was changed through the change process: gaps must be listed in the run configuration with a reason, and any unlisted gap still aborts. A test removes one listed outage and confirms the run aborts.
2. **The MACD fix changes the signals substantially.** With the corrected signal line the composite trades about 54% more often on BTC (2,552 fills against 1,658), and over this period it performed worse. The fix makes the indicator correct; it does not make the strategy profitable.
3. **No rule-based strategy beat buy-and-hold** on either coin in 2020–2025. At 2× costs every active strategy loses most of its value, so trading costs dominate at this trading frequency.
4. Directional accuracy is 49–51% for all strategies, which is no better than chance.

These results are the baseline that Version 2's machine-learning signals must beat.

## Known limitations

- An open position at the end is valued at the last close without an exit cost.
- The Fibonacci rule uses the dashboard's default 288-candle lookback. The dashboard itself uses whatever candles are loaded.
- EMAs are seeded from the first candle of the run, while the dashboard seeds them from the first loaded candle. This affects only MACD; on real candles the windowed and full-history votes agree for all other indicators.
- Directional accuracy compares the target position at the close of candle t with whether candle t+1 closes above its open.
