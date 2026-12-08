# Contributing to Grid Horizons

Welcome! Grid Horizons is an offline, auditable energy-system simulation laboratory licensed under **AGPL-3.0-only**. Whether you are an electrical engineering researcher, student, or scientific Python developer, there are two easy ways to contribute:

1. **Pick a scoped quest:** Browse [open `quest` issues on GitHub](https://github.com/thepianistdirector/grid-horizons/issues?q=is%3Aissue+is%3Aopen+label%3Aquest) (including [`good first issue`](https://github.com/thepianistdirector/grid-horizons/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)) for small, self-contained tasks with explicit acceptance criteria and test commands; the same quests are loaded on the [Grid Horizons Tanduna project](https://tanduna.com/projects/grid-horizons) and become claimable there once their task plan is published.
2. **Open a GitHub pull request directly:** Fork the repository, create a feature branch, add a test that proves your change, and open a PR against `main`.

Before starting, read [README.md](README.md), [ROADMAP.md](ROADMAP.md), [AGENTS.md](AGENTS.md), [ARCHITECTURE.md](ARCHITECTURE.md), and [EXPERIMENTS.md](EXPERIMENTS.md). Project artifacts, code, comments, and PRs are in English.

## Local development and checks

Grid Horizons has zero third-party runtime dependencies and runs on **Linux and macOS with CPython 3.12+** (historical `v1.0.0rc4` packaged verification used Linux CPython 3.12.14):

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 tools/validate_plan.py
python3 tools/render_plan.py --check
python3 -m unittest discover -s tools -p "test_*.py" -v
```

If your change updates `plan/tasks.json`, regenerate the derived plan views before committing:

```sh
python3 tools/render_plan.py
```

Never edit files under `docs/lineage/foundation-2026-09-07/`; they are immutable historical lineage verified by SHA-256 in `tools/validate_plan.py`.

## Pull request expectations

- **One bounded change per PR:** Keep diffs focused, small, and aligned with one quest or roadmap item.
- **Test first:** For bug fixes, include a test that fails before the fix and passes after. For features, include deterministic checks covering boundary and failure cases.
- **Honest evidence:** Report the exact commands you ran, actual pass/fail output, and known limitations. Unit tests prove local behavior; benchmark agreement and physical validity require separate evidence.
- **Never weaken guards:** Do not relax tolerances, conservation checks, evaluator isolation, or feasibility rules to make a test pass.

## Scientific and scope boundaries

- Enforce declared units, power-versus-energy distinctions, passive losses, and conservation laws.
- Optimization and policy search may never relax engineering constraints to improve an objective score.
- Public or synthetic infrastructure only: **out of scope** are live grid / SCADA control, proprietary utility topologies or customer data, electricity markets / commercial optimization, and web UIs with backends or user accounts.
- Any external public feeder or reference dataset requires explicit source citations, revision identity, and verified redistribution rights before admission.

## Security and licensing

- Do not post sensitive vulnerabilities, personal data, or credentials publicly; contact the maintainer privately when needed.
- Contributions of original material must be compatible with [AGPL-3.0-only](LICENSE). Keep all third-party licenses and attributions intact.
