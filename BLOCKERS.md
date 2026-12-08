# Grid Horizons — Open Blockers (Owner-Only)

Items recorded here require owner (Lucas) action, credentials, external human participation, or a policy decision. Agents continue autonomous roadmap work on unblocked tasks.

## 2026-12-08 — Publish roadmap and quests to tanduna.com

Task/PR: [Issue #6](https://github.com/thepianistdirector/grid-horizons/issues/6)   Branch: `main`
Blocked on: The `tanduna.*` MCP tools are now available and `tanduna.projects.search` finds the public project `grid-horizons` (empty description). But `tanduna.projects.get` and `tanduna.tasks.list` return Cloudflare `Error 1102: Worker exceeded resource limits` (marked non-retryable, owner action required), so the story and task drafts cannot be written safely. Until then, `tanduna/quests.json` (10 validated quests, mirrored as GitHub issues #10–#19) is the ready-to-load source.
Options: (a) Fix the Tanduna worker limit, then the CEO agent writes the roadmap story and the 10 task drafts via MCP / (b) Import `tanduna/quests.json` manually on tanduna.com.   Recommendation: (a)
Evidence: MCP calls at 2026-12-08T14:17Z, ray ids `a66c64f0e8e3c803` and `a66c64f3def02031`.

## 2026-12-08 — External human first-use and qualified power-systems review for v1.0.0 sign-off

Task/PR: [STATUS.md](STATUS.md) / [docs/v1/REVIEW-INSTRUCTIONS.md](docs/v1/REVIEW-INSTRUCTIONS.md)   Branch: `main`
Blocked on: Actual independent human first-use reproduction and qualified electrical-engineering model review cannot be satisfied by automated agents alone.
Options: (a) Recruit external reviewer via Tanduna / open-source launch to complete `docs/v1/REVIEW-INSTRUCTIONS.md` / (b) Keep formal v1.0.0 qualified-review gate open while shipping engineering milestones M2–M5.   Recommendation: (a) in parallel with (b)
Evidence: `docs/v1/POST-PUBLICATION-BLOCKED-AUDIT.json` and `STATUS.md`.

## 2026-12-08 — Triage policy for pre-existing open external PRs (#1–#5)

Task/PR: [PR #1](https://github.com/thepianistdirector/grid-horizons/pull/1)–[PR #5](https://github.com/thepianistdirector/grid-horizons/pull/5)   Branch: `main`
Blocked on: Five open pull requests from external contributor `adamholter` predate 2026-12-08 (`fix/kernel-negative-zero`, `fix/lab-import-unreadable-archive`, `fix/reject-overflowed-json-numbers`, `test/ac-lab-contract-boundaries`, `test/tutorial-contract-and-metric-controls`). Confirm whether the CEO agent should review, run CI on, and merge/request changes on external contributor PRs directly.
Options: (a) Authorize CEO agent to review and merge passing external PRs after cross-family review + green CI / (b) Hold external PRs for Lucas's manual review.   Recommendation: (a)
Evidence: `gh pr list --state open` on 2026-12-08 shows PRs #1–#5 open from `adamholter`.
