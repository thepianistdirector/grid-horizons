# Grid Horizons delivery log

## 11 December 2026

At `72232f6` the Linux CPython 3.12.14 baseline passed 80 runtime/governance tests, 40 tool tests and the plan, render and founding-quest checks. [Six proposed demos](ROADMAP.md) reconcile 41 replacement quests with GH-Q04–10, 14 and 20. The [review cards](docs/quests.md) track 52 transfers and one dropped duplicate. The public page already shows project images and 13 active waves. The December 8 snapshot below is historical.

Open [PRs](https://github.com/thepianistdirector/grid-horizons/pulls) #25, #26 and #22 address portions of GH-Q64, 68 and 69 via retired GH-Q01, 02 and 03. Review them before duplicating work. PRs #1–5 concern signed zero, archive errors, JSON overflow and two suites of controls. In #4 the runtime test still expects macOS and Python 3.13 rejection after #20 expanded support. No merge or quest completion is implied.

# Grid Horizons — Progress Log

Last updated: 2026-12-08.

## Current baseline

- **Published prerelease:** [`v1.0.0rc4`](https://github.com/thepianistdirector/grid-horizons/releases/tag/v1.0.0rc4) (tag `ab9d4c8`), packaging revision 2, with 14 verified public download assets and three reproducible computational studies ([research/README.md](research/README.md)).
- **Automated checks baseline:** 77 runtime and governance unit tests (`tests/`), 34 plan validator regression tests (`tools/test_validate_plan.py`), `tools/validate_plan.py` (255 tasks across 31 waves), and `tools/render_plan.py --check`.
- **12-month direction (2026-12-08):** Make Grid Horizons the open, zero-dependency, auditable standard for reproducible distribution-grid studies across Linux & macOS (Python 3.12+), public IEEE/SimBench feeders cross-validated against `pandapower`/OpenDSS, transformer/thermal/uncertainty physics, and matched-budget policy search with held-out Pareto frontiers. See [ROADMAP.md](ROADMAP.md) and [AGENTS.md](AGENTS.md).
- **Tracking issue:** [#6](https://github.com/thepianistdirector/grid-horizons/issues/6).
- **Tanduna (2026-12-08):** the [project page](https://tanduna.com/projects/grid-horizons) has a plain-language description and a 3-month, 12-month, 3-year and 5-year roadmap that match [ROADMAP.md](ROADMAP.md). One task plan is published there, the ten founding quests `GH-Q01`–`GH-Q10` (publication `tpub_34ba462b83afa2f90d569d33da9c2202`, matching `tanduna/quests.json` and GitHub issues #10–#19). The quarter's 52 quests `GH-Q11`–`GH-Q62`, in six two-week waves from 8 December 2026 to 1 March 2027, are submitted as plan `tpub_34aed2c02f0eb61999e18e2d5f6ebdc1` and not yet published: its automated review asked for changes to 11 quests, which wait for Tanduna's quest editing and re-plan tools instead of new copies. The wave grouping is in [tanduna/quarter-plan.json](tanduna/quarter-plan.json) and listed in ROADMAP.md. The machine-readable roadmap for the Tanduna page is [tanduna/roadmap.json](tanduna/roadmap.json). Project images, their alt text and prompts are in [docs/assets/tanduna/](docs/assets/tanduna/IMAGES.md), listed for upload in `docs/assets/tanduna/images.json`; they are not on the Tanduna page yet.

## Launch readiness (Q1 · Milestone M1)

- **T1 (PR #7, merged `dd8f1bf`):** Stripped 20 leading spaces from `LICENSE` (`AGPL-3.0` detected by GitHub API), added `.github/review-models.json`, and added Linux Python 3.12 GitHub Actions CI.
- **T2 (PR #8, merged `132ae56`):** Establish the ambitious 12-month vision and 4-quarter roadmap in `plan/tasks.json` + `tools/render_plan.py` -> `ROADMAP.md`, add `AGENTS.md`, `PROGRESS.md`, `BLOCKERS.md`, and refresh `README.md` and `CONTRIBUTING.md`.
- **T3 (PR #9 + Issues #10–#19, merged `a401f78`):** Add 10 scoped contributor quests in `tanduna/quests.json` laddering up to M2–M6, add `tools/validate_quests.py` + tests + CI hook, with matching GitHub `quest` / `good first issue` issues already open (#10–#19).

## Initial foundation task (Q1 · Milestone M2)

- **T4 (PR #20, merged `28a5f25`):** Linux and macOS CPython 3.12+ support in `cli.py` and `lab.py`, with structured rejection for unsupported platforms, versions and implementations, and a CI matrix (Linux 3.12/3.13, macOS 3.12). Every later quest and the first-release proof assume a contributor can run the CLI and lab on Linux or macOS. Research study reruns (`research/*/rerun.py`) still use Linux-only CPU affinity calls; quest `GH-Q02` covers macOS study reproduction.

The quarter (8 December 2026 to 1 March 2027) is planned as 52 quests in six two-week waves, submitted on Tanduna and awaiting publication, from a ten-minute first study to a release anyone can verify; the IEEE 33-bus feeder lands in wave 4. Per the owner's 2026-12-08 stop rule, the CEO agent builds no further tasks until the owner resumes the programme.

## Merged PRs (since 2026-12-08)

| PR | Summary | Merge SHA |
| --- | --- | --- |
| [#7](https://github.com/thepianistdirector/grid-horizons/pull/7) | Strip LICENSE leading whitespace and add Linux Python 3.12 CI | `dd8f1bf` |
| [#8](https://github.com/thepianistdirector/grid-horizons/pull/8) | 12-month vision, quarterly milestones, AGENTS.md and launch docs | `132ae56` |
| [#9](https://github.com/thepianistdirector/grid-horizons/pull/9) | 10 scoped Tanduna contributor quests, validator and CI check | `a401f78` |
| [#20](https://github.com/thepianistdirector/grid-horizons/pull/20) | Linux and macOS CPython 3.12+ support with a cross-platform CI matrix | `28a5f25` |
