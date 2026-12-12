# What would convince a reviewer?

On 11 December 2026, [Tanduna](https://tanduna.com/projects/grid-horizons/quests) listed 50 active quests. Follow the live brief for the full contract, current claim, model, size, manual checks and branch rules. These cards preserve the published checks. Commands are acceptance targets for the corresponding implementation. Many tests do not exist on main yet.

The [12 December observation](../tanduna/board-observation.json) records the public project ID and wave membership. Offline checks compare local copies only. They cannot authenticate the observation or confirm current status. For a fresh comparison, read the project and every open quest from Tanduna and group the quest codes by published wave.

Read “After” as merged prerequisites. Four gates cross plan boundaries (08 → 98, 09 → 99, 10 → 101 and 102). GH-Q05, GH-Q06 and GH-Q07 remain conditional inputs to 94, 87/89 and 82 respectively. Keep shared files on the latest main. In particular, coordinate edits to the lab CLI and report. See [the machine-readable order](../tanduna/quarter-plan.json).

Write the failing check first. Work only in the listed paths. Preserve the licence, lineage, evaluator isolation, holdouts and tolerances. Retain failures and exclude infeasible candidates. Use original synthetic data unless explicit rights permit a research input. No operational use. Before merge, require green CI and two independent approvals on the current head. Both reviewers must be outside the author's model family and from different families under the [active model list](../.github/review-models.json). For an OpenAI author, require Opus 5.5 and Gemini 4 Neon. Verify merged evidence before changing quest state.

## GH-Q63

**Give newcomers one tested path from clone to first study and first contribution** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_5d5452850380d515c4f46d22b5ce7c8d) · revision 1

- **After** no prerequisites.
- **Start** — Run the example in a clean directory and change one expected digit to prove the test catches drift.
- **Exclude** — Running arbitrary Markdown as a shell script or promising a measured onboarding time.
- **Paths** — `docs/tutorial/`, `docs/glossary.md`, `README.md`, `CONTRIBUTING.md`, `tools/expected_results.py`, `tests/test_docs_commands.py`
- **Check** — Every `<!-- tested -->` block in README.md and docs/tutorial/first-study.md runs in the default test suite and passes on Linux and macOS CI.
- **Check** — docs/tutorial/expected-results.md is byte-identical to a fresh run of tools/expected_results.py, and the test fails when one number is edited.
- **Check** — docs/glossary.md defines every term in the test's term list, and the test fails when one definition is removed.
- **Check** — CONTRIBUTING.md has a first-contribution section that links to the tutorial and the quest list.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_docs_commands.py -v
~~~

## GH-Q14

**Ship three original example feeders: long rural, dense urban and solar-heavy** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_567431f797048b244485925e9c6fba02) · revision 2

- **After** no prerequisites.
- **Start** — Generate a long line with a low end voltage. Match the failing bus and interval to the saved record.
- **Exclude** — External feeders and changes to model limits or solver code.
- **Paths** — `tools/generate_examples.py`, `scenarios/examples/`, `tests/test_examples.py`
- **Check** — Running tools/generate_examples.py twice produces byte-identical copies of its three files in scenarios/examples/.
- **Check** — All three scenarios pass ac.validate and produce studies that pass `lab verify`.
- **Check** — The rural-long example has at least one infeasible baseline interval caused by low voltage, and the solar-heavy example has at least one caused by high voltage; both are reported, never clipped.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_examples.py -v
~~~

## GH-Q20

**Add `lab diff` to compare two studies** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_456a782201730ea9310c5c804cfc1d47) · revision 3

- **After** no prerequisites.
- **Start** — Compare two verified copies, then change one current limit and corrupt one file in a third copy.
- **Exclude** — Ranking across scenarios, mutation of evidence and deltas invented for failed solves.
- **Paths** — `src/grid_horizons/study_diff.py`, `src/grid_horizons/lab.py`, `tests/test_study_diff.py`
- **Check** — `lab diff` prints changed inputs and per-policy deltas, and reports 'no differences' for identical studies.
- **Check** — Unverified studies are rejected before comparison.
- **Check** — Tests cover identical, changed and unverified inputs.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_study_diff.py -v
~~~

## GH-Q04

**Add CSV trajectory export for per-bus voltages and branch loading** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_0c7becc5ec67bf3236b7f4facd68a247) · revision 3

- **After** no prerequisites.
- **Start** — Read row zero of a verified baseline and match each loading ratio to the branch endpoints. Corrupt its hash before trying again.
- **Exclude** — Changes to study files, overwrites and inferred values for missing intervals.
- **Paths** — `src/grid_horizons/lab.py`, `tests/test_ac_lab.py`
- **Check** — Running `python3 grid-horizons.py lab export-csv STUDY --output OUTDIR` verifies the study first, refuses to overwrite an existing OUTDIR, and writes per-policy voltage and branch-loading CSVs with explicit unit headers.
- **Check** — Corrupt or unverified study directories are rejected before writing any CSV output.
- **Check** — Unit tests validate CSV headers, row counts, and numeric agreement with summary.json.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ac_lab.py -v
~~~

## GH-Q64

**Make every input and environment error say what is wrong and how to fix it** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_8c7f64c18493ade93b2c3669857e7355) · revision 1

- **After** no prerequisites.
- **Start** — Reject one invalid branch resistance with its indexed path. Check the runtime keys against PR #25 before extending the lab.
- **Exclude** — Changing domains or editing the separate CLI outside the fence. Preserve platform if present and supply the required system key.
- **Paths** — `src/grid_horizons/ac.py`, `src/grid_horizons/lab.py`, `tools/render_field_reference.py`, `docs/reference/scenario-fields.md`, `tests/test_input_errors.py`
- **Check** — Every validation rule in ac.validate has a test case asserting its field path, allowed domain and fix text.
- **Check** — No bound or check is relaxed: every existing test passes unchanged and a scenario that was rejected before is still rejected.
- **Check** — docs/reference/scenario-fields.md is byte-identical to a fresh render, and the test fails when a field is added to the table without regenerating.
- **Check** — The unsupported-environment error JSON includes system, implementation and python_version.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_input_errors.py -v
~~~

## GH-Q65

**Explain feeders, studies and failed checks in plain words: `lab describe`, `lab explain` and `lab verify --explain`** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_e29b1b5d2995b8bc9829e63a6e025fe2) · revision 1

- **After** no prerequisites.
- **Start** — Record a branch overload and corrupt two files. Check the first physical violation separately from both integrity errors.
- **Exclude** — Guessing a bus for a branch or bypassing verification.
- **Paths** — `src/grid_horizons/explain.py`, `src/grid_horizons/lab.py`, `tests/test_explain.py`, `docs/reference/explain.md`
- **Check** — The `describe` and `explain` outputs contain the values of scenario.json and summary.json exactly (checked by the test).
- **Check** — For an infeasible policy, `explain` names the interval, bus, quantity, value and limit of its first violation.
- **Check** — `lab verify --explain` reports both injected failures in a study with two tampered files and exits non-zero; `lab verify` without the flag is unchanged.
- **Check** — `explain` refuses an unverified study.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_explain.py -v
~~~

## GH-Q67

**Publish a stable, documented Python API for running studies from notebooks and scripts** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_590f817404d9a96172fee299a4144956) · revision 1

- **After** no prerequisites.
- **Start** — Run the same scenario from a script and the CLI. Compare the raw policy bytes.
- **Exclude** — A second solver or stability promises for internal modules.
- **Paths** — `src/grid_horizons/api.py`, `src/grid_horizons/__init__.py`, `docs/reference/api.md`, `tests/test_api.py`
- **Check** — A study run through the API has byte-identical scenario.json, per-policy record files and feasibility.csv to the same scenario run through the CLI.
- **Check** — Every public function has a docstring that states units and raised exceptions.
- **Check** — The example code in docs/reference/api.md is executed by the test.
- **Check** — The core stays pure Python standard library.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_api.py -v
~~~

## GH-Q66

**Prove Linux and macOS give byte-identical studies on Python 3.12 to 3.14, and run every check with one command** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_2209aa1ed3736d506f55f54aba4dd4e2) · revision 3

- **After** no prerequisites.
- **Start** — Compare seed 17 at 24 intervals across two job directories and flip one byte.
- **Exclude** — Platform-specific golden files or rounding a mismatch away.
- **Paths** — `.github/workflows/ci.yml`, `tools/compare_checksums.py`, `tools/check_all.py`, `tests/test_check_all.py`, `CONTRIBUTING.md`, `tests/fixtures/reference/`, `tests/test_reference_outputs.py`
- **Check** — CI runs six verify jobs plus the comparison job.
- **Check** — tools/compare_checksums.py fails when one study file differs and names the file and the job.
- **Check** — tools/check_all.py exits non-zero when any step fails and prints which.
- **Check** — The excluded files (summary.json, report.html, manifest.json, checksums.json) are listed with their reason in the script and in CONTRIBUTING.md, and no numeric value is rounded before comparison.
- **Check** — tests/test_reference_outputs.py re-runs the named reference examples and fails, naming the file, when the SHA-256 of any of their scenario.json, per-policy record files or feasibility.csv differs from tests/fixtures/reference/checksums.json; one committed set serves all six jobs.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_check_all.py -v
PYTHONPATH=src python3 -m unittest tests/test_reference_outputs.py -v
~~~

## GH-Q68

**Let a third party re-check all three published studies with one command and report the result** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_6fab18086afd73107afd53a30180f566) · revision 1

- **After** no prerequisites.
- **Start** — Corrupt one frozen manifest entry in a copy. Reuse PR #26 if merged and distinguish integrity from replay.
- **Exclude** — Editing frozen inputs or treating a quick pass as full reproduction.
- **Paths** — `tools/reproduce_all.py`, `docs/REPRODUCE.md`, `.github/ISSUE_TEMPLATE/reproduction-report.yml`, `tests/test_reproduce_all.py`
- **Check** — `python3 tools/reproduce_all.py --quick` runs in the default test suite and passes on main.
- **Check** — A tampered evidence file makes the command fail and name the file.
- **Check** — Full mode reports pass or fail per study with the reason for each failure.
- **Check** — Nothing under research/ is modified, and the issue form is linked from docs/REPRODUCE.md.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_reproduce_all.py -v
~~~

## GH-Q69

**Show voltage along the feeder, with the limits drawn in, in the offline report** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_74544fa825464c1812c4753fbed5b094) · revision 3

- **After** no prerequisites.
- **Start** — Select the worst interval, compare each plotted voltage to the record and account for the labels in PR #22.
- **Exclude** — Recalculating feasibility in JavaScript or loading remote assets.
- **Paths** — `src/grid_horizons/lab_report.py`, `tests/test_voltage_profile.py`
- **Check** — The plotted points match the study's voltages for each pre-rendered interval to the printed precision; above 96 intervals only the pre-rendered intervals named in the report are selectable.
- **Check** — Both limit bands are drawn with text labels, and violating buses are marked.
- **Check** — The text summary names the worst bus, interval, value and limit and is linked to the chart with aria attributes.
- **Check** — The report makes no network request and loads no external script.
- **Check** — The report size for the 96-interval example stays under 2 MB, checked by the test.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_voltage_profile.py -v
~~~

## GH-Q71

**Generate weather-driven rooftop solar profiles** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_b7c11eff58beae7c823660312ff1d398) · revision 1

- **After** no prerequisites.
- **Start** — Compute clear noon and night at two latitudes before adding seeded clouds.
- **Exclude** — Unreported clipping and observed weather claims.
- **Paths** — `src/grid_horizons/profiles/`, `src/grid_horizons/lab.py`, `tests/test_profile_solar.py`, `docs/models/solar-profile.md`
- **Check** — Night output is zero and the clear-sky noon value matches the hand-computed reference within 1% at two latitudes.
- **Check** — The same seed gives byte-identical profiles; different seeds differ.
- **Check** — Inverter clipping is reported as curtailed energy.
- **Check** — Every formula's source is cited in docs/models/solar-profile.md.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_profile_solar.py -v
~~~

## GH-Q72

**Generate original EV charging demand** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_2eaeb7b8b74fae0d97b5bd2bb3236600) · revision 1

- **After** no prerequisites.
- **Start** — Fit one request into a short window and force a second request to miss its deadline.
- **Exclude** — Silent shortfalls and personal travel traces.
- **Paths** — `src/grid_horizons/profiles/`, `src/grid_horizons/lab.py`, `tests/test_profile_ev.py`, `docs/models/ev-demand.md`
- **Check** — Delivered energy equals requested energy for every car, or the shortfall is recorded with the car and time.
- **Check** — No interval exceeds a charger's rated power.
- **Check** — The same seed gives byte-identical profiles.
- **Check** — Every distribution parameter is documented with its source or marked as an original assumption.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_profile_ev.py -v
~~~

## GH-Q73

**Generate heat-pump demand from outdoor temperature** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_953280b47b6a26d875d1a88e9a489c5b) · revision 1

- **After** no prerequisites.
- **Start** — Hand-check one cold and one mild interval against the cited coefficient of performance.
- **Exclude** — A fitted demand forecast or unsupported equipment claims.
- **Paths** — `src/grid_horizons/profiles/`, `src/grid_horizons/lab.py`, `tests/test_profile_heat_pump.py`, `docs/models/heat-pump-demand.md`
- **Check** — Heat delivered equals electric energy × COP for every interval within 1e-9 relative error.
- **Check** — Colder input gives strictly higher daily electric demand in the test case.
- **Check** — The same seed gives byte-identical profiles.
- **Check** — The COP curve's source is cited.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_profile_heat_pump.py -v
~~~

## GH-Q08

**Build a seeded load-shift and cloud-ramp uncertainty sweep generator** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_370913f6184747baf1a63f83850101f0) · revision 2

- **After** no prerequisites.
- **Start** — Shift a pulse across midnight and sum power times duration. Try assigning the same case to both splits.
- **Exclude** — A weather model or new scenario keys.
- **Paths** — `src/grid_horizons/uncertainty.py`, `tests/test_uncertainty.py`
- **Check** — src/grid_horizons/uncertainty.py deterministically generates a grid-horizons.campaign/v1 payload from a base v2 scenario and explicit perturbation grid + seed, plus a separate split manifest mapping each scenario's canonical SHA-256 checksum to 'explore' or 'holdout'.
- **Check** — Every generated inline scenario passes ac.validate() without adding extra fields to v2 scenario or provenance objects, and the generator rejects any scenario checksum assigned to both splits.
- **Check** — Unit tests prove byte-identical determinism for equal seeds, split-leakage rejection, and daily energy preservation within 1e-9 kWh for pure timing shifts.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_uncertainty.py -v
~~~

## GH-Q75

**Keep a machine-readable rights register and explain how to bring your own feeder legally** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_f124ed423fefbab446396c5b4c868191) · revision 3

- **After** no prerequisites.
- **Start** — Parse the benchmark table, remove one mirrored row and expect rejection.
- **Exclude** — Changing a decision while assigning stable IDs.
- **Paths** — `docs/benchmarks/RIGHTS.json`, `SOURCES.md`, `tools/validate_rights.py`, `docs/BRING-YOUR-OWN-FEEDER.md`, `tests/test_rights_register.py`
- **Check** — tools/validate_rights.py rejects duplicate ids, unknown states, a disagreement with SOURCES.md and a committed PUBLIC_SOURCE scenario whose entry is not CLEARED_REDISTRIBUTION.
- **Check** — Every row of the SOURCES.md benchmark rights table appears in RIGHTS.json with the same state, and the validator fails when either file gains a row the other lacks.
- **Check** — A decided entry without a dossier path, or whose dossier file does not exist, fails the validator; the current SOURCES.md table parses with every row's id and state.
- **Check** — The guide states clearly what may be committed and what may only be loaded locally.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_rights_register.py -v
~~~

## GH-Q05

**Author the IEEE 69-bus (Baran & Wu 1989) benchmark admission dossier and rights audit** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_5b05edd34c3149ef4308d7effcddfe94) · revision 2

- **After** no prerequisites.
- **Start** — Record a source identity and an unresolved rights decision. Test that no data ships in that state.
- **Exclude** — Third-party tables or reference bounds without the required clearance. Leave register integration to GH-Q94.
- **Paths** — `docs/benchmarks/IEEE-69-BARAN-WU-1989.md`, `scenarios/benchmarks/`, `tests/test_ieee69_fixture.py`
- **Check** — docs/benchmarks/IEEE-69-BARAN-WU-1989.md documents the exact primary literature citation and explicit SOURCES.md rights state (CLEARED_REFERENCE, CLEARED_REDISTRIBUTION, REVIEW_REQUIRED, or REJECTED); only when the state is CLEARED_REFERENCE or CLEARED_REDISTRIBUTION does it also document the system base (12.66 kV) and topology/unit conventions (69 buses, 68 radial branches).
- **Check** — Per SOURCES.md, bundle a JSON branch/load fixture under scenarios/benchmarks/ ONLY if the rights state is CLEARED_REDISTRIBUTION; for CLEARED_REFERENCE commit only source identity and published reference bounds (using a clearly labelled synthetic stand-in for loader tests); for REVIEW_REQUIRED or REJECTED record only the source identity, rights state, and blocking rationale without publishing reference bounds or bundling third-party data.
- **Check** — In every rights state, unit tests validate the dossier's provenance and rights fields; when a fixture or synthetic stand-in is committed, they also validate its topology connectivity, bus numbering, and positive impedance domains.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ieee69_fixture.py -v && python3 tools/validate_plan.py
~~~

## GH-Q76

**Decide the rights state of the IEEE 33-bus feeder (Baran & Wu 1989)** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_2a7f46dc4de6e793dba8f6b6a5411bab) · revision 2

- **After** GH-Q75.
- **Start** — Locate the exact 33-bus edition and record terms and access date before deciding.
- **Exclude** — Committing network data.
- **Paths** — `docs/benchmarks/ieee33-dossier.md`, `docs/benchmarks/RIGHTS.json`, `tests/test_rights_register.py`, `SOURCES.md`
- **Check** — The dossier cites the publication and every consulted source with access date.
- **Check** — RIGHTS.json has an ieee33 entry whose state matches the dossier's decision.
- **Check** — The test fails if a decided entry has no dossier file.
- **Check** — No feeder data is committed by this quest.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_rights_register.py -v
~~~

## GH-Q78

**Decide the rights state of the IEEE 123-bus test feeder** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_693e5ec936fa93cd173d863d73bec938) · revision 2

- **After** GH-Q75, GH-Q76.
- **Start** — Trace the precise 123-bus distribution and its terms to a dated dossier.
- **Exclude** — Redistributing the data or inferring rights from a common feeder name.
- **Paths** — `docs/benchmarks/ieee123-dossier.md`, `docs/benchmarks/RIGHTS.json`, `tests/test_rights_register.py`, `SOURCES.md`
- **Check** — The dossier cites the distribution source and its terms with access dates.
- **Check** — RIGHTS.json has an ieee123 entry matching the decision.
- **Check** — tests/test_rights_register.py passes with the new entry.
- **Check** — No feeder data is committed by this quest.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_rights_register.py -v
~~~

## GH-Q74

**Add scenario schema v3 that records where a feeder came from and what its rights allow** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_2d5214d4a189bcbe63209b6ec5156e5e) · revision 1

- **After** GH-Q75, GH-Q66.
- **Start** — Refuse a reference-only public copy and test the local loading path separately.
- **Exclude** — Migration of frozen v2 records and automatic rights upgrades.
- **Paths** — `src/grid_horizons/ac.py`, `src/grid_horizons/lab.py`, `src/grid_horizons/lab_report.py`, `docs/reference/scenario.schema.json`, `tests/test_schema_v3.py`
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).
- **Check** — A PUBLIC_SOURCE scenario whose register entry is not CLEARED_REDISTRIBUTION is refused with an error naming the entry; a USER_SUPPLIED scenario runs when its entry is CLEARED_REFERENCE or CLEARED_REDISTRIBUTION and is refused, naming the entry, when it is REVIEW_REQUIRED or REJECTED.
- **Check** — Every example scenario validates against docs/reference/scenario.schema.json in the test.
- **Check** — For v3 scenarios, report.html and summary.json show source, citation, licence and rights state.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_schema_v3.py -v
~~~

## GH-Q77

**Import a feeder from plain CSV tables, with exact per-unit conversion** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_d55dfc605caaeedfd0fc93a893614f01) · revision 1

- **After** GH-Q74.
- **Start** — Convert one line from ohms to per unit and back, then break the parent link.
- **Exclude** — Guessing missing units or accepting a mesh.
- **Paths** — `src/grid_horizons/units.py`, `src/grid_horizons/importer.py`, `src/grid_horizons/lab.py`, `examples/csv-feeder/`, `tests/test_importer.py`
- **Check** — Per-unit round trips return the original value within 1e-12 relative error for the tested range.
- **Check** — The example CSV feeder imports to a scenario that validates and runs.
- **Check** — Meshed or disconnected topologies and missing columns are refused with errors naming the row or column.
- **Check** — The imported scenario records USER_SUPPLIED or PUBLIC_SOURCE provenance as given.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_importer.py -v
~~~

## GH-Q93

**Run feeders up to 150 buses within a measured time budget** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_77f2424a9c8768a675debb245108205d) · revision 1

- **After** GH-Q74, GH-Q64.
- **Start** — Generate the 150 and 151 bus boundary pair and verify the larger one fails clearly.
- **Exclude** — Raising v2 limits or publishing a speed promise.
- **Paths** — `src/grid_horizons/ac.py`, `docs/reference/`, `tools/generate_feeder.py`, `tools/benchmark_solve.py`, `docs/benchmarks/solve-time.md`, `tests/test_large_feeders.py`, `.github/workflows/benchmark.yml`
- **Check** — A 150-bus generated feeder validates, runs and verifies; 151 buses is refused with a field error.
- **Check** — The JSON Schema and field reference reflect the new bound.
- **Check** — docs/benchmarks/solve-time.md reports median interval times for the four sizes with runner details.
- **Check** — The generator is byte-deterministic per seed.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_large_feeders.py -v
~~~

## GH-Q79

**Decide the rights of one SimBench low-voltage and one medium-voltage network, and admit them if allowed** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_fddeb2d9bdbed22ce5fc5e7fae1f4429) · revision 3

- **After** GH-Q75, GH-Q77, GH-Q93.
- **Start** — Document local and redistribution decisions separately for one LV and one MV case.
- **Exclude** — Packaging restricted data or treating a blocked converter as evidence of agreement.
- **Paths** — `docs/benchmarks/simbench-dossier.md`, `docs/benchmarks/RIGHTS.json`, `tools/import_simbench.py`, `tests/test_simbench_import.py`, `tests/fixtures/simbench/`, `SOURCES.md`
- **Check** — The dossier cites the licence and states the decision for redistribution and for local loading separately.
- **Check** — RIGHTS.json has the simbench entries.
- **Check** — If loading is allowed, the converter turns the fixture into a scenario that validates and runs; otherwise the PR documents why no converter is added.
- **Check** — No SimBench data is committed unless redistribution is CLEARED_REDISTRIBUTION.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_simbench_import.py -v
~~~

## GH-Q80

**Run multi-day studies of up to 14 days** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_c603ffc43e560a464f855f95f7b02bc3) · revision 1

- **After** GH-Q74, GH-Q66.
- **Start** — Compare stored energy just before and after midnight in a seven-day run.
- **Exclude** — A daily state reset or looser horizon balance.
- **Paths** — `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `src/grid_horizons/lab.py`, `src/grid_horizons/lab_report.py`, `tests/test_multiday.py`
- **Check** — A 7-day example study runs and passes `lab verify`.
- **Check** — The full energy balance over the horizon stays within the existing 1e-6 kWh bound.
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).
- **Check** — The run time and memory of the 14-day example are measured and recorded in the PR.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_multiday.py -v
~~~

## GH-Q70

**Run batteries with controllers: peak shaving and solar self-consumption** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_fcefc60619ed088b2a1b9630c87ed8d1) · revision 1

- **After** GH-Q74, GH-Q66.
- **Start** — Trace a short charge and discharge cycle by hand and change one recorded action after solving.
- **Exclude** — A controller import in the evaluator or modified v2 defaults.
- **Paths** — `src/grid_horizons/controllers.py`, `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `src/grid_horizons/lab.py`, `tests/test_controllers.py`
- **Check** — Both controllers produce schedules that pass the independent evaluator on the controller example, and each lowers its target versus baseline.
- **Check** — ac_check.py does not import controllers.py (checked by the test) and recomputes the control law independently.
- **Check** — A tampered resolved schedule is rejected by `lab verify` even after checksums.json is rewritten to match the tampered files.
- **Check** — The default `lab example` output does not change, and tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_controllers.py -v
~~~

## GH-Q81

**Run the IEEE 33-bus feeder end to end and check it against its published base case** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_0b8673074b3048d059a0aa25b2cf5f8f) · revision 1

- **After** GH-Q76, GH-Q77.
- **Start** — Reproduce a cited base point only after rights review. Exercise a labelled substitute separately.
- **Exclude** — Attributing reference agreement to a stand-in.
- **Paths** — `scenarios/ieee33/`, `tools/load_ieee33.py`, `tools/day_profile.py`, `tests/test_ieee33.py`, `docs/benchmarks/ieee33.md`
- **Check** — The scenario follows the recorded rights decision, and a stand-in is labelled as such in the scenario name, provenance and report.
- **Check** — With the real data, total losses and minimum voltage match the cited published values within the documented tolerance.
- **Check** — The 24-hour day scenario validates, runs and verifies.
- **Check** — docs/benchmarks/ieee33.md cites the source of every published value.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ieee33.py -v
~~~

## GH-Q07

**Implement an independently verified substation transformer core and copper loss module** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_9804c42b975aa8e988ae6647e78ee205) · revision 2

- **After** no prerequisites.
- **Start** — Calculate zero and rated-load losses by hand before adding overload.
- **Exclude** — Thermal ageing and changes to the AC solver.
- **Paths** — `src/grid_horizons/transformer.py`, `tests/test_transformer.py`
- **Check** — src/grid_horizons/transformer.py validates transformer nameplate parameters (rated_kva, core_loss_kw, copper_loss_rated_kw, max_loading_pu) and computes exact per-interval core loss, copper loss, total loss, and loading ratio.
- **Check** — Zero-load, rated-load, and overload analytical cases match hand-calculated formulas to within 1e-12 relative error.
- **Check** — Violations of max_loading_pu are reported explicitly and never clipped.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_transformer.py -v
~~~

## GH-Q82

**Model transformer heating and ageing from load** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_69256d8d12c064b86fafadacd6413367) · revision 1

- **After** GH-Q74, GH-Q66.
- **Start** — Compute the steady hot spot and one load step with the cited equations and explicit rated losses.
- **Exclude** — Mandatory dependence on GH-Q07 or using a thermal violation as a valid result.
- **Paths** — `src/grid_horizons/thermal.py`, `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `src/grid_horizons/lab_report.py`, `docs/models/transformer-thermal.md`, `tests/test_thermal.py`
- **Check** — The steady-state hot spot matches the closed-form value within 0.1 K in the test.
- **Check** — A policy that exceeds the hot-spot limit is infeasible and cannot rank.
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).
- **Check** — Every equation is cited in docs/models/transformer-thermal.md.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_thermal.py -v
~~~

## GH-Q83

**Track battery ageing over multi-day studies** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_779f9cae1a41dffb4533cb8fe4ce384e) · revision 1

- **After** GH-Q80, GH-Q66.
- **Start** — Count one complete cycle, then alter the saved wear total.
- **Exclude** — Silent degradation assumptions or changes to v2 fixtures.
- **Paths** — `src/grid_horizons/battery_ageing.py`, `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `src/grid_horizons/lab_report.py`, `docs/models/battery-ageing.md`, `tests/test_battery_ageing.py`
- **Check** — One full charge-discharge cycle counts as one equivalent full cycle within 1e-9.
- **Check** — `lab verify` recomputes ageing and fails on a tampered value.
- **Check** — Ageing parameters are cited in docs/models/battery-ageing.md.
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_battery_ageing.py -v
~~~

## GH-Q84

**Model automatic tap changers and line voltage regulators** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_31dc46fa40732edad32a81a16a2d104b) · revision 1

- **After** GH-Q74, GH-Q66.
- **Start** — Hand-trace five intervals straddling the dead band, including a no-motion case.
- **Exclude** — Real equipment instructions or future measurements in the controller.
- **Paths** — `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `src/grid_horizons/lab_report.py`, `tests/test_regulators.py`, `docs/models/regulators.md`
- **Check** — A hand-traced five-interval case gives exactly the expected tap sequence.
- **Check** — No tap moves while the voltage stays inside the dead band.
- **Check** — A tampered tap trajectory is rejected by `lab verify`.
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_regulators.py -v
~~~

## GH-Q85

**Model capacitor banks and fixed reactive devices** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_deaa7ed236b8d99a42ff03828fc6f871) · revision 1

- **After** GH-Q74, GH-Q66.
- **Start** — Calculate one fixed bank voltage rise, then straddle the switching thresholds.
- **Exclude** — Unaccounted reactive injections and relaxed nodal checks.
- **Paths** — `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `src/grid_horizons/lab_report.py`, `tests/test_capacitors.py`, `docs/models/capacitors.md`
- **Check** — A fixed bank's voltage rise matches the hand-computed value within 1e-6 pu.
- **Check** — A switched bank switches only when its thresholds are crossed.
- **Check** — The full energy balance and nodal residual checks pass with capacitors present.
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_capacitors.py -v
~~~

## GH-Q86

**Show how much rooftop solar a feeder can take, and where a battery helps most** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_cf383e05c5a3dbcd280e622de3349f0a) · revision 1

- **After** GH-Q81.
- **Start** — Construct a known crossing and inspect both adjacent solar steps for the binding bus and time.
- **Exclude** — Counting an unsolved step as feasible or claiming a street capacity.
- **Paths** — `tools/hosting_capacity.py`, `tests/test_hosting_capacity.py`, `docs/walkthroughs/`, `research/hosting-capacity/`
- **Check** — On the constructed feeder, the reported capacity equals the known value within one step.
- **Check** — The report names the binding limit, bus and interval.
- **Check** — Every capacity number in the walkthrough is reproduced by a command shown in it.
- **Check** — Infeasible steps are never counted as hosted.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_hosting_capacity.py -v
~~~

## GH-Q06

**Add an optional isolated pandapower cross-check script for radial AC scenarios** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_9dfc6b8b9eadb27886d458829d966d65) · revision 3

- **After** no prerequisites.
- **Start** — Translate one loaded two-bus case and check signs and bases before installing the optional engine.
- **Exclude** — Core dependencies or agreement claims from a mocked run.
- **Paths** — `tools/crosscheck_pandapower.py`, `tests/test_crosscheck_pandapower.py`, `docs/benchmarks/`
- **Check** — tools/crosscheck_pandapower.py accepts a Grid Horizons v2 scenario JSON and outputs max voltage magnitude difference (pu), max angle difference (deg), and max active line-loss difference (kW) per policy.
- **Check** — Core runtime (src/grid_horizons/) stays 100% standard library with zero third-party imports; default unit tests stay dependency-free and verify schema translation plus clean missing-dependency messaging.
- **Check** — The PR proof note includes one opt-in real execution against a pinned pandapower release on a small loaded radial feeder demonstrating agreement within <= 1e-6 pu voltage magnitude, <= 1e-4 deg angle, and <= 1e-4 kW active line loss.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_crosscheck_pandapower.py -v
~~~

## GH-Q87

**Cross-check results against OpenDSS in one shared report format** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_bb9adbfb0b2873552df51ea135a2a29b) · revision 1

- **After** no prerequisites.
- **Start** — Freeze the report fields and tolerances, reject a missing hash and translate a small circuit.
- **Exclude** — A required engine install in core or duplicate work on the GH-Q06 adapter.
- **Paths** — `tools/crosscheck/`, `tools/crosscheck_opendss.py`, `tools/validate_crosscheck_report.py`, `tools/crosscheck_pandapower.py`, `docs/benchmarks/`, `tests/test_crosscheck_opendss.py`
- **Check** — Reports pass tools/validate_crosscheck_report.py, and the validator rejects a report missing any required field.
- **Check** — Default tests need no third-party package.
- **Check** — The PR includes one opt-in proof run with the pinned environment on the example feeder.
- **Check** — The tolerances are named module constants.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_crosscheck_opendss.py -v
~~~

## GH-Q88

**Document conventions and a tolerance policy that every cross-check follows** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_7f2e4f89793153aed3b5f756d60a1316) · revision 1

- **After** GH-Q87.
- **Start** — Reverse one sign convention in a toy case and perturb one named tolerance.
- **Exclude** — Fitting tolerances to observed gaps.
- **Paths** — `docs/benchmarks/conventions.md`, `docs/benchmarks/tolerance-policy.md`, `tests/test_tolerance_policy.py`
- **Check** — Every convention difference between engines is listed with how the tools convert it.
- **Check** — Every tolerance has a written reason.
- **Check** — The test fails when a tool's constant differs from the policy.
- **Check** — No tolerance is loosened compared with the values in GH-Q06 and the OpenDSS tool.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_tolerance_policy.py -v
~~~

## GH-Q89

**Publish cross-check evidence for the example and IEEE 33-bus feeders, and keep it current in CI** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_be8c79d982074e8eb8f6d2078e8d9910) · revision 1

- **After** GH-Q87, GH-Q88, GH-Q81.
- **Start** — Match a report to the scenario hash and require an explanation for one deliberately large discrepancy.
- **Exclude** — PR-triggered engine runs and claiming optional GH-Q06 evidence before it exists.
- **Paths** — `docs/benchmarks/evidence/`, `docs/benchmarks/crosscheck-results.md`, `.github/workflows/crosscheck.yml`, `tests/test_crosscheck_evidence.py`
- **Check** — Reports exist for the example and IEEE 33-bus (or stand-in) scenarios and pass the report validator.
- **Check** — Every report's scenario hash matches the committed scenario.
- **Check** — Every disagreement beyond tolerance has an explanation in crosscheck-results.md.
- **Check** — The workflow runs only on manual trigger or schedule, never on pull requests.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_crosscheck_evidence.py -v
~~~

## GH-Q90

**Solve unbalanced three-phase radial feeders** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_f477e0201d4dec76fc76e2183ebd1e34) · revision 1

- **After** GH-Q74, GH-Q93.
- **Start** — Reduce a balanced three-phase case to the existing model, then falsify one phase.
- **Exclude** — Sharing producer calculations with the independent checker.
- **Paths** — `src/grid_horizons/ac3.py`, `src/grid_horizons/ac3_check.py`, `src/grid_horizons/ac.py`, `src/grid_horizons/lab.py`, `tests/test_ac3.py`, `docs/models/three-phase.md`, `src/grid_horizons/lab_report.py`
- **Check** — A balanced three-phase feeder gives the same voltages as the balanced model within 1e-9 pu.
- **Check** — A hand-solved unbalanced two-bus case matches within 1e-9 pu.
- **Check** — ac3_check.py does not import ac3.py (checked by the test) and rejects a tampered result.
- **Check** — Voltage unbalance per bus is reported and can be declared as a limit.
- **Check** — `lab run` and `lab verify` accept a three-phase scenario of up to 150 buses and refuse 151.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ac3.py -v
~~~

## GH-Q91

**Run the IEEE 123-bus feeder (or a labelled stand-in)** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_2c97d63889491c51b5b94ed9f771c220) · revision 1

- **After** GH-Q78, GH-Q90, GH-Q77, GH-Q93.
- **Start** — Run a labelled 123-bus substitute and inventory all omitted devices.
- **Exclude** — Treating the substitute as published per-phase evidence.
- **Paths** — `scenarios/ieee123/`, `tools/load_ieee123.py`, `tests/test_ieee123.py`, `docs/benchmarks/ieee123.md`
- **Check** — The scenario follows the recorded rights decision, and a stand-in is labelled everywhere.
- **Check** — With real data, per-phase voltages match the published values within the documented tolerance.
- **Check** — Every omitted device or simplification is listed in the documentation.
- **Check** — The stand-in runs and verifies in the default test suite.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ieee123.py -v
~~~

## GH-Q92

**Cross-check three-phase results against OpenDSS** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_f33b30e5b2e16f97cb3ea4dc2bc9ec97) · revision 1

- **After** GH-Q87, GH-Q91.
- **Start** — Add a phase mismatch to a copy and ensure a legacy report still validates.
- **Exclude** — Replacing balanced evidence or losing environment identity.
- **Paths** — `tools/crosscheck_opendss.py`, `docs/benchmarks/crosscheck-report.schema.json`, `tools/validate_crosscheck_report.py`, `docs/benchmarks/evidence/`, `tests/test_crosscheck_opendss3.py`
- **Check** — Per-phase differences are reported and validate against the extended schema.
- **Check** — Existing single-phase reports still validate.
- **Check** — A 123-bus report is committed with scenario and environment hashes.
- **Check** — Default tests need no third-party package.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_crosscheck_opendss3.py -v
~~~

## GH-Q94

**Run the IEEE 69-bus feeder (or a labelled stand-in)** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_c84a0c3ebda7b8ace8342aa489278e0c) · revision 3

- **After** GH-Q93, GH-Q77.
- **Start** — Check the GH-Q05 dossier if present. Test a missing decision with a labelled stand-in.
- **Exclude** — Bundling uncleared data or duplicating the rights dossier.
- **Paths** — `scenarios/ieee69/`, `tools/load_ieee69.py`, `tests/test_ieee69.py`, `docs/benchmarks/ieee69.md`, `docs/benchmarks/RIGHTS.json`, `SOURCES.md`
- **Check** — The scenario follows the recorded rights state; with no decision it ships only a labelled stand-in.
- **Check** — SOURCES.md and docs/benchmarks/RIGHTS.json carry the same ieee69 state, its dossier path names GH-Q05's file when the entry is decided, and tools/validate_rights.py passes.
- **Check** — With real data, losses and minimum voltage match the cited values within the documented tolerance.
- **Check** — The stand-in runs and verifies in the default test suite.
- **Check** — Every published value is cited.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ieee69.py -v
~~~

## GH-Q09

**Implement a simulation-only N-1 radial branch outage stress evaluator** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_7a3a088c87fcc324f42e4479513737bf) · revision 2

- **After** no prerequisites.
- **Start** — Open the sole root branch on a synthetic tree and account for every downstream kWh.
- **Exclude** — Reconnection, live switching and field data.
- **Paths** — `src/grid_horizons/outages.py`, `tests/test_outages.py`
- **Check** — src/grid_horizons/outages.py enumerates N-1 single-branch openings on a radial feeder, identifies the exact set of islanded downstream buses, and computes unserved kWh per interval.
- **Check** — When at least one energized branch remains, the energized upstream subtree solves through ac.solve() and passes independent ac_check.evaluate() verification; when a root-branch outage leaves zero energized branches, an explicit analytical source-only case reports zero branch flow, zero line loss, and full downstream unserved load without invoking empty-sequence max().
- **Check** — All outputs carry explicit SIMULATION_ONLY_NO_LIVE_CONTROL provenance and unit tests cover single-root-branch (zero energized branches), lateral-branch, and leaf-branch outages.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_outages.py -v
~~~

## GH-Q10

**Build a matched-budget policy search harness and infeasible-free Pareto frontier extractor** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_b82450401e455ed93ff13cc48a2860d2) · revision 2

- **After** no prerequisites.
- **Start** — Give an infeasible point the lowest loss and peak. Spend the last allowed evaluation and try one more.
- **Exclude** — Training on holdouts and dropping rejected attempts.
- **Paths** — `src/grid_horizons/pareto.py`, `tests/test_pareto.py`
- **Check** — src/grid_horizons/pareto.py tracks exact solver evaluation counts and raises a structured BudgetExhaustedError if a searcher attempts to exceed its declared budget.
- **Check** — The Pareto extractor returns only non-dominated policies whose state is COMPLETED_VALID, preserving all dominated and infeasible policies in a separate diagnostic list.
- **Check** — Unit tests prove that an infeasible policy with artificially lower loss or peak demand can never enter the returned Pareto frontier.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_pareto.py -v
~~~

## GH-Q95

**Run a seasonal study: representative weeks across a year** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_bd4d2e30f4b63e9b975aa743b9414a58) · revision 1

- **After** GH-Q80, GH-Q71, GH-Q72, GH-Q73.
- **Start** — Rebuild four seeded weeks and recompute the aggregate from verified outputs.
- **Exclude** — Calling four weeks an observed year or averaging away failures.
- **Paths** — `tools/seasonal_study.py`, `research/seasonal/`, `tests/test_seasonal_study.py`
- **Check** — Four seasonal scenarios are generated deterministically from the committed seeds.
- **Check** — The combined summary is recomputed identically from the four verified studies.
- **Check** — The committed report states each season's binding limit.
- **Check** — Infeasible policies are excluded from the per-season ranking.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_seasonal_study.py -v
~~~

## GH-Q96

**Add smart-inverter volt-var and volt-watt control** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_c0908f5087787a66b5ea52ed7c5ceef8) · revision 1

- **After** GH-Q70, GH-Q66.
- **Start** — Trace the previous voltage through a curve breakpoint and account for curtailed energy.
- **Exclude** — Using future voltage or hiding curtailment.
- **Paths** — `src/grid_horizons/controllers.py`, `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `tests/test_inverter_control.py`, `docs/models/inverter-control.md`
- **Check** — Recorded set points match the curve at the previous interval's measured voltage within 1e-9.
- **Check** — Curtailed energy is reported and included in the energy balance.
- **Check** — A tampered set point is rejected by `lab verify`.
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_inverter_control.py -v
~~~

## GH-Q97

**Add an EV smart-charging policy** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_897d8a143bb6540a1d0b296e06b495fa) · revision 1

- **After** GH-Q70, GH-Q72, GH-Q66.
- **Start** — Force a window too short to meet demand, then validate peak reduction on a feasible fixture.
- **Exclude** — Charging outside a window or dropping unmet energy.
- **Paths** — `src/grid_horizons/controllers.py`, `src/grid_horizons/ac.py`, `src/grid_horizons/ac_check.py`, `tests/test_ev_smart_charging.py`, `docs/models/ev-smart-charging.md`
- **Check** — Every car receives its requested energy within its window, or the shortfall is recorded.
- **Check** — Peak import is lower than uncontrolled charging on the test case.
- **Check** — The evaluator rejects a schedule outside a car's window.
- **Check** — tests/test_reference_outputs.py (added by GH-Q66) passes with its committed fixtures unchanged: re-running the reference v2 examples gives byte-identical scenario.json, per-policy record files and feasibility.csv (manifest.json, summary.json, report.html and checksums.json are excluded: they carry the build hash and the run time).

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ev_smart_charging.py -v
~~~

## GH-Q98

**Compute probabilistic hosting capacity under weather and load uncertainty** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_4097a2aef5169592d7d774c1ebbc2715) · revision 1

- **After** GH-Q86, GH-Q08.
- **Start** — Compute a tiny held-out percentile by hand and inject an extreme exploration case.
- **Exclude** — Mixing splits or interpreting an unresolved search as hosted power.
- **Paths** — `tools/hosting_capacity.py`, `tests/test_hosting_capacity_sweep.py`, `docs/walkthroughs/`
- **Check** — Percentiles on the constructed feeder match the known values within one step.
- **Check** — Only held-out sweep members contribute to the reported percentiles.
- **Check** — The binding limit distribution is reported.
- **Check** — Infeasible steps are never counted as hosted.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_hosting_capacity_sweep.py -v
~~~

## GH-Q99

**Restore supply after a branch outage by closing a tie switch** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_e9559a677cb684670dbaa53291885572) · revision 1

- **After** GH-Q74, GH-Q09.
- **Start** — Use a synthetic tree with one admissible tie and another case with no solution.
- **Exclude** — Field procedures or counting nonradial results.
- **Paths** — `src/grid_horizons/reconfiguration.py`, `src/grid_horizons/ac.py`, `tests/test_reconfiguration.py`, `docs/models/reconfiguration.md`
- **Check** — On the constructed feeder, exactly the expected tie switch is reported as restoring all load.
- **Check** — Every reconfigured case is radial and passes the independent evaluator.
- **Check** — Cases where no tie restores supply are reported, not dropped.
- **Check** — No live-grid control code is added.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_reconfiguration.py -v
~~~

## GH-Q100

**Explore time series, outages and uncertainty in the offline workbench** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_2d6b44659010e63e1c12fcb93a00e5a3) · revision 1

- **After** GH-Q69, GH-Q80.
- **Start** — Match a selected branch series to saved intervals and navigate the controls by keyboard offline.
- **Exclude** — Remote assets, fabricated optional series and browser claims based on static tests alone.
- **Paths** — `src/grid_horizons/lab_report.py`, `tests/test_workbench_explorer.py`, `tools/test_report_browser.mjs`, `docs/reference/workbench.md`
- **Check** — Embedded series equal the study's values exactly.
- **Check** — The page makes no network request and loads no external resource.
- **Check** — Every control is reachable and usable by keyboard. CI has no browser step, so this is verified by the manual check (and by tools/test_report_browser.mjs when run locally), with notes in the PR.
- **Check** — The report size for the 14-day example stays within the bound documented in docs/reference/workbench.md, checked by the test.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_workbench_explorer.py -v
~~~

## GH-Q101

**Show the Pareto frontier of policies in the workbench** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_126b5fc17c675e15c11746996c42e577) · revision 1

- **After** GH-Q100, GH-Q10.
- **Start** — Compare the chart and table to a frontier containing a deliberately rejected low-cost candidate.
- **Exclude** — Recomputing dominance in the UI or plotting infeasible candidates.
- **Paths** — `src/grid_horizons/lab_report.py`, `tests/test_pareto_view.py`
- **Check** — Plotted points equal the frontier extractor's output.
- **Check** — No infeasible candidate is plotted.
- **Check** — The text table lists the same points as the chart.
- **Check** — The page stays self-contained.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_pareto_view.py -v
~~~

## GH-Q102

**Publish a fourth research study: held-out policy search on the IEEE 33-bus feeder** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_69fb355cee9b0791da28a53ca2e2d075) · revision 1

- **After** GH-Q81, GH-Q70, GH-Q96, GH-Q80, GH-Q10.
- **Start** — Submit only the preregistration and its hash first. Wait for merge before producing any result in a second PR.
- **Exclude** — Changing the hypothesis after inspection, unequal budgets or hidden negative results.
- **Paths** — `research/ieee33-policy-search/`, `tests/test_ieee33_policy_search.py`
- **Check** — The results manifest records the sha256 of the committed preregistration, and the test fails when either changes.
- **Check** — Every reported number is reproduced by the rerun script.
- **Proposed M6 evidence** — Test whether the sign of A minus B in total loss (kWh) reverses across two preregistered held-out seasonal cases. Require both policies to be feasible in both cases and both gaps to exceed the declared tolerance. Report a tie, no reversal or an unresolved solve honestly. For independent replay on a rights-cleared IEEE 33-bus feeder, freeze the input, build and protocol hashes. Reproduce both signed loss gaps and one separate infeasible run with its first violating component, interval, value and limit. Keep that run out of the frontier. A labelled substitute leaves public-feeder replay open.
- **Check** — Only held-out days are used for the reported frontier, and infeasible policies never appear on it.
- **Check** — The report states whether the real IEEE 33-bus data or the labelled stand-in was used.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_ieee33_policy_search.py -v
~~~

## GH-Q103

**Verify a whole release with one command, built byte-identically on Linux and macOS** · [Brief and claim](https://tanduna.com/projects/grid-horizons/quests/tsk_921c29eb6a1c2d8c4ec4a5a501c5e640) · revision 1

- **After** GH-Q66, GH-Q68.
- **Start** — Alter a single artifact in a copy and require the verifier to name it.
- **Exclude** — Publishing a release, marking pending work complete or inferring cross-platform identity from one machine.
- **Paths** — `tools/verify_release.py`, `.github/workflows/ci.yml`, `docs/releases/`, `docs/LIMITATIONS.md`, `tests/test_verify_release.py`
- **Check** — tools/verify_release.py fails on a tampered artifact and names it.
- **Check** — The CI job proves byte-identical artifacts on Linux and macOS.
- **Check** — The changelog covers every quest of this plan, marking unmerged ones as open.
- **Check** — LIMITATIONS.md lists every modelling simplification the docs mention.

~~~sh
PYTHONPATH=src python3 -m unittest tests/test_verify_release.py -v
~~~

## Retired work

The ten founding records in [quests.json](../tanduna/quests.json) are historical. Keep GH-Q04–10, GH-Q14 and GH-Q20. GH-Q30 duplicated the independent nodal check in ac_check.evaluate. The remaining replacements below are scope transfers, never evidence of delivery.

- GH-Q11, GH-Q13, GH-Q51, GH-Q52, GH-Q55 → GH-Q63
- GH-Q01, GH-Q12, GH-Q53 → GH-Q64
- GH-Q15, GH-Q19, GH-Q56 → GH-Q65
- GH-Q16, GH-Q18, GH-Q54 → GH-Q66
- GH-Q02, GH-Q17, GH-Q21, GH-Q22 → GH-Q68
- GH-Q03, GH-Q59 → GH-Q69
- GH-Q23, GH-Q28, GH-Q33 → GH-Q74
- GH-Q24, GH-Q57 → GH-Q75
- GH-Q25 → GH-Q76
- GH-Q26, GH-Q27, GH-Q62 → GH-Q77
- GH-Q44 → GH-Q79
- GH-Q29, GH-Q31, GH-Q32 → GH-Q81
- GH-Q34, GH-Q58 → GH-Q86
- GH-Q35, GH-Q36, GH-Q60 → GH-Q87
- GH-Q37, GH-Q38 → GH-Q88
- GH-Q39, GH-Q40, GH-Q61 → GH-Q89
- GH-Q41, GH-Q42, GH-Q45 → GH-Q93
- GH-Q43 → GH-Q94
- GH-Q46, GH-Q47, GH-Q48, GH-Q49, GH-Q50 → GH-Q103
