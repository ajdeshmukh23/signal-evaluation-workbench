# Change control

This repository is the configuration baseline for the Signal Evaluation Workbench. Every change to `main` goes through the steps below so each change can be traced from request to release.

## Configuration items

| Item | Location | Notes |
|---|---|---|
| Source code | `evaluation/`, `src/` | New work for CISC 594 |
| Baseline dashboard | `baseline/` | Prior work; files must match `BASELINE_SHA256SUMS.txt`. Corrections are made in `evaluation/`, never by editing the baseline in place |
| Run configurations | `config/` | A saved configuration must reproduce identical results |
| Dependencies | `evaluation/requirements*.txt`, `package.json`, `.nvmrc` | Version bounds are changed only through a pull request |
| CI workflow | `.github/workflows/` | Changes need a passing run on the pull request itself |
| Documentation | `README.md`, `docs/`, `CHANGELOG.md` | Updated in the same pull request as the change they describe |

Data downloads (`data/raw/`, `data/processed/`) and results are generated, not versioned.

## Process

1. **Request.** Open a GitHub issue describing the change and, if it affects a tracked risk, the risk ID from the risk register.
2. **Branch.** Create a branch from `main` named `<type>/<short-description>`, where type is `feat`, `fix`, `test`, `docs`, `ci` or `chore`.
3. **Commit.** Make small commits with an imperative subject line. Reference the issue (`Refs #12`).
4. **Pull request.** Open a pull request into `main` using the template. CI must pass: Python tests and the configuration validator.
5. **Review and merge.** Review the diff against the checklist in the template, then merge. Direct pushes to `main` are not used after the initial import.
6. **Release.** When a version's system test passes, update `CHANGELOG.md`, tag the merge commit (`git tag -a vX.Y.Z`) and publish a GitHub release.

## Versioning

Tags follow semantic versioning. `v1.0.0` is reserved for the completed and system-tested Version 1 (historical evaluation); `v2.0.0` for Version 2 (machine-learning signals). `v0.x.y` tags mark milestones before v1.

## Scope changes

A change to the agreed scope (assets, candle interval, date range, success criteria or version contents) is recorded in `CHANGELOG.md` under "Scope changes" with the date and reason, in the same pull request that makes it.
