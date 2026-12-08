# Grid Horizons

![A paper-craft neighbourhood at dusk: a substation feeds a glowing branching line to houses with rooftop solar, a home battery and an electric car, while a laptop shows the same feeder as a diagram.](docs/assets/tanduna/cover.webp)

Grid Horizons lets anyone test what rooftop solar, electric cars, heat pumps and home batteries will do to a neighbourhood's electricity network, on an ordinary laptop and for free, and get an answer that someone else can check exactly.

Before a street adds twenty heat pumps or a car park adds chargers, someone has to ask: will the wires overheat, or will the voltage at the far end of the street drop too low? Today that question is answered either with expensive closed software that students and independent researchers cannot inspect, or with homemade scripts whose "best" plan quietly breaks the network's safe limits. Grid Horizons simulates the network hour by hour, never calls a plan a winner if it breaks a limit, and packs every study into one file that anyone can re-run to get the same numbers.

**Who it is for:** students and teachers of electrical engineering, researchers who want results a reviewer can re-run, and Python developers who want to help the energy transition with tested code. It is a research and teaching tool; it never controls a real network.

## What works today, and what does not yet

- **Works today (`v1.0.0rc4`):** a one-day simulation of a small made-up neighbourhood network with solar, a battery and an adjustable substation voltage setting; plans compared side by side, with every plan that breaks a limit shown as failing and never ranked; a second, independent calculation that re-checks every result; an offline report and a verifiable archive per study; three published studies ([release](https://github.com/thepianistdirector/grid-horizons/releases/tag/v1.0.0rc4) · [studies](research/README.md)); tests on Linux and macOS.
- **Not yet:** real public test networks (IEEE 33/69-bus, SimBench), checks against other open simulators, transformer heating, runs longer than one day, stress tests, a fair automatic search for the best plans, and review by independent grid experts. Until that review, results describe the model, not a real street.

## Roadmap at a glance

- **Next 3 months (8 December 2026 to 1 March 2027):** month 1, an easy start and one-command re-checks of every published result; month 2, the first real public network (IEEE 33-bus) with its source and rights recorded, its published results matched and its solar limit shown; month 3, independent simulators agreeing with the lab, networks up to 150 buses and a release anyone can verify. These 52 quests are grouped in six two-week waves ([tanduna/quarter-plan.json](tanduna/quarter-plan.json)); their Tanduna plan is under review and will appear on the [Tanduna roadmap](https://tanduna.com/projects/grid-horizons/roadmap) once published.
- **12 months:** Q1 real networks checked twice; Q2 transformers that heat up, week- and season-long runs and larger networks; Q3 stress tests against unseen weather, demand and line failures; Q4 a fair search for the best plans and a report you can attach to a paper.
- **3 years:** the open lab that distribution-grid courses and journals rely on, with a community library of rights-cleared public networks.
- **5 years:** anyone can ask "what happens to our street if every house adds a heat pump?" and get an answer they can re-check, and other simulators test themselves against Grid Horizons' open networks and agreed answers.

Full detail, with every wave and quest: [ROADMAP.md](ROADMAP.md). Also: [Progress](PROGRESS.md) · [Delivery status](STATUS.md) · [Model and limitations](docs/v1/MODEL.md) · [Project images](docs/assets/tanduna/IMAGES.md).

## How to run

### From a source checkout

No pip packages, accounts, credentials, internet, or containers required (supported on **Linux and macOS with CPython 3.12+**; historical `v1.0.0rc4` packaged verification used Linux CPython 3.12.14):

```sh
python3 grid-horizons.py lab example --output canopy.json
python3 grid-horizons.py lab validate canopy.json
python3 grid-horizons.py lab run canopy.json --output my-study
python3 grid-horizons.py lab verify my-study
```

### From a release zipapp

Download `grid-horizons.pyz` from the [`v1.0.0rc4` release](https://github.com/thepianistdirector/grid-horizons/releases/tag/v1.0.0rc4) and substitute `python3 grid-horizons.pyz` for `python3 grid-horizons.py`.

Open `my-study/report.html` in a browser (Chromium is the tested browser; screen readers are not yet verified) to inspect bus voltages, branch loading, source power, stored energy, power-balance residuals, and exact constraint violations across policies and intervals. The default scenario intentionally starts with an overloaded idle baseline: storage restores feasibility while consuming conversion energy, and infeasible schedules are preserved as diagnostics but never ranked as winners.

Use `python3 grid-horizons.py lab --help` for all commands, `--version` for the release version, and `lab identity` for exact build/runtime provenance.

## How to contribute

Grid Horizons is built for electrical engineering researchers, students, and scientific Python developers—and welcomes contributors via **Tanduna** or **GitHub PRs**:

- **Via scoped quests (GitHub & Tanduna):** Pick an open [GitHub `quest` issue](https://github.com/thepianistdirector/grid-horizons/issues?q=is%3Aissue+is%3Aopen+label%3Aquest) (or [`good first issue`](https://github.com/thepianistdirector/grid-horizons/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)). On the [Grid Horizons Tanduna project](https://tanduna.com/projects/grid-horizons) you can claim the ten founding quests (GH-Q01 to GH-Q10, mirrored as those GitHub issues); the quarter's 52 quests (GH-Q11 to GH-Q62, listed by wave in [ROADMAP.md](ROADMAP.md)) open for claiming once their plan is published. Every quest has a goal, work instructions, allowed paths, acceptance criteria and a test command.
- **Via GitHub PR:** Read [CONTRIBUTING.md](CONTRIBUTING.md), [ROADMAP.md](ROADMAP.md), and [AGENTS.md](AGENTS.md), branch from `main`, write a failing test first, and open a PR.

Run the verification suite:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 tools/validate_plan.py
python3 tools/render_plan.py --check
python3 -m unittest discover -s tools -p "test_*.py" -v
```

## Edit and compare scenarios

`canopy.json` declares every feeder branch, load/solar profile, system base, interval duration, operating limit, solver tolerance, storage parameter, and policy. Units are embedded in field names (`kW`, `kvar`, `kVA`, `kWh`, `kV`, `hours`, `pu`). Branches form an ordered radial tree rooted at bus `0` (2–33 buses, 1–480 intervals summing to 24 hours, up to 16 policies).

- Keep the immutable `baseline` policy idle with zero taps. Policy IDs `scenario`, `manifest`, `summary`, and `checksums` are reserved for study metadata.
- Other policies specify `dispatch_kw` (positive charging) and discrete `tap` (`-4` through `+4`, prescribing ideal slack voltage `1 + 0.00625 * tap` pu).
- Storage must return to its initial energy within `1e-6 kWh`; dispatch and state are never clipped to hide violations. Conversion losses and line losses are reported separately and together.
- See admitted equations, tolerances, and primary references in [docs/v1/MODEL.md](docs/v1/MODEL.md).

## Complete studies, archives, and campaigns

```sh
python3 grid-horizons.py lab export my-study --output study.zip
python3 grid-horizons.py lab import study.zip --output reopened
python3 grid-horizons.py lab rerun reopened --output reproduced
```

Each archive bundles scenario input, build/runtime identity, raw policy trajectories, independent evaluations, feasibility CSV, interactive HTML report, and SHA-256 file checksums. Verification rejects altered builds or files rather than silently migrating historical studies.

Campaign specifications use `{"schema":"grid-horizons.campaign/v1","scenarios":[...]}` (64 MiB JSON reader ceiling, up to 120 sequential cases):

```sh
python3 grid-horizons.py lab campaign campaign.json --output campaign-results
```

## Failure semantics and recovery

- `REJECTED`: Input, compatibility, or integrity check failed. Fix the input and run into a fresh output directory.
- `FAILED_SOLVER`: Solver left numerical domain or hit iteration cap; completed prefix and failing interval are preserved.
- `INVALID_RESULT`: Independent equation/energy verification failed.
- `COMPLETED_INFEASIBLE`: Numerically valid trajectory violated declared operating limits; excluded from feasible rankings.

CLI `lab run` exit `0` means **evidence was recorded**, not that every policy is feasible; always inspect `states` and `ranking` in the JSON output or `summary.json`.

Interrupted single-study runs can be recovered into a new directory without mutating the original attempt:

```sh
python3 grid-horizons.py lab run canopy.json --output interrupted --stop-after 5
python3 grid-horizons.py lab resume interrupted --output recovered
```

## Compatibility and releases

The original lossless tutorial remains available via `example`, `validate`, `run`, `inspect`, `resume`, `verify`, `reconcile`, and `rerun` (without the `lab` prefix) under its v1 schemas. See [docs/v1/VALIDATION.md](docs/v1/VALIDATION.md) and `python3 tools/build_release.py` for reproducible release packaging.

## License

Software and original synthetic fixtures are licensed under **AGPL-3.0-only** ([LICENSE](LICENSE)). No third-party runtime code, dataset, model weights, or fonts are bundled. See [docs/v1/NOTICES.md](docs/v1/NOTICES.md).
