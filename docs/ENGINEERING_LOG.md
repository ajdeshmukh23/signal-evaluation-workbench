# Engineering log

## September 14 2026

**Purpose.** Prepare a local CISC 699 starter workspace for the proposed historical evaluation extension of the existing GRAD 695 cryptocurrency dashboard.

**Actual work.** Created a separate workspace with a Node.js command-line entry point, proposal configuration validator, README, environment inventory, design outline, and local backlog. Initialized local Git without creating a remote or changing the original dashboard. The original backend package manifest was read to confirm the existing Node and Express stack. No original dashboard source was copied or edited.

**Verification.** Recorded the local runtime and operating-system architecture. Ran CLI help and validated the example configuration. Checked that a negative fee is rejected. See `../evidence/readiness.txt` for actual output and return codes. These checks cover only the starter's configuration behavior; no market strategy or experimental result has been tested.

**Decisions and assumptions.** Use JavaScript and Node for the starter to stay close to the existing backend. The proposed pilot is one-hour BTCUSD with three comparisons and next-bar simulated execution. The example costs are assumptions for later review, not verified exchange fees. Final data source, history period, parameter definitions, targets, supervisor and late-submission conditions remain unresolved.

**Assistance.** Codex generated this starter and documentation under the student's instruction. Student review and disclosure are pending. No code has been represented as independently student-written.

**Next actions.** Student reviews and completes the assignment explanations; obtain actual instructor guidance; verify baseline rule definitions and permitted historical data; implement and check the evaluation core only after the protocol is established.

## September 14 2026 inventory verification

Read-only system checks confirmed macOS 27.0 build 26A428, arm64 architecture, and 24 GiB of physical memory. Application metadata confirmed installed Visual Studio Code 1.137.0 and Microsoft Word 16.112.4. Updated `ENVIRONMENT.md` to distinguish installed software from verified project execution. The memory query initially encountered a sandbox restriction and succeeded on the authorized retry. No serial numbers, account details, or network configuration were collected.

No project code changed and no additional tests, commits, remotes, data downloads, or uploads were performed. The prior command-line validator checks remain the only execution evidence; student review of the environment description remains pending.

## September 15 2026 baseline copy

**Purpose and work.** Under the student's instruction, preserved a filtered copy of the current GRAD 695 working tree in `baseline/crypto-dashboard/`, separate from the new `src/crypto_eval/` validator. The copy contains 99 regular files totaling 1,755,754 bytes: frontend and backend source, database schema, tests, dependency manifests and lockfiles, deployment configuration and existing documentation. The original `/Users/ajink/crypto-dashboard` was preserved. Existing modified and untracked files are part of this current snapshot; it is not identified as the exact earlier submitted version.

**Provenance.** Every included file was byte-matched to the source, which remained unchanged. `baseline/BASELINE_PROVENANCE.md` describes the boundary; `BASELINE_SHA256SUMS.txt` records file identities and `BASELINE_SOURCE_STATUS.txt` records source working-tree status. The copy excludes original Git internals, `.env`, installed packages, coverage/build/dist output and `.claude` metadata. Legacy local/default deployment configuration and historical reports remain unaudited source material. The known MACD signal-line error is preserved for a separately documented correction.

**Checks performed.** The record in `../evidence/baseline-checks-2026-09-15.txt` reports 18 successful JavaScript syntax checks, seven successful JSON parses, and successful validator help and valid-example commands. The syntax set covers 15 copied backend source files, the frontend Jest configuration and the two new validator files. No TypeScript compilation, frontend/backend build or test suite, dependency installation, app startup, database access or market-data request was performed. No passing application-test count, coverage, backtest result or operational service is claimed.

**Documentation and next steps.** Updated the README, architecture, environment inventory, backlog and ignore rules to separate baseline dependencies from the new validator. The student's current commitment remains 8–10 hours weekly. Next work is to review the copied dependency/test configuration, verify the baseline's relevant behavior, define corrected indicators, establish permitted historical data and implement the evaluation module. Copying the existing application does not complete those tasks.

**Assistance.** Codex assisted the copy, local checks and documentation. Student review, independent verification and disclosure remain required.

**Assignment package alignment.** Synchronized both assignment packages with the same baseline, generated configuration validator, 8–10-hour commitment and unknown-supervisor status. Updated the shared README and requirements map and created a separate A02 completion checklist. A01's September 15 Word revision passed native review at nine pages. The revised A02 proposal and brief passed native Word Print Layout review at 100%, at seven pages and one page. Both ZIPs were refreshed and checked for integrity, manifest hashes and current-file identity; matching extracted folders were verified. Previous package snapshots are preserved under the root archive directory. The required student recording, independent content/source/code review and actual feedback remain open. This documentation update introduced no new application tests, runtime results, uploads or approval claims.

## September 27 2026 scope update and GitHub setup

**Scope.** Project direction updated from historical evaluation of rule-based signals only to a two-stage project: (1) fix indicators and replay rule-based signals with realistic costs; (2) compare ML signal models (logistic regression, LightGBM, LSTM stretch) under walk-forward evaluation. Scope set to BTC/USDT and ETH/USDT, 1-hour candles, 2020–2026. Success criteria: beats buy-and-hold and MA crossover on Sharpe after fees; drawdown ≥25% smaller than buy-and-hold; ≥53% directional accuracy; held-out Sharpe ≥½ development Sharpe, positive at 2× costs, reproducible.

**Work.** Added the Python `evaluation/` module (Binance archive downloader, data-quality report, 2 unit tests) in a Python 3.13 virtual environment (pyenv 3.12 install is broken). Downloaded and validated January 2024 BTCUSDT and ETHUSDT: 744 rows each, no gaps, duplicates or invalid OHLC rows (`evidence/python-starter-2026-09-27.txt`). Redrew the context diagram (`docs/diagrams/context.png`). First commit, pushed to public GitHub repo `ajdeshmukh23/cisc699-crypto-signal-evaluation`; created 10 issues by hard stop. Found a hardcoded JWT fallback secret in the baseline backend (issue #9).

**Assistance.** Claude (Claude Code) assisted with the Python starter, diagram, GitHub setup and documentation.

## November 22 2026 CISC 594 repository and change control

**Context.** No project work was done between September 27 and November 22. This entry starts the CISC 594 record.

**Work.** Created the private GitHub repository `ajdeshmukh23/signal-evaluation-workbench` and imported the September 27 workspace unchanged as the first commit. On branch `docs/cisc594-change-control`: rewrote the README for CISC 594 and its two-version plan, added the change-control process (`CONTRIBUTING.md`), a changelog and a pull request template, and split Python dependencies into core (`requirements.txt`) and Version 2 (`requirements-ml.txt`).

**Verification.** In a fresh Python 3.13 virtual environment with the core requirements, `python -m pytest -q` passed 2 tests. `node src/crypto_eval/cli.js validate config/proposal.example.json` exited 0 on Node 26.9 (the project pins Node 24 in `.nvmrc`). No indicator, backtester or model code exists yet.

**Assistance.** Anthropic Claude drafted the documents and ran the commands under the student's instruction.

## November 22 2026 Version 1 build and system test

**Work.** Built Version 1 through issues #6–#9 on branches `feat/indicator-engine`, `feat/backtester`, `feat/run-config-report` and `release/v1.0.0`: indicator engine with the MACD fix, backtester, runner with data-quality checks and reproducibility hashes, and the system-test configuration.

**Testing.** 86 tests: 65 unit and integration tests, plus 21 system tests on real data (2020–2025, 105,154 candles). Oracles independent of the code under test: a literal port of the dashboard's TypeScript, hand-calculated ledgers, and a second equity formulation. Three injected faults (MACD defect, same-candle fill, missing sell fee) were each caught and then reverted. `--verify` reproduced the result hash. Details in `docs/SYSTEM_TEST_V1.md`.

**Change request.** Requirement FR-3.3 changed after the data-quality check found 31 missing hours in 15 Binance outages; recorded in `CHANGELOG.md` under Scope changes.

**Assistance.** Anthropic Claude wrote the code and tests with the student and ran the checks under the student's instruction.

## November 22 2026 results dashboard (v1.1.0)

**Work.** Issue #14 on branch `feat/results-dashboard`: the runner keeps daily close and equity series (excluded from the result hash, so the v1 hash is unchanged) and writes a self-contained `dashboard.html`; `signal_eval/dashboard.py` builds it.

**Testing.** 10 new tests (96 in total, all passing). Checked by hand in a browser at desktop and phone widths, in light and dark mode: symbol, cost and scale controls, hover tooltip, figures against `results.json`, no console errors. Two defects were found and fixed before release: a quoting error that stopped the page script (now covered by a test that parses the script with Node) and an unescaped run name in the page title (found by the escaping test).

**Assistance.** Anthropic Claude wrote the dashboard and tests with the student.

## November 23 2026 more strategies and strategy search (v1.2.0)

**Work.** Issue #18 on branch `feat/more-strategies`: 19 new rule-based strategies, window metrics and named periods, and a multi-strategy dashboard. The search protocol (`docs/STRATEGY_SEARCH.md`) and development config were committed and pushed before any new strategy was run (commit `b3d3e56`); the development ranking and frozen selection were pushed before the 2025 run (commit `ae20a2c`).

**Testing.** 154 tests pass: hand-worked examples for each new rule family, once-a-day fills only at 00:00, prefix invariance for all 23 strategies, window metrics that compound exactly to the full period, and the independent real-data equity check for every strategy. The Version 1 result hash is unchanged. A new test found that time-zone-less period dates raised an error; fixed.

**Result.** 30-day momentum (daily) beat buy-and-hold in the held-out 2025 year on both coins at 1× costs, but not on BTC at 2× costs; caveats in the search document. A wrong sentence in the development write-up was corrected in place with a dated note.

**Assistance.** Anthropic Claude wrote the code, tests and analysis with the student.

## November 23 2026 Version 2: machine-learning signals (v2.0.0)

**Work.** Issues #15 and #16 on branch `feat/ml-signals`: `signal_eval/ml.py` (features, labels, quarterly walk-forward, leakage check), four ML strategies, model-accuracy reporting and a held-out guard in the runner, CI installing the ML requirements. The LSTM stretch goal was dropped and recorded as a scope change.

**Protocol.** `docs/V2_ML_PROTOCOL.md` was pushed before the development run (`60b89d0`); the development results and frozen held-out config were pushed before 2025 was evaluated (`9812ff5`). The protocol discloses one earlier sanity run on BTC 2020–2024 and that real-data invariant tests touched 2025 without any performance figures being viewed.

**Testing.** 185 tests pass, including 23 new ML tests (planted-pattern learning, random-walk leakage canary, fold spy, determinism, prefix invariance, held-out guard). All five saved runs reproduce. Extra checks: a reversal rule explains the hourly accuracy; a shuffled-label control scores at chance; the development period inside the held-out run matches the development run exactly.

**Result.** No ML model met the success criteria (`docs/SYSTEM_TEST_V2.md`).

**Assistance.** Anthropic Claude wrote the code, tests and analysis with the student.
