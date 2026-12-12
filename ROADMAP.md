# Grid Horizons outcome roadmap

Generated from `plan/tasks.json`; regenerate with `python3 tools/render_plan.py`. Current delivery is the bounded v1.0 contract in docs/v1/CONTRACT.md; historical 0.1 and long-term contracts remain preserved.

## In plain words

By 2036, give every country and large energy user a revisable 20-year investment plan. Governments, utilities, factories and data centers can reconcile conflicting forecasts, compare dated portfolios and see who invests first, when to delay or retire a project and which evidence would change the choice. See the [first six planning waves](docs/investment-roadmap.md).

**Why is there no ranking when two schedules pass?** Run the [synthetic day](README.md), inspect branch 0–1 at interval 73 and check the input and solver tolerance. The baseline breaks its current limit. The lab withholds the entire ranking even though storage passes.

The [public board](https://tanduna.com/projects/grid-horizons) on 11 December 2026 showed **50 open quests in 13 active waves**, 21 available, none claimed or complete. Of 103 records, 53 were cancelled or replaced. The 255 programme contracts below have their own evidence history. A merged contribution to one does not complete the other.

## Next 3 months

**December · Reproduce.** Start with demos 1 and 2. Capture a failing input and its corrected comparison.

**January · Check assumptions.** Use demos 3 and 4 to distinguish lawful data access from model agreement.

**February to 1 March · Challenge the comparison.** Try demos 5 and 6 against verified prerequisites. Carry unresolved work into the quarterly targets below.

### Waves and quests

Six proposed demos group 41 revised quests, two retained tasks for examples and comparison, and seven founding tasks. Published dates and path limits still apply. The demos give a reading order, not a delivery promise. See the [review cards](docs/quests.md) for prerequisites, first tests, exclusions and proof commands. Check the live claim before starting.

#### Demo 1 · Find the first overload

Change one branch limit. Reopen the report, locate the first failing interval and explain why the ranking disappears.

- [GH-Q63](docs/quests.md#gh-q63) · Give newcomers one tested path from clone to first study and first contribution
- [GH-Q14](docs/quests.md#gh-q14) · Ship three original example feeders: long rural, dense urban and solar-heavy
- [GH-Q20](docs/quests.md#gh-q20) · Add `lab diff` to compare two studies
- [GH-Q04](docs/quests.md#gh-q04) · Add CSV trajectory export for per-bus voltages and branch loading
- [GH-Q64](docs/quests.md#gh-q64) · Make every input and environment error say what is wrong and how to fix it
- [GH-Q65](docs/quests.md#gh-q65) · Explain feeders, studies and failed checks in plain words: `lab describe`, `lab explain` and `lab verify --explain`
- [GH-Q67](docs/quests.md#gh-q67) · Publish a stable, documented Python API for running studies from notebooks and scripts

#### Demo 2 · Replay a day

Recheck the three frozen packages and compare the same seeded day across builds. Separate a file mismatch from a different physical assumption.

- [GH-Q66](docs/quests.md#gh-q66) · Prove Linux and macOS give byte-identical studies on Python 3.12 to 3.14, and run every check with one command
- [GH-Q68](docs/quests.md#gh-q68) · Let a third party re-check all three published studies with one command and report the result
- [GH-Q69](docs/quests.md#gh-q69) · Show voltage along the feeder, with the limits drawn in, in the offline report
- [GH-Q71](docs/quests.md#gh-q71) · Generate weather-driven rooftop solar profiles
- [GH-Q72](docs/quests.md#gh-q72) · Generate original EV charging demand
- [GH-Q73](docs/quests.md#gh-q73) · Generate heat-pump demand from outdoor temperature
- [GH-Q08](docs/quests.md#gh-q08) · Build a seeded load-shift and cloud-ramp uncertainty sweep generator

#### Demo 3 · Admit a feeder

Convert a small table, reject an uncleared copy and keep v2 checksums fixed while testing longer and larger cases.

- [GH-Q75](docs/quests.md#gh-q75) · Keep a machine-readable rights register and explain how to bring your own feeder legally
- [GH-Q05](docs/quests.md#gh-q05) · Author the IEEE 69-bus (Baran & Wu 1989) benchmark admission dossier and rights audit
- [GH-Q76](docs/quests.md#gh-q76) · Decide the rights state of the IEEE 33-bus feeder (Baran & Wu 1989)
- [GH-Q78](docs/quests.md#gh-q78) · Decide the rights state of the IEEE 123-bus test feeder
- [GH-Q74](docs/quests.md#gh-q74) · Add scenario schema v3 that records where a feeder came from and what its rights allow
- [GH-Q77](docs/quests.md#gh-q77) · Import a feeder from plain CSV tables, with exact per-unit conversion
- [GH-Q93](docs/quests.md#gh-q93) · Run feeders up to 150 buses within a measured time budget
- [GH-Q79](docs/quests.md#gh-q79) · Decide the rights of one SimBench low-voltage and one medium-voltage network, and admit them if allowed
- [GH-Q80](docs/quests.md#gh-q80) · Run multi-day studies of up to 14 days
- [GH-Q70](docs/quests.md#gh-q70) · Run batteries with controllers: peak shaving and solar self-consumption

#### Demo 4 · Explain the binding constraint

Bracket a solar limit on a rights-cleared case or a labelled substitute. Reconcile losses, stored energy, heating and device actions.

- [GH-Q81](docs/quests.md#gh-q81) · Run the IEEE 33-bus feeder end to end and check it against its published base case
- [GH-Q07](docs/quests.md#gh-q07) · Implement an independently verified substation transformer core and copper loss module
- [GH-Q82](docs/quests.md#gh-q82) · Model transformer heating and ageing from load
- [GH-Q83](docs/quests.md#gh-q83) · Track battery ageing over multi-day studies
- [GH-Q84](docs/quests.md#gh-q84) · Model automatic tap changers and line voltage regulators
- [GH-Q85](docs/quests.md#gh-q85) · Model capacitor banks and fixed reactive devices
- [GH-Q86](docs/quests.md#gh-q86) · Show how much rooftop solar a feeder can take, and where a battery helps most

#### Demo 5 · Compare independent calculations

Publish signed differences and failed intervals against pinned engines. Distinguish a balanced control from phase-specific evidence.

- [GH-Q06](docs/quests.md#gh-q06) · Add an optional isolated pandapower cross-check script for radial AC scenarios
- [GH-Q87](docs/quests.md#gh-q87) · Cross-check results against OpenDSS in one shared report format
- [GH-Q88](docs/quests.md#gh-q88) · Document conventions and a tolerance policy that every cross-check follows
- [GH-Q89](docs/quests.md#gh-q89) · Publish cross-check evidence for the example and IEEE 33-bus feeders, and keep it current in CI
- [GH-Q90](docs/quests.md#gh-q90) · Solve unbalanced three-phase radial feeders
- [GH-Q91](docs/quests.md#gh-q91) · Run the IEEE 123-bus feeder (or a labelled stand-in)
- [GH-Q92](docs/quests.md#gh-q92) · Cross-check three-phase results against OpenDSS
- [GH-Q94](docs/quests.md#gh-q94) · Run the IEEE 69-bus feeder (or a labelled stand-in)

#### Demo 6 · Challenge a result

Compare locked days and synthetic outages at equal budgets. Replay the archive, including infeasible and unresolved cases.

- [GH-Q09](docs/quests.md#gh-q09) · Implement a simulation-only N-1 radial branch outage stress evaluator
- [GH-Q10](docs/quests.md#gh-q10) · Build a matched-budget policy search harness and infeasible-free Pareto frontier extractor
- [GH-Q95](docs/quests.md#gh-q95) · Run a seasonal study: representative weeks across a year
- [GH-Q96](docs/quests.md#gh-q96) · Add smart-inverter volt-var and volt-watt control
- [GH-Q97](docs/quests.md#gh-q97) · Add an EV smart-charging policy
- [GH-Q98](docs/quests.md#gh-q98) · Compute probabilistic hosting capacity under weather and load uncertainty
- [GH-Q99](docs/quests.md#gh-q99) · Restore supply after a branch outage by closing a tie switch
- [GH-Q100](docs/quests.md#gh-q100) · Explore time series, outages and uncertainty in the offline workbench
- [GH-Q101](docs/quests.md#gh-q101) · Show the Pareto frontier of policies in the workbench
- [GH-Q102](docs/quests.md#gh-q102) · Publish a fourth research study: held-out policy search on the IEEE 33-bus feeder
- [GH-Q103](docs/quests.md#gh-q103) · Verify a whole release with one command, built byte-identically on Linux and macOS

## Next 12 months

**Q1 · Dec 2026–Feb 2027 · Reproduce one changed limit.** A student can change a limit, locate the crossing and give a classmate the same evidence. A reviewer can distinguish a hash check from a replay.

- Repeat seeds 17 and 23 at 24 and 96 intervals across Linux and macOS on CPython 3.12–3.14. Name every differing file and field.
- Recheck all three RC4 studies and publish pass, fail or blocked for each. Record rights decisions before importing a feeder.
- Compare a cleared IEEE 33-bus case with pinned engines or record a blocker. A labelled synthetic replacement tests plumbing only.
- Compare three capital options and no build on a fictional five-node case. Recover from a wrong agent suggestion and verify a rights-cleared 33-bus reference or document why it is blocked.

**Q2 · Mar–May 2027 · Account for a week of energy.** A researcher can follow a seven-day battery trajectory across midnight and explain a thermal or voltage constraint.

- Recompute the ledger within 1e-6 kWh and a steady hot spot within 0.1 K. Report every failure.
- Measure the 14-day case and 150-bus bound with runner details. Reject bus 151.
- Compare IEEE 69/123 and SimBench LV/MV where rights and model fit allow. Record per-phase gaps and every omission.
- Compare generation, transformer and efficiency options on seasonal IEEE 69/123-bus and SimBench cases with a second solver and two interoperable clients.

**Q3 · Jun–Aug 2027 · Test against unseen days.** A student can see whether the same conclusion survives four seasonal weeks, locked demand and solar cases, and synthetic single-branch outages.

- Lock input hashes before tuning. Reject split overlap and check energy after timing shifts.
- Show binding limits, unserved kWh and counts of failed solves alongside held-out percentiles. Keep every attempted case.
- Compare matched cases with pinned pandapower and OpenDSS using predeclared tolerances. Publish discrepancies.
- Search 20-year sequences under lead times, annual budgets, service floors and alternative industrial forecasts. Switch agents midway and reproduce a decision disconnected.

**Q4 · Sep–Nov 2027 · Defend a comparison.** A reviewer can reconstruct a loss versus peak-import frontier and verify one offline archive from a preregistered comparison.

- Merge the protocol before results. Count every solver call against equal budgets. Report the held-out frontier with zero infeasible points.
- Reject a tampered artifact by name and reproduce the offline chart from verified records.
- Seek independent replay of all three RC4 studies and a public IEEE feeder with CI green. Keep human first-use and qualified review as separate release gates.
- Test whether the sign of A minus B in total loss (kWh) reverses across two preregistered held-out seasonal cases. Require both policies to be feasible in both cases and both gaps to exceed the declared tolerance. Report a tie, no reversal or an unresolved solve honestly.
- Ask an independent contributor to extend an adapter. Replay ten historical decisions using only evidence available at each date. Test the hypothesis of 20% more feasible connections at equal cost. Report failures, uncertainty, stranded capacity and deferred expenditure.

## In 3 years

2029 target — reconcile ten regional and industrial expansion plans against successive demand vintages and later observed demand. Three-year target — courses and journals can reuse independently checked cases. Document ten course replications and a library of 30 rights-cleared cases with uncertainty and disagreement logs. Publish balanced and unbalanced teaching exercises with explicit equipment assumptions.

## In 5 years

2031 target — adapt 10,000 versioned reference cases to local conditions and let regional and industrial planners negotiate shared budgets and the cost of waiting. Five-year target — independent simulators can compare against an open collection of versioned tests. Have two independent engines regularly publish matching results or documented differences on the same inputs. Preserve old build identities and failed cases so a reader can reproduce a disputed result offline.

## Why Grid Horizons exists

By 2036, give every country and large energy user a revisable 20-year investment plan. Governments, utilities, factories and data centers can reconcile conflicting forecasts, compare dated portfolios and see who invests first, when to delay or retire a project and which evidence would change the choice.

## 12-month vision

Test dated investment alternatives against reproducible physical, financial and service constraints. Preserve the independent AC checks, public-feeder rights, locked holdouts and matched search budgets below. All outcomes are research targets.

### What must be true to hit it

- Cross-platform determinism on Linux and macOS (CPython 3.12+) without breaking the zero-dependency core or historical archive verification.
- Rigorous admission of canonical public feeders (IEEE 33/69/123-bus, SimBench LV/MV) with verified redistribution rights and automated cross-checks against pinned pandapower/OpenDSS reference runs.
- Versioned physics upgrades (transformer core/copper/thermal losses, multi-day chronological coupling, battery degradation, larger radial/weakly meshed networks) where every new model carries an independent residual verifier.
- Strict scientific anti-gaming discipline: equal evaluation budgets across policy searchers, locked train/holdout splits, retained negative/infeasible outcomes, and zero infeasible candidates on any Pareto front.
- A keyboard-accessible, offline HTML/SVG workbench rich enough to serve directly as a publication supplement without requiring any hosted backend.

### First users and contributors

Public planning teams, utilities and large energy users alongside students, teachers, researchers and scientific Python contributors. Use only fictional or rights-cleared research inputs.

### First post-launch stable release proof

A third party on Linux or macOS reproduces all three v1.0.0rc4 studies and runs at least one canonical public IEEE feeder with independent verification green in CI.

### Explicitly out of scope

- Live grid / SCADA control or real-time operational dispatch
- Proprietary utility topologies, restricted network models, or customer metering data
- Electricity markets, tariff arbitrage, or commercial bidding optimization
- Hosted web UIs with server backends, accounts, or telemetry

## 12-month milestones (Q1–Q4)

| Milestone | Quarter | Outcome |
| --- | --- | --- |
| M1 | Q1 · Launch | Contributor-ready open-source foundation |
| M2 | Q1 | Cross-platform Linux & macOS (Python 3.12+) and independent RC4 reproduction |
| M3 | Q1–Q2 | Canonical public feeders (IEEE 33/69/123 & SimBench) and reference-solver truth harness |
| M4 | Q2–Q3 | High-fidelity zero-dependency physics (transformers, multi-day coupling, larger topologies) |
| M5 | Q3 | Adversarial stress-testing: uncertainty sweeps, holdouts, and simulation-only N-1 outages |
| M6 | Q4 | Matched-budget policy search, Pareto frontiers, and publication-grade offline workbench |

### M1 (Q1 · Launch): Contributor-ready open-source foundation

**What a user can do:** Any contributor can clone the repo, run deterministic CI-backed checks, read the 12-month arc, and claim a scoped Tanduna quest or GitHub issue.

Observable outcomes:
- GitHub detects AGPL-3.0-only cleanly from LICENSE without leading whitespace.
- GitHub Actions CI runs runtime tests, plan validation, and quest schema validation on every PR.
- ROADMAP.md, README.md, AGENTS.md, CONTRIBUTING.md, PROGRESS.md, BLOCKERS.md, and 10 scoped quests in tanduna/quests.json (mirrored as GitHub quest issues) are merged.

### M2 (Q1): Cross-platform Linux & macOS (Python 3.12+) and independent RC4 reproduction

**What a user can do:** Researchers and students on either Linux or macOS (CPython 3.12+) can run the full CLI/AC lab, reproduce all three v1.0.0rc4 studies, and verify study archives cleanly.

Observable outcomes:
- CLI and lab accept Linux and macOS on CPython 3.12+ while rejecting unsupported environments with structured JSON errors.
- CI verifies runtime and plan suites across Linux Python 3.12/3.13 and macOS.
- One-command reproduction harness verifies the benchmark, policies, and robustness study suites against recorded numerical tolerances.

### M3 (Q1–Q2): Canonical public feeders (IEEE 33/69/123 & SimBench) and reference-solver truth harness

**What a user can do:** Users can run standard IEEE and SimBench distribution feeders out of the box and inspect exact bus-voltage and loss agreement against pinned pandapower/OpenDSS reference solvers.

Observable outcomes:
- IEEE 33-bus (Baran & Wu 1989) ships first with explicit literature provenance, independent nodal Newton check (<1e-12 pu residual), and base-case loss/voltage regression checks in CI.
- IEEE 69-bus, IEEE 123-bus (balanced reduction + documented scope), and SimBench LV/MV admission matrices publish exact source revisions and redistribution rights.
- Optional isolated pandapower and OpenDSS cross-check adapters run in CI and emit machine-readable discrepancy reports without adding runtime dependencies to the core.

### M4 (Q2–Q3): High-fidelity zero-dependency physics (transformers, multi-day coupling, larger topologies)

**What a user can do:** Engineers can model substation and distribution transformer losses and thermal limits, multi-day/seasonal storage cycles with degradation, and larger radial or weakly meshed feeders.

Observable outcomes:
- Versioned AC scenario/study v3 schema adds transformer core + copper losses and thermal loading checks with independent analytical verification.
- Multi-day and seasonal chronological runs conserve energy across arbitrary interval counts without clipping or silent drift.
- Topology engine scales cleanly beyond 33 buses (supporting 69- and 123-bus feeders and documented weakly meshed loops) with deterministic runtime budgets.

### M5 (Q3): Adversarial stress-testing: uncertainty sweeps, holdouts, and simulation-only N-1 outages

**What a user can do:** Users can actively try to break their candidate storage and tap schedules against unseen weather/load realizations and N-1 branch outages before trusting any performance claim.

Observable outcomes:
- Deterministic seeded uncertainty sweeps quantify how often a nominally feasible policy fails under load/solar shifts and timing delays.
- Immutable train/holdout partition manifests prevent post-hoc tuning on confirmation scenarios.
- Simulation-only N-1 contingency campaigns enumerate supported radial reconfigurations, flag unsupported islanding explicitly, and retain all failure states.

### M6 (Q4): Matched-budget policy search, Pareto frontiers, and publication-grade offline workbench

**What a user can do:** Researchers can run fair, equal-budget optimization across policy families, extract guaranteed-feasible Pareto frontiers, and attach a single offline HTML + study.zip supplement to any paper or course.

Observable outcomes:
- Pluggable searchers (grid, random, evolutionary/surrogate, rule-based) share an enforced evaluation counter and produce matched-budget comparison reports.
- Pareto frontier extractor trades off total loss, peak import, DER hosting capacity, and holdout robustness while strictly excluding every infeasible candidate.
- Accessible offline HTML/SVG workbench renders interactive Pareto fronts, sensitivity tornadoes, bus-voltage heatmaps, and failure disclosures, passing automated accessibility checks.
- Trace M3 feeder admission (GH-Q81) and the M5 seasonal evidence (GH-Q95) to the M6 comparison (GH-Q102). Keep IEEE 69/123 and SimBench LV/MV as scale targets (GH-Q94, GH-Q91 and GH-Q79). A five-bus exercise cannot establish benchmark agreement.
- For independent replay on a rights-cleared IEEE 33-bus feeder, freeze the input, build and protocol hashes. Reproduce both signed loss gaps and one separate infeasible run with its first violating component, interval, value and limit. Keep that run out of the frontier. A labelled substitute leaves public-feeder replay open.

## Canonical programme waves

An offline energy research laboratory with distinct domain models and feasibility before objective comparison.

Original synthetic 13-bus AC feeder laboratory, chronological storage/taps, independent checks, complete study archives and three reproducible computational research packages; public and human gates remain separate.

Synthetic v1.0 computational evidence has bounded model applicability. Original public-feeder, transformer, field, qualified-review and publication contracts remain separately gated; the aspirational programme is not a v1.0 prerequisite.

Original foundation contracts remain DONE for documentation/tooling only. Every new proposal starts PLANNED and later transitions require recorded evidence. The original public feeder, reference solver, transformer and full tap/storage programme remains separate later work.

The source nine-wave programme and all original contracts are preserved byte-for-byte in [lineage](docs/lineage/foundation-2026-09-07/ROADMAP.md). Current outcome waves remap its work without relaxing acceptance. [Reconciliation](docs/lineage/owner-launch-reconciliation.md) records the launch decision and source treatments.

Current v1.0 critical path: nonlinear synthetic laboratory → three frozen computational studies → skeptical reproduction → exact release package → external/qualified review and owner approval → public access and Tanduna readback. Waves 28–30 are the bounded cut; prior aspirational waves retain their own future contracts.

Later domains require their own source, rights, model applicability, reference and qualified-review gates. Exploratory concepts are hypotheses, not promised delivery. Exact dates, paid resources, domain reviewers and external dependency adoption remain unallocated. Cut richer visuals, scale, search and additional domains before quantity integrity, conservation, feasibility and reproducibility.

| Wave | Outcome | Horizon | Tasks |
| --- | --- | --- | ---: |
| 0 | Accepted architecture and planning foundation | foundation | 3 |
| 1 | A synthetic feeder has an honest model contract | 0.1 | 8 |
| 2 | Baseline and storage policy actually execute | 0.1 | 8 |
| 3 | Invalid or infeasible schedules cannot win | 0.1 | 8 |
| 4 | Energy evidence remains inspectable and recoverable | 0.1 | 8 |
| 5 | External users reproduce the tutorial | 0.1 | 8 |
| 6 | Public feeder admission is evidence-based | later 0.x | 11 |
| 7 | Engine adapters reproduce official references | later 0.x | 9 |
| 8 | Transformer losses have bounded credibility | later 0.x | 9 |
| 9 | Time-series coupling conserves quantities | later 0.x | 9 |
| 10 | Tap and storage policies expose their tradeoffs | later 0.x | 11 |
| 11 | Uncertainty can reverse a conclusion | later 0.x | 8 |
| 12 | Holdouts test weather and load transfer | later 0.x | 9 |
| 13 | Outages remain simulation-only | later 0.x | 9 |
| 14 | Numerical assumptions survive cross-checks | later 0.x | 9 |
| 15 | Generation and storage planning remain feasible | long-term | 9 |
| 16 | Component fidelity is earned | long-term | 9 |
| 17 | Lifecycle boundaries remain visible | long-term | 9 |
| 18 | Novel concepts are falsifiable hypotheses | exploratory | 8 |
| 19 | More network classes have explicit support | long-term | 8 |
| 20 | Design proposals retain provenance | long-term | 9 |
| 21 | Search comparisons use equal budgets | long-term | 9 |
| 22 | Pareto candidates survive confirmation | long-term | 9 |
| 23 | The workbench shows model limits accessibly | long-term | 9 |
| 24 | Batch work is isolated and recoverable | long-term | 9 |
| 25 | Portable studies support independent inspection | long-term | 9 |
| 26 | Independent networks challenge transfer | long-term | 9 |
| 27 | Engineering review and release remain bounded | long-term | 10 |
| 28 | A portable nonlinear synthetic feeder laboratory | 1.0 | 5 |
| 29 | Three bounded reproducible computational studies | 1.0 | 4 |
| 30 | Reviewed candidate and authorized public distribution | 1.0 | 3 |

## Wave 0: Accepted architecture and planning foundation

Outcome: Accepted architecture and planning foundation.

Release horizon: **foundation**. Gate: **ACCEPTED_FOUNDATION**.

Entry dependencies: accepted original foundation source.

Assigned tasks: GH-F01, GH-F02, GH-F03.

Exit evidence:
- All original foundation acceptance remains evidenced in the immutable source STATUS record.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 1: A synthetic feeder has an honest model contract

Outcome: A synthetic feeder has an honest model contract.

Release horizon: **0.1**. Gate: **PENDING**.

Entry dependencies: GH-F03.

Assigned tasks: GH-S01, GH-S02, GH-S03, GH-S04, GH-S05, GH-S06, GH-S07, GH-S08.

Exit evidence:
- Separate original demonstration limits from model applicability and roundoff tolerances; no engineering or AC accuracy claim appears.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 2: Baseline and storage policy actually execute

Outcome: Baseline and storage policy actually execute.

Release horizon: **0.1**. Gate: **PENDING**.

Entry dependencies: GH-S02, GH-S04, GH-S05, GH-S06, GH-S07, GH-S08.

Assigned tasks: GH-S09, GH-S10, GH-S11, GH-S12, GH-S13, GH-S14, GH-S15, GH-S16.

Exit evidence:
- Adapter output carries every bus, branch, storage and interval quantity expected by the evaluator, with version and policy identity.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 3: Invalid or infeasible schedules cannot win

Outcome: Invalid or infeasible schedules cannot win.

Release horizon: **0.1**. Gate: **PENDING**.

Entry dependencies: GH-S04, GH-S06, GH-S07, GH-S08, GH-S15, GH-S16.

Assigned tasks: GH-S17, GH-S18, GH-S19, GH-S20, GH-S21, GH-S22, GH-S23, GH-S24.

Exit evidence:
- Mutations cover units, topology, impossible capacity/SOC, limits, incomplete output and changed exogenous conditions; each fails for its intended reason.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 4: Energy evidence remains inspectable and recoverable

Outcome: Energy evidence remains inspectable and recoverable.

Release horizon: **0.1**. Gate: **PENDING**.

Entry dependencies: GH-S16, GH-S23, GH-S24.

Assigned tasks: GH-S25, GH-S26, GH-S27, GH-S28, GH-S29, GH-S30, GH-S31, GH-S32.

Exit evidence:
- Keyboard operation, headings/table labels, visible focus, narrow/zoom layouts and non-color failure cues pass observed checks; errors offer recovery.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 5: External users reproduce the tutorial

Outcome: External users reproduce the tutorial.

Release horizon: **0.1**. Gate: **PENDING**.

Entry dependencies: GH-S03, GH-S09, GH-S24, GH-S27, GH-S29, GH-S30, GH-S31, GH-S32.

Assigned tasks: GH-S33, GH-S34, GH-S35, GH-S36, GH-S37, GH-S38, GH-S39, GH-S40.

Exit evidence:
- Authorized supported workflow publishes waves/tasks/dependencies/scope/access instructions; public read-back reconciles returned native IDs and partial failures.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 6: Public feeder admission is evidence-based

Outcome: Public feeder admission is evidence-based.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-F03.

Assigned tasks: GH-001, GH-002, GH-003, GH-P06-01, GH-P06-02, GH-P06-03, GH-P06-04, GH-P06-05, GH-P06-06, GH-P06-07, GH-P06-08.

Exit evidence:
- A reviewer can accept or reject the complete source/rights/reference matrix; failed candidates and reasons remain retained.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 7: Engine adapters reproduce official references

Outcome: Engine adapters reproduce official references.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-001, GH-002, GH-003, GH-P06-08.

Assigned tasks: GH-004, GH-P07-01, GH-P07-02, GH-P07-03, GH-P07-04, GH-P07-05, GH-P07-06, GH-P07-07, GH-P07-08.

Exit evidence:
- Actual small-case time, memory and output size establish a local budget and abort/recovery behavior without universal hardware claims.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 8: Transformer losses have bounded credibility

Outcome: Transformer losses have bounded credibility.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-001, GH-002, GH-003.

Assigned tasks: GH-005, GH-P08-01, GH-P08-02, GH-P08-03, GH-P08-04, GH-P08-05, GH-P08-06, GH-P08-07, GH-P08-08.

Exit evidence:
- Qualified interpretation records validated range, residuals, uncertainty and prohibited extrapolation before use in comparisons.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 9: Time-series coupling conserves quantities

Outcome: Time-series coupling conserves quantities.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-001, GH-002, GH-003.

Assigned tasks: GH-006, GH-P09-01, GH-P09-02, GH-P09-03, GH-P09-04, GH-P09-05, GH-P09-06, GH-P09-07, GH-P09-08.

Exit evidence:
- Compare local coupling limitations against FMI/HELICS cost and conformance; adoption waits for measured need and dependency approval.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 10: Tap and storage policies expose their tradeoffs

Outcome: Tap and storage policies expose their tradeoffs.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-004, GH-005, GH-006.

Assigned tasks: GH-007, GH-008, GH-009, GH-P10-01, GH-P10-02, GH-P10-03, GH-P10-04, GH-P10-05, GH-P10-06, GH-P10-07, GH-P10-08.

Exit evidence:
- Public feeder, transformer and coupling evidence support fixed/tap/storage policies and reproduction required by GH-007 through GH-009.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 11: Uncertainty can reverse a conclusion

Outcome: Uncertainty can reverse a conclusion.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-007, GH-008, GH-009.

Assigned tasks: GH-P11-01, GH-P11-02, GH-P11-03, GH-P11-04, GH-P11-05, GH-P11-06, GH-P11-07, GH-P11-08.

Exit evidence:
- A sensitivity report identifies which assumption could change a decision and proposes bounded additional evidence without promising a winner.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 12: Holdouts test weather and load transfer

Outcome: Holdouts test weather and load transfer.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-007, GH-008, GH-009.

Assigned tasks: GH-010, GH-P12-01, GH-P12-02, GH-P12-03, GH-P12-04, GH-P12-05, GH-P12-06, GH-P12-07, GH-P12-08.

Exit evidence:
- A fixed report binds selected policy, partition history and all holdout outcomes including negative or indeterminate conclusions.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 13: Outages remain simulation-only

Outcome: Outages remain simulation-only.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-007, GH-008, GH-009.

Assigned tasks: GH-011, GH-P13-01, GH-P13-02, GH-P13-03, GH-P13-04, GH-P13-05, GH-P13-06, GH-P13-07, GH-P13-08.

Exit evidence:
- Scenario enumeration, unsupported contingencies and no-live-operation limits accompany reproducible outage results.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 14: Numerical assumptions survive cross-checks

Outcome: Numerical assumptions survive cross-checks.

Release horizon: **later 0.x**. Gate: **PENDING**.

Entry dependencies: GH-007, GH-008, GH-009.

Assigned tasks: GH-012, GH-P14-01, GH-P14-02, GH-P14-03, GH-P14-04, GH-P14-05, GH-P14-06, GH-P14-07, GH-P14-08.

Exit evidence:
- Validated configurations, discrepancy limits, unresolved cases and allowed interpretations bind the exact adapter revision.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 15: Generation and storage planning remain feasible

Outcome: Generation and storage planning remain feasible.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-010, GH-011, GH-012.

Assigned tasks: GH-013, GH-P15-01, GH-P15-02, GH-P15-03, GH-P15-04, GH-P15-05, GH-P15-06, GH-P15-07, GH-P15-08.

Exit evidence:
- Reproducible portfolios disclose feasible energy, service, cost/degradation assumptions, sensitivity and unsupported extrapolations.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 16: Component fidelity is earned

Outcome: Component fidelity is earned.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-010, GH-011, GH-012.

Assigned tasks: GH-014, GH-P16-01, GH-P16-02, GH-P16-03, GH-P16-04, GH-P16-05, GH-P16-06, GH-P16-07, GH-P16-08.

Exit evidence:
- Qualified review states supported material/load/cooling range and rejects unsupported component-gain or certification claims.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 17: Lifecycle boundaries remain visible

Outcome: Lifecycle boundaries remain visible.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-010, GH-011, GH-012.

Assigned tasks: GH-015, GH-P17-01, GH-P17-02, GH-P17-03, GH-P17-04, GH-P17-05, GH-P17-06, GH-P17-07, GH-P17-08.

Exit evidence:
- Boundary, lifetime and geography variations that reverse ordering produce bounded/indeterminate conclusions with full inventory provenance.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 18: Novel concepts are falsifiable hypotheses

Outcome: Novel concepts are falsifiable hypotheses.

Release horizon: **exploratory**. Gate: **PENDING**.

Entry dependencies: GH-012, GH-P17-01.

Assigned tasks: GH-P18-01, GH-P18-02, GH-P18-03, GH-P18-04, GH-P18-05, GH-P18-06, GH-P18-07, GH-P18-08.

Exit evidence:
- Advantage language requires conservation, model validity, feasible service and independent review; speculative results remain hypotheses.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 19: More network classes have explicit support

Outcome: More network classes have explicit support.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-012.

Assigned tasks: GH-P19-01, GH-P19-02, GH-P19-03, GH-P19-04, GH-P19-05, GH-P19-06, GH-P19-07, GH-P19-08.

Exit evidence:
- A reader can see tested combinations, unsupported classes and which source assumptions fail across network families.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 20: Design proposals retain provenance

Outcome: Design proposals retain provenance.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-013, GH-014, GH-015.

Assigned tasks: GH-016, GH-P20-01, GH-P20-02, GH-P20-03, GH-P20-04, GH-P20-05, GH-P20-06, GH-P20-07, GH-P20-08.

Exit evidence:
- A bounded agent workflow is admitted only after schema, provenance, isolation and fixed-baseline evidence pass.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 21: Search comparisons use equal budgets

Outcome: Search comparisons use equal budgets.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-013, GH-014, GH-015, GH-P20-08.

Assigned tasks: GH-017, GH-P21-01, GH-P21-02, GH-P21-03, GH-P21-04, GH-P21-05, GH-P21-06, GH-P21-07, GH-P21-08.

Exit evidence:
- Matched-budget results report gains, losses or indeterminacy against both fixed and random/grid methods without cherry-picking.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 22: Pareto candidates survive confirmation

Outcome: Pareto candidates survive confirmation.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-013, GH-014, GH-015, GH-P21-08.

Assigned tasks: GH-018, GH-P22-01, GH-P22-02, GH-P22-03, GH-P22-04, GH-P22-05, GH-P22-06, GH-P22-07, GH-P22-08.

Exit evidence:
- Frozen candidates, access history, failures, uncertainty and independent review support bounded tradeoff conclusions.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 23: The workbench shows model limits accessibly

Outcome: The workbench shows model limits accessibly.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-016, GH-017, GH-018.

Assigned tasks: GH-019, GH-P23-01, GH-P23-02, GH-P23-03, GH-P23-04, GH-P23-05, GH-P23-06, GH-P23-07, GH-P23-08.

Exit evidence:
- Actual participants complete declared evidence-finding/comparison tasks; observations and unresolved accessibility limits are recorded honestly.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 24: Batch work is isolated and recoverable

Outcome: Batch work is isolated and recoverable.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-016, GH-017, GH-018.

Assigned tasks: GH-020, GH-P24-01, GH-P24-02, GH-P24-03, GH-P24-04, GH-P24-05, GH-P24-06, GH-P24-07, GH-P24-08.

Exit evidence:
- Artifact integrity, remote cancellation, cost reconciliation and explicit resource/account approval precede distributed deployment.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 25: Portable studies support independent inspection

Outcome: Portable studies support independent inspection.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-016, GH-017, GH-018.

Assigned tasks: GH-021, GH-P25-01, GH-P25-02, GH-P25-03, GH-P25-04, GH-P25-05, GH-P25-06, GH-P25-07, GH-P25-08.

Exit evidence:
- A fresh environment reconstructs supported results and failures from the lawful bundle, recording deviations and observer type.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 26: Independent networks challenge transfer

Outcome: Independent networks challenge transfer.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-019, GH-020, GH-021.

Assigned tasks: GH-022, GH-P26-01, GH-P26-02, GH-P26-03, GH-P26-04, GH-P26-05, GH-P26-06, GH-P26-07, GH-P26-08.

Exit evidence:
- An identified independent observer/reviewer records actual reconstruction steps, differences and bounded conclusions.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 27: Engineering review and release remain bounded

Outcome: Engineering review and release remain bounded.

Release horizon: **long-term**. Gate: **PENDING**.

Entry dependencies: GH-019, GH-020, GH-021.

Assigned tasks: GH-023, GH-024, GH-P27-01, GH-P27-02, GH-P27-03, GH-P27-04, GH-P27-05, GH-P27-06, GH-P27-07, GH-P27-08.

Exit evidence:
- Review chooses CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE using reference validity, uncertainty, rights and measured cost rather than backlog counts.
- All assigned task acceptance has evidence at the required level; task counts alone cannot pass this gate.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 28: A portable nonlinear synthetic feeder laboratory

Outcome: A portable nonlinear synthetic feeder laboratory.

Release horizon: **1.0**. Gate: **LOCAL_RUNTIME_VERIFIED**.

Entry dependencies: GH-F03.

Assigned tasks: GH-V01, GH-V02, GH-V03, GH-V04, GH-V05.

Exit evidence:
- Every assigned acceptance has actual artifact evidence at the required level.
- Human review, owner approval, public distribution and native adoption remain separate states.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 29: Three bounded reproducible computational studies

Outcome: Three bounded reproducible computational studies.

Release horizon: **1.0**. Gate: **LOCAL_REPRODUCTION_VERIFIED**.

Entry dependencies: GH-V05.

Assigned tasks: GH-V06, GH-V07, GH-V08, GH-V09.

Exit evidence:
- Every assigned acceptance has actual artifact evidence at the required level.
- Human review, owner approval, public distribution and native adoption remain separate states.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Wave 30: Reviewed candidate and authorized public distribution

Outcome: Reviewed candidate and authorized public distribution.

Release horizon: **1.0**. Gate: **HUMAN_REVIEW_AND_PUBLIC_APPROVAL_PENDING**.

Entry dependencies: GH-V09.

Assigned tasks: GH-V10, GH-V11, GH-V12.

Exit evidence:
- Every assigned acceptance has actual artifact evidence at the required level.
- Human review, owner approval, public distribution and native adoption remain separate states.

Gate decisions: CONTINUE, REDIRECT, DESCOPE, HOLD or TERMINATE. An unresolved prerequisite or missing required human/qualified evidence keeps the affected gate open.

## Publication and release state

Native publication state: NOT_PUBLISHED. 2026-12-11 · The public board shows 50 active contributor quests. The September ledger of 255 contracts remains a separate unpublished export. Its September observation (zero tasks, project prj_d7ab70af9e4710ae50d34c3c7317d1e9) is historical. No native task mapping is inferred.

The discussion proposal is not accepted delivery authority. Private drafts may exist; compare authenticated state before any write. Exact native IDs are acquired from supported publication and read-back; a local export is not publication.

Current access instructions: PUBLIC_RC4_DOWNLOADS_AND_RUNTIME_VERIFIED. Download the exact RC4 complete ZIP or zipapp from the release page; follow README.md. All 14 anonymous downloads matched approved hashes and the downloaded app passed 22 clean-environment checks on the same Linux host.

Replan when rights fail, references disagree, coupling breaks conservation, confirmation becomes tuning data, uncertainty reverses conclusions, reviewer availability changes or measured workload invalidates architecture assumptions. Preserve negative evidence and reopen only affected downstream claims.
