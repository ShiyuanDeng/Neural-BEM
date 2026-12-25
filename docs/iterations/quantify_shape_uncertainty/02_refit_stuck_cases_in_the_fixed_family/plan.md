# Plan: refit E2's stuck cases in the fixed seven-number family (first part of U4)

**Written on 25 December 2026 by `investigator-fable`, on the coordinator's [brief](../brief_investigator_fable_stuck_cases.md) (`314fee629`).**
It plans the first part of U4 of the user's instructions (`../source_experiment_instructions.md`, line 150 on, local only), with another method than the source's.
**Not TG-002**: E2's simulated line array, by the user's source. **No fit, refit or derivative has been run on any of E2's 271 labelled cases.** Everything measured here is on development seeds (below 100).
The names are those of [activity 01's plan](../01_weigh_answers_and_measure_local_spread/plan.md): q, p, N, S, J, H, family A, candidate, pool, edge.

## In short

1. **The question.** In a stuck case none of 200 starts of the default fit passed the data check. Does a refit of those stored ends in family A reach a passing state, is it the right object, and what does it cost?
2. **On 24 MANY development cases that look stuck, the refit finds a passing candidate at the right object in 20, each time from start 0 alone**, in about 1 s and 110 factorisations. On 12 such MIDDLE cases: in 10, from start 0 in 9.
   Five of the six others end at the right object with S above the limit: the family is too small there. One is not found from any of its 21 ends.
3. **The family does the work, on the MANY cases.** The same loop from the start circles, without E2's fit, finds the candidate in 21 of the 24 within 5 starts. The default method run again from its own ends passes in none.
4. **The family advantage is real and was measured.** Without the three-lobed part the family solves 2 of the 24. Over both families: 22 of 27 where the true outline lies within 7% of the radius of the family, 0 of 21 beyond.
5. **The plan:** all 200 ends of the 103 cases in family A, read at budgets of 1 to 200 starts with 20 as the main one; three comparison arms at 20 starts; a control of 40 one-answer cases; the truth in the report only.
6. **Cost:** about 48 core-hours and 9 million factorisations, about 2.4 hours on 20 workers. Range 40 to 115 core-hours. Three cuts that take off about half are listed under "Run budget".

## Questions

1. **Reach.** For how many of the 103 stuck cases does a refit of the stored ends in family A give a candidate, and with how many starts?
2. **Right object.** Is the candidate the simulated object, by the area error and the image error of the material map?
3. **Cost.** What does the refit add to E2's work, for one start and for 20?
4. **What does the work:** the family, or the second run from E2's end?
5. **The family advantage.** How near is each true outline to the family, and how does success fall with that distance?
6. **Control.** In cases that E2 labelled as one answer, do the refits of the failing ends give a passing state of another area?

## Who chose what

| Choice | Who |
|---|---|
| U4, its purpose and its control of 20 one-answer cases; "a passing state is reached in most cases" | The user's source, instructions of 25 December 2026 |
| "go" to "Shall I have Fable plan the seven-number refit of E2's 103 stuck cases?" | The user, 25 December 2026, through the coordinator |
| Image or area error of the material map is the measure of recovery; area error is missing plus excess area over the true area | The user, 2 December 2026 |
| Plan first; family A and activity 01's candidate rule; the seven questions; success read against the number of starts; a pass at a wrong object is never a success; the truth in the report only; E1, E2 and activity 01 stay closed | The coordinator, brief of 25 December 2026 |
| Everything under "My choices" | `investigator-fable` |

## How this differs from the source's U4

| | The source, for the stuck cases | This activity |
|---|---|---|
| Starts from | the best failing state of the rule's 20 starts | every stored end of the 200 label starts, in E2's order |
| Move | four refits with the area or the permittivity held (0.75, 1.3; 0.8, 1.25), 5 steps each; then free, 5 steps; a second pass at 0.6 and 1.6 | one free refit to a stationary point |
| Unknowns | the default method's moving harmonics | the fixed family A: 7 outline numbers and log permittivity |
| Keeps | every passing end that does not cross itself and differs by 1.3 in area from the pool | a candidate by activity 01's rule: stationary, passes at both resolutions, local checks |
| Larger model | one Gauss-Newton step with two more harmonics, the drop of S recorded | one refit in the 9-number family from A's minimum, where that lies above the limit |
| Planned cost | 100 to 200 factorisations a case, twice that with the second pass | measured: about 110 for a candidate from one end; see "Run budget" |

- **Not in this activity:** the held-area and held-permittivity search, the 7 missed ambiguous cases, the deflated method.
- **What would make the source's search the next step:** see "Readings", line 7.

## What I checked in E2's tables (no refit)

From `fits.csv.gz`, `labels.json` and `summary.json` in `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/`. **The coordinator's counts hold.**

- **103 cases with 200 starts and no pass:** 87 MANY ("stuck everywhere") and 16 MIDDLE. Twelve seeds are stuck on both layouts.
- **20,600 ends:** 19,747 fail the check, 847 are invalid (674 permittivity out of range, 173 cross themselves), 6 have no check. All have a stored state.
- **How they ended:** 17,078 because no step lowered the misfit, 2,432 on a numerical failure, 1,060 at the iteration limit, 30 on the gradient.
- **The best failing misfit of a case over its limit:** 1.013 at the least, 1.507 in the median, 25.5 at the most. Its 90% point is 3.58 as the 92nd of 103, and 3.82 by interpolation.
  It is below 1.1 in 16 cases (14 MANY, 2 MIDDLE) and above 3 in 15.
- **Start 0:** fails the check in 89 cases and is invalid in 14. **The first 20 starts** hold 1,959 failing ends, 100 invalid and 1 without a check.
- **The truth passes** in 78 of the 87 and 15 of the 16. It fails in MANY 117, 179, 181, 194, 196, 229, 249, 377, 381 and MIDDLE 127 (S over N from 1.27 to 1.44). These ten have their own line in every table.
- **E2's work on these cases:** 6.63 million factorisations and 90 core-hours for the 20,600 fits; 322 factorisations and 15.8 s a fit in the mean.
- **For the control:** the 20 "Found" cases have 684 ends that do not pass. The first 20 "Middle and unique" cases whose start 0 passes have 791. All 40 have a complete label pool with one candidate group in activity 01's committed `pools.json.gz`.

## What the development seeds showed (25 December)

**Cases:** the rate check of 23 December (`results/active_sensing/2026-12-23_check_strict_missed_rate/`) fitted start 0 on MANY for seeds 0 to 99, and 20 more starts where start 0 failed.
**24 seeds look stuck** (no pass in 21 starts). Seven others have a passing start. All ends are stored. I refitted them with activity 01's `refit_end`, unchanged.
Scripts: `experiments/refit_stuck_cases/development_checks/`. Outputs: `results/shape_uncertainty/2026-12-25_stuck_case_development_checks/`, one line a refit, committed. Commands at the end.
The rate check's case records, and those of the MIDDLE fits of item 6 (`middle/`, checksums in `middle_records.sha256`), are local.
**These observations shaped the arms, the lines and the bins below. So every comparison of the run is descriptive.** The truth is read here on development seeds only.

**1. The refit from E2's ends** (24 cases, 504 ends, family A):

| Outcome of an end | Ends | Seconds each, mean (most) | Factorisations each, mean |
|---|---|---|---|
| Candidate | 386 | 1.1 (3.1) | 111 |
| Minimum that fails the check | 59 | 4.0 (55) | 324 |
| No allowed start | 35 | 0 | 0 |
| Edge | 18 | 33.7 (132) | 1,197 |
| No minimum | 6 | 68.5 (77) | 1,798 |
| **All** | **504** | **3.3 (132), median 1.1** | **187** |

- **20 of the 24 cases have a candidate, and each has one from start 0.** More starts add no case: 20 of 24 at 1, 2, 5, 10 and 21 starts.
- **All candidates of a case are one point:** within 1e-4 standard deviations, S equal to 1e-8. All 20 pass activity 01's local check and its trust probes. The 95% half-width of log area is 1.2% to 1.9%.
- **Beside the truth:** area 0.987 to 1.025 of the true one, permittivity 0.984 to 1.007. Area error 0.012 to 0.057 (median 0.034). Image error 0.11 to 0.24 (median 0.19).
- **The stored ends that became candidates** had S from 1.03 to 265 times the limit (median 1.8), and lay 0.7 to 17 mm from the nearest family outline (median 2.4 mm).
- **The four cases without a candidate:**
  - seeds 36, 58 and 78: 15, 21 and 21 of the 21 refits end at one stationary point a case, with S 132.0, 109.9 and 101.89, above the limit of 101.88. Its area is 0.998, 0.974 and 1.008 of the true one. The permittivity is 15 in all three.
  - seed 43: 16 of 21 ends have no allowed start, and none of the other five reaches the object (two stationary points at twice its area, three stalls).
- **Invalid ends:** 2 of 19 gave a candidate (the outline crossed itself). The 17 with a permittivity out of range have no allowed start.
- **Edges and stalls are 5% of the ends and 61% of the time.**

**2. The reference from the truth** (one refit a case from the family outline nearest to the true object):
- It ends at the same point as the refits from E2's ends in all 23 cases where those end near the object. So the three minima above the limit are the family's own best there. **Family A cannot pass in seeds 36, 58 and 78.**
- In seed 43 the reference is a candidate with S 54.3. **There the refit from E2's ends missed a candidate that exists.**
- The family's best lies from 6.6 below to 58 above the S of the true object (median 6.8 above; above in 16 of 24).

**3. What does the work** (the same 24 cases and 504 starts):

| Arm | Passing ends | Cases with one, by 1 / 2 / 5 / 21 starts | Seconds a start, mean | Factorisations, mean |
|---|---|---|---|---|
| Family A from E2's end (item 1) | 386 candidates | 20 / 20 / 20 / 20 | 3.3 | 187 |
| Family A from the start circle, without E2's fit | 182 candidates | 6 / 12 / 21 / 21 | 17.6 | 656 |
| The default method again from E2's end, E2's settings | 0 | 0 / 0 / 0 / 0 | 8.9 | 197 |
| The default method's last stage alone from E2's end, stop off | 0 | 0 / 0 / 0 / 0 | 1.2 | 27 |
| E2's default fit from the start circle (how the cases were chosen) | 0 | 0 / 0 / 0 / 0 | | |

- **The family's loop needs no fit of the default method.** From the circles it reaches the same points (S equal to 1e-8), also in seed 43 (5 of 21 circles). It fails in the same three cases as above.
- **E2's end makes it cheap and sure:** 77% of the ends lead to the candidate, against 36% of the circles. Of the circles, 247 run to an edge (49%).
- **A second run of the default method does nothing here.** Its last stage accepts no step from 467 of the 504 ends.

**4. The family advantage.** The true outlines are `family A plus c_2 e^{2it}`, with c_2 up to 0.15 of the radius. To first order c_2 only shifts a circle.
- **Family A holds these outlines closely:** the largest gap from the true outline to the nearest family outline is 0.4% to 6.6% of the radius (median 3.4%).
- **The family without its three-lobed part** (centre, radius, ellipse part; 5 numbers) lies 2.3% to 25% away (median 13%). **It gives a candidate in 2 of the 24 cases** (seeds 35 and 55, gaps 4.6% and 2.3%).
  Elsewhere 429 of its 504 refits end at a stationary point above the limit, 419 of them within 1.3 of the true area.
- **Success against the gap, both families together:** 10 of 12 below 3% of the radius, 12 of 15 from 3% to 7%, 0 of 21 at 7% or more.
- **The 9-number family of the truth, from A's minimum above the limit:** a candidate in seeds 36, 58 and 78 (S 64.9, 63.9, 74.1; area within 0.8% of the truth), in 1 s. Not in seed 43.

**5. The seven cases with a passing start** (147 ends, 116 of them not passing; a look at the control): every candidate of a case is one point, at the right object (area error 0.013 to 0.055).
The 54 failing ends that became candidates all join it. **No candidate of another area.** These ends cost more: 13.0 s and 541 factorisations in the mean, with 24 edges and stalls among the 116.

**6. MIDDLE.** The rate check has MANY cases only. I fitted the MIDDLE layout of the same 24 seeds with E2's own task and settings, 21 starts each (504 fits, 11.7 s in the mean). **12 look stuck, 12 have a passing start.**
- **The 12 that look stuck** (252 ends: 150 candidates, 41 minima above the limit, 36 without an allowed start, 22 edges, 3 stalls): **a candidate in 10, from start 0 in 9.** In seed 35 start 0 is invalid and the first candidate comes at start 2.
  One point a case. Area error 0.015 to 0.063, image error 0.12 to 0.25. All 10 are the reference's point.
- **Seeds 58 and 96:** 20 of the 21 refits of each end at the family's own best, S 58.8 and 56.1 against a limit of 55.76, at 0.979 and 1.011 of the true area. In seed 58 the true object fails the check too (S 56.2).
- **Cost:** 4.7 s and 362 factorisations an end in the mean (median 1.3 s); an edge 19 s, at most 46 s.
- **The 12 with a passing start:** all 229 candidates of a case are one point, at the right object; none of another area. Their 41 ends that do not pass cost 22.4 s and 902 factorisations in the mean.
- **The layouts differ case by case:** seed 43, not found on MANY, is found on MIDDLE from start 0; seeds 36 and 78, above the limit on MANY, pass on MIDDLE; seed 96 is the reverse.
- The cold arm, the default again and the two other families were tried on MANY only.

**7. What the development cases are not.** They look stuck after 21 starts; E2's cases stayed stuck through 200. So E2's cases are a harder selection, and fewer may be solved.

## Definitions

Activity 01's, unchanged, with its code: family A (`z(t) = c0 + r e^{it} + c_-1 e^{-it} + c_-2 e^{-2it}`, r positive, and log permittivity; p = 8), S, the limits c95(40) = 55.76 and c95(80) = 101.88, E2's two resolutions.

- **The refit of one end** is activity 01's `refit_end`: from the family outline nearest to the stored one, else from the stored outline cut to the family; the damped Gauss-Newton loop; S at twice the resolution at the end.
  A refit that does not end in a candidate from its first allowed start is run from the other one. Both are kept and charged.
- **The outcome of one refit** is one of activity 01's five: candidate, minimum that fails the check, edge, no minimum, no allowed start.
- **A candidate** needs what activity 01 asked: a predicted further drop of S of at most 1e-6 and a weakest singular value above 1e-4, at both resolutions; the data check at both; no descent in the 16 small steps.
  The last conditions are checked at the first member of each group of a pool, and a pool is settled in rounds, as in activity 01.
- **A pool** is the set of refits that one reading uses: here the first k label starts of a case, k = 1, 2, 5, 10, 20, 40, 100, 200. **Each pool is settled and read on its own.**
  Start 0 is the default start; start i is E2's i-th drawn circle. The rule's own starts and its finite changes are not used: they are another draw of the same kind, and budgets of the label starts nest.
- **Invalid ends and ends without a check** are refitted like any other and use their place in the budget. Where neither family start is allowed the outcome is "no allowed start". Nothing is repaired.
- **The outcome of a case at a budget**, without the truth, the first that applies:

  | Outcome | When |
  |---|---|
  | **Differing candidates** | two candidate groups whose areas are 1.3 apart |
  | **One answer found** | one candidate group or more, none 1.3 apart |
  | **A passing end, no candidate** | no candidate; some refit ends at an allowed state that passes the check at both resolutions (an edge, a stall, or an end that the local check rejected) |
  | **A minimum above the limit** | none of these; some refit is a minimum that fails the check |
  | **Nothing** | none of these |

  "One answer found" speaks of the ends tried, as in activity 01. It is no claim that the answer is unique.
- **An end at an edge is no candidate and earns no success.** If its state passes the check it makes the third outcome, and is shown beside the truth in the report, as FEW 124 was. If not, it counts as nothing.
- **Beside the truth, in the report only**, for the first member of each candidate group, each passing end without a candidate, and the lowest minimum above the limit:
  - **area error:** missing plus excess area over the true area, from the two outlines as polygons of 2,048 points;
  - **image error:** the norm of the map minus the true map over the norm of the true map minus the background, the map being the permittivity over the background's, exact from the same polygons;
  - the ratios of area and of permittivity to the truth.
- **The right object:** an area error below 0.23. A state that differs from the truth by E2's rule, 1.3 in area either way, always has 0.23 or more (1 - 1/1.3). **A candidate with 0.23 or more is "a pass at a wrong object": its own outcome, never a success.**
  Beside it: the image errors as they are, and each candidate whose permittivity is 1.3 or more from the true one, by name.
- **Solved** (report only): "one answer found", and its best candidate is the right object. With differing candidates the case is not solved; each side is shown beside the truth.

## Part A: the refits of the stored ends

- **Cases:** the 103 with E2's outcome "stuck" in `labels.json`. **Ends:** all 200 of each, 20,600.
- **Read at every budget:** the five outcomes of a case; the first start that gives a candidate; the count of groups; the outcomes of the single ends.
  By layout, with the ten cases whose truth fails the check apart. **The main budget is 20 starts**, E2's line and the source's. One start stands beside it in the first lines.
- **Ten blocks:** starts 0 to 19, 20 to 39, and so on to 180 to 199, each read as a pool of its own. They show how far the count at 20 starts depends on the draw. Start 0 is in the first block only.
- **Cost at each budget:** the factorisations and seconds of that pool's refits, retries and checks, beside E2's own work for the same starts and for its 200.
- **What all 200 add to the first 20:** the curve up to 200 and "no candidate from any of 200 ends"; the ten blocks; the count of groups over every end; the rates of edges and stalls.

## Part B: what does the work

Three arms on the same 103 cases, each on the first 20 label starts, read at 1, 2, 5, 10 and 20.

| Arm | What runs | Passing means |
|---|---|---|
| **Cold** | family A's loop from the start circle of that start, read from E2's record; no stored end is used | a candidate, by the same rule and pools |
| **Default again** | the default method from the stored end, by E2's own task and settings (`many_starts.fit_start` with `begin`, as E2 refitted its finite changes) | E2's data check |
| **Smaller family** (Part C) | `refit_end` in the family of centre, radius and ellipse part | a candidate in that family |

- The square is then complete: the default method from the circle is E2 itself, with no pass in these cases by their selection.
- **The cold arm needs no fit of E2.** Its cost is its own; the main arm's cost stands on top of E2's fit of that start.
- The last stage alone with the stop off is left out: on the development cases it moved in 37 of 504 ends and passed in none.

## Part C: the family advantage

1. **The distance, in the report:** for each case the largest gap from the true outline to the nearest outline of family A and of the smaller family, over the true radius; and c_2 over the radius.
2. **The smaller family** at 20 starts (Part B's third arm): the same cases with one more term of the truth missing.
3. **Success against the gap**, both families together, in three fixed bins: below 3% of the radius, 3% to 7%, 7% or more. And the largest gap of a solved case beside the smallest of an unsolved one.
4. **The reference from the truth, in the report:** for each of the 103 cases, one refit in A and one in the smaller family from the family outline nearest to the true object. It says whether a candidate of A exists near the object.
   A case without a candidate then has a reason: **the family** (the reference is no candidate either) or **the search** (the reference is one, and no end reached it).
5. **The 9-number family** (with c_2, the truth's own): for each case whose pool of 1 or of 20 starts has no passing end and a minimum above the limit, one refit from the lowest such minimum with c_2 = 0, and its local check. Activity 01's check C, from another start.
   It is close to the source's "global-fit test". **It has the largest family advantage that exists here: the truth lies in it.** It is shown as "A, then the wider family", never inside A's count.

## Part D: the control

- **Cases:** E2's fixed group "Found" (20 MANY cases, start 0 passes), and the first 20 "Middle and unique" cases in seed order whose start 0 passes. Both are fixed by E2's labels.
- **Ends:** every end of their 200 that does not pass: 684 and 791. The same refit and candidate rule; one pool a case.
- **Read:** each candidate group against the one group that activity 01 found from that case's passing ends (`pools.json.gz`, committed): the ratio of areas, and the distance in that group's standard deviations.
  **A differing candidate** is one whose area is 1.3 or more from it. Passing ends without a candidate are shown apart, with their areas.
- **In the report:** each control candidate beside the truth.

## Readings, fixed before the run

**All of it is descriptive.** The cases have been seen: E2 named them, and activity 01 counted their pools as empty.

| # | Reading | From |
|---|---|---|
| 1 | "In the stuck cases a passing state is reached in most cases." Counted as "one answer found" at 20 starts in more than half of the 87 MANY cases: 44 or more. The 16 MIDDLE cases and all 103 beside it | The source; the count is mine |
| 2 | Every "one answer found" is then called solved or a pass at a wrong object, by the area error. **Each pass at a wrong object is named in the first lines of the results** | The coordinator; the line of 0.23 is mine |
| 3 | **The refit helps** if 52 or more of the 103 are solved at 20 starts. **It helps in part** from 11 to 51. **It does not help** at 10 or fewer, or if the passes at a wrong object outnumber the solved cases | Mine |
| 4 | **What does the work**, at 20 starts. Cold: "the family alone is enough" if it gives one answer in at least 0.8 times as many cases as the main arm; "E2's end is needed" below 0.5 times; "both matter" between. Default again: "a second run alone does nothing" below 0.1 times | Mine |
| 5 | **The family advantage:** "success depends on the family holding the outline" if the smaller family gives one answer in fewer than half as many cases as family A at 20 starts. The three bins are reported as counts | Mine |
| 6 | Control: "few false second answers" (the source). Counted as control cases with a differing candidate: 0 to 2 of 40 is few; each one is named | The source; the count is mine |
| 7 | **The source's search is the next step** if, after all 200 starts, 10 or more of the 93 cases whose truth passes are not solved. If most of those are minima above the limit at the right object, the wider family is the cheaper step, and the results say so | Mine |

**What I expect, written before the run:**
- One answer from start 0 in 60% to 80% of the MANY cases, at the right object in all of them. More starts add few cases.
- Most cases without an answer end at a minimum above the limit at the right object, at a high permittivity; the 9-number family passes there.
- A few cases like development seed 43: no end reaches the object, and the cold arm finds it.
- The cold arm solves about as many cases by 5 starts, at five times the cost a start. Default again: none or nearly none. The smaller family: under a fifth of the cases.
- The control: no differing candidate.
- MIDDLE: like MANY, with one answer from start 0 in about two thirds of the 16.

## Limits on what it can show

- **E1, E2 and activity 01 are closed.** No label, answer or pass line changes.
- **A candidate found here says that E2's label "no pass in 200 starts" was a limit of that search.** It corrects nothing in E2, whose labels are defined by the default method's starts.
- **The family nearly holds the simulated bodies.** Part C measures how success falls with the gap, inside this scene and up to gaps of about 25% of the radius. **Nothing follows for a shape that no such family holds within a few percent**: the TG-002 shapes, several bodies, a body with a hole.
  A user who does not know the shape class would not know which family to take.
- **"The family does the work" names the fixed family with its loop**, against the default method with its moving harmonics, its stop rule and its step control. This activity does not say which of those differences matters. Nothing under `solvers/` is tried or changed.
- **A candidate is not a proven minimum,** and "one answer found" speaks of the ends tried.
- **One scene family, one body, one noise level, one noise draw a case.** Coverage is U5. U3 and U5 to U8 are not started.

## Run budget

**Priced on the development timing above, by the counts of E2's committed tables.** The seconds are means over ends, with the edges and stalls in them.

| Part | Records | Seconds each | Factorisations each | Core-hours | Factorisations |
|---|---|---|---|---|---|
| A: the stored ends, 103 cases | 20,600 (MANY 17,400; MIDDLE 3,200) | 3.3; 4.7 | 187; 362 | 20 | 4.4 million |
| B: cold, 20 starts | 2,060 | 17.6 | 656 | 10 | 1.4 million |
| B: default again, 20 starts | 2,060 | 8.9 | 197 | 5 | 0.4 million |
| C: smaller family, 20 starts | 2,060 | 5.1 | 447 | 3 | 0.9 million |
| C: the 9-number family | at most 206 | 1 to 30 | 140 to 950 | under 1 | under 0.2 million |
| D: control | 1,475 (MANY 684; MIDDLE 791) | 13.0; 22.4 | 541; 902 | 7 | 1.1 million |
| Local checks, every pool of every arm | 2,000 to 6,000 | 2.5 | 290 | 1.5 to 4 | 0.6 to 1.7 million |
| The report: the reference from the truth, both families, 103 cases | 206 | 1 to 5 | 100 to 450 | under 1 | under 0.1 million |
| **All** | | | | **about 48** | **about 9 million** |

- **The range, and its basis.** A case's own mean of an end runs from 0.9 to 14.6 s on the 24 MANY cases and from 1.0 to 19.2 s on the 12 MIDDLE cases. Cases drawn again from these give 16 to 25 core-hours for Part A (95 of 100 draws).
  If every case were like the slowest of its layout, Part A would take 87. The control's times rest on 7 and 12 cases, 116 and 41 ends.
  **All of it: 40 to 60 core-hours if every part moves with Part A's range, and about 115 if Part A were all like the slowest case. I time the first 2,000 ends of Part A before I quote an end time. No stop on time.**
- **What activity 01's projection lacked is in this one:** the timing sample is failing ends of both layouts, with their edges and stalls.
  An edge took 34 s in the mean and 132 s at most on MANY (19 s and 46 s on MIDDLE); a stall 69 s and 77 s. Among the control-like ends an edge took up to 170 s and a stall up to 145 s.
  **Still not timed:** the three arms of Parts B and C on MIDDLE, and cases that stay stuck through 200 starts.
- **About 2.4 hours at 20 workers** for 48 core-hours.
- **Three cuts, each the coordinator's to take:**
  1. Part A in two steps: starts 0 to 19 of every case, then starts 20 to 199 only where the pool of 20 has no answer. Saves about 15 core-hours if four cases in five are answered. Loses the ten blocks and the count of groups over 200 ends in the answered cases.
  2. The cold arm on 10 starts: saves 5 core-hours. Loses the like-for-like count at 20.
  3. Default again on 5 starts: saves 4 core-hours. The same loss.
- Workers by plan 02's rule: 23 minus the other user's threads at the launch, at most 20; `nice -n 10`; one thread a worker; the memory guard.
- Disk: local records of about 150 MB, committed tables under 10 MB. Free disk was 19 GB at 19:34 UTC on 25 December. Under 4 GB I tell the coordinator at once and delete nothing.

## Code, commands and outputs

- **Activity 01's package is reused and not changed:** `family`, `refit` (`refit_end`, `retry_end`, `refit`, `open_case`), `local.local_check`, `pools` (`settle`, `read_pool`, the groups and the trust flags), `inputs.folder_digest`.
  Its tables, readings and tests stay as they are, since no file of it is touched. E2's package is imported and not changed. Nothing under `solvers/` changes.
- **New code:** its own folder `experiments/refit_stuck_cases/`, with tests, written by `builder-opus` in a fresh session on my brief once this plan is accepted. I read it whole.
  Parts: the lists of cases, ends and pools; the tasks of the four arms; settling; the wider family; the tables; the report; a launcher like activity 01's.
- **Before any task, on every part and relaunch:** E2's case folders have the digests of its committed `local_records.sha256`; every case has its 200 label starts; the kinds of their ends are those of `fits.csv.gz`; the 103 cases and the 40 control cases are those that `labels.json` gives.
  The code is pinned in `run.json`; a folder that began with other code is refused. A case is opened read-only; nothing is written into E2's or activity 01's folders.
- **Order:** this plan; Codex's review and the coordinator's decision; code and tests; a dry run of the whole chain on development cases; the freeze commit with the measured cost; Codex's look at the code; the coordinator's go; one launch; the report; `results.md`; its review.
- **Dry run:** the five MANY development cases without a pass in `results/active_sensing/2026-12-23_dry_run_series_budget_throwaway/` (40 starts each, E2's settings), and the MIDDLE development cases of this plan.
- **Run folder:** `results/shape_uncertainty/<launch date>_refit_stuck_cases_in_the_fixed_family/`. Committed: one line a refit of each arm, the pools with their groups and outcomes, the control's comparison, the work, the summary. Step records stay local with checksums.
- **The report is the only step that reads the truth.** It runs after the tables are committed, and it holds the reference refits.

```bash
# after the coordinator's go; detached, one launcher a folder, "already running, do not relaunch"; --test-seeds allows E2's labelled cases
setsid nohup nice -n 10 experiments/refit_stuck_cases/launch.sh <launch date> <workers> --test-seeds >/dev/null 2>&1 &
# parts, in order: end_refits, cold_refits, default_again, small_refits, settle, wider, tables
# last, the only step that reads the truth
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.refit_stuck_cases.report \
    --out <run> --figures docs/iterations/quantify_shape_uncertainty/02_refit_stuck_cases_in_the_fixed_family/figures
```

```bash
# the development checks of 25 December (seeds below 100 only); P = the EMNerf python, O = results/shape_uncertainty/2026-12-25_stuck_case_development_checks
M=experiments.refit_stuck_cases.development_checks; export PYTHONPATH=solvers:.
STUCK="0 4 8 9 14 24 28 29 32 35 36 42 43 45 50 53 55 58 59 68 78 82 92 96"
for arm in end start small last_stage default; do nice -n 10 $P -m $M.refit_ends $arm $O/${arm}_stuck_looking.jsonl.gz 16 $STUCK; done
nice -n 10 $P -m $M.refit_ends end $O/end_with_a_pass.jsonl.gz 16 19 26 57 38 77 79 93
nice -n 10 $P -m $M.refit_ends truth $O/truth_stuck_looking.jsonl.gz 6 $STUCK
nice -n 10 $P -m $M.refit_ends wider $O/wider_stuck_looking.jsonl.gz 4 $O/end_stuck_looking.jsonl.gz
nice -n 10 $P -m $M.check_candidates $O/end_stuck_looking.jsonl.gz $O/local_stuck_looking.jsonl.gz 8
$P -m $M.read_ends $O/end_stuck_looking.jsonl.gz; $P -m $M.read_arms $O stuck_looking
# MIDDLE: E2's default fit of the same seeds, 21 starts, then the same refits and the reference
nice -n 10 $P -m $M.fit_cases $O/middle middle 16 $STUCK
export CASES=$O/middle LAYOUT=middle
nice -n 10 $P -m $M.refit_ends end $O/end_middle_stuck_looking.jsonl.gz 16 8 9 24 32 35 36 43 53 55 58 78 96
nice -n 10 $P -m $M.refit_ends end $O/end_middle_with_a_pass.jsonl.gz 16 0 4 14 28 29 42 45 50 59 68 82 92
nice -n 10 $P -m $M.refit_ends truth $O/truth_middle.jsonl.gz 12 $STUCK
```

## My choices

| # | Choice | Why |
|---|---|---|
| 1 | Every stored end is refitted, invalid ones too, in E2's start order | A user has the ends in that order; 2 of 19 invalid development ends gave a candidate |
| 2 | The label starts, not the rule's own starts or its finite changes | All 200 are stored and budgets nest; the rule's starts are another draw of the same kind |
| 3 | Budgets 1, 2, 5, 10, 20, 40, 100, 200; the main one 20 | 20 is E2's line and the source's budget; 1 is what a user has after the default fit |
| 4 | All 200 ends | About 20 core-hours; what they add is under Part A. Cut 1 is the cheaper way |
| 5 | Each pool settled on its own, with its own local checks | Activity 01's rule: nothing is borrowed from a larger pool |
| 6 | Five outcomes of a case, in a fixed order | A passing edge and a minimum above the limit say different things, and neither is a success |
| 7 | The right object: area error below 0.23 | The user's measure; E2's 1.3 in area, either way, always gives 0.23 or more; development candidates have 0.063 or less |
| 8 | The cold arm | It separates the family from the use of E2's end |
| 9 | Default again with E2's full settings, not the last stage alone | It is what "run it again from where it ended" means; the last stage alone did nothing on development ends |
| 10 | The smaller family as the measure of the family advantage, and the bins 3% and 7% | One more missing term on the same cases; the bins are where the development cases split |
| 11 | The 9-number family only from a minimum above the limit, and counted apart | It tells "the family is too small" from "the search missed"; the truth lies in it |
| 12 | The reference from the truth | It is the only way to tell a family limit from a search miss; it stays in the report |
| 13 | Control: the 20 "Found" cases, and 20 MIDDLE cases chosen the same way | E2's fixed group, as the brief asks; 16 of the stuck cases are MIDDLE |
| 14 | A control candidate is compared with activity 01's committed group | That group came from the passing ends of the same case, by the same rule |
| 15 | The lines of readings 1 and 3 to 7 | The source gives words, not counts |

## Left out

- The source's held-area and held-permittivity search, its second pass, the 7 missed ambiguous cases, the deflated method.
- Any repair of an invalid end; any new start that E2 did not draw.
- The rule's own starts and finite changes; the FEW layout, which has no stuck case.
- Weights, rows and widths of activity 01 for the new candidates: the trust flag and the half-width of log area are reported, no more.
- Any change to the default method. What the arms show about it is a description.
- U3 and U5 to U8.
