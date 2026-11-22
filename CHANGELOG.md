# Changelog

All notable changes are listed here. Format based on [Keep a Changelog](https://keepachangelog.com/); versions follow semantic versioning (see `CONTRIBUTING.md`).

## [Unreleased]

Nothing yet.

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

None yet. Scope as proposed: BTC/USDT and ETH/USDT, 1-hour candles, 2020–2026.
