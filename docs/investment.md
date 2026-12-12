# What changes the investment year?

Use the [forecast exercise](forecast.md) to save a resolved `chosen.json`. Run these from the source checkout.

```sh
python3 grid-horizons.py plan prepare chosen.json --output study.json
python3 grid-horizons.py plan solve study.json --output calendar.json
```

## Read the decision

Start with the fictional 2037 reinforcement. Each row below changes one assumption relative to the first row. Keep each original input and write a fresh result.

| Input | First no-build breach | Least discounted capital among feasible choices |
| --- | --- | --- |
| Consumer forecast | Winter 2034 | Advance reinforcement to 2034, order in 2032 |
| Same forecast, planned year 2031 | Winter 2034 | Delay reinforcement to 2034 |
| Utility forecast | None observed through 2047 | Abandon this planned reinforcement within the horizon |
| Annual capital budget of USD 1 | Winter 2034 | Infeasible with the given projects |
| One solver iteration | Unknown | Inconclusive, no ranking |

The first case reaches 1.017392 times the current limit on branch 0–1 in winter 2034 at interval 1 (06:00–12:00). Follow `options[0].first_violation` to the year, season and option in `cases`. The preferred USD 120,000 project costs USD 98,724.30 discounted to 2028 at 5% per year. A zero-cost no-build option can enter the ranking only if all checks pass.

## What the calculation assumes

- A 100 kVA, 12.47 kV base. Buses 1–4 represent the factory, school, hospital and data center. Bus 0 supplies bus 1, which feeds the other three. Each line uses 0.006 + j0.004 pu. Reactive demand in kvar is 0.25 times active demand in kW. Each year tests two independent representative days. Default winter demand is multiplied by 1.10. Summer uses 1.00.
- Test no build plus every commissioning year for three projects. Reinforcement increases the first line's current allowance. Efficiency reduces the data center's demand at unchanged assumed service. Solar supplies bus 4 at fractions 0, 0.6, 1, 0 of its rating, halved in winter. Projects persist once online. No load shedding, dispatch, asset combinations, transformer heating, running costs, inflation or salvage.
- Charge all capital to the order year. Apply the same budget ceiling in every year. Orders before the first study year are unavailable. Minimize capital divided by (1 + discount rate) raised to the number of years from study start to order. Break exact cost ties by later commissioning then option name.
- Evaluate each distinct project, season and year once with [AC v2](v1/MODEL.md). Reuse the pre-build baseline. Require a 1e-10 pu solver update, independent residual within 1e-7 pu and energy balance within 1e-6 kWh. An unresolved cheaper or tied calendar blocks preference. A known violation still disqualifies a calendar even if another day is unresolved. Both findings remain visible.
- ADVANCE, DELAY and KEEP compare the selected online year with the proposed year. ABANDON means no reinforcement within the horizon, possibly with another project instead. Check the preferred option. A later forecast can change any result.

This is a fictional sensitivity exercise. Two days per year cannot establish annual energy, reliability, national adequacy or a real capital decision.

## Which option survives both forecasts?

```sh
python3 grid-horizons.py plan compare study.json --site data-center --output alternatives.json
```

Each run changes only the overlap selection for that site. The shared comparison keeps an option only if both runs find it feasible. In the example, the utility baseline passes and the consumer baseline fails. Both admit a 2034 reinforcement. The extra discounted capital relative to the utility-only choice is USD 98,724.30. Relative to the consumer-only choice it is zero. These differences quantify the price of satisfying both assumptions without assigning either a probability.

Inspect `wait_one_year.outcomes` as a feasibility check. A later feasible date for the same project would already win on discounting or the tie rule. Deferring that same project to 2035 breaks the consumer case in winter 2034. The lower present cost of the late project is therefore ineligible as a saving. An unresolved comparison has no implied premium. The full alternative list retains exclusions and both sources' diagnostics.

## Audit a result

Use the same build and input for an exact replay. A match includes the failures. It does not authenticate who supplied the input or demonstrate agreement with a second solver.

```sh
python3 grid-horizons.py plan verify study.json calendar.json
python3 grid-horizons.py plan explain study.json --year 2034 --season winter --option none
python3 grid-horizons.py plan case study.json --year 2034 --season winter --option none --output winter.json
python3 grid-horizons.py lab run winter.json --output winter-day
python3 grid-horizons.py lab verify winter-day
```

Open `winter-day/report.html` at interval 1. Match the current ratio in the first branch to `intervals[1].branch_loading[0]` in the explanation. Compare the complex power residual with 1e-7 pu, the solver update with 1e-10 pu and the day energy residual with 1e-6 kWh. For a build date use `none` before commissioning and the project name on or after commissioning. The scenario hash uses the exact lab serialization of scenario.json, including the trailing newline. The study input hash uses compact canonical JSON. Calendar replay requires the recorded build and runtime identity, including the exact Python patch version, system and machine type. A mismatch or missing identity blocks replay before the solver runs. The separate `lab verify` command checks the implementation hash without requiring the same machine.

## Present a decision offline

Generate a local brief and open `brief.html` in a browser. The report works without scripts, an account or a server.

```sh
python3 grid-horizons.py plan report study.json --site data-center --output brief.html
```

Switch between Both forecasts, Utility and Consumer with the arrow keys. In the example only five calendars pass both forecasts. Read each row from 2028 to 2047. The last passing reinforcement year is 2034. Expand **Inspect all 61 calendars** and compare the costs and exclusions for 2034 and 2035. The premium and one-year comparison below the grid always cover both forecasts. Printing includes all three views.

Try three challenges with separate copies of the original study.

1. Change `assumptions.planned_year` to 2031. Compare DELAY with the original ADVANCE. The constraint year stays fixed.
2. Change `assumptions.annual_budget_usd` to 1. No shared calendar passes. Check the order-year budget and network evidence separately.
3. Change `assumptions.max_iterations` to 1. INCONCLUSIVE keeps the costs visible but withholds a preference. Restore the original solver settings and replay the same input to recover.

The brief discloses site, forecast dates, input fingerprints, capital assumptions and constraint evidence. Use the [selective export](proposals.md#work-without-mcp) for a smaller disclosure. To challenge the choice, compare a [proposed change](proposals.md) or ask a [local agent](planning-agents.md) to preview it. Keep the source study and any returned proposal separate.
