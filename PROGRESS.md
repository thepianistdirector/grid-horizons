# Grid Horizons — Progress Log

Last updated: 2026-12-08.

## Current baseline

- **Published prerelease:** [`v1.0.0rc4`](https://github.com/thepianistdirector/grid-horizons/releases/tag/v1.0.0rc4) (tag `ab9d4c8`), packaging revision 2, with 14 verified public download assets and three reproducible computational studies ([research/README.md](research/README.md)).
- **Automated checks baseline:** 77 runtime and governance unit tests (`tests/`), 34 plan validator regression tests (`tools/test_validate_plan.py`), `tools/validate_plan.py` (255 tasks across 31 waves), and `tools/render_plan.py --check`.
- **12-month direction (2026-12-08):** Make Grid Horizons the open, zero-dependency, auditable standard for reproducible distribution-grid studies across Linux & macOS (Python 3.12+), public IEEE/SimBench feeders cross-validated against `pandapower`/OpenDSS, transformer/thermal/uncertainty physics, and matched-budget policy search with held-out Pareto frontiers. See [ROADMAP.md](ROADMAP.md) and [AGENTS.md](AGENTS.md).
- **Tracking issue:** [#6](https://github.com/thepianistdirector/grid-horizons/issues/6).

## Launch readiness (Q1 · Milestone M1)

- **T1 (PR #7, merged `dd8f1bf`):** Stripped 20 leading spaces from `LICENSE` (`AGPL-3.0` detected by GitHub API), added `.github/review-models.json`, and added Linux Python 3.12 GitHub Actions CI.
- **T2 (PR #8):** Establish the ambitious 12-month vision and 4-quarter roadmap in `plan/tasks.json` + `tools/render_plan.py` -> `ROADMAP.md`, add `AGENTS.md`, `PROGRESS.md`, `BLOCKERS.md`, and refresh `README.md` and `CONTRIBUTING.md`.
- **T3 (PR #9 + Issues #10–#19):** Add 10 scoped contributor quests in `tanduna/quests.json` laddering up to M2–M6, add `tools/validate_quests.py` + tests + CI hook, with matching GitHub `quest` / `good first issue` issues already open (#10–#19).

## Next autonomous build tasks (Q1–Q2 · Milestones M2–M3)

- **T4:** Enable Linux and macOS CPython 3.12+ support in `cli.py` and `lab.py` with structured rejection for unsupported platforms/versions and cross-version CI.
- **T5:** Admit the canonical balanced IEEE 33-bus radial feeder (Baran & Wu 1989) with explicit literature provenance and independent nodal power-balance verification (<1e-12 pu residual).

## Merged PRs (since 2026-12-08)

| PR | Summary | Merge SHA |
| --- | --- | --- |
| [#7](https://github.com/thepianistdirector/grid-horizons/pull/7) | Strip LICENSE leading whitespace and add Linux Python 3.12 CI | `dd8f1bf` |
