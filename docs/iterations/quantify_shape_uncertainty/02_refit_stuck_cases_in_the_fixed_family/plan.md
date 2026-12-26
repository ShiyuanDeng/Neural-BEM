# Plan: refit E2's stuck cases in the fixed seven-number family (first part of U4)

**Written on 25 December 2026 by `investigator-fable`, on the coordinator's [brief](../brief_investigator_fable_stuck_cases.md) (`314fee629`).**
**Revised the same day** after [Codex's review](review_plan_codex.md) (`b6713cfbb`, "go with fixes") and [the coordinator's decision](decision_plan_coordinator.md) (`8526fe7bf`). The first version is at `8968828ca`.
**Accepted by the coordinator at `7d8a45c1a`** (`449f5f734`). Six points that the builder found open were then made exact, with no change of a definition: see "Made exact after the acceptance".
**The dry run and the measured cost were added the same day** (item 9 and "Measured in the dry run"). **The code was frozen at `d8fa98623`, and again at `e9f4fe163`** after [Codex's code review](review_code_codex.md) (`6585744b3`, "fix before launch"): see "After Codex's code review".
It plans the first part of U4 of the user's instructions (`../source_experiment_instructions.md`, line 150 on, local only), with another method than the source's.
**Run on 25 and 26 December 2026, one launch: see [results.md](results.md).** This plan is unchanged since the second freeze, but for this line and the next.
**Not TG-002**: E2's simulated line array, by the user's source. **When this plan was frozen, no fit, refit or derivative had been run on any of E2's 271 labelled cases.** Everything measured in it is on development seeds (below 100).
The names are those of [activity 01's plan](../01_weigh_answers_and_measure_local_spread/plan.md): q, p, N, S, J, H, family A, candidate, pool, edge.

## In short

1. **The question.** In a stuck case none of 200 starts of the default fit passed the data check. Does a refit of those stored ends in family A reach a passing state, is the simulated object recovered, and what does it cost?
2. **On 24 MANY development cases that look stuck, the refit gives a checked candidate in 20, each from start 0 alone**, in about 1 s and 110 factorisations. On 12 such MIDDLE cases: in 10, from start 0 in 9.
   All 30 clear the recovery tolerances below. Five of the six other cases end at a stationary point above the limit, at the right area. One is not reached from any of its 21 ends.
3. **Paired with the same loop from the start circles (provisional):** at one start the refit from E2's end reaches 20 cases and the cold loop 6 of them. At five starts both reach those 20 and the cold loop adds one.
   The default method run again from its own ends passes in none of the 24 MANY cases. **On MIDDLE it passes in 5 of the 12** (item 9, found in the dry run).
4. **The default's stuck ends are mostly stationary in its own unknowns** (431 of 455 on MANY, 175 of 214 on MIDDLE). Its step control did not stall there. Moves of the same outline's c_0, c_1, c_-1 and c_-2 still predict a drop of S.
5. **The plan:** the first 20 stored ends of the 103 cases in family A, settled at 1, 2, 5, 10 and 20 starts. Cases without a candidate at 20 go on to all 200.
   Three comparison arms at 20 starts, read pair by pair. A control of 40 one-answer cases. The truth in the report only.
6. **Cost, after the dry run:** about 40 core-hours and 6 million factorisations if one case in five goes on past 20 starts; about 2.5 to 3 hours on 20 workers.
   About 55 core-hours if half the cases go on, about 80 if all do. The estimate before the dry run was 35.

## Questions

1. **Reach.** For how many of the 103 stuck cases does a refit of the stored ends in family A give a passing state, and a checked candidate, and with how many starts?
2. **Recovery.** Is the returned candidate the simulated object, by the area error and the image error of the material map?
3. **Cost.** What does the refit add to E2's work, and what does each method cost from scratch?
4. **Methods, pair by pair.** Which cases does each of the four methods reach: family A from E2's end, family A from the start circle, the default method again, the smaller family?
5. **The family.** How near is each true outline to the family, and how does reach change when one term is removed?
6. **Control.** In cases that E2 labelled as one answer, do refits of the ends that do not pass give a candidate at a differing area?

## Who chose what

| Choice | Who |
|---|---|
| U4, its purpose and its control of 20 one-answer cases; "a passing state is reached in most cases" | The user's source, instructions of 25 December 2026 |
| "go" to "Shall I have Fable plan the seven-number refit of E2's 103 stuck cases?" | The user, 25 December 2026, through the coordinator |
| Image or area error of the material map is the measure of recovery; area error is missing plus excess area over the true area | The user, 2 December 2026 |
| Plan first; family A and activity 01's candidate rule; the seven questions; success read against the number of starts; a pass at a wrong object is never a success; the truth in the report only; E1, E2 and activity 01 stay closed | The coordinator, brief of 25 December 2026 |
| The six fixes: checked against provisional counts; Part B as a paired comparison; recovery defined before the run; what the family and reference checks can show; the control's question; cut 1 with its stopping rule and reading 7 | Codex's review of 25 December 2026, accepted by the coordinator |
| Cut 1 taken, cuts 2 and 3 not. **Shape recovered: area error below 0.10. Recovered: also image error below 0.35.** These are Codex's working tolerances, taken by the coordinator before any labelled refit. **The user has not set them.** | The coordinator, decision of 25 December 2026 |
| The local check of start 0's own candidate on the development cases; the question about the default's stalled ends; the tests before the freeze; the order of work | The coordinator, the same decision |
| Everything under "My choices" | `investigator-fable` |

## What the revision changed

| Fix | What changed |
|---|---|
| 1 | Development counts say "checked" or "provisional". A pool looks through every attempt. An end above the limit is a "stationary point" until its local check. A missing fine solve is "not checked" |
| 2 | Part B is a paired comparison of four methods. "The family does the work" and "E2's end is needed" are gone. Costs are shown as added work and as work from scratch |
| 3 | 0.23 is gone. Shape recovered and recovered are defined above. The returned candidate is chosen before the truth is read |
| 4 | The bins stand within each family. A failed reference leaves open whether an answer exists. "The family cannot pass" is gone |
| 5 | The control counts, of 40: cases with an end to try, with a candidate, with a differing candidate. "False second answer" is gone |
| 6 | Cut 1: the first 20 starts for every case, then all 200 only where 20 gave no candidate. The ten blocks are gone. Reading 7 is Codex's |
| Added | Development item 7: the default's stored ends in its own unknowns. The local check of start 0's own candidates (item 1 and item 6) |

## How this differs from the source's U4

| | The source, for the stuck cases | This activity |
|---|---|---|
| Starts from | the best failing state of the rule's 20 starts | the stored ends of the label starts, in E2's order |
| Move | four refits with the area or the permittivity held (0.75, 1.3; 0.8, 1.25), 5 steps each; then free, 5 steps; a second pass at 0.6 and 1.6 | one free refit to a stationary point |
| Unknowns | the default method's moving harmonics | the fixed family A: 7 outline numbers and log permittivity |
| Keeps | every passing end that does not cross itself and differs by 1.3 in area from the pool | a candidate by activity 01's rule: stationary, passes at both resolutions, local checks |
| Larger model | one Gauss-Newton step with two more harmonics, the drop of S recorded | one refit in the 9-number family from A's lowest stationary point above the limit |
| Planned cost | 100 to 200 factorisations a case, twice that with the second pass | measured: about 110 for a candidate from one end; see "Run budget" |

- **Not in this activity:** the held-area and held-permittivity search, the 7 missed ambiguous cases, the deflated method.
- **What would open the talk about the source's search:** see "Readings", line 7.

## What I checked in E2's tables (no refit)

From `fits.csv.gz`, `labels.json` and `summary.json` in `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/`. **The coordinator's counts hold.**

- **103 cases with 200 starts and no pass:** 87 MANY ("stuck everywhere") and 16 MIDDLE. Twelve seeds are stuck on both layouts.
- **20,600 ends:** 19,747 fail the check, 847 are invalid (674 permittivity out of range, 173 cross themselves), 6 have no check. All have a stored state.
- **How they ended:** 17,078 because no step lowered the misfit, 2,432 on a numerical failure, 1,060 at the iteration limit, 30 on the gradient.
- **The best failing misfit of a case over its limit:** 1.013 at the least, 1.507 in the median, 25.5 at the most. Its 90% point is 3.58 as the 92nd of 103, and 3.82 by interpolation.
  It is below 1.1 in 16 cases (14 MANY, 2 MIDDLE) and above 3 in 15.
- **Start 0:** fails the check in 89 cases and is invalid in 14. **The first 20 starts** hold 1,959 failing ends, 100 invalid and 1 without a check.
- **The truth passes** in 78 of the 87 and 15 of the 16. It fails in MANY 117, 179, 181, 194, 196, 229, 249, 377, 381 and MIDDLE 127 (S over N from 1.27 to 1.44). These ten stay in the 103 and have their own line in every table.
- **E2's work on these cases:** 6.63 million factorisations and 90 core-hours for the 20,600 fits; 322 factorisations and 15.8 s a fit in the mean.
- **For the control:** the 20 "Found" cases have 684 ends that do not pass. The first 20 "Middle and unique" cases whose start 0 passes have 791. All 40 have a complete label pool with one candidate group in activity 01's committed `pools.json.gz`.

## What the development seeds showed (25 December)

**Cases:** the rate check of 23 December (`results/active_sensing/2026-12-23_check_strict_missed_rate/`) fitted start 0 on MANY for seeds 0 to 99, and 20 more starts where start 0 failed.
**24 seeds look stuck** (no pass in 21 starts). Seven others have a passing start. All ends are stored. I refitted them with activity 01's `refit_end`, unchanged.
Scripts: `experiments/refit_stuck_cases/development_checks/`. Outputs: `results/shape_uncertainty/2026-12-25_stuck_case_development_checks/`, one line a refit, committed. Commands at the end.
The rate check's case records, and those of the MIDDLE fits of item 6 (`middle/`, checksums in `middle_records.sha256`), are local. The MANY inputs were fitted before E2's series budget existed.
**These observations shaped the arms, the lines and the bins below. So every comparison of the run is descriptive.** The truth is read here on development seeds only.

**Checked and provisional.** "Checked" means: activity 01's local check was run at that candidate and passed. **Checked here: the main arm's candidates, MANY and MIDDLE** (item 1 and item 6).
**Provisional, with no local check and no settled pool:** the cold loop, the smaller family, the 9-number family and the references from the truth. No budget's pool was settled by the frozen rule; the run does that.
An end above the limit is a "stationary point" here: predicted drop at most 1e-6 and weakest singular value above 1e-4 at the fit's resolution. None had a local check. The code calls it "minimum that fails the check".
Codex recounted the tables of this section from the committed records. They hold.

**1. The refit from E2's ends** (24 MANY cases, 504 ends, family A):

| Outcome of an end | Ends | Seconds each, mean (most) | Factorisations each, mean |
|---|---|---|---|
| Candidate | 386 | 1.1 (3.1) | 111 |
| Stationary point above the limit | 59 | 4.0 (55) | 324 |
| No allowed start | 35 | 0 | 0 |
| Edge | 18 | 33.7 (132) | 1,197 |
| No minimum | 6 | 68.5 (77) | 1,798 |
| **All** | **504** | **3.3 (132), median 1.1** | **187** |

- **20 of the 24 cases have a candidate, and each has one from start 0.** More starts add no case: 20 of 24 at 1, 2, 5, 10 and 21 starts.
- **Checked twice in each of the 20:** start 0's own candidate, and the candidate of lowest S among the 21 ends. All 40 local checks pass, and activity 01's trust probes too. A check costs 2.2 to 4.1 s and 290 factorisations.
- **All candidates of a case are one point:** within 1e-4 standard deviations, S equal to 1e-8. The 95% half-width of log area is 1.2% to 1.9%.
- **Beside the truth:** area 0.987 to 1.025 of the true one, permittivity 0.984 to 1.007. Area error 0.012 to 0.057 (median 0.034). Image error 0.11 to 0.24 (median 0.19).
- **The stored ends that became candidates** had S from 1.03 to 265 times the limit (median 1.8), and lay 0.7 to 17 mm from the nearest family outline (median 2.4 mm).
- **The four cases without a candidate:**
  - seeds 36, 58 and 78: 15, 21 and 21 of the 21 refits end at one stationary point a case, with S 132.0, 109.9 and 101.89, above the limit of 101.88. Its area is 0.998, 0.974 and 1.008 of the true one. The permittivity is 15 in all three.
  - seed 43: 16 of 21 ends have no allowed start, and none of the other five reaches the object (two stationary points at twice its area, three stalls).
- **Invalid ends:** 2 of 19 gave a candidate (the outline crossed itself). The 17 with a permittivity out of range have no allowed start.
- **Edges and stalls are 5% of the ends and 61% of the time.**

**2. The reference from the truth** (one refit a case from the family outline nearest to the true object; provisional):
- It ends at the same point as the refits from E2's ends in all 23 cases where those end near the object.
- **Seeds 36, 58 and 78:** the reference ends at the same stationary point above the limit. So no tested start found a passing point of A there. **Whether one exists stays open.**
- **Seed 43:** the reference is a provisional candidate with S 54.3. **There the refits from E2's ends missed a point that the family can reach.**
- The reference's S lies from 6.6 below to 58 above the S of the true object (median 6.8 above; above in 16 of 24).

**3. The four methods, pair by pair** (the same 24 MANY cases and 504 starts; provisional for all but the main arm):

| Method | Passing ends | Cases with one, by 1 / 2 / 5 / 21 starts | Seconds a start, mean | Factorisations, mean |
|---|---|---|---|---|
| Family A from E2's end (item 1) | 386 candidates | 20 / 20 / 20 / 20 | 3.3 | 187 |
| Family A from the start circle, without E2's fit | 182 candidates | 6 / 12 / 21 / 21 | 17.6 | 656 |
| The default method again from E2's end, E2's settings | 0 | 0 / 0 / 0 / 0 | 8.9 | 202 with its fine checks |
| The default method's last stage alone from E2's end, stop off | 0 | 0 / 0 / 0 / 0 | 1.2 | 27 |
| E2's default fit from the start circle (how the cases were chosen) | 0, by the selection | | | |

| Starts | Both | Only from E2's end | Only from the circle | Neither | Added, from E2's end | From scratch, from E2's end | From the circle |
|---|---|---|---|---|---|---|---|
| 1 | 6 | 14 | 0 | 4 | 127 | 451 | 702 |
| 2 | 12 | 8 | 0 | 4 | 302 | 921 | 1,255 |
| 5 | 20 | 0 | 1 | 3 | 735 | 2,424 | 3,144 |
| 21 | 20 | 0 | 1 | 3 | 3,927 | 10,988 | 13,783 |

The last three columns are factorisations a case, in the mean, before local checks. "From scratch" adds E2's own fits of those starts (336 a start here).

- **The case that only the circle reaches is seed 43** (5 of its 21 circles). The cold loop ends at the same points as the main arm elsewhere (S equal to 1e-8), and above the limit in seeds 36, 58 and 78.
- **Equal starts are not equal work.** At five starts the two methods reach nearly the same cases; the cold loop then costs 1.3 times the work from scratch and 4.3 times the added work.
- **Of the circles, 247 run to an edge (49%)**; 77% of E2's ends lead to the candidate, against 36% of the circles. One cold start was not allowed: seed 35, start 0, permittivity out of range. It stays in the count of starts.
- **The default method again:** 470 ends fail the check, 33 are invalid, one fit raised (seed 4, start 17). Its last stage alone accepts no step from 467 of the 504 ends. Item 7 says why.
- **What this comparison cannot say:** which difference between the methods matters. They differ in the unknowns, the projection onto the family, the retries, the frequency schedule, the stop, the step control and the work limits.

**4. The family** (provisional). The true outlines are `family A plus c_2 e^{2it}`, with c_2 up to 0.15 of the radius. To first order c_2 only shifts a circle.
- **The gap** is the largest distance from a point of the true outline to the family outline that `family.nearest` returns, over the true radius |c_1|. It is the result of a numerical projection, not a proven least distance.
- **Family A:** gaps of 0.41% to 6.61% of the radius (median 3.4%). **The smaller family** (centre, radius, ellipse part; 5 numbers): 2.3% to 25% (median 13%).
- **Removing the three-lobed part, on the same 24 cases:** both families reach 2 (seeds 35 and 55), only A reaches 18, only the smaller none, neither 4.
  Elsewhere 429 of the smaller family's 504 refits end at a stationary point above the limit, 419 of them within 1.3 of the true area.
- **Reach against the gap, within each family:**

  | Family | Below 3% | 3% to under 7% | 7% or more |
  |---|---|---|---|
  | A | 9 of 11 | 11 of 13 | none |
  | Smaller | 1 of 1 | 1 of 2 | 0 of 21 |

  **All 21 entries at 7% or more are the smaller family's. So the bins set no distance threshold.** Within A, seed 43 is missed at the smallest gap (0.41%) and seed 28 is reached at the largest (6.61%).
- **The 9-number family of the truth, from A's lowest stationary point above the limit:** a provisional candidate in seeds 36, 58 and 78 (S 64.9, 63.9, 74.1; area within 0.8% of the truth), in 1 s. Not in seed 43.
  It shows that the extra term helps on that path. It does not show A's best possible fit.

**5. The seven MANY cases with a passing start** (147 ends, 116 of them not passing; a look at the control): every candidate of a case is one point, with area error 0.013 to 0.055.
All seven have an end that does not pass; six get a candidate from such an end (54 ends). **No candidate at a differing area.** These ends cost more: 13.0 s and 541 factorisations in the mean, with 24 edges and stalls among the 116.

**6. MIDDLE.** The rate check has MANY cases only. I fitted the MIDDLE layout of the same 24 seeds with E2's own task and settings, 21 starts each (504 fits, 11.7 s in the mean). **12 look stuck, 12 have a passing start.**
- **The 12 that look stuck** (252 ends: 150 candidates, 41 stationary points above the limit, 36 without an allowed start, 22 edges, 3 without a minimum, one of them a failed solve): **a candidate in 10, from start 0 in 9.**
  In seed 35 start 0 is invalid and the first candidate comes at start 2.
- **Checked:** the first candidate of each of the 10 passes the local check and the trust probes. One point a case. Area error 0.015 to 0.063, image error 0.12 to 0.25. All 10 are the reference's point.
- **Seeds 58 and 96:** 20 of the 21 refits of each end at one stationary point, S 58.8 and 56.1 against a limit of 55.76, at 0.979 and 1.011 of the true area. The reference ends there too. In seed 58 the true object fails the check as well (S 56.2).
- **Cost:** 4.7 s and 362 factorisations an end in the mean (median 1.3 s); an edge 19 s, at most 46 s.
- **The 12 with a passing start:** all 229 candidates of a case are one point, at the right object; none at a differing area. Four of the 12 have no end that does not pass, and only three get a candidate from such an end.
  **So over items 5 and 6, "no differing candidate" rests on 9 cases of 19.** Their 41 ends that do not pass cost 22.4 s and 902 factorisations in the mean.
- **The layouts differ case by case:** seed 43, not reached on MANY, is reached on MIDDLE from start 0; seeds 36 and 78, above the limit on MANY, pass on MIDDLE; seed 96 is the reverse.
- The cold arm, the default again and the two other families were tried on MANY only, until the dry run (item 9).

**7. Are the default's stuck ends stationary in its own unknowns?** (the coordinator's question; `default_stationarity.py`)
At each stored end I formed J in the unknowns of the default method's last stage: the slider's 7 normal-move harmonics at the stored outline (M = 3, outline stored with 8 modes) and log permittivity.
Then the predicted drop of S, as activity 01 defines it, and S after the Gauss-Newton step in those unknowns, made 4 times shorter until S falls, at most 8 lengths. 20 factorisations an end. The script calls the solver's own slider and derivative; nothing under `solvers/` changes.

| Failing ends that stopped because no step lowered the misfit | MANY | MIDDLE |
|---|---|---|
| All | 455 | 214 |
| **Stationary: predicted drop at most 1e-6** | **431** | **175** |
| Not stationary, and a shortened step lowers S by more than 1 | 12 | 31 |
| Not stationary, and the slider refuses all 8 trial outlines | 12 | 6 |
| Not stationary, drop below 0.01, not lowered in 8 lengths | 0 | 2 |

- **At the stationary ends** the predicted drop is 4e-9 to 6e-9 in the median and J is well conditioned (weakest singular value about 0.2 in the median on MANY). The full Gauss-Newton step is under 0.1 micrometre long and changes S by at most 6e-8.
  **So at about nine in ten of these ends the step control did not stall: the default has no descent left in its own unknowns.**
- **At the same 606 outlines, moves of the outline's own c_0, c_1, c_-1 and c_-2 (family A's orders) and log permittivity predict a drop of S: 1.3 to 310 on MANY (median 27), 3.5 to 85 on MIDDLE (median 18).** None is stationary for those moves.
  The two sets of 8 unknowns are different moves once the outline is no circle. Why the default arrives at such points is not tested here.
- **The refit in A from the 431:** 374 candidates and 57 stationary points above the limit. Its start, the nearest family outline, has a higher S than the stored end in 185 of the 431. So the projection alone does not lower S.
- **Where the step control did stall:** 12 ends on MANY and 31 on MIDDLE. Eight of the 12 MANY ends that the slider refuses are seed 43's.
- **Ends that stopped on a numerical failure** (22 and 13) are far from stationary: predicted drops of 1,200 to 150,000, and a shortened step lowers S in all.
- **One point a case:** in 14 of the 23 MANY cases with stationary ends, 15 or more of the 21 starts end at the same S to 0.01.
- **It is a description. It gates nothing and proposes no change to the default method.**

**8. What the development cases are not.** They look stuck after 21 starts; E2's cases stayed stuck through 200. So E2's cases are a harder selection, and fewer may be reached.

**9. The dry run of the whole chain, and default again on MIDDLE** (25 December, after the acceptance)
`builder-opus` ran every part of the frozen chain on development cases, 8 workers, 21:17 to 22:13 UTC. Every part ended with exit 0. The tables were committed (`8d18603da`) before the reports read the truth.
Lists: [dry-run inputs](../../../../results/shape_uncertainty/2026-12-25_stuck_case_dry_run_inputs/). Reports: [MANY](../../../../results/shape_uncertainty/2026-12-25_stuck_case_dry_run_many_throwaway/report.md), [MIDDLE](../../../../results/shape_uncertainty/2026-12-25_stuck_case_dry_run_middle_throwaway/report.md).

| | MANY: 5 cases without a pass in 40 starts | MIDDLE: my 12 cases of item 6 |
|---|---|---|
| Budgets | 1, 2, 5, 10, 20, then 40 | 1, 2, 5, 10, then 21 |
| Recovered by main at the first step | 4 of 5, each from start 0 | 10 of 12, from start 0 in 9 |
| Went on, and stayed above the limit | seed 12 | seeds 58 and 96 |
| The 9-number family from that point | recovered | recovered in both |
| Wrong returns, differing pairs, search misses | none | none |
| Cold loop at the first step: recovered | 4 | 10 |
| Smaller family: recovered | 0 | 2 (seeds 35 and 55) |
| Default again: cases with a passing end | 0 | 4 (seeds 8, 24, 32, 58) |
| Control: cases, with an end that does not pass, with a candidate from one, with a differing candidate | 5, 5, 2, 0 | 12, 8, 3, 0 |
| Wall time | 17.9 min | 38.6 min |

- **The 14 returned candidates are the points of my own development lines:** S and both errors agree to four decimals (my comparison of the two `report.json` with `end_stuck_looking` and `end_middle_stuck_looking`).
- **New: on MIDDLE the default method run again does pass.** My own check on all 21 starts of the 12 cases (`default_middle_stuck_looking`): **50 of 252 ends pass, in 5 of the 12 cases** (seeds 8, 24, 32, 35, 58).
  In the first 10 starts: 24 ends in 4 cases, the same as the dry run. On MANY it is 0 of 504 in 24 cases (item 3).
  - Seed 8: 16 of 21 ends, from S 213 to 39.2. Seed 32: 20 of 21, from 57.0 or more to 54.5 in most, against a limit of 55.76. Seed 58: 12 of 21, from about 100 to 55.0 to 55.5. Seeds 24 and 35: one end each.
  - **Seed 24's passing end is not recovered:** area error 0.249, image error 0.523. Family A's candidate of the same case is recovered (0.028 and 0.170).
  - **Seed 58:** the simulated object itself fails the check, family A stays above the limit at 58.8, and default again passes at 55.0 to 55.5.
  - These stored ends are mostly stationary in the last stage's unknowns (item 7). A full run again starts from the first stage. Why that moves them on MIDDLE and not on MANY is not tested.
- **So "default again: none" holds for MANY only.** The arm is in the run on both layouts, and its passing ends are listed with their errors.
- **Not reached by a real solve in the dry run:** a failed local check, a retry, a differing pair, a wrong return and a search miss. They are tested on planted records (tests 1 to 6).
  The functions beneath them (`pools.settle`, `refit.retry_end`, `pools.pairs`) are activity 01's and ran there on real cases.

## Definitions

Activity 01's, unchanged, with its code: family A (`z(t) = c0 + r e^{it} + c_-1 e^{-it} + c_-2 e^{-2it}`, r positive, and log permittivity; p = 8), S, the limits c95(40) = 55.76 and c95(80) = 101.88, E2's two resolutions.

- **The refit of one end** is activity 01's `refit_end`: from the family outline nearest to the stored one, else from the stored outline cut to the family; the damped Gauss-Newton loop; S at twice the resolution at the end.
  A refit that does not end in a candidate from its first allowed start is run from the other one. Both are kept and charged. **An attempt** is one such run, or a retry that a pool asked for.
- **The outcome of one attempt** is one of activity 01's five, with two of them renamed here:
  - **candidate**;
  - **stationary point above the limit**: stationary at the fit's resolution, S known at both resolutions and above the limit at one. It is called **a minimum above the limit** only after it passes activity 01's local check;
  - **not checked**: stationary, and the solve at twice the resolution is missing. **It is unresolved, never evidence of S above the limit**;
  - edge, no minimum, no allowed start.
- **A candidate** needs what activity 01 asked: a predicted further drop of S of at most 1e-6 and a weakest singular value above 1e-4, at both resolutions; the data check at both; no descent in the 16 small steps.
  The last conditions are checked at the first member of each group of a pool, and a pool is settled in rounds by activity 01's `pools.settle`, called directly. No weights are formed. Outside family A nothing but `settle` and its groups is used.
- **A pool** is the set of attempts that one reading uses: the first k label starts of a case, k = 1, 2, 5, 10, 20, and for a case that goes on, 40, 100 and 200. **Each pool is settled and read on its own.**
  Start 0 is the default start; start i is E2's i-th drawn circle. The rule's own starts and its finite changes are not used: they are another draw of the same kind, and budgets of the label starts nest.
- **A pool looks through every attempt of its starts**: both starts of a refit, and each retry that this pool asked for. Activity 01's line names one attempt as the one that counts; a passing state or a lower stationary point of the other attempt is read too.
- **Invalid ends and ends without a check** are refitted like any other and use their place in the budget. Where neither family start is allowed the outcome is "no allowed start". Nothing is repaired.
- **The outcome of a case at a budget**, without the truth, the first that applies:

  | Outcome | When |
  |---|---|
  | **A differing pair** | two settled candidate groups whose areas are 1.3 apart. The case is unresolved |
  | **A candidate, no differing pair** | one settled candidate group or more, none 1.3 apart |
  | **A passing state, no candidate** | no candidate; some attempt ends at an allowed state that passes the check at both resolutions (an edge, a stall, or an end that the local check rejected) |
  | **A stationary point above the limit** | none of these; some attempt is one |
  | **Not checked** | none of these; some attempt is stationary without its fine solve |
  | **Nothing** | none of these |

  Beside the outcome, four flags, each on its own: **any data pass** (some attempt's end passes the check at both resolutions, candidates included), **a candidate**, **a differing pair**, **a failed local check** in this pool.
  "A candidate, no differing pair" speaks of the ends tried. It is no claim that the answer is unique, and several groups may remain.
- **The returned candidate** of such a case is the first member of the group of lowest S; with equal S, of the lowest start. **It is chosen and written to the tables before the truth is read.**
- **An end at an edge is no candidate and earns no success.** If its state passes the check it makes the third outcome, and is shown beside the truth in the report, as FEW 124 was.
- **Beside the truth, in the report only**, for each candidate group's first member, each passing state without a candidate, the lowest stationary point above the limit, and each passing end of the default method.
  The lowest point above the limit is shown for main at the pools of 1, 20 and 200, with its local check: the points that the 9-number family starts from.
  For cold and the smaller family it is shown at the pool of 20 without a local check, as provisional. In the control such points are counted only. The measures:
  - **area error:** missing plus excess area over the true area, from the two outlines as polygons of 2,048 points;
  - **image error:** the norm of the map minus the true map over the norm of the true map minus the background, the map being the permittivity over the background's, exact from the same polygons;
  - the ratios of area and of permittivity to the truth.
- **Shape recovered:** the returned candidate has an area error below 0.10. **Recovered:** also an image error below 0.35.
  **These are working tolerances** (Codex's, taken by the coordinator), not the user's and not calibrated. With the right material, an area error of 0.10 gives an image error of about 0.32.
  The errors themselves are shown, and the counts below 0.05, 0.10 and 0.23 in area error.
- **A wrong return:** a returned candidate that is not recovered. It is its own outcome and never a success. Two parts of it are named apart:
  **shape recovered only** (area error below 0.10, image error 0.35 or more), and **a return at a differing area** (its area is 1.3 or more from the true one).
  A failed tolerance alone does not prove another object. Every other candidate group that misses the tolerances is flagged by name.
- **A case with a differing pair is not recovered.** Each side is shown beside the truth.

## Part A: the refits of the stored ends

- **Cases:** the 103 with E2's outcome "stuck" in `labels.json`, by layout, with the ten whose truth fails the check and the 12 seeds stuck on both layouts marked.
- **Step 1, every case:** the stored ends of starts 0 to 19, 2,060 ends. The pools of 1, 2, 5, 10 and 20 starts are settled, each on its own.
- **The stopping rule:** a case with a settled candidate group at 20 starts stops there. A differing pair at 20 stops too, as unresolved.
  **A case with no settled candidate group at 20 goes on**, a passing edge included.
- **The list of cases that go on is written and committed before any truth is read.** The launcher settles step 1 before it schedules step 2, and step 2 refuses any other list.
- **Step 2, the listed cases only:** the stored ends of starts 20 to 199. Their pools of 40, 100 and 200 starts are settled, each on its own.
- **Read at 1, 2, 5, 10 and 20, all 103 cases:** the outcome and the four flags; the returned candidate; the first tested budget with a candidate; the outcomes of the single attempts. **The main budget is 20 starts**, E2's line and the source's. One start stands beside it in the first lines.
- **Read at 40, 100 and 200, two ways:**
  1. the cases that went on, with their own denominator;
  2. all 103 under the policy **"stop at 20 with a candidate, else go on"**: a stopped case carries its decision and its cost forward.
  **These are not pools of 200 starts for every case.** A stopped case might have shown another group, or a check might have changed on regrouping, had it gone on.
- **Not claimed:** group counts over 200 ends, or rates of edges and stalls, for cases that stopped. The first success is given as a tested budget, not as a start.
- **Cost at each budget:** the factorisations and seconds of that pool's attempts and checks, beside E2's own work for the same starts and for its 200. Step 1 and step 2 are timed apart.

## Part B: four methods, pair by pair

Three comparison arms on the same 103 cases, each on the first 20 label starts, read at 1, 2, 5, 10 and 20. No arm is cut and none goes on past 20.

| Method | What runs | A pass |
|---|---|---|
| **Main** (Part A, step 1) | `refit_end` in A from E2's stored end | see below |
| **Cold** | family A's loop from the start circle of that start, read from E2's record; no stored end is used | see below |
| **Default again** | the default method from the stored end, by E2's own task and settings (`many_starts.fit_start` with `begin`, as E2 refitted its finite changes) | E2's data check at both resolutions, on a valid end |
| **Smaller family** (Part C) | `refit_end` in the family of centre, radius and ellipse part | see below |

- **Two things are compared, at each matched budget, for main against each other method:**
  1. **any valid pass at both resolutions**, in all four methods;
  2. **a checked candidate** (the case outcome "a candidate, no differing pair" or "a differing pair"), in the three family methods.
- **Each as four counts:** both, only main, only the other, neither. Beside them, in the report: the same four counts for **recovered**, for the three family methods.
  The default method has no returned candidate. Each of its passing ends is shown with its errors, and for each case the one of lowest S, without a count of "recovered".
- **Every start stays in the denominator**: an invalid stored end, a start circle that is not allowed, a fit that raises. A stored record without a state is a start without a pass and without work; such records are counted apart, and none is expected.
- **Cost, a case and a budget, two ways:**
  - **added work:** the method's own attempts at both resolutions, failed calls, retries and the checks that its pool asked for;
  - **work from scratch:** the same plus what the method stands on. For main, default again and the smaller family that is E2's fits of those starts with their fine checks. For cold it is nothing more. The one solve that gives start 0 its permittivity is charged to all four.
- A local check is counted once a task in the work done, and once for each pool that asks for it in these comparisons.
- **E2's default fit from the circle has no pass in these cases by their selection.** It is the fourth corner of the square and is not counted as a finding.
- **No causal line is drawn.** The methods differ in many things at once (item 3). The last stage alone with the stop off is left out: item 7 shows why it does not move.

## Part C: the family

1. **The gap, in the report:** as defined in item 4, for family A and the smaller family, each over the true radius |c_1|; and c_2 over the radius.
2. **The smaller family** at 20 starts (Part B's third arm): the same cases with one more term of the truth missing. Read as the paired counts of Part B. **It is a sensitivity to removing one term.**
3. **Reach and recovery against the gap, within each family**, in three fixed bins: below 3% of the radius, 3% to under 7%, 7% or more. Counts only. **No distance threshold is read from them**, and they explain no single miss.
4. **The references from the truth, in the report:** for each of the 103 cases, one refit in A and one in the smaller family from the family outline nearest to the true object, each with its local check.
   They run after the tables are committed. Their work is charged apart and enters no method's cost.
   - **A checked, recovered reference** shows that the family can reach such a point. If no tested start of the case reached it, the case is **a search miss**.
     **Reached** means: a settled candidate group of the method lies within 0.1 standard deviations of the reference, in the reference's H, activity 01's rule for one point.
     It is said for main at 20 starts and at its last pool, for cold at 20, and for the smaller family against its own reference at 20. A search miss can have a wrong return as well.
   - **A reference that fails leaves open whether an answer exists in the family.** Nothing is said about the family's limit.
5. **The 9-number family** (with c_2, the truth's own): one refit from the lowest stationary point above the limit, with c_2 = 0, and its local check. Activity 01's check C, from another start.
   **It is triggered by a pool and named by it:** the pool of 1, the pool of 20, and for a case that went on the pool of 200, wherever that pool has no data pass and has such a point. The point it starts from gets its local check too.
   It is close to the source's "global-fit test". **It has the largest family advantage that exists here: the truth lies in it.** It is shown as "A, then the wider family", never inside A's count.
   A success shows that the extra term helps on that path. It does not show A's best fit, or which next method costs less.

## Part D: the control

- **Cases:** E2's fixed group "Found" (20 MANY cases, start 0 passes), and the first 20 "Middle and unique" cases in seed order whose start 0 passes. Both are fixed by E2's labels. All 40 stay in every denominator.
- **Ends:** every end of their 200 that does not pass: 684 and 791. The same refit and candidate rule; one pool a case.
- **The reference** is the one group that activity 01 found from that case's passing ends (`pools.json.gz`, committed). Its file is pinned by its digest in the run. It is a comparison, not a proof that the answer is unique.
- **Headline, of 40 and by layout:** how many cases had an end that does not pass, how many a candidate from such an end, and how many **a differing candidate**: one whose area is 1.3 or more from the reference group.
- **In the report:** both sides of every differing candidate beside the truth. A new candidate can be the nearer one. Passing states without a candidate are shown apart, with their areas.

## Readings, fixed before the run

**All of it is descriptive.** The cases have been seen: E2 named them, and activity 01 counted their pools as empty.

| # | Reading | From |
|---|---|---|
| 1 | "In the stuck cases a passing state is reached in most cases." Counted as **any data pass** at 20 starts in more than half of the 87 MANY cases: 44 or more. Beside it, apart: the cases with a candidate and the recovered cases; the 16 MIDDLE cases; all 103 | The source; the count is mine, the split Codex's |
| 2 | Every returned candidate is scored as recovered or as a wrong return; "shape recovered only" and "at a differing area" are named parts of the wrong returns. **Each wrong return and each differing pair is named in the first lines of the results** | The coordinator; the tolerances are Codex's working ones |
| 3 | **The refit helps** if 52 or more of the 103 are recovered at 20 starts, a majority. **It helps in part** from 11 to 51. **Low yield** at 10 or fewer | Mine; "recovered" by the coordinator |
| 3b | **The wrong-return warning**, on its own beside line 3: the count of wrong returns at 20 starts, and "a return cannot be trusted without the truth" if they outnumber the recovered cases | Mine; kept apart on Codex's advice |
| 4 | **The four methods:** the paired counts of Part B at 1, 2, 5, 10 and 20 starts, for a valid pass, a checked candidate and recovery, with both costs. No line says what does the work | Codex's fix, the coordinator's decision |
| 5 | **The family:** the paired counts of A against the smaller family, and the bins within each family. No threshold and no cause | Codex's fix |
| 6 | **Control:** of 40, the cases with an end to try, with a candidate, with a differing candidate. The last is a frequency, with each case named | The source's purpose; the count is Codex's |
| 7 | **The source's directed search is to be discussed** if 10 or more of the 93 cases whose truth passes have **no candidate of A through the extension**. Beside it: the cases not recovered under the policy, split into wrong returns that stopped at 20, differing pairs that stopped at 20, and misses after the extension; and among the misses, the recovered points that the cold arm or the reference found. Successes of the 9-number family are shown apart. Neither this count nor a majority of points above the limit says which next search costs less | Codex's version, the coordinator's decision |

**What I expect, written before the run:**
- A candidate from start 0 in 60% to 80% of the MANY cases, recovered in nearly all of them. About one case in five goes on past 20, and few of those gain a candidate.
- Most cases without a candidate end at a stationary point above the limit near the right area, at a high permittivity; the 9-number family passes there.
- A few cases like development seed 43: no stored end reaches the object, and the cold arm does.
- The cold arm reaches nearly the same cases by 5 starts, at more work from scratch. Default again: none or nearly none. The smaller family: under a fifth of the cases.
- The control: no differing candidate.
- MIDDLE: like MANY, with a candidate from start 0 in about two thirds of the 16.
- **Changed after the dry run, before any labelled case:** default again passed in 5 of 12 MIDDLE development cases (item 9). So on MIDDLE I expect it to pass in a few of the 16 cases; on MANY still in none or nearly none.

## Limits on what it can show

- **E1, E2 and activity 01 are closed.** No label, answer or pass line changes.
- **A candidate found here says that E2's label "no pass in 200 starts" was a limit of that search.** It corrects nothing in E2, whose labels are defined by the default method's starts.
- **The family nearly holds the simulated bodies.** Part C shows how reach changes when one term is removed, inside this scene. **Nothing follows for a shape that no such family holds within a few percent**: the TG-002 shapes, several bodies, a body with a hole.
  A user who does not know the shape class would not know which family to take.
- **The comparison of methods names no cause.** The fixed family with its loop and the default method with its moving harmonics differ in the unknowns, the projection, the retries, the schedule, the stop, the step control and the work limits.
  Item 7 describes the default's ends on development seeds. Nothing under `solvers/` is tried or changed.
- **A candidate is not a proven minimum,** and "a candidate, no differing pair" speaks of the ends tried.
- **Budgets above 20 are read under a stopping policy,** not as full pools.
- **One scene family, one body, one noise level, one noise draw a case.** Coverage is U5. U3 and U5 to U8 are not started.

## Run budget

**The dry run moved the total from about 35 to about 40 core-hours: see "Measured in the dry run" at the end of this section.** The table below is the estimate that was accepted.

**Priced on the development timing above, by the counts of E2's committed tables.** The seconds are means over ends, with the edges and stalls in them. Part A's figures are Codex's.

| Part | Records | Seconds each | Factorisations each | Core-hours | Factorisations |
|---|---|---|---|---|---|
| A, step 1: starts 0 to 19, 103 cases | 2,060 | 3.3 MANY; 4.7 MIDDLE | 187; 362 | 2 | 0.4 million |
| A, step 2: starts 20 to 199 where 20 gave no candidate | 180 a case; about 15 MANY and 3 MIDDLE cases expected | 7.5 MANY, on development misses | | 6 | 1.2 million |
| B: cold, 20 starts | 2,060 | 17.6 | 656 | 10 | 1.4 million |
| B: default again, 20 starts | 2,060 | 8.9 | 202 | 5 | 0.4 million |
| C: smaller family, 20 starts | 2,060 | 5.1 | 447 | 3 | 0.9 million |
| C: the 9-number family | at most 309 | 1 to 30 | 140 to 950 | under 1 | under 0.2 million |
| D: control | 1,475 (MANY 684; MIDDLE 791) | 13.0; 22.4 | 541; 902 | 7 | 1.1 million |
| Local checks, distinct tasks of all pools | 500 to 2,000 | 2.5 to 4 | 290 | 0.5 to 2 | 0.15 to 0.6 million |
| The report: the references from the truth, both families | 206, with checks | 1 to 5 | 100 to 750 | under 1 | under 0.2 million |
| **All** | | | | **about 35** | **about 6 million** |

- **Part A with the cut: 8.0 core-hours and 1.62 million factorisations** (Codex). The first 20 starts as observed; the next 180 at each case's own mean, only where the first 20 missed. A miss cost 7.50 s a start on MANY, a success 2.62 s.
  All 200 ends of every case would have cost about 21 core-hours; the cut saves about 13.
- **Scenarios, not forecasts.** The labelled cases stayed stuck through 200 starts, and only four MANY and two MIDDLE development misses price the tail.

  | Scenario | Part A | All |
  |---|---|---|
  | Development cases drawn again within each layout (95 of 100 draws) | 4.7 to 11.8 | 32 to 39 |
  | 40 cases in 100 go on, at the cost of the development misses | 16.3 | about 43 |
  | Every case goes on, at the cost of the slowest development case of its layout | 87 | about 115 |

- **Long single runs exist in every arm:** one cold start took 350 s, one fit of default again 739 s, one refit in the smaller family 231 s. If each of 309 runs in the 9-number family took 30 s, that part would take 2.6 hours.
  The control's times rest on 7 and 12 cases, 116 and 41 ends.
- **Each arm, step 1 and step 2 are timed apart.** I quote an end time after step 1. **No stop on time.**
- **Still not timed:** cases that stay stuck through 200 starts. The comparison arms on MIDDLE were timed in the dry run.
- **About 2 hours at 20 workers** for 35 core-hours, with the settling between the two steps.
- Workers by plan 02's rule: 23 minus the other user's threads at the launch, at most 20; `nice -n 10`; one thread a worker; the memory guard.
- Disk: local records of about 60 MB, committed tables under 10 MB. Free disk was 19 GB at 20:35 UTC on 25 December. Under 4 GB I tell the coordinator at once and delete nothing.

### Measured in the dry run (25 December)

MANY rates come from the 24 development cases of item 1 (504 ends), a wider base than the dry run's 5. MIDDLE and the control come from the dry run. I recomputed the builder's figures from the committed tables.

| Part | Records, MANY; MIDDLE | Seconds each | Core-hours |
|---|---|---|---|
| A, step 1 | 1,740; 320 | 3.3; 2.9 | 1.8 |
| B: cold | 1,740; 320 | 17.6; 28.6 | 11.0 |
| B: default again | 1,740; 320 | 9.0; 12.4 | 5.4 |
| C: smaller family | 1,740; 320 | 5.1; 4.6 | 2.9 |
| D: control | 684; 791 | 16.3; 19.7 | 7.4 |
| **Sum without step 2** | | | **about 29** (the builder's range when whole cases are drawn again: 23 to 34), 4.3 million factorisations |
| Local checks | about 600; 2 to 3 a case for main in the dry run | 2.6 | 0.5, at most 3 |
| The 9-number family and the references | | 1 to 7 | under 1 each |
| A, step 2 | 180 a case that goes on | 9.6 (2.1 to 19.1 by case) | by the share that goes on, below |

- **Step 2 costs more a start than I priced:** 9.6 s in the mean of the five MANY development cases without a candidate, against 7.5 s. The dry run's seed 12 is the slowest of them, at 19.1 s.
- **The share that goes on is the main unknown.** In development it was 4 of 24 on MANY, 1 of 5 in the dry run's MANY cases and 2 of 12 on MIDDLE. E2's cases failed all 200 starts, so more may go on.

  | Cases that go on, of 100 | Step 2, core-hours | All, core-hours | Factorisations |
  |---|---|---|---|
  | 17, as in development | 8 | about 38 | 6 million |
  | 20 | 10 | about 40 | 6 million |
  | 50 | 25 | about 55 | 9 million |
  | 100 | 49 | about 80 | 13 million |
  | 100, at the slowest case's rate | 98 | about 130 | |

- **Wall time on 20 workers:** about 2.5 to 3 hours at 40 core-hours, about 5 at 80. Each part waits for its longest task.
- **One task can be long:** a cold start on MIDDLE (seed 78, start 9) took 1,278 s. Its outline shrank to 4 cm² at a permittivity of 8.6, where one factorisation took 1.6 s; it ended at an edge.
  The longest fit of default again on MIDDLE took about 400 s. **There is no stop on time**; the stop file ends a part cleanly and a relaunch goes on.
- **Files:** at most about 0.25 GB of local records. Free disk 19 GB at 22:20 UTC.
- **The first freeze** (the second is in "After Codex's code review"). Code at `d8fa98623`: `report.py` changed last (one line a state in two tables), all else is `3452323c8`. I read all of it against this plan and found no defect.
  68 tests pass, the six of the next section among them (`test_chain.py`, `test_1` to `test_6`).
  Pinned digest (`inputs.code_digest()`): `0c600766417e78e635b602b9b6e0f22c6e13a60c3ece75589687619ad2e297c9`; without the report: `1c53bb0d9e93f1fc262427a8625eadb07ed1960f81bc700f353f823581a75e1d`. The launch writes both into `run.json`.
- **The real run's inputs were checked read-only, with nothing solved or written:** 103 stuck and 40 control cases, E2's digests and end kinds, one complete reference group for each control case, 1,475 control ends, no stuck record without a state.

## Tests before the freeze

On made-up records and on development cases, in the new package's own tests:

1. a first member that fails its local check, the retry that follows, and the pool settled again;
2. a refit whose first attempt fails and whose second attempt passes the check at an edge: the case is "a passing state, no candidate", and it goes on past 20;
3. a cold start that is not allowed: it stays in the denominator and costs nothing;
4. a stopped case whose returned candidate is a wrong return: it stops at 20, is carried forward, and is named;
5. a differing pair at 20: unresolved, stopped, not in the list of cases that go on;
6. **a stop and a relaunch between step 1 and step 2:** the list of cases that go on, the pools and the totals of the report are the same as without the stop.

## Code, commands and outputs

- **Activity 01's package is reused and not changed:** `family`, `refit` (`refit_end`, `retry_end`, `refit`, `open_case`), `local.local_check`, `pools` (`settle`, `group`, the trust flags), `inputs.folder_digest`.
  Its tables, readings and tests stay as they are, since no file of it is touched. E2's package is imported and not changed. Nothing under `solvers/` changes.
- **New code:** its own folder `experiments/refit_stuck_cases/`, with tests, written by `builder-opus` in a fresh session on my brief. I read it whole.
  Parts: the lists of cases, ends and pools; the tasks of the four methods; settling and the list of cases that go on; the wider family; the tables; the report; a launcher like activity 01's.
- **Before any task, on every part and relaunch:** E2's case folders have the digests of its committed `local_records.sha256`; every case has its 200 label starts; the kinds of their ends are those of `fits.csv.gz`; the 103 cases and the 40 control cases are those that `labels.json` gives; activity 01's `pools.json.gz` has its pinned digest.
  The code is pinned in `run.json`; a folder that began with other code is refused. A case is opened read-only; nothing is written into E2's or activity 01's folders.
- **Order:** this revised plan to the coordinator; code and tests; a dry run of the whole chain on development cases; the freeze commit with the measured cost; Codex's look at the code; the coordinator's go; one launch; the report; `results.md`; its review.
- **Dry run:** the five MANY development cases without a pass in `results/active_sensing/2026-12-23_dry_run_series_budget_throwaway/` (40 starts each, E2's settings; step 2 then runs to 40), and the MIDDLE development cases of this plan.
- **Run folder:** `results/shape_uncertainty/<launch date>_refit_stuck_cases_in_the_fixed_family/`. Committed: one line an attempt of each method, the pools with their groups, outcomes, flags and returned candidates, the list of cases that go on, the control's comparison, the work and the times of each part, the summary. Step records stay local with checksums.
- **`numbers.py` is the only step that reads the truth.** It runs after the tables are committed, holds the reference refits, and writes every number of the report into `report.json`.
  It takes the permission for labelled seeds from `run.json` and refuses if any pinned code changed since the launch. **Every selection, score and count is pinned code**, with the tolerances, the bins, the lines of the readings and the tasks of the reference refits.
  `report.py` reads `report.json` alone and words, lays out and draws it. Only that file may change after the launch; it writes its own digest and commit into `report.md`.

```bash
# after the coordinator's go; detached, one launcher a folder, "already running, do not relaunch"; --test-seeds allows E2's labelled cases
setsid nohup nice -n 10 experiments/refit_stuck_cases/launch.sh <launch date> <workers> --test-seeds >/dev/null 2>&1 &
# parts, in order: first_refits, settle_first (writes the list of cases that go on), extension_refits, settle_extension,
#                  cold_refits, default_again, small_refits, settle_arms, control_refits, settle_control, wider, tables
# then commit the tables; after that the only step that reads the truth (pinned), and last the wording and the figures
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.refit_stuck_cases.numbers --out <run> --workers <workers>
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.refit_stuck_cases.report \
    --out <run> --figures docs/iterations/quantify_shape_uncertainty/02_refit_stuck_cases_in_the_fixed_family/figures
```

```bash
# the development checks of 25 December (seeds below 100 only); P = the EMNerf python, O = results/shape_uncertainty/2026-12-25_stuck_case_development_checks
M=experiments.refit_stuck_cases.development_checks; export PYTHONPATH=solvers:.
STUCK="0 4 8 9 14 24 28 29 32 35 36 42 43 45 50 53 55 58 59 68 78 82 92 96"
MIDDLE_STUCK="8 9 24 32 35 36 43 53 55 58 78 96"
for arm in end start small last_stage default; do nice -n 10 $P -m $M.refit_ends $arm $O/${arm}_stuck_looking.jsonl.gz 16 $STUCK; done
nice -n 10 $P -m $M.refit_ends end $O/end_with_a_pass.jsonl.gz 16 19 26 57 38 77 79 93
nice -n 10 $P -m $M.refit_ends truth $O/truth_stuck_looking.jsonl.gz 6 $STUCK
nice -n 10 $P -m $M.refit_ends wider $O/wider_stuck_looking.jsonl.gz 4 $O/end_stuck_looking.jsonl.gz
nice -n 10 $P -m $M.check_candidates $O/end_stuck_looking.jsonl.gz $O/local_stuck_looking.jsonl.gz 8
nice -n 10 $P -m $M.check_candidates $O/end_stuck_looking.jsonl.gz $O/local_first_stuck_looking.jsonl.gz 16 first
nice -n 10 $P -m $M.default_stationarity $O/default_stationarity_stuck_looking.jsonl.gz 16 $STUCK
$P -m $M.read_ends $O/end_stuck_looking.jsonl.gz; $P -m $M.read_arms $O stuck_looking
$P -m $M.read_stationarity $O/default_stationarity_stuck_looking.jsonl.gz $O/end_stuck_looking.jsonl.gz
# MIDDLE: E2's default fit of the same seeds, 21 starts, then the same refits, checks and the reference
nice -n 10 $P -m $M.fit_cases $O/middle middle 16 $STUCK
export CASES=$O/middle LAYOUT=middle
nice -n 10 $P -m $M.refit_ends end $O/end_middle_stuck_looking.jsonl.gz 16 $MIDDLE_STUCK
nice -n 10 $P -m $M.refit_ends end $O/end_middle_with_a_pass.jsonl.gz 16 0 4 14 28 29 42 45 50 59 68 82 92
nice -n 10 $P -m $M.refit_ends truth $O/truth_middle.jsonl.gz 12 $STUCK
nice -n 10 $P -m $M.check_candidates $O/end_middle_stuck_looking.jsonl.gz $O/local_first_middle_stuck_looking.jsonl.gz 12 first
nice -n 10 $P -m $M.default_stationarity $O/default_stationarity_middle_stuck_looking.jsonl.gz 16 $MIDDLE_STUCK
nice -n 10 $P -m $M.refit_ends default $O/default_middle_stuck_looking.jsonl.gz 16 $MIDDLE_STUCK    # after the dry run, item 9
```

## Made exact after the acceptance (25 December, on the builder's questions)

None of these changes a definition, a tolerance or a count.

1. **Wrong return** is every returned candidate that is not recovered, as "Definitions" says. Reading 2 named "shape recovered only" beside it as if it were a third class; it is a named part of the wrong returns.
2. **Recovery in Part B** is counted for the three family methods. The default method has no returned candidate; its passing ends are listed with their errors.
3. **"Reached"** in a search miss is activity 01's rule for one point, against the checked reference.
4. **The lowest point above the limit beside the truth:** main at the pools of 1, 20 and 200 with its local check; cold and the smaller family at 20, provisional.
5. **The one solve of start 0** is in the work from scratch of all four methods, not in the added work. A record without a state is counted apart.
6. **The report** may change after the launch in its own file only; everything that sets a number of a reading is pinned.

## After Codex's code review (25 December): three fixes, no new fit

[Codex's review](review_code_codex.md) of the first freeze said "fix before launch". The coordinator accepted both must-fixes and both reporting details ("Third look" in its [decision](decision_plan_coordinator.md), `590441232`). `builder-opus` made them at `e9f4fe163`. No definition, tolerance or count changed.

1. **Every number of the report is now pinned.** A new module, `numbers.py`, holds every selection, score and count, the guards and the reference refits. It alone imports `truth.py` and writes `report.json`.
   `report.py` reads `report.json` alone and keeps wording, layout and plots. It leaves out rows of no case and merges the lines of one state; it counts nothing.
   Tests: a change in any pinned file is refused before the truth is read; a change of wording leaves `report.json` byte for byte the same.
2. **Failed calls by E2's rule** (`rule.failed_calls`), for E2's stored fits and for default again: the failures inside a fit, its final misfit and its fine check.
   A fit whose counts are lost stands in a new count of its own. The attempt rows of default again show the final and the fine failure.
3. **The row of a retry** reads the last pool that asked for the retry. **The data checks of the simulated object** (10 factorisations a case) are their own line of the work table, in no method's cost.

**Shown on the dry run's stored records, with no fit and no solve** ([comparison](../../../../results/shape_uncertainty/2026-12-25_stuck_case_recount_comparison/comparison.md), tables at `7e250bbae`, numbers at `68cee7370`):
- The local records and references of both dry runs were copied to two new throwaway folders and every part ran again. **No part began a task**, by the state files. The list of cases that go on, the local checks, the references and every state beside the truth came out byte for byte the same.
- **Failed calls: 16 places changed, all from one fit** (MANY seed 4, start 17: one failure inside, a final and a fine one). Default again on MANY has 11 failed calls, not 9. MIDDLE has no change.
- **All else is the same number for number**, apart from the new keys and columns, the wall times and the provenance. No retry occurs in the dry run, so no retry row differs.
- I checked this with a comparison of my own, leaf by leaf over all ten tables and files of both runs: it finds the same 16 places and nothing else.
- **82 tests pass** (68 before), the six pre-freeze tests among them.

**The second freeze.** Pinned digest without the report (`run.json`, `code_but_the_report`): `5f447bc72c94b939336f05ce1672e8b1917ef98317273297c164e283c5c6de72`; of all code: `ebf2591c6ba47575ebce10081467b813702791eb76aad8db1faebb8dfe84efe6`.
The measured cost stands: the fixes change no task. The coordinator accepted 40 to 80 core-hours, with no stop on time.

**Still tested on planted records only:** a fit with lost counts, a retry, a differing pair, a wrong return and a search miss. No development record has one.

## My choices

| # | Choice | Why |
|---|---|---|
| 1 | Every stored end of a pool is refitted, invalid ones too, in E2's start order | A user has the ends in that order; 2 of 19 invalid development ends gave a candidate |
| 2 | The label starts, not the rule's own starts or its finite changes | All 200 are stored and budgets nest; the rule's starts are another draw of the same kind |
| 3 | Budgets 1, 2, 5, 10, 20, and 40, 100, 200 for the cases that go on; the main one 20 | 20 is E2's line and the source's budget; 1 is what a user has after the default fit |
| 4 | Each pool settled on its own, with its own local checks | Activity 01's rule: nothing is borrowed from a larger pool |
| 5 | Six outcomes of a case in a fixed order, and four flags | A passing edge, a point above the limit and a missing check say different things; none is a success |
| 6 | The lowest stationary point above the limit gets a local check before it is called a minimum, where the wider family starts from it or it is shown beside the truth | Codex's fix 1; one check each, not one for every such end |
| 7 | The cold arm | It shows which cases need no fit of the default method |
| 8 | Default again with E2's full settings, not the last stage alone | It is what "run it again from where it ended" means; item 7 shows that the last stage has nothing to gain |
| 9 | The smaller family, and the bins 3% and 7% | One more missing term on the same cases; the bins are where the development cases split, so they are counts and no test |
| 10 | The 9-number family only from a stationary point above the limit, named by its pool, and counted apart | The truth lies in it |
| 11 | The references from the truth | They tell a search miss, where they succeed; they stay in the report |
| 12 | Control: the 20 "Found" cases, and 20 MIDDLE cases chosen the same way | E2's fixed group, as the brief asks; 16 of the stuck cases are MIDDLE |
| 13 | A control candidate is compared with activity 01's committed group | That group came from the passing ends of the same case, by the same rule |
| 14 | The counts in readings 1, 3 and 3b | The source gives words, not counts |
| 15 | The 9-number family is triggered at the pools of 1, 20 and 200 | One start, the main budget, and the end of the extension |

## Left out

- The source's held-area and held-permittivity search, its second pass, the 7 missed ambiguous cases, the deflated method.
- Any repair of an invalid end; any new start that E2 did not draw.
- The rule's own starts and finite changes; the FEW layout, which has no stuck case.
- Starts 20 to 199 of a case that has a candidate at 20; the ten blocks of 20 starts.
- Weights, rows and widths of activity 01 for the new candidates: the trust flag and the half-width of log area are reported, no more.
- Any change to the default method. What item 7 and the arms show about it is a description.
- U3 and U5 to U8.
