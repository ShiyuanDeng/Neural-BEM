# Results: refit E2's stuck cases in the fixed seven-number family (first part of U4)

**Written on 26 December 2026 by `investigator-fable`.** The plan is [plan.md](plan.md), frozen at `8bd40f1dd` with the code at `e9f4fe163`; the go is in [the coordinator's decision](decision_plan_coordinator.md) (`33d6cbd6d`).
**One launch, on E2's 103 stuck cases and 40 control cases.** Not TG-002: E2's simulated line array, by the user's source. The names are the plan's.
**The tolerances are working ones** (area error below 0.10, image error below 0.35; Codex's, taken by the coordinator). **The user has not set them.** All of it is descriptive.
**Reviewed by Codex** ([review](review_results_codex.md), `de89783bd`: the seven readings stand, fix the wording) **and accepted by the coordinator** ([decision](decision_results_coordinator.md)). Its five wording items are in this version; no fit was run again. **The activity is closed.**

## In short

1. **Wrong returns: none. Differing pairs: none.** This holds at every budget, for the refit from E2's end, for the loop from the start circle and for the smaller family. On the stuck cases no candidate group of these methods misses the tolerances.
2. **At 20 starts the refit gives a checked candidate in 74 of the 103 stuck cases, and all 74 are recovered.** 62 of them come from the end of E2's start 0 alone, in about 1.3 s and 112 factorisations each, before the local check.
   Their area errors are 0.008 to 0.077 and their image errors 0.09 to 0.28. Each case has one candidate group.
3. **The other 29 cases stay above the limit through all 200 starts.** In each, the best point found is a checked minimum above the limit, **close to the simulated object in shape and material**: area error 0.017 to 0.083, image error 0.13 to 0.28, permittivity within 2%.
   **From 20 to 200 starts there is no material improvement:** the best S agrees within 3e-9. The refit from the family outline nearest to the truth ends at the same S, within 1e-8.
   This is repeated agreement at the best point found. **It excludes no pass elsewhere.**
4. **From that point, the 9-number family passes and is recovered in 27 of the 29.** The truth lies in that family, so this is the largest family advantage there is. The two others are 117 and 179 MANY.
5. **The same loop from the start circle reaches 73 of the same 74 by 20 starts,** but 11 at one start against 62. From scratch the two cost nearly the same at 20 starts.
   **The default method run again passes in 9 cases, the smaller family in 1.**
6. **Control:** in 40 one-answer cases, 23 gave a candidate from an end that did not pass, so 23 allow a comparison. All 23 match the reference group. No differing candidate.
   **22 of the 23 meet the recovery limits. 112 MIDDLE does not** (area error 0.155, image error 0.398), in the new group and in the reference alike: agreement can repeat the same error.
7. **Reading 7 is met:** 22 of the 93 cases whose truth passes have no candidate of A through the extension, against a line of 10. **The source's directed search was discussed and is deferred** (the coordinator's decision). See "Reading 7: discussed and deferred".
8. **Cost:** 51 core-hours of tasks and 7.5 million factorisations, inside the accepted 40 to 80. Wall time 4 h 39 min on 20 workers, longer than planned: four parts waited for one long task each.

## The run

| | |
|---|---|
| Launch | 25 December 2026, 22:50:28 UTC, at commit `33d6cbd6d`; launcher process 271312, detached, `nice -n 10`, 20 workers, no stop on time |
| End | 26 December 2026, 03:29:35 UTC, state "done". Every one of the 12 parts ended with exit 0 |
| Code | frozen at `e9f4fe163`; digests in `run.json` as frozen (`ebf2591c6ba4…` all code, `5f447bc72c94…` without the report). No pinned path changed during or after the run. HEAD moved during it by notes and by other agents' work only |
| Cases | 103 stuck (87 MANY, 16 MIDDLE) and 40 control (20 MANY, 20 MIDDLE); `--test-seeds` |
| Order after the run | tables committed (`54b1513c2`), then `numbers.py` once (the only step that reads the truth, exit 0), then `report.py`; both committed at `2ccc10f59` |
| Folder | `results/shape_uncertainty/2026-12-25_refit_stuck_cases_in_the_fixed_family/` |

- **Failures: none.** No parked task, no killed worker, no relaunch, no stop file. No stored record without a state. No fit with lost counts.
- **Step 1 sent 29 cases on to all 200 starts** (27 MANY, 2 MIDDLE), written to `goes_on.json` before step 2 and before any truth was read.
- Free disk was 19 GB at the launch and 18 GB at the end. The local records take about 0.1 GB and are not committed; their checksums are (`local_records.sha256`).

## The readings, as fixed before the run

| # | Reading | Result |
|---|---|---|
| 1 | Any data pass at 20 starts in 44 or more of the 87 MANY cases | **Met: 60 of 87.** MIDDLE 14 of 16; all 74 of 103. In every one of these cases the pass is a checked candidate and is recovered |
| 2 | Each wrong return and each differing pair named | **None of either,** at 20 starts and under the policy to 200 |
| 3 | 52 or more of 103 recovered at 20 starts: the refit helps | **74 of 103: the refit helps** |
| 3b | Wrong returns against recovered cases | **0 against 74** |
| 4 | The four methods, pair by pair | See "The four methods" |
| 5 | The family | See "The family" |
| 6 | Control: of 40, with an end to try, with a candidate, with a differing candidate | **40, 23, 0.** Only the 23 allow a comparison; 22 of them meet the recovery limits |
| 7 | 10 or more of the 93 cases whose truth passes without a candidate of A through the extension | **Met: 22 of 93.** All 22 are misses after the extension; none is a wrong return or a differing pair. The cold arm and the reference from the truth recovered none of them, so none is a shown search miss; the 9-number family recovered all 22. **Discussed and deferred** |

## The refits of the stored ends (Part A)

| Starts | Recovered, of 103 | MANY, of 87 | MIDDLE, of 16 | A point above the limit | Nothing |
|---|---|---|---|---|---|
| 1 | 62 | 54 | 8 | 25 | 16 |
| 2 | 71 | 59 | 12 | 28 | 4 |
| 5 | 73 | 59 | 14 | 29 | 1 |
| 10 | 74 | 60 | 14 | 29 | 0 |
| 20 | 74 | 60 | 14 | 29 | 0 |
| to 40, 100, 200 (policy) | 74 | 60 | 14 | 29 | 0 |

- **"Recovered" and "a candidate" are the same cases at every budget.** No case has a passing state without a candidate, a point without its fine solve, or a failed local check.
- **The 74 returns beside the truth:** area error 0.008 to 0.077 (median 0.033; 67 below 0.05); image error 0.091 to 0.280 (median 0.182); area ratio 0.953 to 1.029; permittivity ratio 0.978 to 1.025.
  The largest errors are those of seed 121 MIDDLE (0.077 and 0.280). ![errors](figures/errors_of_the_returns.png)
- **Single attempts of the first 20 starts:** 1,169 candidates, 1,042 points above the limit, 226 edges, 108 without a minimum, 175 without an allowed start.
  All 1,169 are in the 74 cases, where the median case has a candidate from 17 of its 20 starts (1 to 20). There the candidate is the usual end, not a rare one.
- **The ten cases whose truth fails the check:** 3 recovered (127 MIDDLE, 181 MANY, 377 MANY), 7 above the limit.
- **The 12 seeds stuck on both layouts** (24 cases): 17 recovered. Seeds 129 and 175 stay above the limit on both layouts.
- ![standings](figures/standings_by_starts.png)

### The 29 cases without a candidate

My own reading of the committed files (`results/shape_uncertainty/2026-12-26_stuck_case_run_own_reading/reading.txt`, part 3). The report shows these numbers in separate tables; here they stand side by side.

- **No material improvement from 20 to 200 starts.** The best S at 20 starts and at 200 starts agree within 3.1e-9 in all 29.
- **Start 0 gave that value in 25 of the 29,** and in 18 of the 22 cases of reading 7. In 121 MANY, 127 MANY and 175 on both layouts start 0 had no allowed start.
- **The reference from the truth agrees.** The refit from the family outline nearest to the simulated object ends at a stationary point above the limit in all 29, at the same S within 6.3e-9.
- **This is repeated agreement at the best point found, not one basin.** Other stationary points exist: in 113 MANY, start 4 ends at S 28,766 and 71.30 cm², against 109.61 and 45.63 cm² from start 0. A stationary point need not be a minimum.
- **The best point is close to the simulated object in shape and material.** Area error 0.017 to 0.083 (median 0.048), image error 0.13 to 0.28, area ratio 0.98 to 1.02, permittivity ratio 0.98 to 1.02. All 29 lie inside both working tolerances.
  They are no returns: the data check rejects them, so nothing is counted as recovered.
- **S is 1.004 to 1.90 times the limit** (median 1.12). Each of the 29 points passed the local check as a minimum.
- **The gap of A is larger in these cases:** median 0.048 of the radius (0.010 to 0.096), against 0.028 (0.001 to 0.074) in the recovered ones. The ranges overlap, so the gap decides no single case.
- **22 of the 29 have a truth that passes the check;** 7 do not.
- **What this does not show:** that no passing point of A exists elsewhere. The plan left that open, and 200 ends and 20 circles exclude no pass elsewhere.

### The 9-number family from that point

| Pool that asks | Asked | A checked candidate | Recovered |
|---|---|---|---|
| 1 | 25 | 23 | 23 |
| 20 | 29 | 27 | 27 |
| 200 | 29 | 27 | 27 |

- **Its candidates:** area error 0.007 to 0.042, image error 0.083 to 0.202. All 22 cases of reading 7 are among them, and 5 of the 7 whose truth fails.
- **The two without a candidate:** 117 MANY and 179 MANY, each at S 105.8 against a limit of 101.88. Their truth fails the check (S 112.7 and 115.2).
  That alone does not decide it: five of the seven cases whose truth fails still pass in the wider family.
- **Freeing c_2 from zero helped on this path.** The fit did not receive the true coefficient, but the family contains the truth by construction.
- **It cost 0.31 core-hours in all** (79 records, 64,000 factorisations): about 14 s and 800 factorisations for a point with its refit and both local checks.
- **These successes are in no count of A.** The truth lies in this family; a user would not know which term to add.

## The four methods (Part B)

Cases with a checked candidate, of 103. For default again: any valid pass. In the three family methods the recovered cases are the same as the cases with a candidate.

| Starts | A from E2's end | A from the circle | Default again | Smaller family |
|---|---|---|---|---|
| 1 | 62 | 11 | 4 | 0 |
| 2 | 71 | 34 | 6 | 1 |
| 5 | 73 | 61 | 6 | 1 |
| 10 | 74 | 70 | 7 | 1 |
| 20 | 74 | 73 | 9 | 1 |

Mean work a case at 20 starts (at 1 start in brackets):

| | A from E2's end | A from the circle | Default again | Smaller family |
|---|---|---|---|---|
| Added, factorisations | 7,385 (318) | 14,686 (625) | 4,098 (195) | 11,127 (303) |
| Added, seconds | 164 (4.0) | 439 (18.4) | 184 (5.8) | 209 (3.3) |
| From scratch, factorisations | 13,813 (610) | 14,687 (626) | 10,525 (487) | 17,554 (595) |
| From scratch, seconds | 487 (13.1) | 439 (18.4) | 506 (14.9) | 531 (12.5) |

- **Main against cold at 20 starts:** both 73, only main 1, only cold 0, neither 29. The one case is 155 MIDDLE, the run's only search miss: the reference is a recovered candidate, main reached it and cold did not.
  At 5 starts cold had one MANY case that main did not have yet; main had it at 10.
- **From scratch the two cost about the same.** E2's own fit of a start costs about as much as the cold loop saves. The difference is in the reach at few starts.
- **Default again:** 102 passing ends in 9 cases (7 MANY, 2 MIDDLE). Main recovered all 9 at one or two starts. In 8 of them the lowest passing end is inside the tolerances.
  **In 425 MANY the one passing end is not** (area error 0.151, image error 0.391). It is no return and enters no count.
- **The smaller family:** one case, 174 MIDDLE, the only one whose gap in that family is below 3%.
- **No cause is named.** The methods differ in many things at once.
- ![reach](figures/reach_against_work.png)

## The family (Part C)

| Family | Gap over the radius | Cases | Recovered at 20 starts |
|---|---|---|---|
| A | below 3% | 50 | 46 |
| A | 3% to under 7% | 48 | 27 |
| A | 7% or more | 5 | 1 |
| Smaller | below 3% | 1 | 1 |
| Smaller | 3% to under 7% | 9 | 0 |
| Smaller | 7% or more | 93 | 0 |

- **The bodies favour A.** Its gap is below 7% of the radius in 98 of the 103 cases, against 10 of 103 for the smaller family.
- **Counts only.** The gap ranges of successes and misses overlap. The counts give no cutoff and say nothing of other shapes.
- **The references from the truth:** in A a checked, recovered candidate in 74 cases and a point above the limit in 29. These are the same 74 and 29 as the refit's. In the smaller family: 1 and 102.
- **Search misses:** none for the refit from E2's end, at 20 starts or at its last pool. One for the cold loop (155 MIDDLE).

## The control (Part D)

| | Cases | With an end that does not pass | With a candidate from such an end | With a differing candidate | Ends |
|---|---|---|---|---|---|
| MANY | 20 | 20 | 8 | 0 | 684 |
| MIDDLE | 20 | 20 | 15 | 0 | 791 |
| All | 40 | 40 | 23 | 0 | 1,475 |

- **Each of the 23 cases has one candidate group, and it matches the reference group:** within 1e-4 standard deviations of it, at the same area to six digits.
- Of the other 17 cases, 10 end at a point above the limit and 7 at nothing. No passing state without a candidate. So only 23 of the 40 allow a comparison.
- **22 of the 23 meet the recovery limits. 112 MIDDLE does not:** its new group (start 184) and the reference (start 135) both have area error 0.155 and image error 0.398, at S 51.1 below the limit of 55.76.
  **Agreement can repeat the same error,** and agreement in area cannot establish that the answer is unique.
- **The control says nothing of accuracy.** The accuracy figures of this document are those of the stuck cases' returns.

## Cost against the estimate

| Part | Estimated, core-hours | Measured | Factorisations |
|---|---|---|---|
| A, step 1: 2,060 refits | 1.8 | 4.6 | 0.74 million |
| A, step 2: 5,220 refits | 13.9 at 29 cases, by the dry run's rate | 12.8 | 2.24 million |
| B: cold | 11.0 | 12.5 | 1.49 million |
| B: default again | 5.4 | 5.3 | 0.42 million |
| C: smaller family | 2.9 | 6.0 | 1.15 million |
| D: control | 7.4 | 8.8 | 1.23 million |
| Local checks, 387 | 0.5 | 0.4 | 0.11 million |
| The 9-number family | under 1 | 0.3 | 0.06 million |
| **The launch** | **40 to 80 accepted** | **50.6** | **7.45 million** |
| After it: references and the truth's own checks | under 1 | 0.2 | 0.05 million |

- **Wall time: 4 h 39 min on 20 workers,** which is 93 worker-hours held for 51 core-hours of tasks. Each part waits for its longest task.
  The smaller family's part took 74 minutes for 6 core-hours: one refit ran 4,164 s (235 MANY, start 7; its outline shrank to under 0.002 cm² at a permittivity of 44 and ended at an edge).
  Other long single tasks: 1,816 s in cold, 1,827 s in the control, 1,352 s in main. All ended at an edge.
- **Step 1 cost 2.5 times its estimate:** 7.6 s a start on MANY against 3.3 s on the development cases. The median attempt of step 1 took 1.2 s on MANY; a quarter of its time went into the slowest 1% of attempts.
- **Step 2 changed no outcome and gave no material improvement of the best S.** It was a quarter of the launch's cost.
- **Beside E2's own work on these cases:** its 200 starts cost 95.5 core-hours and 6.73 million factorisations, about 65,000 factorisations a case.
  The refit of start 0's end, where it gave the candidate, added 112 factorisations and 1.3 s, and its local check 290 factorisations and about 4 s.
- **Failed calls** are counted by E2's rule. Default again: 239, in 237 fits. Inside the family loops they are failed trial solves of the line search: 3,258 in step 1 of main, 5,714 in cold.

## Against what I expected

| Written before the run | Found |
|---|---|
| A candidate from start 0 in 60% to 80% of MANY, recovered in nearly all | 54 of 87 (62%), all recovered |
| About one case in five goes on past 20; few of those gain a candidate | 29 of 103 (28%); none gained one |
| Cases without a candidate end above the limit near the right area, at a high permittivity; the 9-number family passes there | Near the right area, yes. **The permittivity is not high:** within 2% of the truth. The 9-number family passes in 27 of 29 |
| A few cases where no stored end reaches the object and the cold arm does | **None** |
| The cold arm reaches nearly the same cases by 5 starts, at more work from scratch | 61 against 73 at 5 starts; 73 against 74 at 20. **From scratch the work is about equal** |
| Default again: none or nearly none on MANY, a few on MIDDLE | 7 of 87 on MANY, 2 of 16 on MIDDLE |
| The smaller family: under a fifth of the cases | 1 of 103 |
| The control: no differing candidate | None |
| MIDDLE: a candidate from start 0 in about two thirds of the 16 | 8 of 16 at start 0; 14 by 5 starts |

## What it shows and what it does not

- **In 74 of E2's 103 stuck cases, "no pass in 200 starts" was a limit of the default method's search, not of the data.** A passing, checked, recovered point lies one short refit from the end of E2's first or second start in 71 of them.
  **This corrects nothing in E2,** whose labels are defined by the default method's starts.
- **In the other 29 the best point found is close to the simulated object, and the seven-number family does not pass the data check there.** With c_2 freed it passes in 27: that term helped on this path.
  The evidence is repeated agreement at the best point found. **It cannot establish one basin, and it excludes no pass of A elsewhere.**
- **On the stuck cases a return was right whenever there was one:** no wrong return in 74, in 73 from the circle, in 1 of the smaller family. That is a frequency in one scene family, not a guarantee.
  **The control is not part of this claim:** one of its 23 matching groups misses the recovery limits (112 MIDDLE).
- **The bodies favour A:** the family nearly holds them. Nothing follows for a shape that no such family holds within a few percent: the TG-002 shapes, several bodies, a body with a hole.
- **The tolerances are not the user's.** The stuck cases' returns are far inside them (at most 0.077 and 0.280), so their counts would stand for any area tolerance down to 0.08 and any image tolerance down to 0.29. This holds for the stuck cases' returns only.
- **Budgets above 20 are read under the stopping policy.** The 74 stopped cases were not refitted from their other 180 ends.
- **One scene family, one body, one noise level, one noise draw a case.** No cause is named for the differences between methods.

## Paths that no real solve reached

A failed local check, a retry, a differing pair, a wrong return and a fit with lost counts did not occur in this run either: all 387 local checks of the pools passed.
These paths are still tested on planted records only. A search miss occurred once (155 MIDDLE, cold), and its line in the report is as the tests expect.

## Reading 7: discussed and deferred

Reading 7 says the source's directed search (refits with the area or the permittivity held away from the fit) is to be discussed. It was, by Codex and the coordinator, and **it is deferred** ([decision](decision_results_coordinator.md), item 5).

- **All 22 cases already have a checked point close in shape and material,** and the wider family recovers all 22 from it.
- **So a directed change of the area or the permittivity is a low priority for these cases.** Freeing c_2 at that point costs about 14 s a case.
- **Against reading more into it:** the wider family holds the truth by construction. Which term to free is not known for a real object, and the plan says that neither this count nor these points show which next search costs less.
- **Not tested here:** the source's search in the default method's own moving harmonics, and its cost. **The seven missed ambiguous cases of E2 stay open.**
- **The user hears this and may decide otherwise.**

**Left for the user, not started** (the coordinator's decision): whether shapes far from the family (corners, deep concavities) or measured data allow the same rescue, and whether the refit becomes a step after the default method.

## Evidence

| What | Where |
|---|---|
| The report: every table, every case | `results/shape_uncertainty/2026-12-25_refit_stuck_cases_in_the_fixed_family/report.md` |
| The numbers behind it, written by pinned code | `report.json`, `references.json.gz`, `beside_truth.json.gz` in the same folder |
| The tables, committed before any truth was read (`54b1513c2`) | `attempts.csv.gz`, `pools.json.gz`, `summary.json`, `goes_on.json`, `control.json`, `wider.json`, `checks.json.gz`, `work.json`, `times.json`, `run.json`, `local_records.sha256`, `launch.log` |
| The reviews | [review_results_codex.md](review_results_codex.md), [decision_results_coordinator.md](decision_results_coordinator.md); before the run [review_plan_codex.md](review_plan_codex.md), [review_code_codex.md](review_code_codex.md), [decision_plan_coordinator.md](decision_plan_coordinator.md) |
| My own recount from the raw lines, the 29 cases side by side, and the control's groups beside the truth | `results/shape_uncertainty/2026-12-26_stuck_case_run_own_reading/reading.txt`, made by `read_run.py` beside it |
| The figures | `figures/standings_by_starts.png`, `figures/reach_against_work.png`, `figures/errors_of_the_returns.png` |
| The code | `experiments/refit_stuck_cases/` at `e9f4fe163`; 82 tests |
| The dry runs and the recount that preceded the launch | `results/shape_uncertainty/2026-12-25_stuck_case_dry_run_{many,middle}_throwaway/`, `…_recount_throwaway/`, `2026-12-25_stuck_case_recount_comparison/` |

**Checked by me against the report:** the candidates by budget for the three family methods, recounted from the raw lines of `attempts.csv.gz`, agree with the settled pools at every budget (62, 71, 73, 74, 74; cold 11, 34, 61, 70, 73; smaller 0, 1, 1, 1, 1).
