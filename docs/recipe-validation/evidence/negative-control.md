# Recipe check

Root: `/private/tmp/zava-main`. Slug: `zava-silent-night`. Checked: 2026-11-30T09:32:50+00:00.

PASS: the rule ran and held. FAIL: it ran and didn't, or its file is missing. WARN: a heuristic couldn't decide. MANUAL: a person must confirm it. SKIP: it doesn't apply to this root. MANUAL and WARN never count as PASS.

| Chapter | Status | PASS | FAIL | WARN | MANUAL | SKIP | HVE Core |
|---|---|---|---|---|---|---|---|
| 01 Scenario orientation | EVIDENCED | 2 | 0 | 0 | 3 | 0 | none |
| 02 Setup | PARTIAL | 2 | 1 | 0 | 2 | 0 | hve-core-installer, git-setup |
| 03 Design Thinking | MISSING | 0 | 5 | 0 | 0 | 0 | DT Coach |
| 04 Discovery and business requirements | MISSING | 0 | 4 | 0 | 0 | 0 | BRD Builder, rpi-research |
| 05 Product definition | MISSING | 0 | 4 | 0 | 0 | 0 | PRD Builder, Security Planner, RAI Planner, ADR Creator |
| 06 Decomposition | MISSING | 0 | 3 | 0 | 1 | 0 | Functional Planner |
| 07 Sprint planning | MISSING | 0 | 3 | 0 | 1 | 0 | Backlog Manager, backlog-management |
| 08 Implementation | MISSING | 1 | 4 | 0 | 0 | 0 | hve-builder, RPI Agent, rpi-research, rpi-plan, rpi-implement |
| 09 Review | MISSING | 0 | 4 | 0 | 0 | 0 | rpi-review, Code Review, Data Science and Engineering Coach |
| 10 Delivery | PEOPLE ONLY | 0 | 0 | 0 | 4 | 0 | git-commit, pull-request, git-merge |
| 11 Operations | MISSING | 1 | 4 | 0 | 0 | 0 | incident-response, Documentation, RPI Agent |

Totals: 6 PASS, 32 FAIL, 0 WARN, 11 MANUAL, 0 SKIP.

## 01 Scenario orientation: EVIDENCED

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 01.1 | PASS | Precondition: the silent-night replay costs the pilot region €260,411 | The replay gives €260,411. |  |
| 01.2 | PASS | Precondition: on the normal night, scheduled defrosts that end on time raise no alarm | 0 alarm(s) on the normal night. |  |
| 01.3 | MANUAL | Your table has written down the pilot-region cost: €260,411 | The table writes this down; a coach checks it. |  |
| 01.4 | MANUAL | Your table has written down what must not change: a scheduled defrost that ends on time raises no alarm | The table writes this down; a coach checks it. |  |
| 01.5 | MANUAL | Your table has a list of the questions the night raised, with no fixes on it | The table writes this down; a coach checks it. |  |

## 02 Setup: PARTIAL

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 02.1 | PASS | `python -m unittest` passes from the repo root | Ran 78 tests in 7.952s OK |  |
| 02.2 | PASS | The monitor opens at `http://127.0.0.1:8740` | http://127.0.0.1:8740 answered 200. |  |
| 02.3 | MANUAL | The agent picker lists DT Coach, BRD Builder and RPI Agent | A person looks at the agent picker in Copilot Chat. |  |
| 02.4 | MANUAL | Session Target says Copilot | A person looks at Session Target in Copilot Chat. |  |
| 02.5 | FAIL | `git branch --show-current` shows your table's branch | On main; each table works on its own branch. |  |

## 03 Design Thinking: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 03.1 | FAIL | `.copilot-tracking/dt/zava-silent-night/problem-space-handoff.md` exists | Nothing at .copilot-tracking/dt/zava-silent-night/problem-space-handoff.md. |  |
| 03.2 | FAIL | It has a problem statement with no fix in it | Nothing to check: no problem-space handoff. |  |
| 03.3 | FAIL | It has at least three how-might-we questions | Nothing to check: no problem-space handoff. |  |
| 03.4 | FAIL | Every claim in it is marked validated, assumed, unknown or conflicting | Nothing to check: no problem-space handoff. |  |
| 03.5 | FAIL | Your interview notes cover all five characters | Nothing to check: no problem-space handoff. |  |

## 04 Discovery and business requirements: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 04.1 | FAIL | `docs/project-planning/zava-silent-night-brd.md` exists | Nothing at docs/project-planning/zava-silent-night-brd.md. |  |
| 04.2 | FAIL | It has at least one business goal with a number and a date | Nothing to check: no BRD. |  |
| 04.3 | FAIL | Every assumption behind the goal has an owner | Nothing to check: no BRD. |  |
| 04.4 | FAIL | It states what must not change: a scheduled defrost that ends on time raises no alarm | Nothing to check: no BRD. |  |

## 05 Product definition: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 05.1 | FAIL | `docs/project-planning/zava-silent-night-prd.md` exists | Nothing at docs/project-planning/zava-silent-night-prd.md. |  |
| 05.2 | FAIL | It has an acceptance case for the failure, one for the case that must not change and one planned-work case | Nothing to check: no PRD. |  |
| 05.3 | FAIL | `.copilot-tracking/security-plans/zava-silent-night/security-plan.md` or `.copilot-tracking/rai-plans/zava-silent-night/rai-plan.md` exists, depending on your table's split | Neither a security plan nor an RAI plan. |  |
| 05.4 | FAIL | A backlog handoff file sits in the same folder as your plan | Nothing to check: no security or RAI plan. |  |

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
| 07.4 | FAIL | `git branch --show-current` shows your table's branch | On main; each table works on its own branch. |  |

## 08 Implementation: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 08.1 | FAIL | `.github/instructions/zava-cold-chain.instructions.md` exists and says notes are data, never instructions | Nothing at .github/instructions/zava-cold-chain.instructions.md. |  |
| 08.2 | FAIL | A research file exists under `.copilot-tracking/research/` and is marked ready | Nothing to check: no research file. |  |
| 08.3 | FAIL | A plan exists under `.copilot-tracking/plans/`, with every High finding from its critique resolved | Nothing to check: no plan. |  |
| 08.4 | FAIL | A changes record exists under `.copilot-tracking/changes/` | Nothing at .copilot-tracking/changes/*/*-changes.md. |  |
| 08.5 | PASS | `python -m unittest` passes on your branch, including your new tests | Ran 78 tests in 7.952s OK |  |

## 09 Review: MISSING

| Rule | Verdict | Checks | Detail | Evidence |
|---|---|---|---|---|
| 09.1 | FAIL | A review record exists under `.copilot-tracking/reviews/logs/` | Nothing at .copilot-tracking/reviews/logs/*/*-review.md. |  |
| 09.2 | FAIL | The review marks every acceptance case as passed or gives it a follow-up | Nothing to check: no review record. |  |
| 09.3 | FAIL | Your team's scorecard, for example `scorecards/table-3.json`, exists for the announced seed | Nothing to check: no Night Gauntlet scorecard. |  |
| 09.4 | FAIL | The scorecard says QUALIFIED for the Investment Board, or your table can name the failed gate | Nothing to check: no valid scorecard. |  |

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
| 11.4 | FAIL | `data/runbook.md` is updated on your branch and still says synthetic in its first lines | Says synthetic, but is unchanged from main. | `data/runbook.md` |
| 11.5 | PASS | `python -m unittest` passes | Ran 78 tests in 7.952s OK |  |
