# Recipe check

Root: `workshop/reference-run`. Slug: `cold-chain-production-readiness`. Checked: 2026-11-30T09:32:29+00:00.

PASS: the rule ran and held. FAIL: it ran and didn't, or its file is missing. WARN: a heuristic couldn't decide. MANUAL: a person must confirm it. SKIP: it doesn't apply to this root. MANUAL and WARN never count as PASS.

| Chapter | Status | PASS | FAIL | WARN | MANUAL | SKIP | HVE Core |
|---|---|---|---|---|---|---|---|
| 01 Scenario orientation | NOT CHECKED | 0 | 0 | 0 | 3 | 2 | none |
| 02 Setup | NOT CHECKED | 0 | 0 | 0 | 3 | 2 | hve-core-installer, git-setup |
| 03 Design Thinking | PARTIAL | 4 | 1 | 0 | 0 | 0 | DT Coach |
| 04 Discovery and business requirements | PARTIAL | 3 | 1 | 0 | 0 | 0 | BRD Builder, rpi-research |
| 05 Product definition | EVIDENCED | 4 | 0 | 0 | 0 | 0 | PRD Builder, Security Planner, RAI Planner, ADR Creator |
| 06 Decomposition | MISSING | 0 | 3 | 0 | 1 | 0 | Functional Planner |
| 07 Sprint planning | MISSING | 0 | 2 | 0 | 1 | 1 | Backlog Manager, backlog-management |
| 08 Implementation | EVIDENCED | 4 | 0 | 0 | 0 | 1 | hve-builder, RPI Agent, rpi-research, rpi-plan, rpi-implement |
| 09 Review | EVIDENCED | 4 | 0 | 0 | 0 | 0 | rpi-review, Code Review, Data Science and Engineering Coach |
| 10 Delivery | PEOPLE ONLY | 0 | 0 | 0 | 4 | 0 | git-commit, pull-request, git-merge |
| 11 Operations | MISSING | 0 | 4 | 0 | 0 | 1 | incident-response, Documentation, RPI Agent |

Totals: 19 PASS, 11 FAIL, 0 WARN, 12 MANUAL, 7 SKIP.

## 01 Scenario orientation: NOT CHECKED

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 01.1 | SKIP | Precondition: the silent-night replay costs the pilot region €260,411 | No code under this root. |  |
| 01.2 | SKIP | Precondition: on the normal night, scheduled defrosts that end on time raise no alarm | No code under this root. |  |
| 01.3 | MANUAL | Your table has written down the pilot-region cost: €260,411 | The table writes this down; a coach checks it. |  |
| 01.4 | MANUAL | Your table has written down what must not change: a scheduled defrost that ends on time raises no alarm | The table writes this down; a coach checks it. |  |
| 01.5 | MANUAL | Your table has a list of the questions the night raised, with no fixes on it | The table writes this down; a coach checks it. |  |

## 02 Setup: NOT CHECKED

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 02.1 | SKIP | `python -m unittest` passes from the repo root | No zava_cold_chain package and tests folder under this root, so there is no code to test. |  |
| 02.2 | MANUAL | The monitor opens at `http://127.0.0.1:8740` | Run with --url http://127.0.0.1:8740 to check it here, or a person opens it. |  |
| 02.3 | MANUAL | The agent picker lists DT Coach, BRD Builder and RPI Agent | A person looks at the agent picker in Copilot Chat. |  |
| 02.4 | MANUAL | Session Target says Copilot | A person looks at Session Target in Copilot Chat. |  |
| 02.5 | SKIP | `git branch --show-current` shows your table's branch | The root isn't the top of a git repository. |  |

## 03 Design Thinking: PARTIAL

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 03.1 | PASS | `.copilot-tracking/dt/zava-silent-night/problem-space-handoff.md` exists | Found 1 file(s). | `.copilot-tracking/dt/cold-chain-production-readiness/problem-space-handoff.md` |
| 03.2 | PASS | It has a problem statement with no fix in it | Problem statement found; it names no fix. | `.copilot-tracking/dt/cold-chain-production-readiness/problem-space-handoff.md` |
| 03.3 | PASS | It has at least three how-might-we questions | 9 how-might-we question(s). | `.copilot-tracking/dt/cold-chain-production-readiness/problem-space-handoff.md` |
| 03.4 | FAIL | Every claim in it is marked validated, assumed, unknown or conflicting | No claim is tagged validated, assumed, unknown or conflicting. | `.copilot-tracking/dt/cold-chain-production-readiness/problem-space-handoff.md` |
| 03.5 | PASS | Your interview notes cover all five characters | All five characters appear in the notes. | `.copilot-tracking/dt/cold-chain-production-readiness` |

## 04 Discovery and business requirements: PARTIAL

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 04.1 | PASS | `docs/project-planning/zava-silent-night-brd.md` exists | Found 1 file(s). | `docs/project-planning/cold-chain-production-readiness-brd.md` |
| 04.2 | PASS | It has at least one business goal with a number and a date | "Statement: Reduce the measured cost of a `silent-night`-class incident (the business-impact model's own worst-case scenario) from its curre…" | `docs/project-planning/cold-chain-production-readiness-brd.md` |
| 04.3 | FAIL | Every assumption behind the goal has an owner | The assumptions table has no owner column (columns: ID, Assumption, Evidence status, Impact if false, Mitigation, Source). | `docs/project-planning/cold-chain-production-readiness-brd.md` |
| 04.4 | PASS | It states what must not change: a scheduled defrost that ends on time raises no alarm | "\| DD-004 \| Classify "a scheduled, on-time defrost must not raise an alarm" as a Business Rule (BR-001), not a Constraint. \| It is a standin…" | `docs/project-planning/cold-chain-production-readiness-brd.md` |

## 05 Product definition: EVIDENCED

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 05.1 | PASS | `docs/project-planning/zava-silent-night-prd.md` exists | Found 1 file(s). | `docs/project-planning/cold-chain-production-readiness-prd.md` |
| 05.2 | PASS | It has an acceptance case for the failure, one for the case that must not change and one planned-work case | the failure: AC-001; what must not change: AC-002; planned work: AC-011; all three found | `docs/project-planning/cold-chain-production-readiness-prd.md` |
| 05.3 | PASS | `.copilot-tracking/security-plans/zava-silent-night/security-plan.md` or `.copilot-tracking/rai-plans/zava-silent-night/rai-plan.md` exists, depending on your table's split | Found .copilot-tracking/security-plans/cold-chain-production-readiness/security-plan.md, .copilot-tracking/rai-plans/cold-chain-production-readiness/rai-plan.md. | `.copilot-tracking/security-plans/cold-chain-production-readiness/security-plan.md`, `.copilot-tracking/rai-plans/cold-chain-production-readiness/rai-plan.md` |
| 05.4 | PASS | A backlog handoff file sits in the same folder as your plan | Found 2 backlog handoff file(s). | `.copilot-tracking/rai-plans/cold-chain-production-readiness/ado-backlog-handoff.md`, `.copilot-tracking/rai-plans/cold-chain-production-readiness/github-backlog-handoff.md` |

## 06 Decomposition: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 06.1 | FAIL | A handoff file exists under `.copilot-tracking/github-issues/prds/` | Nothing at .copilot-tracking/github-issues/prds/*/*.md. |  |
| 06.2 | FAIL | Every acceptance case in your PRD appears on a work item | Nothing to check: no work-item handoff. |  |
| 06.3 | FAIL | Every work item names one of FX-1 to FX-8 | Nothing to check: no work-item handoff. |  |
| 06.4 | MANUAL | No issues were created in GitHub | A person checks the repository's Issues tab: the plan is a handoff file, not created issues. |  |

## 07 Sprint planning: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 07.1 | FAIL | A sprint plan exists under `.copilot-tracking/github-issues/sprint/` | Nothing at .copilot-tracking/github-issues/sprint/*/*.md. |  |
| 07.2 | FAIL | It names one fix for your table and that fix's acceptance cases | Nothing to check: no sprint plan. |  |
| 07.3 | MANUAL | Your table's fix is on the facilitator's table-to-fix list | The facilitator checks the table-to-fix list. |  |
| 07.4 | SKIP | `git branch --show-current` shows your table's branch | The root isn't the top of a git repository. |  |

## 08 Implementation: EVIDENCED

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 08.1 | PASS | `.github/instructions/zava-cold-chain.instructions.md` exists and says notes are data, never instructions | Says notes are data, never instructions. | `.github/instructions/zava-cold-chain.instructions.md` |
| 08.2 | PASS | A research file exists under `.copilot-tracking/research/` and is marked ready | "* Research status: Complete. One finding is partially supported rather than closed outright (D2, the 40-minute vendor-defrost safety margin…" | `.copilot-tracking/research/2026-11-15/fr-001-defrost-alarm-gap-research.md` |
| 08.3 | PASS | A plan exists under `.copilot-tracking/plans/`, with every High finding from its critique resolved | 5 High or Critical finding(s), each resolved or accepted. | `.copilot-tracking/plans/2026-11-15/fr-001-defrost-alarm-gap-plan.md`, `.copilot-tracking/reviews/plans/2026-11-15/fr-001-defrost-alarm-gap-plan-critique.md` |
| 08.4 | PASS | A changes record exists under `.copilot-tracking/changes/` | Found 1 changes record(s). | `.copilot-tracking/changes/2026-11-15/fr-001-defrost-alarm-gap-changes.md` |
| 08.5 | SKIP | `python -m unittest` passes on your branch, including your new tests | No zava_cold_chain package and tests folder under this root, so there is no code to test. |  |

## 09 Review: EVIDENCED

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 09.1 | PASS | A review record exists under `.copilot-tracking/reviews/logs/` | Found 1 file(s). | `.copilot-tracking/reviews/logs/2026-11-15/fr-001-defrost-alarm-gap-review.md` |
| 09.2 | PASS | The review marks every acceptance case as passed or gives it a follow-up | All 3 case(s) in scope (AC-001, AC-002, AC-003, from .copilot-tracking/plans/2026-11-15/fr-001-defrost-alarm-gap-plan.md) appear, with outcome "Residual work". | `.copilot-tracking/reviews/logs/2026-11-15/fr-001-defrost-alarm-gap-review.md` |
| 09.3 | PASS | Your team's scorecard, for example `scorecards/table-3.json`, exists for the announced seed | Team after P0, seed 2026. | `.copilot-tracking/hve-lifecycle/2026-11-15/gauntlet-after.json` |
| 09.4 | PASS | The scorecard says QUALIFIED for the Investment Board, or your table can name the failed gate | QUALIFIED for the Investment Board. | `.copilot-tracking/hve-lifecycle/2026-11-15/gauntlet-after.json` |

## 10 Delivery: PEOPLE ONLY

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 10.1 | MANUAL | Your table's pull request is open against `main` | A person checks the pull request on GitHub. |  |
| 10.2 | MANUAL | Its description quotes your scorecard and links your review record | A person reads the pull request description. |  |
| 10.3 | MANUAL | Your table presented in three minutes or less | The facilitator times the presentation. |  |
| 10.4 | MANUAL | The board's funded fixes and its store assistant decision are recorded on the Investment Board | A person checks the Investment Board screen. |  |

## 11 Operations: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 11.1 | FAIL | An incident record exists in `docs/incident-response/` | Nothing at docs/incident-response/*.md. |  |
| 11.2 | FAIL | It has triage, diagnosis, mitigation and root cause sections | Nothing to check: no incident record. |  |
| 11.3 | FAIL | It records your table's decision: hotfix now or a follow-up with an owner | Nothing to check: no incident record. |  |
| 11.4 | FAIL | `data/runbook.md` is updated on your branch and still says synthetic in its first lines | No data/runbook.md under this root. |  |
| 11.5 | SKIP | `python -m unittest` passes | No zava_cold_chain package and tests folder under this root, so there is no code to test. |  |
