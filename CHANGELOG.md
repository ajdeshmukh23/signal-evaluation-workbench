# Changelog

All notable changes are listed here. Format based on [Keep a Changelog](https://keepachangelog.com/); versions follow semantic versioning (see `CONTRIBUTING.md`).

## [Unreleased]

Nothing yet.

## [2.0.0] — 2026-11-23

Version 2: machine-learning signals. System test: `docs/SYSTEM_TEST_V2.md`; protocol and results: `docs/V2_ML_PROTOCOL.md`.

### Added
- `signal_eval/ml.py` (#15): 35 causal features, hourly and daily labels, quarterly walk-forward training with a label-horizon embargo and `LeakageError`; logistic regression and LightGBM with fixed, deterministic settings. Strategies `ml_logreg_hourly`, `ml_lgbm_hourly`, `ml_logreg_daily`, `ml_lgbm_daily`.
- Runner: model accuracy per period; refuses held-out data unless the config sets `protocol_frozen` (FR-6.2).
- 23 ML tests, including a planted-pattern learning test and a random-walk leakage canary. 185 tests in total.
- Pre-registered development and held-out runs (`config/runs/v2_ml_*.json`); evidence in `evidence/v2-ml/`.

### Result
- No ML model met the proposal's success criteria. The hourly models' 54% development accuracy (mostly short-term reversal) fell to about 52.6% in 2025 and lost almost everything to trading costs. The daily models were at chance in development and lost money on BTC in 2025. The rule-based 30-day momentum strategy (v1.2.0) remains the best out-of-sample result.

### Changed
- Empty trade ledgers keep datetime column types.
- CI installs `requirements-ml.txt`.

## [1.2.0] — 2026-11-23

### Added
- 19 more strategies (#18): each dashboard indicator traded on its own; SMA crosses (20d/50d, 50d/200d), trend filters (above SMA 50d/100d/200d), Donchian breakouts (20d/10d, 55d/20d) and time-series momentum (30d/90d/180d) with once-a-day decisions. 23 in total.
- Metrics for a date window and named `periods` in run configurations (e.g. development and held-out).
- Dashboard: period selector, every strategy ranked against buy-and-hold, toggleable legend with distinct colours for the shown lines.
- Pre-registered strategy search (`docs/STRATEGY_SEARCH.md`): selection on 2020–2024, one held-out test on 2025. Result: 30-day momentum beat buy-and-hold in 2025 on both coins at 1× costs (not on BTC at 2×). Evidence in `evidence/strategy-search/`.

### Fixed
- Period dates without a time zone are treated as UTC (previously raised a comparison error; found by a new test).

## [1.1.0] — 2026-11-22

### Added
- Results dashboard (#14): every run writes `series.json` (daily close and equity, excluded from the result hash) and a self-contained `dashboard.html` with equity and drawdown charts, metrics at 1× and 2× costs, and data-quality and hash details. `python -m signal_eval.dashboard <results dir>` rebuilds it.
- Tests for the dashboard, including a check that the page's script parses and that run names are escaped.

### Fixed
- Found by the new tests before release: a run name containing `</script>` was not escaped in the page title.

## [1.0.0] — 2026-11-22

Version 1: historical evaluation of the dashboard's rule-based signals. System test: 86/86 tests passed on real BTCUSDT and ETHUSDT data, 2020–2025 (`docs/SYSTEM_TEST_V1.md`).

### Added
- Indicator engine porting the dashboard's ten indicators and composite vote, computed per candle from past data only, with the MACD signal-line defect fixed (#6).
- Backtester: next-candle-open execution, fee and slippage on every fill, ledger, look-ahead guard; metrics: net return, Sharpe, max drawdown, directional accuracy, fills, exposure (#7).
- Runner: JSON run configurations, data-quality abort, 1× and 2× cost reporting, SHA-256 hashes of inputs and results, `--verify` reproducibility check (#8).
- System-test configuration `config/runs/v1_system_test.json`, real-data system tests and evidence in `evidence/system-test-v1/` (#9).

## [0.1.0] — 2026-11-22

Workspace baseline for CISC 594: change control and CI in place. No Version 1 features yet; `v1.0.0` is reserved for the system-tested Version 1.

### Added
- CISC 594 README with the two-version plan.
- Change-control process (`CONTRIBUTING.md`), this changelog and a pull request template.
- `evaluation/requirements-ml.txt` for Version 2 dependencies.
- CI workflow (#3): Python tests, configuration validator and baseline checksum check on every push and pull request.

### Changed
- `evaluation/requirements.txt` now holds only the core dependencies needed for Version 1; CI installs from it.

## Initial import — 2026-11-22

- Imported the CISC 699 Week 1 workspace (`ajdeshmukh23/cisc699-crypto-signal-evaluation@2b1da95`, 2026-09-27) unchanged, including the GRAD 695 dashboard baseline. Prior work, not new for CISC 594.

## Scope changes

- **2026-11-22, requirement FR-3.3 (#8).** "Abort on any missing candle" changed to "abort on any missing candle not listed in the run configuration's `accepted_gaps`, each with a reason". Reason: the real Binance archive has 31 missing hours in 15 exchange-wide outages (2020–2023), so the original requirement could never pass. Unlisted gaps, duplicates, unsorted data and invalid OHLC still abort the run.
- **2026-11-22, data period.** Version 1 is tested on 2020-01 to 2025-12, the last complete year; the proposal said 2020–2026.

- **2026-11-23, LSTM dropped (#15).** The proposal listed an LSTM as a stretch goal. Version 2 uses logistic regression and LightGBM only; `torch` was removed from `requirements-ml.txt`. Reason: time before the deadline, and the two tree/linear models already answer the proposal's question.

Scope otherwise as proposed: BTC/USDT and ETH/USDT, 1-hour candles.
