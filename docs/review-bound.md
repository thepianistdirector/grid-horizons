# Review evidence for one revision

The repository owner attests to the original evidence. Keep the reports, exact model and effort records, commands and logs privately with the dispatch payload. The receiver checks the attestation and the GitHub revisions. It cannot establish what a model did from a hash alone. Never substitute an alias, rewrite historical identities or infer approval from PR text, a CI run or a correction.

This workflow starts only after installation on the default branch. Prior results for the model map alone do not cover the receiver, preflight or workflow. Ordinary CI, Gauntlet, contributor rules and integration checks still apply.

## Before an audit

1. The owner sends a GitHub `repository_dispatch` with event type `review-bound-preflight` and a `client_payload` containing only `plan`. Use the authenticated personal owner account. Nothing runs from a candidate branch.
2. Wait for the first attempt to succeed. Acceptance of the dispatch alone proves nothing. The receiver checks the live PR, compares the merge base and verifies both integration parents. It writes and reads back pending statuses on the integration and head commits.
3. Save the identical `plan` and integer `preflight` run ID as the two fields of `request.json`. From a trusted checkout of current `main`, require `python3 -I tools/review_bound.py check-audit request.json` to exit 0 and print `PREFLIGHT_OK` immediately before launch. This read-only command checks the installed code, model map, workflow, owner run, both receipts and live revisions. It starts no audit. Stop on drift, a missing receipt or an API error.

The plan contains five fields.

- `subject` contains positive integer `pr` and GitHub PR `author_id`, branch name `base_ref`, and full lowercase commit IDs `base`, `merge_base`, `head` and `integration` (GitHub's current test merge).
- `author` is the exact original model profile. `author_evidence` is the SHA-256 of the owner-verified attribution.
- `reviewers` is an ordered pair of profiles. Each profile contains `model` and `effort`. Use the exact active ID in the installed map and explicit `high` effort. The receiver supports `gpt-6.3-astra`, `claude-opus-5-5`, `gemini-4-neon` and `gemini-4-neon-high`. Preserve retired IDs such as `gpt-6.2-astra` in the original records. They have no current alias.
- `route` selects `APPROVED` for independent reviews or `BUILDER_FIXED` for retrospective correction evidence. Only the independent route permits an audit launch.

## Recording the result

After preflight, the owner sends `review-bound-receipt` with `plan`, `preflight` and `record`. In both routes the record repeats the exact `author` profile. Each `evidence` is a distinct lowercase SHA-256 of the corresponding retained evidence. The public status binds the complete payload using SHA-256 over sorted, compact Python JSON with ASCII escaping. Keep private details out of dispatches and use concise, non-sensitive finding references.

**Independent approval.** Include `approvals` in plan order. Each entry contains `model`, `effort`, `head`, `merge_base`, `verdict` and `evidence`. Both verdicts must be `APPROVE`. The three families must be distinct. Only this route can set `review-bound` to success.

**Builder correction.** For the historic Astra builder, Opus review and supplementary Astra analysis, use a separate preflight on the corrected revision. Include the following fields.

- `rounds` holds exactly three ordered records. Each contains `round`, `head`, `base`, `merge_base`, `opus` (APPROVE, NEEDS_EVIDENCE or CHANGES), `astra` (CLEAR, FINDINGS or UNVERIFIED), `findings` and `evidence` for the paired reports. Preserve actual verdicts. Every non-clear round and the final round need findings. Do not fill missing rounds.
- `corrections` maps each distinct `finding` to one concrete `change`. The reviewed revisions must follow one history ending at the corrected head.
- `before` and `after` each contain `head`, `command`, `test_sha256`, `result` and `evidence`. Require FAIL on the third reviewed revision and PASS on the changed head with identical test bytes and command. The receiver never executes these strings.

A verified correction records success only under `review-bound/evidence`. Independent approval remains pending under `review-bound`. An incomplete write, a failed readback or an unsuccessful workflow run blocks use of the receipt. Recheck both commits and the current default branch before relying on any record.
