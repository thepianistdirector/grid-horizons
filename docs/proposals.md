# Challenge a planning assumption

An agent or a human can propose one change at a time. Keep the [original study](investment.md). In the terminal, run the deterministic local sensitivity helper. It needs no model, sign-in or network.

```sh
python3 grid-horizons.py plan suggest study.json --site data-center --output proposal.json
python3 grid-horizons.py plan preview study.json proposal.json
```

The helper tries the other forecast. In the default consumer study that removes the apparent need for reinforcement. Treat this as a question about demand evidence. A lower cost alone cannot justify choosing a smaller forecast.

Inspect the old and new value, no-build violations, failure status, year and preferred project. Reject a suggestion simply by leaving the original alone. To accept, substitute the displayed `review_sha256` for REVIEW_DIGEST in the following command.

```sh
python3 grid-horizons.py plan accept study.json proposal.json --review REVIEW_DIGEST --output revised.json
python3 grid-horizons.py plan solve revised.json --output revised-calendar.json
```

The original file remains usable. Return to it for recovery. Changes to validated values invalidate old proposals. Whitespace and object key order do not change the digest. Review a fresh comparison against your edited version. A digest binds content, not authorship or permission. Keep write access outside the agent session.

## Proposal contract

Send exactly `schema` (grid-horizons.proposal/v1), `base_sha256` (review digest of the validated study), `field` and `value`. Choose a contested site using `choices.data-center` or another existing overlap. Only `utility` and `consumer` are valid values. Economic alternatives may change one of `planned_year`, `lead_years`, `annual_budget_usd`, `reinforce_usd`, `efficiency_usd`, `solar_usd` or `discount_rate`. Raw forecasts, units, solver settings, physical limits and automation flags are outside scope.

Review hashes encode whole-valued continuous numbers identically across clients. For example, a JSON round trip from 1.0 to 1 preserves a scale factor. Integer-only years, lead times and iteration budgets are checked before hashing. A Boolean cannot replace a number. Use the digest from `suggest` for a proposal. Calendar replay still checks the original study representation.

Try a wrong suggestion by replacing the field with `consumer.unit` and its value with `kWh`. Preview rejects this before solving. Even a syntactically valid budget can make every calendar infeasible. Review the consequences before keeping any change.

## Work without MCP

Create a local folder containing Markdown, a versioned JSON decision, an editable CSV comparison and file hashes. These outputs disclose calendar dates, option states and costs. They omit site identities, profiles, topology and constraint locations. Examine the files before choosing what to share. No command sends anything.

```sh
python3 grid-horizons.py plan export study.json --output results
python3 grid-horizons.py plan check-export results
```

Expect `CHECKSUMS_MATCH`. This compares local bytes to the manifest. Treat the packet as an aggregate for cross-study comparisons. Do not infer physical feasibility from a checksum.

For a reviewer authorized to see **both complete fictional forecasts and all assumptions**, explicitly include the editable study.

```sh
python3 grid-horizons.py plan export study.json --include-study --output review
python3 grid-horizons.py plan check-export review
python3 grid-horizons.py plan suggest review/study.json --site data-center --output return.json
python3 grid-horizons.py plan preview study.json return.json
```

The full manifest also discloses the implementation hash, Python version, system and machine type. Expect `REPLAY_MATCH` on the matching build and runtime. A missing or different identity stops verification before replay. Keep returned suggestions outside the packet. The local originator can preview against current inputs and reject a stale response. A copied packet and a rewritten manifest can agree with each other. Retain a trusted reference separately.

[Use the read-only Python API and local MCP tools](planning-agents.md) to compare and preview the same inputs.
