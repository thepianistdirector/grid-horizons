# Which forecast counts?

A fictional utility includes a data center in its forecast. Its developer files a larger forecast in MW. Counting both would create a fictitious peak. The two sources share a study clock and cover the same site. You must decide which trajectory to keep.

From the checkout on Linux or macOS with CPython 3.12 or newer, save two vintages in one editable file.

```sh
python3 grid-horizons.py plan example --output pair.json
python3 grid-horizons.py plan reconcile pair.json
```

The second command should reject the unresolved overlap with exit 2. Keep the original. Save a copy named `chosen.json` with `"choices": {"data-center": "consumer"}`. Then run:

```sh
python3 grid-horizons.py plan reconcile chosen.json --output demand.json
```

The 2030 data center peak now uses 0.032 MW (32 kW) instead of 12 kW. The alternative remains in `differences`. A separate copy can select `utility`. Missing choices, extra choices, inconsistent durations, post-decision vintages and energy units in a power field are errors. The source digest covers both vintages and the selection. The CLI refuses existing output names.

## Scope of v1

Only the four named fictional sites are supported. Each source carries its own date, kW or MW unit and fixed six-hour interval. Each site supplies a start year, an initial peak, an additive annual increment in the same power unit and four fractions of that peak starting at midnight on the common fictional clock. Zero demand precedes the start. Each year means one representative day. `day_kwh` integrates that day, with no annual extrapolation. Sum coincident kW before taking a peak.

The envelope requires a fictional origin declaration. It cannot establish ownership of supplied data. Use original fictional inputs only. This exercise makes no claim about national supply adequacy or real projects.
