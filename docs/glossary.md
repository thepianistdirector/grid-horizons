# Reading a simulated day

## Feeder

A branching network carrying electricity from a source to loads and generators.

## Bus

A numbered connection point with a calculated voltage.

## Branch

A line connecting a parent bus to a child bus.

## Slack bus

The source bus sets the voltage reference and supplies or absorbs the power imbalance.

## Tap

An integer setting that changes the ideal source voltage by 0.00625 pu per step.

## Per unit

A quantity divided by its base. A voltage of 1 pu equals the base voltage. The lab uses line-to-line kilovolts (kV) and three-phase apparent power in kilovolt-amperes (kVA).

## Voltage limit

A lower or upper bound on bus voltage magnitude specified in the input.

## Loading

The ratio of current magnitude to the branch current limit. A ratio of one reaches the limit.

## Losses

Energy dissipated in lines and storage conversion. A kilowatt (kW) measures active power. One kW for one hour gives one kilowatt-hour (kWh). Reactive power uses kvar.

## Storage efficiency

The fraction retained on charging or delivered on discharge. Positive dispatch charges the battery.

## Feasibility

A checked solution respects the declared limits and returns storage to its initial energy.

## Policy

A schedule of storage power and source taps. The baseline leaves both at zero.

## Hosting capacity

The largest additional generation or demand meeting the chosen constraints under stated assumptions.

## Residual

The amount by which an equation fails to balance. A solver tolerance sets when iteration can stop. Separate checks decide whether the solution is consistent.

## Radial AC model

An alternating-current calculation with one path from the source to each bus. The balanced model treats the three phases symmetrically.
