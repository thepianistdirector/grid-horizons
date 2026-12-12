# When should a fictional project move?

A government needs comparable service and capital totals across regions. A utility needs the limiting asset, date and lead time. Factories and data centers need to see how shift patterns and connection dates compete with a school or hospital for capacity. Keep the service floor explicit and show the cost of waiting.

These six proposed two-week studies run alongside the [published work](quests.md). Quest references identify reusable evidence or prerequisites. They do not change IDs, ownership, paths, deadlines or the Gauntlet. Dates below are relative to adoption. The commands are acceptance checks for the respective implementation branches. A missing input, unmerged prerequisite or missing test remains open.

## Wave 1 · Two forecasts, one connection

**First test.** Include the same data center in a fictional utility file and a customer file. Start with the five-bus teaching pattern from GH-Q14. An agent may flag the overlap and propose a source. A human chooses it.

**Proof.** Preserve both dated series and their hash. Reject kWh as kW, a future vintage and double counting. Check the converted 32 kW peak and coincident site sum with `PYTHONPATH=src python3 -m unittest tests/test_forecast.py`.

**Exclude** private files, real customers and automatic conflict resolution.

## Wave 2 · Compare timing and capital

**First test.** Give the same project two lead times and a budget too small for either order. Use GH-Q20 for comparison conventions. Restrict a proposed change to an explicit, reviewable field.

**Proof.** Show a no-build outcome, an earlier and a later commissioning date and a blocked order. Reject stale agent edits after a manual correction. Preserve the initial input for recovery. Run `PYTHONPATH=src python3 -m unittest tests/test_portfolio.py tests/test_comparison.py`.

**Exclude** prices from live markets and assumed operating savings.

## Wave 3 · Replay a constraint

**First test.** Exhaust the solver budget and ask a reviewer to locate the failed interval. Require GH-Q75, GH-Q76, GH-Q77 and GH-Q81 before crediting a 33-bus comparison.

**Proof.** Run `PYTHONPATH=src python3 -m unittest tests/test_ieee33.py` on the admission branch. Compare a cleared feeder against a pinned independent engine under GH-Q89. Keep residuals, unit bases, voltage extrema, invalid records and non-convergence. A labelled stand-in leaves public reference agreement open.

**Exclude** reference numbers copied without rights or a claim that convergence proves accuracy.

## Wave 4 · Price competing projects

**First test.** Compare no build, a capacity change, demand efficiency and local generation under equal service assumptions. Keep the line allowance proxy distinct from GH-Q07 transformer losses and GH-Q82 heating.

**Proof.** Require analytical checks with `PYTHONPATH=src python3 -m unittest tests/test_transformer.py tests/test_thermal.py`. Show capital, timing, energy saved and unserved demand separately. A hot-spot violation must exclude a low-cost result. Compare identical input hashes through two clients.

**Exclude** unpriced benefits and unverified transformer performance.

## Wave 5 · Can winter reverse the choice?

**First test.** Freeze two policies, the input vintages, seasonal split and tolerance before seeing results. Use GH-Q08 and GH-Q95. Run `PYTHONPATH=src python3 -m unittest tests/test_seasonal_study.py`.

**Proof.** Reproduce both signed kWh differences on a rights-cleared feeder. Count a reversal only if each policy passes both days and both signed gaps exceed tolerance in opposite directions. Also retain an infeasible case with its first violation and an unresolved case without a ranking. Independently replay the archive. Test investment-year changes separately from loss ordering.

**Exclude** selecting only favorable winters, holdout leakage or requiring a positive finding.

## Wave 6 · A decision someone else can challenge

**First test.** Give a reviewer three calendars and a one-year deferral. Replace a recorded result and require the replay to identify the mismatch. Use GH-Q10, GH-Q102 and GH-Q103 as evidence gates. GH-Q102 still requires its own preregistration to merge before results.

**Proof.** Show the date, capital premium, first failing constraint and trigger for reconsideration. Export a selective summary and an opt-in editable package. Require offline recovery after rejecting an outdated proposal. Run `PYTHONPATH=src python3 -m unittest tests/test_ieee33_policy_search.py` on the research branch, with the preregistration hash and solver-call count.

**Exclude** external publication, live operations and silently treating missing evidence as success.

## One workflow across interfaces

Use the same forecast import, portfolio solve and constraint explanation for local Python calls, the CLI, agent tools and an offline report. Keep interpretation separate from computation. A suggested patch needs a preview against the exact revision and a human choice. No automatic file writes from a model. Test compatible clients separately, including Codex, Claude Code, Antigravity and T3 Code. A portable Markdown and JSON exchange must work without MCP.

Keep client sign-in local. Remote inference would require a supported provider route, explicit authorization, a visible data boundary and a stated cost. No consumer token transfer, assumed entitlement, silent fallback or charge. The research lab stays independently usable offline.

## Evidence for a national comparison

Before aggregating, reconcile geography, overlapping sites, time zones, forecast vintages, service commitments, shared transfer limits and budgets. Publish assumptions, not private topology. Follow capacity years delivered, saved and unserved kWh, discounted total costs, forecast errors, deferred expenditure and stranded capacity against later observations. Count an additional connection only at the same service floor, cost basis and horizon. If the comparator admits zero connections, report absolute counts. A local feeder cannot establish national feasibility.
