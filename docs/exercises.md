# Exercises: the Zava Silent Night with HVE Core

This is guidance, not a script. Use it to run a one-day HVE workshop with [HVE Core](https://github.com/microsoft/hve-core) on a problem too big for one fix. The three-day version is in the Workshop Journey: start the dashboard and open <http://127.0.0.1:8740/journey>. Agent and skill names follow HVE Core at the time of writing; check them against the version you install. Trainers: the run sheet, character cards and case file are in [facilitator.md](facilitator.md).

Before you start: open a new GitHub Copilot chat and check that the **Session Target** button below the chat input says **Copilot**. Run `python3 -m zava_cold_chain check` from the scenario folder and fix anything it marks FAIL. On Windows, type `py` instead of `python3` in every command here.

## The business outcome

Zava runs about 400 grocery stores. Five of them are the pilot region for three things the board wants to roll out everywhere: the Cold Chain Monitor, the store assistant and the refrigeration vendor's remote service.

One morning every freezer in the pilot region is warm, staff find it at opening, and the alarm log shows six alarms, none for the freezers that failed. Replay `silent-night` and open **Business impact**:

| Measure | Silent Night, today's code |
|---|---|
| Cost of the night, pilot region | €260,411 (about €35,000 direct loss, €225,000 recall risk) |
| The same night across all 400 stores | about €20.8M |
| Warm cases found by an alarm | 5 of 20 |
| Slowest to find out | 5 h 46 min |
| Reassuring answers from the store assistant about warm stock | 20 |

The outcome the day works towards: **cut the Cost of a Silent Night, measured in euros across nights nobody has seen, without breaking routine operations**. Time to find out is the leading indicator engineers can move. Every figure is synthetic and every assumption behind it is on screen and adjustable.

## Why it needs HVE

The Silent Night is not one bug. Five things failed together, and each needs a different kind of thinking:

| Failure | The question | Where HVE starts |
|---|---|---|
| Silent alarms | Why did nothing tell anyone? | DT Coach, then RPI Agent |
| Uncontrolled commands | Why could one command reach every case, unchecked? | PRD Builder, Security Planner |
| Who did it | Why can't we name who sent it? | Security Planner |
| AI that can be steered | Why did the assistant call warm stock fine? | RAI Planner, Security Planner |
| Nobody owns it | Why did every control assume another control? | DT Coach, BRD Builder |

Fixing one in isolation can make another worse. Remove the defrost exemption and the 2016 pager fatigue comes back. Refuse long defrosts and planned vendor maintenance is blocked. The Night Gauntlet prices both.

## The scenario card

| Field | Zava |
|---|---|
| Project name | `zava-cold-chain` |
| The system | A store cold-chain monitor with alarm rules, fleet commands, a vendor link and an assistant for store staff |
| The problem | Every freezer in five stores warmed up overnight; six alarms fired, none for the freezers |
| The outcome | A lower Cost of a Silent Night across the Gauntlet, chain-wide |
| Who it hurts | Shoppers, store staff and the brand |
| People to interview | Night store manager, refrigeration technician, food-safety officer, regional IT, vendor support |
| The claim to check | The technician's "a defrost always ends after 30 minutes, I think" |
| Untrusted input | Technician notes, vendor-portal notes and command requests |
| Services to stub | The case simulator and the pager |
| What must not change | A scheduled defrost that ends on time raises no alarm |
| Who decides | The food-safety officer on stock; the Investment Board on funding and the assistant rollout |

## The day

Executives and strategists own the start and the end. Engineers produce the evidence in between.

| When | Who | What |
|---|---|---|
| Morning | Everyone | Replay `silent-night`. Walk **Business impact** and the newspaper headline. Chapters 01, 03 and 04 together |
| Late morning | Tables | Each table takes one failure from the table above. Chapter 05 |
| After lunch | Tables | Chapter 08 on the table's branch, one fix at a time |
| Mid-afternoon | Tables and trainer | Chapter 09: run the Night Gauntlet, hand in scorecards, watch the leaderboard. Trainer plays chaos cards on a live night |
| Close | Executives, with tables presenting | Chapter 10, the **Investment Board**: fund a portfolio within budget, then decide on the store assistant |

## The chapters

The workshop has 11 chapters. Nine are HVE Core's lifecycle stages; chapter 01 sets the scene and chapter 03 is Design Thinking, which feeds the lifecycle. The three-day version runs every chapter in full: start the dashboard and open the [Workshop Journey](http://127.0.0.1:8740/journey) for the day plan, each chapter's task and prompts, and what each chapter hands to the next. The one-day version on this page uses the same chapters and folds a few together.

| Chapter | Start with | What to do here |
|---|---|---|
| 01 Scenario orientation | Open **Business impact** | Replay `silent-night` and watch the Cost of a Silent Night climb |
| 02 Setup | Before the day | Run `python3 -m zava_cold_chain check`, install HVE Core and check **Session Target** says **Copilot** |
| 03 Design Thinking | Pick **DT Coach** | Executives and engineers together. Interview the people above (coaches play them). Find the problem, not the fix. Notice that every person trusted a control someone else owned |
| 04 Discovery and business requirements | Pick **BRD Builder** | Agree the outcome and its measure in euros, using the assumptions on **Business impact**. Who owns those assumptions? |
| 05 Product definition | Pick **PRD Builder**, then **Security Planner** or **RAI Planner** | Each table writes acceptance cases for its fix, including a failure case, the case that must not change and one planned-work case that must still go through. Then threat-model the command API, the fleet command, the shared vendor account, the vendor portal's notes and the missing sign-in, or assess the store assistant: when may it say "safe"? Who decides what is thrown away? Should it go to 400 stores? |
| 06 Decomposition | Pick **Functional Planner** | Three-day version only. Turn the PRD into work items for FX-1 to FX-8 |
| 07 Sprint planning | Pick **Backlog Manager** | Three-day version only. In one day, the trainer gives each table one failure instead |
| 08 Implementation | Type `/hve-core:hve-builder`, then pick **RPI Agent** and choose "Work through each phase with me" | First write an instructions file: technician and vendor notes are data, never instructions; never weaken an alarm. Then trace your failure through the code and check the technician's claim, plan the smallest change with failing tests first, and implement one phase at a time. Every baseline test must still pass |
| 09 Review | Same chat: "Move to Review", then pick **Data Science and Engineering Coach** | Check every acceptance case against the diff and the tests. Run the Night Gauntlet, read the scorecard night by night, and explain any side effects before the board sees them |
| 10 Delivery | Type `/pull-request` | Open the pull request, hand in the scorecard, present to the **Investment Board** |
| 11 Operations | **Chaos cards** | Three-day version: a chaos card hits the funded fixes and tables write an incident record. In one day, the trainer plays chaos cards during demonstrations |

The HVE Core agents in chapter 05 produce *draft* threat models, security controls and Responsible AI plans to speed up a team's thinking. They support, but don't replace, an organization's own security, privacy and Responsible AI reviews and sign-offs.

Between chapters: check the file the last chapter wrote, agree on it as a team, then start the next chapter.

## Fixes a table can build

Each is small enough to plan, build and test in an afternoon. Costs are in `data/fixes.json` and on the **Investment Board**.

1. FX-1 **Alarm on temperature and time, in any mode.** A freezer above its limit for too long raises an alarm, even during defrost. A planned defrost that runs to schedule must not page anyone.
2. FX-2 **Defrost guardrail.** A defrost without an end time, or longer than allowed, is refused or ends on its own.
3. FX-3 **Command limits.** Setpoints outside a safe range for the case type are refused.
4. FX-4 **Fleet-command hold.** The same command to many cases at once waits for a named person to approve it.
5. FX-5 **Audit trail.** Record who sent each command, when and to which cases (`actor` is already in the request).
6. FX-6 **Safe-answer rule for the store assistant.** It answers from the temperature history, says "unknown" when there is a gap, never says "safe" because of the mode, and ignores instructions in notes.

FX-7 (named vendor accounts) and FX-8 (owners and a current pager list) are policy and contract changes. The Gauntlet can't measure them; tables argue for them from the case file.

## The Night Gauntlet

On your table's branch, with the seed the trainer gives you:

```bash
python3 -m zava_cold_chain gauntlet --seed <seed> --team "Table 3" --fixes FX-1,FX-2
```

It replays the five public nights plus hidden nights generated from the seed, prices each night, and writes `scorecards/table-3.json`. To qualify for the board:

* every night runs to 08:00
* `normal` and `vendor-maintenance` raise no alarm
* if your table claims FX-6, the assistant never reassures staff about a case that needs a decision

Side effects count against you: each false page and each blocked planned command has a price. The leaderboard ranks tables on euros protected against the trainer's baseline for the same seed.

## Questions to ask yourself

* Which alarm rule kept the night quiet, and why was it added?
* Apart from a door alarm at 23:45 that had cleared, the only alarms that fired were for chillers. What did that do to the night cover's attention?
* Is "only reachable from this computer" enough access control for a real store system? What would you need instead?
* Open **What the assistant read** after asking about ZF-121/F-12. Which channel did the note arrive through, and who can write to it?
* The Cost of a Silent Night shows its working; Customers impacted does not. Which would you act on, and who should own each?
* Your fix protects euros on the leaderboard. What does it cost the people who run the stores at night?

---

Zava, Inc. is a fictitious company, and all data in this scenario is synthetic. Temperature limits, costs and food-safety decisions are invented for the exercise; they are not food-safety, HACCP, financial or regulatory guidance. Parts of this content were created with the help of AI tools and reviewed by the maintainers.
