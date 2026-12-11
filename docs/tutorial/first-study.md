# Find the first overload

Start with a [feeder](../glossary.md#feeder) of 13 connection points. Each [bus](../glossary.md#bus) receives power through a [branch](../glossary.md#branch), except the [slack bus](../glossary.md#slack-bus) at the source. Which connection exceeds its current limit first?

## Make a day

Download the [source](https://github.com/thepianistdirector/grid-horizons) or use `git clone https://github.com/thepianistdirector/grid-horizons.git` and enter `grid-horizons`. Use CPython 3.12+ on Linux or macOS. All remaining steps work offline from that directory. Start with unused file and directory names.

<!-- tested -->
```sh
python3 grid-horizons.py lab example --output canopy.json
python3 grid-horizons.py lab validate canopy.json
python3 grid-horizons.py lab run canopy.json --output day
python3 grid-horizons.py lab verify day
```

1. The example fixes seed 17 and creates 96 intervals of 0.25 hours. Open `canopy.json`. The first branch has `current_limit_pu` of 0.90 [per unit](../glossary.md#per-unit) on a 100 kVA, 12.47 kV base. Each [policy](../glossary.md#policy) fixes storage power and a [tap](../glossary.md#tap) at each step.
2. Validation checks shape, units and bounds. It cannot predict [feasibility](../glossary.md#feasibility).
3. Run saves the input, build manifest, raw and evaluated policy records, summary, report, CSV and file hashes. Verify checks hashes and build identity and independently evaluates solved records. Keep the directory together.
4. Open **day/report.html** in a browser. Select **baseline** and interval **73**, counting from zero. Expand the failures. The first [loading](../glossary.md#loading) violation is branch 0–1 at 18:15. Its ratio is 1.012215. The maximum over the day is 1.045543. The [voltage limit](../glossary.md#voltage-limit) range is 0.95–1.05 pu.

## Change one limit

In a text editor, save a copy of `canopy.json` as **wider.json**. In `branches[0]` change only `current_limit_pu` from `0.9` to `0.95`. This changes a hypothetical constraint while leaving the simulated demand and flows alone.

<!-- tested -->
```sh
python3 grid-horizons.py lab run wider.json --output wider
python3 grid-horizons.py lab verify wider
```

Compare `day/summary.json` with `wider/summary.json`. The baseline maximum ratio falls to 0.990515. The ranking changes from empty to **tap, baseline, combined, storage** in ascending total [losses](../glossary.md#losses). Each policy has the same losses as before. [Storage efficiency](../glossary.md#storage-efficiency) explains why shifting power can increase total loss. This comparison does not estimate solar [hosting capacity](../glossary.md#hosting-capacity).

## Check a number

- In `day/baseline.json`, follow `evaluation.violations[0]` to `evaluation.intervals[73].branch_loading[0]`. The branch order matches the input. Multiply the ratio by 0.90 pu to recover current magnitude. Changing the divisor to 0.95 predicts the new ratio.
- Compare `raw.rows[73].update_pu` with `solver.tolerance` (1e-10 pu, at most 100 iterations). Independently check `residual_pu` against 1e-7 pu. Voltage and loading comparisons allow 1e-9 in their respective units.
- Power in kW times hours gives energy in kWh. In `evaluation.metrics`, import minus export plus solar must equal load plus network loss, storage loss and the change in stored energy within 1e-6 kWh. See [equations](../v1/MODEL.md) and [expected results](expected-results.md).

## Force a failed solve

Save another copy of the original as **short.json**. Change only `solver.max_iterations` to `1`.

<!-- tested -->
```sh
python3 grid-horizons.py lab run short.json --output short
python3 grid-horizons.py lab verify short
```

All four policies report `FAILED_SOLVER`. Inspect `short/baseline.json` for the failed interval and reason. The verifier can confirm a recorded failure. It cannot infer feasibility from it. A solved trajectory can also fail independent checks (`INVALID_RESULT`) or break a declared limit (`COMPLETED_INFEASIBLE`). A `REJECTED` input or archive needs correction or its original build.

## Recover a run

<!-- tested -->
```sh
python3 grid-horizons.py lab run canopy.json --output stopped --stop-after 5
python3 grid-horizons.py lab resume stopped --output recovered
python3 grid-horizons.py lab verify recovered
```

The cancelled prefix stays in `stopped`. Recovery runs a fresh attempt. For a batch, `lab campaign` accepts a JSON object with schema `grid-horizons.campaign/v1` and a `scenarios` array of 1–120 inline inputs within 64 MiB. Inspect each case in the inventory.

[Contribute a check](../../CONTRIBUTING.md#your-first-contribution) · [Back to the quickstart](../../README.md)
