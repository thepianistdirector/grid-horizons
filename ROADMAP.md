# Grid Horizons outcome roadmap

Generated from `plan/tasks.json`; regenerate with `python3 tools/render_plan.py`. Current delivery is the bounded v1.0 contract in docs/v1/CONTRACT.md; historical 0.1 and long-term contracts remain preserved.

## In plain words

Grid Horizons lets anyone test what rooftop solar, electric cars, heat pumps and home batteries will do to a neighbourhood's electricity network, on an ordinary laptop and for free, and get an answer that someone else can check exactly.

Before a street adds twenty heat pumps or a car park adds chargers, someone has to ask: will the wires overheat, or will the voltage at the far end of the street drop too low? Today that question is answered either with expensive closed software that students and independent researchers cannot inspect, or with homemade scripts whose "best" plan quietly breaks the network's safe limits. Grid Horizons simulates the network hour by hour, never calls a plan a winner if it breaks a limit, and packs every study into one file that anyone can re-run to get the same numbers.

**Who it is for.** **Students and teachers** of electrical engineering who need a simulator they can open, read and run without a licence. **Researchers** who want results a reviewer can re-run exactly, instead of a chart in a paper nobody can check. **Python developers** who like careful numerical work and want to help the energy transition with tested code. It is a research and teaching tool. It never controls a real network.

## Next 3 months

**Month 1, 8 December to 4 January: easy to start, easy to check.** A newcomer follows one tested page from download to an opened report, error messages say exactly what to fix, three contrasting example neighbourhoods show why a long rural line behaves differently from a dense city street, and a first contribution has a clear path. Then one command re-checks every published result, and the automatic tests prove Linux and macOS produce identical numbers. Waves 1 and 2.

**Month 2, 5 January to 1 February: the first real public network.** The simulator learns to record where a network came from and whether its data may be shared, refuses data whose rights are not cleared, and turns ordinary spreadsheet-style tables into networks. Then the standard IEEE 33-bus research feeder runs end to end, its results match the numbers published for it, and a user can see how much rooftop solar it can take. Waves 3 and 4.

**Month 3, 2 February to 1 March: independent agreement and a release.** Independent open-source simulators re-compute the same networks, and every difference is published in one shared format with the tolerance that was set in advance. Networks of up to 150 connection points run within a measured time, the 69-bus feeder and a European SimBench network are admitted or clearly blocked, and the quarter ends with a release candidate that anyone can verify with one command. Waves 5 and 6.

### Waves and quests

Every quest below is written as a Tanduna task for one plan with six two-week waves (grouping in [tanduna/quarter-plan.json](tanduna/quarter-plan.json)); the plan is under review and not yet published on the [Grid Horizons Tanduna roadmap](https://tanduna.com/projects/grid-horizons/roadmap). Each quest has its goal, work instructions, acceptance criteria, allowed paths, test command and dependencies. Quests GH-Q01 to GH-Q10 (runtime diagnostics, study integrity verifier, CSV export, IEEE 69-bus rights dossier, pandapower cross-check, and later physics, stress-test and search quests) were published earlier and also remain open.

#### Wave 1 · Dec 8–21: A newcomer runs a first study in ten minutes

A newcomer on Linux or macOS follows one page from download to an opened report, every input error says what to fix, and their first contribution has a clear path.

- GH-Q11 · Write a first-study tutorial whose commands are tested (size M)
- GH-Q12 · Make every scenario validation error name the field and the fix (size S)
- GH-Q13 · Add a plain-language glossary of grid terms (size S)
- GH-Q14 · Ship three original example feeders: long rural, dense urban and solar-heavy (size M)
- GH-Q15 · Add `lab explain` to summarise a study in plain words (size M)
- GH-Q16 · Test on Python 3.13 for macOS and 3.14 for Linux in CI (size S)
- GH-Q51 · Add a first-contribution walkthrough to CONTRIBUTING.md (size S)
- GH-Q52 · Check that every command shown in the README runs (size S)
- GH-Q53 · Document every scenario field in one table (size S)

#### Wave 2 · Dec 22–Jan 4: Every published result re-checks with one command

Anyone runs one command and gets a pass or fail for each published study, and CI proves Linux and macOS produce the same results.

- GH-Q17 · Reproduce all three published studies with one command (size M)
- GH-Q18 · Prove in CI that Linux and macOS produce identical study results (size M)
- GH-Q19 · Make `lab verify` explain each failed check in plain words (size S)
- GH-Q20 · Add `lab diff` to compare two studies (size M)
- GH-Q21 · Write a reproduction guide for third parties (size S)
- GH-Q22 · Add an issue form for third-party reproduction reports (size S)
- GH-Q54 · Run every local check with one command (size S)
- GH-Q55 · Publish the expected results of the tutorial example (size S)

#### Wave 3 · Jan 5–18: Public feeders can be described honestly

The lab accepts a feeder taken from a public source, records its citation and rights state, refuses data whose rights do not allow the use, and imports feeders from plain tables.

- GH-Q23 · Add scenario schema v3 that records public-source provenance (size M)
- GH-Q24 · Create a machine-readable register of data-source rights (size S)
- GH-Q25 · Decide the rights state of the IEEE 33-bus feeder (Baran & Wu 1989) (size M)
- GH-Q26 · Add per-unit conversion helpers with exact round trips (size S)
- GH-Q27 · Import a feeder from plain CSV tables (size M)
- GH-Q28 · Publish a JSON Schema for scenario files (size M)
- GH-Q56 · Add `lab describe` to summarise a feeder before running it (size S)
- GH-Q57 · Explain how to bring your own feeder legally (size S)
- GH-Q62 · Ship an original CSV example feeder to copy (size S)

#### Wave 4 · Jan 19–Feb 1: The IEEE 33-bus feeder runs end to end

A user runs the IEEE 33-bus feeder (or a labelled stand-in plus a loader for their own copy), its base case matches the published numbers, and they can see how much solar it takes.

- GH-Q29 · Add the IEEE 33-bus scenario, or a labelled stand-in, per the rights decision (size M)
- GH-Q30 · Add an independent nodal check of every power-flow solution (size M)
- GH-Q31 · Show the IEEE 33-bus base case matches the published losses and voltages (size M)
- GH-Q32 · Turn a single-snapshot feeder into an original 24-hour day (size S)
- GH-Q33 · Show the feeder's source, citation and rights state in the report (size S)
- GH-Q34 · Write a walkthrough: where should a battery go on the IEEE 33-bus feeder? (size S)
- GH-Q58 · Show how much rooftop solar the IEEE 33-bus feeder can take (size M)
- GH-Q59 · Draw voltage along the feeder from the substation to the far end (size M)

#### Wave 5 · Feb 2–15: Independent engines agree with the lab

Results on the example feeder and the IEEE 33-bus feeder are checked against independent open-source engines, with every gap published in one shared format and every tolerance justified.

- GH-Q35 · Pin a hash-locked optional environment for engine cross-checks (size S)
- GH-Q37 · Document sign and angle conventions for every engine (size S)
- GH-Q60 · Define one report format shared by every cross-check tool (size S)
- GH-Q36 · Add an optional OpenDSS cross-check for radial scenarios (size M)
- GH-Q38 · Write a tolerance policy and keep tools in agreement with it (size S)
- GH-Q39 · Run engine cross-checks in an optional CI workflow (size S)
- GH-Q40 · Publish cross-check evidence for the example and IEEE 33-bus feeders (size M)
- GH-Q61 · Explain the cross-check results in plain words (size S)

#### Wave 6 · Feb 16–Mar 1: Bigger feeders and a release anyone can verify

Feeders up to 150 buses run with a measured time budget, the 69-bus and SimBench cases are admitted or clearly blocked, and a release candidate can be verified with one command.

- GH-Q41 · Allow feeders up to 150 buses under schema v3 (size M)
- GH-Q43 · Add the IEEE 69-bus scenario, or a labelled stand-in, per its rights decision (size M)
- GH-Q44 · Decide the rights state of one SimBench low-voltage network (size M)
- GH-Q45 · Generate original large feeders for stress tests (size S)
- GH-Q42 · Benchmark solve time on 13, 33, 69 and 150-bus feeders (size S)
- GH-Q46 · Verify a whole release with one command (size M)
- GH-Q48 · Write a release checklist (size S)
- GH-Q49 · Prove the release build is byte-identical on Linux and macOS (size M)
- GH-Q50 · Write a plain-language page of known limitations (size S)
- GH-Q47 · Write a plain-language changelog for the quarter (size S)

## Next 12 months

**Quarter 1 (December to February): real networks, checked twice.** By March you can run a standard public research network, see it match its published results and see two other simulators agree with it. Today you can only run a made-up network.

**Quarter 2 (March to May): physics that matches real equipment.** By June you can model transformers that heat up under load, run a week or a whole season instead of one day, and use larger networks such as the 123-bus research feeder. Today a study is one day long and transformers are not modelled.

**Quarter 3 (June to August): try to break your plan before you trust it.** By September you can test a battery or voltage plan against hundreds of unseen weather and demand days and against single line failures, with test days locked away so nobody can tune on them. Today the published robustness study checks chosen plans on 48 held-out operating cases, with no line-failure tests.

**Quarter 4 (September to November): find the best plans fairly.** By December you can let several search methods hunt for the best plans with exactly the same effort each, see the trade-off between losses and peak demand with no failing plan on it, and attach one offline report and archive to a paper or a course.

## In 3 years

Grid Horizons is the open lab that university courses on electricity distribution use for assignments, and that journals accept as the reproducible supplement to a paper. It covers unbalanced three-phase networks, heat pumps and electric-car fleets as flexible demand, and maps of how much solar each street can take. A community-maintained library holds dozens of public networks with cleared rights, each checked against independent simulators. A study archive is a citable object that a reviewer re-runs in a minute on any laptop.

## In 5 years

Any student, town planner or energy cooperative can ask "what happens to our street if every house adds a heat pump?" and get an answer they can open, read and re-check, with no licence and no account. Grid Horizons' library of open networks and agreed answers becomes the common test that other simulators measure themselves against, so a published grid study is something you verify rather than something you trust. It stays a simulation and teaching tool: it never touches a live network.

## Why Grid Horizons exists

Distribution-grid decarbonization research (rooftop solar, EVs, heat pumps, batteries, and voltage regulation) is trapped between expensive, opaque proprietary desktop tools that students and independent researchers cannot audit or share reproducibly, and fragile scripts whose winning schedules silently violate voltage/thermal limits or hide conversion losses. Grid Horizons exists to make auditable, byte-reproducible distribution-grid studies the open default—runnable on any plain laptop with zero proprietary licenses and zero cloud accounts.

## 12-month vision

Within 12 months, Grid Horizons becomes the open gold standard for distribution-grid storage, tap, and DER engineering studies on Linux and macOS (CPython 3.12+): researchers, students, and scientific Python developers can load canonical public feeders (IEEE 33/69/123-bus and SimBench LV/MV networks), run multi-day and seasonal nonlinear AC + transformer thermal/loss + storage/tap studies, cross-validate every trajectory against pinned reference solvers (pandapower / OpenDSS), stress-test policies under weather/load uncertainty and simulation-only N-1 contingencies, discover held-out multi-objective Pareto frontiers under matched-budget policy search, and hand any reviewer a single checksum-verified archive (study.zip + offline interactive HTML workbench) that replays byte-for-byte with one command.

### What must be true to hit it

- Cross-platform determinism on Linux and macOS (CPython 3.12+) without breaking the zero-dependency core or historical archive verification.
- Rigorous admission of canonical public feeders (IEEE 33/69/123-bus, SimBench LV/MV) with verified redistribution rights and automated cross-checks against pinned pandapower/OpenDSS reference runs.
- Versioned physics upgrades (transformer core/copper/thermal losses, multi-day chronological coupling, battery degradation, larger radial/weakly meshed networks) where every new model carries an independent residual verifier.
- Strict scientific anti-gaming discipline: equal evaluation budgets across policy searchers, locked train/holdout splits, retained negative/infeasible outcomes, and zero infeasible candidates on any Pareto front.
- A keyboard-accessible, offline HTML/SVG workbench rich enough to serve directly as a publication supplement without requiring any hosted backend.

### First users and contributors

Electrical engineering researchers, university students, and scientific Python developers seeking reproducible, auditable distribution-grid simulations without proprietary licenses.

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

Native publication state: NOT_PUBLISHED. 2026-09-07: public tasks count 0; no published native plan; private drafts unverified.

The discussion proposal is not accepted delivery authority. Private drafts may exist; compare authenticated state before any write. Exact native IDs are acquired from supported publication and read-back; a local export is not publication.

Current access instructions: PUBLIC_RC4_DOWNLOADS_AND_RUNTIME_VERIFIED. Download the exact RC4 complete ZIP or zipapp from the release page; follow README.md. All 14 anonymous downloads matched approved hashes and the downloaded app passed 22 clean-environment checks on the same Linux host.

Replan when rights fail, references disagree, coupling breaks conservation, confirmation becomes tuning data, uncertainty reverses conclusions, reviewer availability changes or measured workload invalidates architecture assumptions. Preserve negative evidence and reopen only affected downstream claims.
