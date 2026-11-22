# Signal Evaluation Workbench

CISC 594 Software Testing Principles & Techniques (Fall 2026), Harrisburg University — Ajinkya Deshmukh

Retail crypto dashboards show BUY / SELL / HOLD signals but rarely show how those signals would have performed. This system answers two questions for a signal: how would it have performed after trading costs, and is there a better one? Simulation only — no orders, no real money, not investment advice.

## Versions

| Version | Capability | Status |
|---|---|---|
| **v1 — Historical evaluation** | Corrected indicator engine (fixes the baseline MACD signal line), candle-by-candle backtester with fees, slippage and next-candle execution, performance report against buy-and-hold and a moving-average crossover, reproducible run configurations | Released `v1.0.0` (2026-11-22), see [system test](docs/SYSTEM_TEST_V1.md) |
| **v2 — Machine-learning signals** | Logistic regression and LightGBM models trained on indicator features (LSTM stretch goal), walk-forward evaluation, ranking against the v1 rule-based signals | Not started |

Each version is built, fully system tested and tagged (`v1.0.0`, `v2.0.0`) before the next begins. `v0.x` tags mark workspace milestones before v1 is complete.

Scope: BTC/USDT and ETH/USDT, 1-hour candles, 2020–2026, Binance public data archive.

## Repository layout

```
baseline/crypto-dashboard/   GRAD 695 dashboard (prior work, preserved with checksums)
evaluation/                  Python module: data, indicators, backtester, models (new work)
src/crypto_eval/             Run-configuration validator (Node)
config/                      Run configurations
docs/                        Architecture, environment, backlog, engineering log, diagrams
evidence/                    Saved output from checks
.github/                     CI workflow and pull request template
```

## Quick start

```sh
cd evaluation
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # core: data, backtester, tests
python -m pytest -q
python -m signal_eval.data BTCUSDT 2024-01   # download one month + quality report
```

Version 2 adds `pip install -r requirements-ml.txt`.

Run an evaluation (downloads monthly data into `data/raw/` on first use):

```sh
python -m signal_eval.run ../config/runs/v1_system_test.json            # writes results/<name>/results.json and report.md
python -m signal_eval.run ../config/runs/v1_system_test.json --verify   # rerun and compare the recorded result hash
```

`python -m pytest` runs 65 unit and integration tests, plus 21 system tests when the real data is cached.

Configuration validator (Node 24):

```sh
node src/crypto_eval/cli.js validate config/proposal.example.json
```

## Configuration management

All changes follow the process in [CONTRIBUTING.md](CONTRIBUTING.md): an issue, a branch, a pull request that passes CI, then a merge to `main`. Releases are listed in [CHANGELOG.md](CHANGELOG.md).

## Prior work and AI use

The first commit imports prior work unchanged: the CISC 699 Week 1 workspace (September 2026), which preserves my GRAD 695 dashboard under `baseline/` (see `baseline/BASELINE_PROVENANCE.md`). Work for CISC 594 starts after that commit. AI assistance (OpenAI Codex, Anthropic Claude) is disclosed in `docs/ENGINEERING_LOG.md`.

*Educational project. Not investment advice.*
