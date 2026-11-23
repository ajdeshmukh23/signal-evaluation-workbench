# Version 2 system test

Date: 2026-11-23. Branch `feat/ml-signals`. Protocol and results: [`docs/V2_ML_PROTOCOL.md`](V2_ML_PROTOCOL.md). Evidence: [`evidence/v2-ml/`](../evidence/v2-ml/).

## Scope

Version 2 adds machine-learning signals (`signal_eval/ml.py`) to Version 1:
- **Models:** logistic regression and LightGBM, each predicting hourly and daily.
- **Training:** quarterly walk-forward with a label-horizon embargo.
- **Guards:** a leakage check (FR-6.1, FR-6.3) and a held-out guard (FR-6.2).

## Regression

The full Version 1 and 1.x suite was rerun unchanged. All three earlier saved runs reproduce their recorded result hashes:

| Run | Result SHA-256 |
|---|---|
| `v1_system_test` | `32c86737…f60a5` |
| `strategy_search_dev` | `f7e48e42…b316` |
| `strategy_search_holdout` | `318a1208…89d8` |

So adding Version 2 did not change any Version 1 result.

## New tests (`tests/test_ml.py`, 23 tests)

| Test | What it shows |
|---|---|
| Hand-worked labels (hourly and daily) | Label and known-at times are correct |
| Feature prefix invariance | Features use past candles only |
| `check_fold` raises on label and sample overlap | FR-6.3 |
| Fold spy on 3 quarterly folds | Every training label is known before its test window (FR-6.1) |
| Planted-pattern learning | The models really learn when there is something to learn (71–76% on planted data) |
| Random-walk leakage canary | Accuracy stays at chance (about 51%) when there is nothing to learn; leakage would push it toward 100% |
| Determinism | Two training runs give identical predictions |
| Target prefix invariance, daily decisions only at 23:00 | No look-ahead; behaviour as specified |
| Held-out guard | The runner refuses 2025 data unless `protocol_frozen` (FR-6.2) |
| Runner model accuracy per period | Reporting works |

The real-data system tests (`tests/test_system_v1.py`) now also cover the four ML strategies on 2020–2025: equity matches an independent formulation, there is no look-ahead, and fills come after signals.

**Total: 185 tests, all passing locally** (`evidence/v2-ml/pytest_full.txt`). CI installs `requirements-ml.txt` and runs everything except the real-data system tests, which need the local data cache.

## Additional checks on the real-data results

- **Short-term reversal:** a trivial "next hourly candle reverses the last one" rule explains most of the hourly models' 54% development accuracy.
- **Shuffled-label control:** a model trained on shuffled labels scores at chance (51.3% / 50.4%).
- **Consistency between runs:** the development period inside the held-out run equals the development run exactly on every trading metric.
- **Reproducibility:** both Version 2 runs reproduce with `--verify`.

## Result

The system works as specified, and no defects are open. As a trading signal, ML failed the proposal's success criteria (see the protocol). That is a valid, reported finding, not a defect.
