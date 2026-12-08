# Grid Horizons

Distribution-grid decarbonization research is trapped between opaque, expensive proprietary simulators nobody can audit and fragile scripts whose "winning" battery or tap schedules silently break voltage limits or cannot be reproduced on another machine. **Grid Horizons** is an open, zero-dependency Python energy-system simulation laboratory built to make **auditable, byte-reproducible distribution-grid studies the standard**: run chronological AC feeder simulations with storage and voltage-regulating taps, enforce strict feasibility-before-ranking equations independently of the solver, explore results in an offline interactive HTML workbench, and share complete checksum-verified study archives anyone can replay with one command.

## Where we are and where we are going (12-month vision)

- **Shipped today (`v1.0.0rc4`):** Published and verified zero-dependency AC 13-bus synthetic feeder laboratory, independent equation/energy/feasibility verifier, offline accessible HTML workbench, portable `study.zip` archives, sequential sensitivity campaigns, and three reproducible computational studies ([release downloads](https://github.com/thepianistdirector/grid-horizons/releases/tag/v1.0.0rc4) · [research studies](research/README.md)). External human/qualified domain review remains pending; current studies are computational evidence for declared synthetic models, not validated real-grid operation.
- **12-month target:** Make Grid Horizons the open gold standard for distribution-grid storage, tap, and DER studies across **Linux and macOS (Python 3.12+)**—covering canonical public feeders (**IEEE 33/69/123-bus and SimBench LV/MV**), cross-validation against pinned reference engines (**pandapower / OpenDSS**), transformer loss and thermal models, multi-day uncertainty and N-1 contingency stress tests, and **matched-budget policy search with held-out Pareto frontiers** inside a single reproducible archive.
- **Explicitly out of scope:** Live grid / SCADA control, proprietary utility topologies or customer data, electricity markets / commercial bidding optimization, and hosted web UIs with backends or user accounts.
- **Key links:** [12-Month Roadmap](ROADMAP.md) · [Progress](PROGRESS.md) · [Delivery Status](STATUS.md) · [Model & Limitations](docs/v1/MODEL.md) · [Tanduna Project](https://tanduna.com/projects/grid-horizons).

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

- **Via scoped quests (GitHub & Tanduna):** Pick an open [GitHub `quest` issue](https://github.com/thepianistdirector/grid-horizons/issues?q=is%3Aissue+is%3Aopen+label%3Aquest) (or [`good first issue`](https://github.com/thepianistdirector/grid-horizons/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)); the same quests will also publish to the [Grid Horizons Tanduna project](https://tanduna.com/projects/grid-horizons) once Tanduna launch publication completes (see [BLOCKERS.md](BLOCKERS.md)). Every quest ladders directly up to our 12-month roadmap with explicit scope paths, acceptance criteria, and test commands.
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
