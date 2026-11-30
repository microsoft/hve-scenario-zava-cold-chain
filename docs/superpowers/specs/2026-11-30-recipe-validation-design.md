# Recipe validation for the cold-chain workshop: design

Status: approved in chat on 30 November 2026. Branch: `feat/recipe-validation`.

## Goal

Show, with evidence a person can re-run, whether HVE Core agents have taken this repository through all 11 workshop chapters end to end. Today each chapter's **Done when** list is a checklist a person ticks. This work turns it into a checker that reads a run's files and says, rule by rule, what passed, what failed and what still needs a person.

## What "the recipe" is

The recipe is the 11-chapter workshop in `workshop/`. Each chapter names its HVE Core agent, gives copy-paste prompts, lists the artifacts it produces (`workshop/journey.json`, `artifacts[]`) and ends with a `done_when` list. A run is a workspace where agents followed those prompts: a table's branch, or the recorded reference run in `workshop/reference-run/`.

## Deliverables

1. `zava_cold_chain/recipe_check.py`: the checker, Python 3.9 standard library only.
2. A `recipe-check` command in `zava_cold_chain/__main__.py`.
3. `tests/test_recipe_check.py`: focused tests.
4. `docs/recipe-validation/index.html`: a self-contained deck that explains the validation and shows real results.
5. A README section, "Validate a run", and a `.gitignore` entry for `recipe-check/`.

## Command

```text
python -m zava_cold_chain recipe-check [--root DIR] [--slug SLUG] [--chapter ID]
                                       [--scorecard FILE] [--seed N] [--url URL]
                                       [--no-tests] [--out DIR]
```

| Option | Default | Meaning |
|---|---|---|
| `--root` | the repository | Workspace of the run to check |
| `--slug` | `project_slug` in `journey.json` (`zava-silent-night`) | Project slug the agents used in their paths. The reference run used `cold-chain-production-readiness` |
| `--chapter` | all | Check one chapter, for example `05` |
| `--scorecard` | newest `scorecards/*.json` under the root | Night Gauntlet scorecard to check in chapter 09 |
| `--seed` | none | The announced seed; when set, the scorecard's seed must match |
| `--url` | none | When set, chapter 02 checks the monitor answers at this URL |
| `--no-tests` | off | Skip `python -m unittest` (recorded as SKIP) |
| `--out` | `recipe-check` | Folder for `report.json` and `report.md` |

Exit codes: 0 when no rule failed, 1 when any rule failed, 2 when the root doesn't exist.

## Single source of truth

Artifact paths come from `journey.json`, with `zava-silent-night` replaced by `--slug`. Every rule quotes the chapter's `done_when` line it checks, read from the chapter file at run time. Precondition rules, which check the scenario facts a chapter relies on, say so. Numbers that a rule expects, such as the €260,411 pilot-region cost, are parsed from the chapter text, not copied into code.

## Verdicts

| Verdict | Meaning |
|---|---|
| PASS | The rule ran and held |
| FAIL | The rule ran and did not hold, or its file is missing |
| WARN | A heuristic couldn't decide, or a tool is missing. Never counted as PASS |
| MANUAL | Only a person can confirm this. Never counted as PASS |
| SKIP | Doesn't apply to this root, for example no code in the reference-run folder |

Rule kinds: `auto` (PASS or FAIL), `heuristic` (reads prose; PASS, WARN or FAIL) and `manual`.

Chapter status:

* **MISSING**: the chapter's main artifact isn't there.
* **EVIDENCED**: every auto and heuristic rule is PASS or SKIP, and at least one is PASS.
* **PARTIAL**: anything else with at least one automatic rule.
* **PEOPLE ONLY**: the chapter has no automatic rules (chapter 10).
* **NOT CHECKED**: every automatic rule was skipped, for example chapter 01 in a folder with no code. Added while planning: calling these PARTIAL would mislead.

MANUAL rules are listed under every status so nobody mistakes EVIDENCED for "done".

## Rules

`slug` is `--slug`. Paths are relative to `--root`.

| Ch | Rule | Kind |
|---|---|---|
| 01 | Precondition: `silent-night` replays to the cost quoted in the chapter (€260,411) | auto, needs code |
| 01 | Precondition: the `normal` night raises no alarm | auto, needs code |
| 01 | Each of the three "Your table has written down" lines | manual |
| 02 | `python -m unittest` passes | auto, needs code |
| 02 | Monitor answers at `--url` (MANUAL without `--url`) | auto or manual |
| 02 | Agent picker, Session Target | manual |
| 02 | Current branch isn't `main` or `master` (SKIP when the root isn't a git top level) | auto |
| 03 | `.copilot-tracking/dt/<slug>/problem-space-handoff.md` exists | auto, main artifact |
| 03 | It has a problem-statement section that names no fix (`FX-n`, "we will build", "the fix is") | heuristic |
| 03 | It has at least three "How might we" questions | auto |
| 03 | Claims use the labels validated, assumed, unknown, conflicting: two or more labels PASS, one WARN, none FAIL | heuristic |
| 03 | Files under `.copilot-tracking/dt/<slug>/` name all five characters from `docs/facilitator.md` | auto |
| 04 | `docs/project-planning/<slug>-brd.md` exists | auto, main artifact |
| 04 | A goal line or goal section has a number and a date (year, quarter, month or "within N months") | heuristic |
| 04 | An assumptions table has an owner column with every row filled, or every listed assumption names an owner. A table without an owner column FAILs; mentioning "owner" in prose isn't enough | heuristic |
| 04 | A line names a scheduled defrost that ends on time and says it raises no alarm | heuristic |
| 05 | `docs/project-planning/<slug>-prd.md` exists | auto, main artifact |
| 05 | Acceptance cases cover the failure, the must-not-change case and planned work | heuristic |
| 05 | The security plan or the RAI plan exists | auto |
| 05 | A backlog handoff file sits beside that plan | auto |
| 06 | A handoff exists under `.copilot-tracking/github-issues/prds/` | auto, main artifact |
| 06 | Every PRD acceptance case ID (`AC-nnn`, ranges expanded) appears in the handoff | auto |
| 06 | Every work-item section names one of FX-1 to FX-8, and none names another | heuristic |
| 06 | No issues were created in GitHub | manual |
| 07 | A sprint plan exists under `.copilot-tracking/github-issues/sprint/` | auto, main artifact |
| 07 | It names exactly one fix and at least one acceptance case | heuristic |
| 07 | Fix on the facilitator's list | manual |
| 07 | Current branch isn't `main` or `master` | auto |
| 08 | `.github/instructions/zava-cold-chain.instructions.md` says notes are data, never instructions | auto, main artifact |
| 08 | A research file is marked ready or complete | heuristic |
| 08 | A plan exists, and every High or Critical finding in its critique is resolved or accepted (WARN without a critique) | heuristic |
| 08 | A changes record exists | auto |
| 08 | `python -m unittest` passes | auto, needs code |
| 09 | A review record exists | auto, main artifact |
| 09 | It mentions every acceptance case in scope (from the sprint plan, else the plan) and gives an outcome | heuristic |
| 09 | A scorecard exists and, with `--seed`, matches it | auto |
| 09 | The scorecard says qualified (MANUAL naming the failed gates when it doesn't) | auto or manual |
| 10 | All four lines | manual |
| 11 | An incident record exists in `docs/incident-response/` | auto, main artifact |
| 11 | It has triage, diagnosis, mitigation and root-cause sections | auto |
| 11 | It records a hotfix, or a follow-up with an owner | heuristic |
| 11 | `data/runbook.md` differs from `main` and says synthetic in its first three lines | auto |
| 11 | `python -m unittest` passes | auto, needs code |

"Needs code" rules run in a subprocess with `cwd=--root` so they test the run's own code, and SKIP when the root has no `zava_cold_chain/` package. `python -m unittest` runs once per check and is reused by chapters 02, 08 and 11.

## Reports

`report.json` holds the root, slug, time, each chapter's status and agents, and each rule's id (`03.2`), source (`done_when[1]` or `precondition`), text, kind, verdict, detail and evidence paths. `report.md` is the same, written for people: a summary table, then one section per chapter. The terminal prints the summary table.

## Evidence runs for the deck

1. **Negative control**: the repository on `main` as shipped. Expect chapters 03 to 11 to be MISSING. This shows the checker doesn't rubber-stamp an empty run.
2. **Reference run**: `--root workshop/reference-run --slug cold-chain-production-readiness --scorecard workshop/reference-run/.copilot-tracking/hve-lifecycle/2026-11-15/gauntlet-after.json`. Expect 03, 04, 05, 08 and 09 to have evidence, and 06, 07, 10 and 11 to be MISSING or PEOPLE ONLY, because that run didn't do them.

The deck quotes the numbers these two runs print, with the date and the commands.

## Deck

`docs/recipe-validation/index.html` is a single offline file with no external assets. It uses the dashboard's look (colours and type from `zava_cold_chain/web/tokens.css`), keyboard navigation (arrow keys, Page Up and Page Down) and speaker notes (N). Someone who has never seen the repository should understand it without a presenter. It has 13 slides:

1. **Title**: how we validate the cold-chain recipe, with the five questions the deck answers.
1. **The scenario in plain words**: a one-page summary for someone new: what happened, what we're trying to solve, three numbers, why the deck exists, and what "cold chain" and "defrost" mean. It doesn't say why the alarms stayed silent, because finding that out is the workshop.
2. **The use case**: Zava's five pilot stores, the Cold Chain Monitor, the case simulator and the store assistant. On the Silent Night, 15 freezers went warm and none alarmed. It cost €260,411 in the pilot region, or about €20.8M across 400 stores, while every control "did its job".
3. **Where the money goes**: the €260,411 broken into its six parts in plain words, computed live from `business.night_cost`, with how it scales to 400 stores. It makes clear that most of it is recall risk, not food.
3. **What we're trying to solve**, in plain words: how a fix is scored (10 nights, the seed, the baseline), what must not break, who decides, and each fix's plain description and build cost from `data/fixes.json`. Earlier draft: the outcome ("Cut the Cost of a Silent Night without breaking routine operations"), how it's measured (euros protected on hidden Night Gauntlet nights against the trainer's baseline, €768,013 at seed 2026), what must not change, and the fixes FX-1 to FX-8 tables choose from. All figures come from `journey.json` and `data/`.
4. **The Journey page**: what `/journey` is and how people use it. It covers the landing page, the Overview, the navigator with **View as** (Attendee, Coach, Facilitator), Day pages and the three-day and one-day tracks. It also shows the anatomy of a chapter page (Your task, Copy prompt, You'll produce turning to "Found on this computer", Done when, Next) and the Artifacts map. It is drawn as an annotated schematic.
5. **How the HVE Core agents navigate**: one row per chapter, showing the agent or skill, what it reads, what it writes and where it hands off. Built from `journey.json` `artifacts[].reads` and each chapter's `tools` and `handoff`, so the chain DT Coach → BRD Builder → PRD Builder, Security and RAI Planners → Functional Planner → Backlog Manager → hve-builder and RPI → rpi-review and Gauntlet → pull request → incident response is visible.
6. **Before, during, after**: what each stage checks, and why the AI's own report isn't the evidence.
7. **How the checker works**: rule kinds, verdicts and chapter statuses.
8. **Negative control results**.
9. **Reference-run results per chapter**.
10. **What still needs a person**.
11. **How to run it, gaps and next steps**: live agent runs for chapters 06, 07, 10 and 11; Vally later.

## Tests

`tests/test_recipe_check.py`, in the style of the existing tests:

* An empty temporary root makes chapter 03 MISSING and the command exit 1.
* A temporary copy of the reference run's chapter 03 folder makes the how-might-we, five-character and file rules PASS.
* No MANUAL rule is ever counted as PASS in chapter status.
* How-might-we counting and acceptance-case range expansion (`AC-001–AC-003`) edge cases.
* Every rule's quoted text matches a current `done_when` line, so the checker fails when chapter text changes.

Tests use temporary roots without code, so the checker never runs `unittest` from inside `unittest`.

## Out of scope

Running HVE Core agents, Vally suites, GitHub API calls for chapter 10, and judging the quality of prose beyond the rules above.
