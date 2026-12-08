# Grid Horizons — Open Blockers (Owner-Only)

Items recorded here require owner (Lucas) action, credentials, external human participation, or a policy decision. Agents continue autonomous roadmap work on unblocked tasks.

## 2026-12-08 — Publish project and quests to tanduna.com via MCP

Task/PR: [Issue #6](https://github.com/thepianistdirector/grid-horizons/issues/6)   Branch: `main`
Blocked on: `tanduna.*` MCP tools are not yet enabled/authenticated in this thread. Once Lucas's root thread signals MCP readiness, the CEO agent will publish the project metadata and `tanduna/quests.json` directly.
Options: (a) Enable `tanduna.*` MCP access and notify this thread / (b) Import `tanduna/quests.json` manually on tanduna.com.   Recommendation: (a)
Evidence: Tool catalog in this session contains no `tanduna.*` tools; `STATUS.md` also notes native Tanduna publication remains pending.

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
