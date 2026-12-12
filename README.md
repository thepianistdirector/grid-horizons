# Grid Horizons

**Can a battery reduce peak demand and still waste more energy?** Run a synthetic neighbourhood for one day and check the answer on your laptop. Electrical engineering students can trace a limit to a branch and a quarter hour. Researchers can reopen the inputs, solver records and independent checks behind each number.

[First study](docs/tutorial/first-study.md) · [Expected results](docs/tutorial/expected-results.md) · [Model](docs/v1/MODEL.md) · [Roadmap](ROADMAP.md) · [Contribute](CONTRIBUTING.md)

## When should a project move?

Our 2036 research target is a revisable 20-year plan for every country and large energy user. Compare the cost of investing now, waiting or dropping a project. Make the forecasts, service promises and first binding constraint visible to governments, utilities, factories and data centers.

The [planning drafts](https://github.com/thepianistdirector/grid-horizons/pull/36) ask whether two forecasts count the same connection twice. Follow that branch’s [five-node investment exercise](https://github.com/thepianistdirector/grid-horizons/blob/5564eebf90a7f4bc416d07f8578664310c61dc32/docs/investment.md) to compare winter demand and lead times. This checkout’s starting exercise is the one-day AC lab below. Neither example establishes national feasibility.

## Try it offline

From a fresh source checkout on Linux or macOS with CPython 3.12 or newer, run these commands once. No packages, accounts or network connection are required after download. Use fresh output names for another run.

<!-- tested -->
```sh
python3 grid-horizons.py lab example --output canopy.json
python3 grid-horizons.py lab validate canopy.json
python3 grid-horizons.py lab run canopy.json --output day
python3 grid-horizons.py lab verify day
```

Open **day/report.html** locally. Select **baseline**, move to interval **73** (18:15) and expand the failures. Branch 0–1 exceeds its declared current limit. Compare the same interval under **storage**.

| Default synthetic day | Peak import (kW) | Total loss (kWh) | Highest current / limit | Result |
| --- | ---: | ---: | ---: | --- |
| Idle baseline | 91.21 | 7.68 | 1.046 | Six overloads |
| Storage | 83.83 | 9.92 | 0.966 | Feasible |

Storage reduces this peak but conversion costs energy. An infeasible baseline blocks the entire ranking, even when alternatives pass. A successful command means the lab saved evidence. Check each policy state before drawing conclusions.

**Change one assumption.** [Repeat with a different branch limit](docs/tutorial/first-study.md#change-one-limit) and watch the ranking appear. Then exhaust the solver budget and see why an unanswered question belongs in the record.

## Make a first contribution

Reproduce interval 73 and add a regression test showing that a smaller solver budget cannot create a winner. Check [open PRs](https://github.com/thepianistdirector/grid-horizons/pulls) and the [live quests](https://tanduna.com/projects/grid-horizons/quests) for overlapping work. [Start here](CONTRIBUTING.md#your-first-contribution).

![A model feeder branching from a substation to homes with solar and storage, beside the same diagram on a laptop.](docs/assets/tanduna/cover.webp)

## What the evidence covers

- The balanced AC lab admits original synthetic radial networks of 2–33 buses, 1–480 intervals totalling 24 hours and up to 16 policies. It models fixed power, solar, constant-efficiency storage and ideal source taps. The [glossary](docs/glossary.md) explains the units.
- A separate evaluator checks solved trajectories against equations, conservation and limits. An integrity check cannot establish physical validity. The [three frozen studies](research/README.md) and [RC4 prerelease](https://github.com/thepianistdirector/grid-horizons/releases/tag/v1.0.0rc4) have their own build identities. Use the original build to verify old studies. With a compatible zipapp, substitute `grid-horizons.pyz` for `grid-horizons.py`.
- [Research targets](ROADMAP.md) include rights-cleared IEEE 69/123-bus and SimBench studies, independent engine comparisons, multi-day heating, dedicated EV and heat-pump models, held-out search and qualified review. Across seasonal cases, can two feasible policies switch places on energy loss? An independent reviewer should be able to replay that comparison and a separate infeasible run. This is a teaching and research model. It offers no operational guidance or live connections.

## Keep the evidence

<!-- tested -->
```sh
python3 grid-horizons.py lab export day --output study.zip
python3 grid-horizons.py lab import study.zip --output reopened
python3 grid-horizons.py lab rerun reopened --output reproduced
python3 grid-horizons.py lab verify reproduced
```

Keep the original build with the archive. Compare inputs, policy records and feasibility, allowing for timing and environment metadata. The [tutorial](docs/tutorial/first-study.md#recover-a-run) covers recovery and campaigns. The original lossless tutorial uses commands without `lab`.

[Delivery status](STATUS.md) · [Validation evidence](docs/v1/VALIDATION.md) · [Review guide](docs/v1/REVIEW-INSTRUCTIONS.md) · [AGPL-3.0-only](LICENSE) · [Notices](docs/v1/NOTICES.md)
