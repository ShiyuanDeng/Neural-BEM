# Results: tell a missed fit from ambiguous data (E2, a simulated line array)

**Run on 23 and 24 December 2026 by `investigator-fable`**, with `builder-opus` for the code, as the [plan](plan.md) says. The coordinator's goes and checks are in its [decision](decision_plan_coordinator.md).
**A simulated scene outside TG-002, one body, one noise level: a test of one decision rule, not a result to publish.**
**Reviewed with fixes** on 24 December 2026: the [review](review_results_codex.md) and the [coordinator's decision](decision_results_coordinator.md). The reading stands; what changed is listed at the end.

## The answer

**Two results stand side by side, at 20 starts.**

| Test | Result | The rule | Beside it |
|---|---|---|---|
| **The user's line:** 20 Missed and 20 Ambiguous cases, 16 of 20 needed in each, and cheaper than both constant actions at the middle price | **passes** | 20 of 20 Missed, 18 of 20 Ambiguous; 3.854 million factorisations | always compute 4.404 million, always measure 4.805 million |
| **The trace count on the same 40 cases:** the layout and the default check, no search | 20 of 20 and 20 of 20 | | 3.337 million factorisations: cheaper than the rule |
| **The middle group:** 80 cases of one layout, where the trace count cannot tell | **the reading fails** | 8 of the 15 cases that need more data, 12 needed; 65 of 65 others | trace count 0 of 15 and 65 of 65 |

- **The fixed-layout test failed.** That alone does not name the cause. The rule called no unique or stuck middle case ambiguous; it misses ambiguity.
- **On the user's line**, and no more: "The rule met the two selected-group thresholds and cost less than both constant actions at the middle price. Layout and the default check alone answered every selected case at lower cost."
  The plan's sentence said "at the stated prices". That is too wide: at the cheap price "always measure" costs 2.162 million against the rule's 2.532 million.
- **Six of the 20 right answers on Missed came without any passing end** at 20 starts. "Compute more" names the reason; it is not a repair.
- **Look-ahead births and "one body against two" were left out, by the user's word** of 24 December. E2 covers one body and reads "ambiguous" from area alone. Two bodies were not tested.

![Share of right answers by label and budget](figures/share_correct.png)

Every panel is one label; the dashed line is the 80% of the user's line. The two panels of the line show all 24 Missed and 20 Ambiguous cases searched; the line itself reads the first 20 of each.

## The run

| Step | Start (UTC) | End (UTC) | Workers | Fits | Commit at launch | Results |
|---|---|---|---|---|---|---|
| Part A, labels | 23 Dec 16:07:35 | 24 Dec 04:42:18 | 20 | 46,729 | `d9b0be537` | `3e4a07fcd` |
| Part A again, MIDDLE from 40 to 80 seeds | 24 Dec 04:48:34 | 07:01:45 | 20 | 8,000 | `055ee06d4` | `7c83ebfbc` |
| Repeat of the fits cut by the series budget | 07:02:56 | 07:42:33 | 16 | 22 | `7c83ebfbc` | `573f7a1e2` |
| Part B, the rule | 14:11:13 | 20:01:54 | 14 | 14,890 | `7eed495f2` | `dabd009e2` |
| Part C, permittivity gaps | 20:01:54 | 20:14:47 | 14 | 1,296 | the same launch | `dabd009e2` |
| The report (the only step that reads the truth) | 20:16:26 | 20:17 | 1 | none | `dabd009e2` | with this file |

- **Every step ended with exit 0 in one launch.** No fit was parked, no worker was killed, nothing was stopped, and no step had a stop on time.
- **Code:** Part A's files as frozen at `789c5e96c`; Parts B and C and the report at `9bd5f4357`. The later commits in the table differ from those only by plans, notes and results: `git diff 9bd5f4357 dabd009e2` is empty for the package and for `solvers/bem_inverse`, and between the freeze and `9bd5f4357` no file of Part A's label search changed.
- **Machine:** shared with another user's jobs, all ours at `nice -n 10`. Part B ran at about half speed (5.8 hours against the 4 planned); the series budget is counted in terms, so no end depends on the load.
- **Settings, as planned and unchanged:** background permittivity 4, one body; FEW = 2 traces (N = 20), MIDDLE = 4 (N = 40), MANY = 8 (N = 80); five frequencies from 0.4 to 1.2 GHz; noise at 5% with a known eta.
  One fit is the project's default method (`modal_muller` + `slider`, real data, recovered contrast, band-1 warm-up, localization `none`) with a budget of 4,000,000 series terms. The data check is the 95% chi-square point (31.41, 55.76, 101.88). Two states differ when their areas are 1.3 times apart.
- **Seeds:** 100 to 459, three blocks of 120. 271 cases were searched with 200 starts each: 161 MANY, 30 FEW and 80 MIDDLE.

## Part A: the labels

| Label | Cases | Right answer |
|---|---|---|
| **Missed** (MANY; start 0 fails the check, a start passes at another area) | 24, the first 20 on the line | compute more |
| Default failed, area agrees (MANY) | 15 | compute more |
| Default not valid (MANY) | 12 | compute more |
| **Ambiguous** (FEW; two passing ends differ) | 20, all on the line | measure more |
| Found (MANY control; start 0 passes) | 20 | stop |
| Stuck everywhere (MANY; no start of 200 passes) | 87 | compute more, by convention |
| Many and ambiguous | 3 | measure more |
| Few and unique | 10 | stop or compute more |
| Middle and ambiguous | 15 | measure more |
| Middle and unique | 49 | stop (28) or compute more (21) |
| Middle and stuck | 16 | compute more, by convention |

- **The pass line is complete**: 20 Missed, the first of 24 found in 121 searches of failing MANY defaults, and 20 Ambiguous, found in 30 FEW searches. The coordinator and I each recounted the labels from `fits.csv.gz`; all agree.
- **The stuck share:** of the 121 searched MANY cases whose start 0 ends valid and fails the check, 80 are stuck (66%). Of the 20 whose start 0 is not valid, 7. **This is not a share of all seeds.**
- **"Unique" is weak for many Missed cases:** 8 of the 20 on the line have 8 or fewer passing starts of 200, one a single one. So the rule can be right there without finding a passing end; see Part B.
- **Two traces are not always ambiguous:** 10 of the 30 FEW cases searched are unique. They are off the line, and the trace count is wrong on all 10.
- **Unknown work:** 6,170 of Part A's 54,729 fits (11%) had a call that raised, against about 6% on the development seeds. Part B: 1,183 of 14,890 (8%). The costs below are given with every failed call at zero and at one factorisation.
- **Beside the labels, the truth** (read by the report only, to describe): in the Ambiguous cases the passing areas run from 0.51 to 1.12 times the true area in the median, and contain it in 18 of 20.
  In all 24 Missed cases every passing end lies within 1.3 of the true area.
- **Stuck cases:** in 78 of the 87 stuck-everywhere cases and in 15 of the 16 stuck middle cases the simulated object passed the check at both resolutions, yet none of the 200 starts found a passing state. **So the search missed a feasible solution there.**
  This does not show that the solution is unique, that the data fix the area, or that more starts would find it. "Compute more" stays the convention for stuck cases.

## Part B: the rule on the user's line

Right answers of 20, by the number of starts:

| Group | Starts | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 10 | 20 | 20 | 20 | 20 | 0 | 20 |
| Missed | **20** | **20** | 20 | 18 | 20 | 0 | 20 |
| Missed | 40 | 19 | 20 | 18 | 20 | 0 | 20 |
| Ambiguous | 10 | 18 | 11 | 0 | 0 | 20 | 20 |
| Ambiguous | **20** | **18** | 14 | 1 | 0 | 20 | 20 |
| Ambiguous | 40 | 18 | 17 | 4 | 0 | 20 | 20 |

Total cost over the 40 cases at 20 starts, in factorisations. The price of 8 traces is a tenth of, the same as, and ten times the mean continued search of the 40 cases (73,407 factorisations).
**The convention:** start 0 is sunk, so no policy pays for it. A policy pays for its own fits and for its answer: "compute more" is the case's continued search, "measure more" is 8 traces, "stop" is nothing. A wrong answer also pays for the right one, so a wrong "stop" adds no penalty.

| Price of 8 traces | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|
| cheap | 2,532,220 | 2,528,114 | 3,191,826 | 3,083,076 | 2,162,129 | 2,015,316 |
| **equal**, the middle price (the line) | **3,853,538** | 3,849,432 | 4,513,144 | **4,404,394** | **4,804,766** | 3,336,634 |
| dear | 17,066,722 | 17,062,616 | 17,726,328 | 17,617,578 | 31,231,133 | 16,549,818 |
| equal, each failed call at one factorisation | 3,853,919 | 3,849,873 | 4,513,656 | 4,404,872 | 4,805,072 | 3,336,940 |
| fits with unknown work behind it | 375 | 435 | 506 | 473 | 302 | 302 |

- **The cost test holds at both bounds of the unknown work**, and the mixed comparison is decided for both: no split of the failed calls between the rule and a constant action can turn it. No fit is without counts.
- **Where the rule's cost comes from:** 3,336,634 is what the right answers cost, which is all the trace count pays. The rule adds 363,923 for its own fits and 152,981 for two wrong answers.
- **At the cheap price "always measure" is cheaper than the rule** (2.162 against 2.532 million). The line reads the middle price, where 8 traces cost the same as the mean continued search; the other prices cannot replace it.
- **The two Ambiguous misses are seeds 116 and 118 at every budget.** Start 0 is not valid there and the rule's passing states agree in area, so it answers "compute more".
- **The finite changes carry the Ambiguous group at small budgets.** They turn 7, 4 and 1 answers at 10, 20 and 40 starts. Without them the rule has 11, 14 and 17 of 20, and would miss the line at 10 and 20 starts.
- **A larger budget can answer worse.** At 40 starts a finite change gives the Missed case of seed 310 a passing state of another area, so the rule answers "measure more". The dry run on development seed 93 showed the same: 40 starts lost the Ambiguous case that 10 and 20 had right, because the larger budget changes another best state.
- **Missed: how often the budget repairs the miss.** Of the 20 cases on the line the budget holds a passing state in 12, 14 and 16 (10, 20, 40 starts), each time of another area than start 0's end; from its starts alone in 9, 11 and 14.
  In the 8 cases with 8 or fewer passing label starts: 3, 3 and 4, at 10 and 20 starts through a finite change only. **So at 20 starts the rule is right on 6 of the 20 Missed cases without any passing end**: "compute more" names the reason, not a repair.
- **Unseen minima fails the Ambiguous group** (0, 1 and 4 of 20): it answers "compute more" there.

## Part B: the middle group

**Decided after the labels were seen:** the first 40 MIDDLE cases had 6 ambiguous, under the 8 a side that a reading needs. The coordinator extended the group to 80 seeds before any fit of the rule ran on a test seed; all 80 are read, and the first 40 are shown beside them.

At 20 starts, 80 cases, 16 of them stuck. A side holds at 80% of its cases, rounded up:

| Right answer | Cases | Needed | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|---|
| measure more | 15 | 12 | **8** | 7 | 0 | 0 | 15 | 0 |
| all others | 65 | 52 | **65** | 65 | 41 | 37 | 0 | 65 |
| reading | | | **fails** | fails | fails | fails | fails | fails |

| The rule at 20 starts: right answer | gave "measure more" | gave "stop" | gave "compute more" |
|---|---|---|---|
| measure more (15) | 8 | 5 | 2 |
| stop (28) | 0 | 28 | 0 |
| compute more (37) | 0 | 0 | 37 |

- **No policy holds both sides.** The rule holds the side of the others and fails the side that needs more data.
- **Without the stuck cases the same:** 8 of 15 and 49 of 49.
- **Other budgets:** 6 of 15 at 10 starts, 8 of 15 at 40. The other side is 65 of 65 at each.
- **The first 40 seeds, as first planned: too few to read.** 3 of 6 cases to measure (5 needed) and 34 of 34 others.
- **The trace count gives the default check's answer here** and so is right on all 65 others and on none of the 15.

## Part B: every searched case at 20 starts

| Label | Cases | rule | rule without finite changes | unseen minima | always compute | always measure | trace count |
|---|---|---|---|---|---|---|---|
| Missed | 24 | 24 | 24 | 22 | 24 | 0 | 24 |
| Default failed, area agrees | 15 | 15 | 15 | 10 | 15 | 0 | 15 |
| Default not valid | 12 | 12 | 12 | 10 | 12 | 0 | 12 |
| Ambiguous | 20 | 18 | 14 | 1 | 0 | 20 | 20 |
| Found (control) | 20 | 19 | 20 | 12 | 0 | 0 | 20 |
| Stuck everywhere | 87 | 87 | 87 | 41 | 87 | 0 | 87 |
| Many and ambiguous | 3 | 1 | 1 | 0 | 0 | 3 | 0 |
| Few and unique | 10 | 9 | 9 | 5 | 8 | 0 | 0 |
| Middle and ambiguous | 15 | 8 | 7 | 0 | 0 | 15 | 0 |
| Middle and unique | 49 | 49 | 49 | 31 | 21 | 0 | 49 |
| Middle and stuck | 16 | 16 | 16 | 10 | 16 | 0 | 16 |

- **"Default failed, search passed"** (its three rows with cases; none raised): the rule is right on all 51, as is "always compute". Start 0 fails the check in each, so the default check alone gives the answer.
- **Ambiguity is what the rule misses, on every layout:** 18 of 20 on FEW, 8 of 15 on MIDDLE, 1 of 3 on MANY. On the 233 cases that are not ambiguous it is wrong twice at 20 starts (seeds 101 MANY and 125 FEW; see "Label doubts").
- **Stuck everywhere:** no start of the rule passes in any of the 87 cases, at any budget. A finite change passes in 14, 13 and 13 of them. The answer stays "compute more", which is the convention.
- **Where the differing states of the Ambiguous group came from:** from the starts in 11, 14 and 17 cases, from a finite change in 7, 4 and 1. The same seed's MANY case is unique in 16 and stuck in 4.
- **Finite changes at 20 starts:** 2,154 refitted; 285 skipped (219 move less than 1% of the area, 22 too near the antenna line, 18 leave less than half the area, 17 fall into parts, 9 cross themselves). Every case had a valid state to change.

## Label doubts (no label is changed)

- **The fits cut by the series budget in Part A:** 22 of 54,729, in 15 cases, 3 of them Missed cases of the line (seeds 103, 187, 310). All 22 were repeated at 16,000,000 terms: none passes (the nearest is at 8.6 times the limit), none is cut again, each goes through the state of the first cut bit for bit. **No label and no right answer differs** (`573f7a1e2`).
- **Five of Part B's 14,890 fits met the budget and were not repeated**; the plan keeps 4,000,000 for Parts B and C. Two are starts of the Missed case of seed 310, cut at M near 1,120 against a limit of 101.88; that case's three label starts cut at the same M failed when repeated.
  The others: one start of seed 133 MIDDLE (unique), one of seed 148 MIDDLE (ambiguous, used at 40 starts only), one finite change of seed 215 MANY (stuck).
- **The rule's own search contradicts "unique" in a few cases:** its passing states, taken with the label's, span 1.3 in area in 1, 2 and 5 cases at 10, 20 and 40 starts. At 20: seed 101 MANY (Found; through a finite change) and seed 125 FEW (through its own starts).
  At 20 the rule answers "measure more" on both and is scored wrong. At 40 there are five: seeds 100, 125 and 127 FEW, seed 101 MANY and seed 310 MANY, the Missed case above.
  On four of them the rule answers "measure more" and is scored wrong. On seed 127 FEW it answers "compute more" and is scored right. The labels are one-sided: 200 starts found no rival.
- **"Stuck" is one-sided too:** at 20 starts a finite change of the best valid state passes in 13 of the 87 stuck-everywhere cases and in 8 of the 16 stuck middle cases, where no start of 200 did.
- **Some "ambiguous" labels rest on one start:** see the look below.
- **Other limits on M** (no verdict): with 1.21 N the right answer changes in 11 of the 271 cases, with the 99% point in 19. The table is in the run's [summary](../../../../results/active_sensing/2026-12-23_tell_missed_from_ambiguous/summary.md).

## Part C: single-start against many-start permittivity gaps

On the 20 Ambiguous cases of the line, with the permittivity held at the rival's value and the outline free.
**What the comparison measures:** both searches give upper bounds on the lowest misfit with the rival's permittivity held. A better state would lower the many-start value further.
So the counts below are candidates with a shown threefold difference. Other candidates may have one against the true minimum. They are not a rate over independent scenes.

| Read-out | Value |
|---|---|
| Cases with a rival (a passing end whose contrast differs by 1.3 or more) | 18 of 20; seeds 116 and 118 have none |
| Candidates (8 MANY traces and the first FEW trace again, a case) | 162, all complete |
| **Single-start G at least 3 times the many-start G** | **32 of 162 candidates**; the same 32 at twice the resolution |
| The same for the excess over the floor G0, where the two gaps also differ by 1 or more | 48 of 162 candidates; the same 48 at twice the resolution; 49 without that condition |
| Single-start G over many-start G: median; at 1.5 or more; largest | 1.16; 57 of 162; 123 (seed 101: 2,418 against 19.6) |
| Refits: all, raised, without an accepted step, at the series budget | 1,296, 0, 6, 0 |
| Refits that had not finished | 57: 55 at the iteration limit of 44, 2 at the stage work quota |
| Ends left out | 8 cross themselves |
| Area of the state behind G over the rival's: smallest, median, largest | 0.80, 0.99, 1.04 |
| Area of the state behind G over object 1's: smallest, median, largest | 0.38, 0.69, 1.78 |
| Areas of the state behind G a factor of 1.3 or more from object 1's | 152 of 162; the same at twice the resolution |

- **The overstatement is concentrated:** 10 of the 18 cases have no such candidate; four cases (seeds 101, 106, 117, 120) hold 25 of the 32.
- **Every MANY trace has some** (2 to 5 of 18 cases); the anchor, the first FEW trace again, has none.
- **The area stays near the rival's** while the permittivity is held: the state behind G keeps 0.80 to 1.04 of the rival's area.
  In 152 of the 162 candidates it differs from object 1's area by a factor of 1.3 or more. The other ten do not (seeds 103, 109 and 124; the nearest is 1.18, seed 103 with trace (3, 4)). The rival was chosen by contrast, not by area.
- **The floor G0 is empirical:** the lowest misfit on the old traces among the states that the case kept, the same for both searches.
- The two cases without a rival are the two that the rule missed: no passing end there has a contrast 1.3 times apart from object 1's.

## Cost

| Part | Fits | Factorisations | Right-hand sides | Reciprocal | With unknown work | Core hours | Wall hours |
|---|---|---|---|---|---|---|---|
| Data generation (nodal) | | 8,000 | 39,200 | | 0 | 0.2 | |
| Part A: labels | 54,729 | 17,710,937 | 109,749,694 | 32,247,502 | 6,170 | 293.9 | 14.8 |
| Part B: the rule | 14,890 | 4,625,138 | 28,489,102 | 8,909,968 | 1,183 | 81.3 | 5.8 |
| Part C: refits | 1,296 | 137,675 | 413,025 | 256,095 | 0 | 2.1 | 0.2 |
| Part C: scoring of states | | 20,920 | 229,760 | | 0 | | |
| Truth scoring (the report) | | 2,710 | 16,680 | | 0 | | |

The repeat of the cut fits is apart: 22 fits, 40 minutes on 16 workers. Ends of Part B's fits: 4,907 pass, 9,142 fail the check, 834 are not valid, 7 have no check; none is without an end.

## Failures and departures from the plan

- **The middle group went from 40 to 80 seeds after the labels were seen** (the coordinator's decision, before any fit of the rule on a test seed). The first 40 are shown beside the 80. The code that shows them (`9bd5f4357`) was written after the labels too; it changes no answer.
- **The repeat of the cut fits was added after the labels** (my proposal, the coordinator's go). It changes no label, case or price.
- **Births were left out** by the user's word; the plan had them pending.
- **Part B took 5.8 hours, not 4**, on a full machine. Nothing was stopped or changed.
- **My expectation was wrong on one point:** I wrote that ten starts should find two differing states in the Ambiguous cases. The starts alone found them in 11 of 20 at 10 starts and 14 of 20 at 20.
- No other departure: the rule, its numbers, the prices, the budgets and the readings are as fixed before the first test fit. Nothing was tuned after an answer was seen.

## What this shows, and what it does not

- **The user's line is met, but passing it does not require a search.** Its two groups differ in layout, and the default check splits the rest: the trace count is right on all 40 at no search cost. The comparison still measures what this search achieved.
- **Where the layout is fixed, the rule fails on the cases that need more data.** At 20 starts it finds 8 of 15 on MIDDLE, at 40 starts still 8. It raises no false alarm there: 65 of 65.
- **It does not show why.** The look below describes the missed cases; it tests nothing.
- **It does not show a saving over a policy that knows the layout**, and no saving in general: the cost test has no penalty for a wrong "stop", so the share of right answers is what guards against it.
- **One scene family, one body, one noise level, antennas on one line, a known eta.** The labels are one-sided, from 200 circle starts.

## A look at the missed ambiguous cases, made after the run, outside the plan

**This describes; it tests nothing and changes no reading.** It uses the committed tables only and runs no fit: [`look_at_the_ambiguous_cases.py`](look_at_the_ambiguous_cases.py).
For each ambiguous case it asks how thin the second side is in the label search itself:
- **Outside the fullest class:** the fewest passing label starts one must take away so that no two of the rest differ.
- **The chance** that start 0 and 19 other label starts, drawn from the 200 without replacement, show two passing ends that differ. The rule's starts come from another stream of the same distribution.

| MIDDLE seed | The rule at 20 starts | Start 0 | Label starts that pass, of 200 | Outside the fullest class | Chance that 20 label starts show two that differ | Passing among the rule's 20 starts | Their largest area over the smallest | The same with the finite changes |
|---|---|---|---|---|---|---|---|---|
| 101 | measure more | passes | 121 | 39 | 0.99 | 13 | 1.86 | 1.89 |
| 115 | measure more | passes | 119 | 6 | 0.46 | 13 | 1.30 | 1.30 |
| 117 | measure more | passes | 99 | 24 | 0.92 | 10 | 4.70 | 4.70 |
| 148 | measure more | passes | 9 | 1 | 0.56 | 2 | 1.74 | 1.74 |
| 149 | measure more | passes | 75 | 7 | 0.51 | 11 | 2.20 | 2.20 |
| 163 | measure more | passes | 151 | 1 | 0.10 | 16 | 1.28 | 2.61 |
| 171 | measure more | passes | 181 | 12 | 0.69 | 17 | 3.80 | 3.84 |
| 177 | measure more | not valid | 126 | 55 | 1.00 | 11 | 3.41 | 3.41 |
| **107** | compute more | not valid | 108 | 1 | 0.09 | 10 | 1.09 | 1.18 |
| **108** | compute more | not valid | 4 | 1 | 0.03 | 0 | none | none |
| **136** | stop | passes | 164 | 1 | 0.07 | 16 | 1.17 | 1.20 |
| **144** | stop | passes | 156 | 4 | 0.33 | 12 | 1.05 | 1.05 |
| **145** | stop | passes | 96 | 9 | 0.60 | 8 | 1.01 | 1.05 |
| **168** | stop | passes | 167 | 1 | 0.05 | 17 | 1.19 | 1.19 |
| **178** | stop | passes | 117 | 1 | 0.09 | 12 | 1.05 | 1.08 |

What it shows:

- **In 5 of the 7 missed cases the label is ambiguous by one start of 200** (seeds 107, 108, 136, 168, 178). Twenty of the label's own starts would show two differing ends there in 3% to 9% of draws.
  The other two (seeds 144 and 145) have 4 and 9 such starts, and chances of 0.33 and 0.60; the rule's passing states lay within 5% in area.
- **The rule's starts found about what the label's own starts would:** summed over the 15 cases, 20 label starts would show two differing ends in 6.5 cases; the rule's starts did in 7, and its finite changes added one (seed 163).
  At 10 starts 4.4 expected, 4 found and 2 added. At 40 starts 8.7 expected, 7 found and 1 added.
- **The reading asks for 12 of 15.** Twenty of the label's own starts would be expected to show 6.5.
- **The same on the line:** the two Ambiguous misses (seeds 116 and 118) are each ambiguous by one start of 200, with chances of 0.01 and 0.09. Over the 20 cases 15.7 were expected from 20 label starts; the rule's starts found 14 and its finite changes 4 more.
- **Finite changes add much on FEW and little on MIDDLE:** 7, 4 and 1 cases on FEW at 10, 20 and 40 starts; 2, 1 and 1 on MIDDLE.

What it does not show: whether those one-start labels are real second answers or chance ends of the label search, and whether another search of 20 fits would find them. No cause is claimed.

## Evidence

- Run folder: [`results/active_sensing/2026-12-23_tell_missed_from_ambiguous/`](../../../../results/active_sensing/2026-12-23_tell_missed_from_ambiguous/): `labels.json`, `fits.csv.gz` (one line a label fit), `answers.json`, `rule_fits.csv.gz`, `gaps.json`, `summary.md` and `summary.json` (the report), `launch.log`, `local_records.sha256` (checksums of the step-by-step records, which stay local).
- The repeat of the cut fits: [`results/active_sensing/2026-12-24_repeat_the_cut_fits/`](../../../../results/active_sensing/2026-12-24_repeat_the_cut_fits/), `summary.md`.
- Code: `experiments/tell_missed_from_ambiguous/` (`label.py`, `rule.py`, `gaps.py`, `report.py`, `repeat_cut_fits.py`, `launch.sh`).
- **Checks of the numbers:** the coordinator recounted the labels and recomputed all 813 answers and costs of Part B from `rule_fits.csv.gz`. I recomputed all 813 rows and six policies from the raw records with my own copy of the plan's tables, and Part C's counts from its candidates: no difference.
- The plan's reviews: [the plan](review_plan_codex.md), [Part A's code](review_part_a_code_codex.md).

## Review

Reviewed by `reviewer-codex` on 24 December 2026: [review](review_results_codex.md) (`7c8a87727`), "fix the report, no rerun". The reviewer recounted Part C from the saved scores: 32 and 48 of 162 at both resolutions.
The coordinator accepted all three must-fix items and the three suggestions: [decision](decision_results_coordinator.md) (`76987f722`). **No number of the answer changed:** the line passes, the middle group fails, the trace count does as well on the line for less.

1. **Cost claim (must fix):** the opening now says "at the middle price", not "at the stated prices". At the cheap price "always measure" is cheaper than the rule.
2. **Part C (must fix):** both searches are upper bounds, so 32 of 162 counts candidates with a shown threefold difference and is no rate over scenes; the percentages are gone. The 48 need a difference of 1 or more (49 without). "57 at the cap on steps" is now 55 at the iteration limit and 2 at the stage work quota. "Far from object 1's" is now 152 of 162 areas a factor of 1.3 or more apart.
3. **Stuck cases (must fix):** the simulated object passes the check and no start of 200 found a passing state, so the search missed a feasible solution. The text no longer says "the search failed, not the data", and it says what this does not show.
4. **Opening (suggestion):** six of the 20 right answers on Missed came without a passing end; "does not test the search" is now "passing it does not require a search".
5. **Cost convention (suggestion):** it stands beside the cost table.
6. **Label doubts (suggestion):** at 40 starts four of the five cases answered "measure more" and scored wrong; seed 127 FEW answered "compute more" and scored right.

**My check of the corrected numbers, from `gaps.json`:** 55 refits stop at `maximum_iterations`, each with 44 accepted steps, and 2 at `STAGE_QUOTA_REACHED` (seed 101, the fourth trace, with 36 and 40 steps); these 57 are the flagged ones.
The area of the state behind G is a factor of 1.3 or more from object 1's in 152 of the 162 complete candidates, at both resolutions; the ten others are at seeds 103 (2), 109 (6) and 124 (2), with ratios from 1.18 to 1.30.
