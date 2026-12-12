# Contributing to Grid Horizons

## Your first contribution

1. Follow the [first study](docs/tutorial/first-study.md). Locate the first overloaded interval and check the units. Try to make a failed solve enter the ranking in a test.
2. Compare the [live quest list](https://tanduna.com/projects/grid-horizons/quests) with [open pull requests](https://github.com/thepianistdirector/grid-horizons/pulls). Older GitHub issues may describe replaced work. For Tanduna, read the current brief and prerequisites, claim an available quest and use its branch, path limits and proof commands. You can also contribute directly through GitHub.
3. Branch from current main. Add one failing test, record the failure and implement the smallest change that passes. Keep documentation, code and evidence in English.
4. Run the checks below. Open a focused draft PR with the command, observed results and any unresolved failures. Before merge, require green CI and two independent approvals on the current head. Both reviewers must be outside the author's model family and from different families under the [active model list](.github/review-models.json). For an OpenAI author, require Opus 5.5 and Gemini 4 Neon. Verify the merged result against every criterion before recording completion.

Read [the operating guide](AGENTS.md), [roadmap](ROADMAP.md), [architecture](ARCHITECTURE.md) and [experiments](EXPERIMENTS.md).

## Local development and checks

Grid Horizons has zero third-party runtime dependencies and runs on **Linux and macOS with CPython 3.12+** (historical `v1.0.0rc4` packaged verification used Linux CPython 3.12.14):

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 tools/validate_quests.py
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
