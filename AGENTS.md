# Grid Horizons — Agent and Contributor Operating Guide

This file is the repository-level operating contract for coding agents and contributors working in `thepianistdirector/grid-horizons`.

## Purpose, 12-month vision, and owner direction

Recorded owner decisions (`scope: project:grid-horizons`, 2026-12-08):

- **Why Grid Horizons exists (purpose):** Distribution-grid decarbonization research (rooftop solar, EVs, heat pumps, batteries, voltage regulation) is split between expensive, opaque proprietary desktop tools that students and independent researchers cannot inspect or reproduce, and fragile notebooks whose "winning" control schedules silently violate voltage/thermal limits or hide conversion losses. Grid Horizons exists to make **auditable, byte-reproducible distribution-grid studies the open default**—runnable on any plain laptop with zero proprietary licenses and zero cloud accounts.
- **12-month vision** (`owner: 2026-12-08-grid-horizons-grid-horizons-north-star-0ca3f2`, `owner: 2026-12-08-grid-horizons-grid-horizons-ambition-directi-458209`): Within 12 months, any electrical engineering researcher, student, or scientific Python developer on Linux or macOS can load standard public distribution feeders (IEEE 33/69/123-bus and SimBench LV/MV networks), run multi-day and seasonal nonlinear AC + transformer thermal/loss + storage/tap studies, cross-validate every trajectory against pinned reference solvers (`pandapower` / OpenDSS), stress-test policies under weather/load uncertainty and N-1 contingencies, discover held-out Pareto frontiers under matched-budget policy search, and share a single self-contained checksum-verified study archive (`study.zip` + offline interactive HTML workbench) that anyone can verify and reproduce with one command.
- **First users and contributors** (`owner: 2026-12-08-grid-horizons-grid-horizons-first-audience-8b7e08`): Electrical engineering researchers/students and scientific Python developers seeking reproducible, auditable simulations without proprietary licenses.
- **First post-launch stable release proof** (`owner: 2026-12-08-grid-horizons-grid-horizons-first-release-pr-585f9b`): A third party on Linux or macOS reproduces all three `v1.0.0rc4` studies and runs at least one public IEEE feeder with independent verification green in CI.
- **Explicitly out of scope** (`owner: 2026-12-08-grid-horizons-grid-horizons-out-of-scope-ff05e9`): Live grid / SCADA control, proprietary utility topologies or customer data, electricity markets / commercial bidding optimization, and web UI with a backend or user accounts.

## Repository map

- `src/grid_horizons/` — Zero-dependency Python numerical runtime (`ac.py`, `ac_check.py`, `lab.py`, `lab_report.py`, `cli.py`, `contracts.py`, `coordinator.py`, `evaluator.py`, `kernel.py`, `reports.py`, `raw_contract.py`, `assets.py`).
- `tests/` — Standard-library unit and regression tests (`unittest`).
- `tools/` — Canonical plan validator (`validate_plan.py`), deterministic plan renderer (`render_plan.py`), plan regression tests (`test_validate_plan.py`), release builder (`build_release.py`), and browser checks.
- `plan/tasks.json` — Canonical programme ledger; `ROADMAP.md`, `TASKS.md`, and `plan/publication.json` are generated from it via `python3 tools/render_plan.py`.
- `research/` — Three frozen, reproducible computational studies (`benchmark`, `policies`, `robustness`) and independent reproduction audit.
- `docs/v1/` — Current bounded v1.0 model contract, validation evidence, and review instructions.
- `docs/lineage/foundation-2026-09-07/` — **Immutable historical lineage.** Never edit files here; `tools/validate_plan.py` verifies exact SHA-256 hashes.
- `STATUS.md`, `PROGRESS.md`, `BLOCKERS.md` — Delivery state, incremental progress, and owner-only blockers.

## Non-negotiable invariants

1. **License:** Repository software and original synthetic fixtures are `AGPL-3.0-only` ([LICENSE](LICENSE)). Verify redistribution rights and preserve attributions before admitting any public dataset or optional reference-solver adapter.
2. **Scientific integrity:** Feasibility always precedes objective ranking. Never clip violations, hide infeasible schedules, or weaken equation residuals, tolerances, conservation checks, holdout boundaries, or evaluator isolation to make a check pass.
3. **Zero-dependency core:** Core simulation, verification, study archives, and offline HTML workbenches remain pure Python standard library. Optional reference-solver adapters (`pandapower`, OpenDSS) live behind isolated optional extras with strict version pinning and never become mandatory for running core studies.
4. **Immutable lineage:** Never modify `docs/lineage/foundation-2026-09-07/` or weaken `tools/validate_plan.py`.
5. **Generated plan views:** Whenever `plan/tasks.json` or `tools/render_plan.py` changes, run `python3 tools/render_plan.py` and confirm `python3 tools/render_plan.py --check` and `python3 tools/validate_plan.py` pass.
6. **Security and scope:** Never commit secrets, credentials, proprietary utility data, or live-grid control code.
7. **Language:** Code, docs, comments, commit messages, and PR bodies are written in English.

## Verification commands

Run full test suites in GitHub Actions CI or a Linux development environment:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 tools/validate_plan.py
python3 tools/render_plan.py --check
python3 -m unittest discover -s tools -p "test_*.py" -v
```

## Pull request workflow

- One bounded vertical slice per branch/worktree/PR (stay under ~600 changed lines where practical).
- Write a failing test or acceptance check first, then make the smallest change that turns it green.
- Update `PROGRESS.md` when milestones or delivered capabilities advance, and record owner-only decisions in `BLOCKERS.md`.
- Every PR must pass CI and cross-family review before merge.
- Before starting a review audit, run `python3 -I tools/review_bound.py check-audit request.json` from trusted, current `main`. Require exit 0 and `PREFLIGHT_OK` for the exact plan. Stop if the consumer, model or effort, owner preflight, or either receipt is unavailable. See [review evidence](docs/review-bound.md).
