# Review evidence for Grid Horizons

Run the preflight from the installed default branch before allocating a review. For example, for a verified Astra author with high effort, set `PR` to the open PR number and run the following command using existing owner access.

```sh
python3 -I tools/review_comments.py check-audit "$PR" gpt-6.3-astra@high claude-opus-5-5@high gemini-4-neon@high
```

Require exit zero and `PREFLIGHT_OK` with the exact head. Stop on any other result. The command makes GitHub reads only. It checks the installed code, model registry, identities, comment access, open revision and current consumer run. It requires a genuine missing-approvals result from the installed reader. An existing pass is no reason to spend another round. The preflight binds the exact owner comment sequence, reevaluates the current votes and confirms the latest status again. Repeat after changes. A new consumer cannot prove readiness from its own PR.

## Trust and delivery

This Python port follows [Build Commons at 83ac4e3](https://github.com/thepianistdirector/build-commons/blob/83ac4e327a241276479d77bacda5b25272d54f85/.github/review-bound.md). A push to main rechecks every open PR targeting main. For stacked branches, a permissions-free push notification wakes the default-branch reader for the affected PRs. The reader also handles PR conversation events, CI completion and PR metadata notifications. Events only wake the reader. It reads live GitHub objects, checks out its own trusted revision and writes one definitive `review-bound` status on the head. It checks both integration parents and rejects ambiguous heads, a changed target or changed evidence. The status includes a digest of the live PR binding. Existing CI, Gauntlet and integration requirements remain separate.

The previous dispatch prototype has no live entry point. Its validators and offline replay tests remain. Do not use dispatches, status overrides, PR text as a vote, candidate policy, external artifacts or commands copied from evidence. PR 42 is excluded. Prior checks of the model map or dispatch prototype do not cover this reader.

## Original owner comments

Use only unedited repository-owner conversation comments on this PR, each consisting of `<!-- review-bound v1 -->` followed by a single fenced `json` object. The owner must check original private receipts before attesting. Keep reports, credentials, identities of people and private session links out of comments. Hashes alone confer no authority.

Every record includes full lowercase `head_sha` and `base_sha` (the actual merge base), `pr_body_sha256` of the trimmed UTF-8 description, integer `round` from 1 through 3, `author_model` and `author_effort`. Match the single exact `Built-by:` and `Built-by-effort:` lines. Only `high` and `xhigh` are accepted. A medium-specific model cannot be promoted by changing the effort field. Keep historical identities including `gpt-6.2-astra` literal. A generic or missing owner attribution stays ineligible. Only a non-owner contributor without either declaration may use `external` in the author position and omit author effort.

Each status links to its run with a fragment containing the PR number, record count and hash of the ordered owner evidence. Later checks require every previously observed sequence for this PR and head to remain an exact prefix. Status history can only block a decision. A deleted or edited owner record, or a gap that prevents verifying the history, blocks reuse on that head even if an older approval is still visible. Preserve prior comments and append objections or new decisions in separate records.

For ordinary reviews include `reviewer_model`, `effort`, `verdict`, the common `author_evidence_sha256` and a distinct `evidence_sha256` for each actual review. Only two current APPROVE records from distinct families outside the author family can pass this path. A later objection removes its family's vote. An unknown reviewer or malformed owner evidence cannot preserve an earlier pass.

## Pinned historical records

The owner decision `2026-12-12-tanduna-oss-tanduna-bc73-rollout-fc0f36` supplies four unchanged candidates in `groupedReviews` for PRs 27, 28, 30 and 31. No correction is currently pinned. An empty archive cannot qualify a candidate. Only the original owner branch and exact Astra author are eligible. Retain all records in order. Intervening or later owner evidence blocks this exception.

Each pair contains a technical `claude-opus-5-5` record followed by a supplemental `gpt-6.3-astra` record. Include the exact `reviewer_model`, `effort`, `verdict`, distinct provider `review_id` from that round's sources, the pinned PR `evidence_sha256` and a `findings` array of stable IDs. The unchanged path requires round 3 APPROVE and CLEAR with empty findings. CLEAR never counts as an independent vote.

The final owner record omits `reviewer_model` and binds the current head, merge base, author, body and round. Include `repo`, integer `pull_number`, live `target_sha`, `mode` equal to `neon-quota-outage`, pinned `quota_evidence_sha256` and `evidence_sha256`. For unchanged work use kind `grouped_review`, verdict `RECORDED` and numeric comment IDs `technical` and `supplementary`.

A separately pinned correction requires kind `builder_correction`, verdict `BUILDER_FIXED` and all of the following.

- Three ordered `rounds` reference all six original comments by `technical` and `supplementary`, with `round`, `head_sha` and `base_sha`. Preserve actual Opus APPROVE, CHANGES or NEEDS_EVIDENCE and Astra CLEAR or FINDINGS. UNVERIFIED cannot qualify. The final reviewed parent needs an actual Opus approval. Each non-clear result needs findings.
- Every distinct finding has exactly one entry in `fixes` with `id`, `finding`, `correction`, `test`, and distinct observed `before` and `after` text. Grid Horizons also requires top-level `before` and `after` objects containing `head`, `command`, `test_sha256`, `result` and distinct log `evidence` digests. The same test bytes and command must FAIL on the third reviewed revision and PASS on the corrected head.
- Include `reviewed_parent`, `checks` and integer `check_run_id` of this repository's completed successful CI workflow run for this PR and exact corrected head. The reviewed revision must be its sole parent. Recheck integration separately.
