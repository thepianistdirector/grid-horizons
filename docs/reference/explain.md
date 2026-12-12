# Trace a constraint back to the input

Use a fresh directory for each study. From the checkout, run the example with the same build you plan to use for verification.

```sh
python3 grid-horizons.py lab example --output canopy.json
python3 grid-horizons.py lab describe canopy.json
python3 grid-horizons.py lab run canopy.json --output day
python3 grid-horizons.py lab explain day
python3 grid-horizons.py lab verify day --explain
```

## Before the solve

`describe` validates the input. The longest electrical path maximizes the magnitude of the sum of complex series impedances from the source. The first bus in input order breaks ties. Peak load and peak solar are separate maxima of interval totals in kW. They may occur at different times. Add `--json` for the branches, bases, storage settings and limits.

## After the solve

`explain` requires verification. Add `--json` for the original policy metrics and the first recorded violation. At interval 73 in the default example, bus 1 is the receiving end of branch 0–1. Its current divided by the 0.9 pu input limit exceeds one. Check `baseline.json` under `evaluation.intervals[73].branch_loading[0]` and `scenario.json` under `branches[0].current_limit_pu`.

A failed solve leaves feasibility unresolved. A completed trajectory can violate a limit or fail the [independent equation checks](../v1/MODEL.md). Only a feasible baseline enables ranking by total loss. No command changes the study.

## When verification fails

`verify --explain` keeps the normal success output. A rejection returns exit code 2 and a JSON list of failures with file, expected value, observed value and possible cause. The extra checks run only after rejection. A missing or unreadable checksum index prevents file comparisons. Invalid inputs or records can also prevent dependent checks. Causes are hypotheses.

A summary must record a nonnegative elapsed time in seconds. A cancellation applies to all policies at one interval boundary, except those whose solver already failed. Even if individual file hashes match, conflicting boundaries invalidate the study.

Keep the original evidence. Reopen a clean copy with the recorded build and compare the affected files. Plain `verify` still stops at the first error.
