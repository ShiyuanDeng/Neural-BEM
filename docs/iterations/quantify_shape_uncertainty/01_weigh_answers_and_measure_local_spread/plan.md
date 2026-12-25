# Plan: weigh the answers of E2's cases and measure the local spread (U1 and U2)

**Written on 25 December 2026 by `investigator-fable`, on the coordinator's [brief](../brief_investigator_fable.md) (`e8cae2d8b`).**
**Revised the same day after the coordinator's [decision](decision_plan_coordinator.md) (`ce942c4d1`): option A accepted, five changes made here.**
It plans U1 and U2 of the user's instructions (`../source_experiment_instructions.md`, local only) with their names: q, p, N, F(q), sigma, S(q), J, H, C, c95(k), answer.
**Not TG-002**: E2's simulated line array, by the user's source. **No fit, refit or derivative has been run on any of E2's 271 labelled cases.** Seeds below 100 are development seeds; everything measured so far is on them.

**A finding that reaches beyond this activity: the end of the default fit depends on its path.** The fit moves 7 harmonics that it draws anew on each outline, and stores the outline with 34 numbers.
With the discrepancy stop off, the ends of one case still differ by 10 or more in S. So S of a default fit's end cannot be compared between starts as it stands.

## Questions

1. **U1.** Are the states that pass E2's data check comparably likely? Do E2's labels and its rule change when "passes" becomes a weight?
2. **U2.** How wide is the spread near one answer (band, area, permittivity, their trade-off), next to the 1.3 in area that makes two states differ in E2?
3. **Before both:** how many separate answers does a case have at all, once its passing ends are refitted to minima?

## Who chose what

| Choice | Who |
|---|---|
| U1 and U2, their steps, the names, the five rules, the weight formula, the limits 0.05 and 0.01, c95(1) and c95(p), log(1.3) | The user, instructions of 25 December 2026 |
| "yes" to "Shall I have Fable plan U1 and U2, including the extra refits?" | The user, 25 December 2026, through the coordinator |
| One activity for both; plan first; refits and derivatives are new work and are counted; E2 stays closed; at least two priors; the truth is read by the report only | The coordinator, brief of 25 December 2026 |
| Option A; my reading of rule 1; every passing end refitted; the 1e-6 stop; "same answer" at 0.1; w2; the trust probes; the growth factor once | The coordinator, decision of 25 December 2026 |
| The row "unresolved in this family"; one table for every ambiguous case; check D with c_-3; the flat prior as the main one; prior 3 as drawn; the ratio of singular values of the normal moves | The coordinator, the same decision |
| Everything else under "My choices" | `investigator-fable` |

## What I checked in E2's stored fits (no refit)

The coordinator's four points, checked in `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/` and in the code:

1. **Most stored states are not at a minimum: confirmed.** 17,230 fits pass; 15,736 stopped on the discrepancy rule. In the 271 labelled cases: 16,975 pass, in 168 cases (103 are stuck and have none); 15,496 stopped on the rule.
   The rule's own pool: 4,907 of 14,890 fits pass (3,336 starts, 1,571 finite changes); 4,460 stopped on the rule.
2. **No derivatives are stored: confirmed.** A record holds the end state, its misfit and its work.
3. **p is 8 in one step, but a fit does not stay in one 8-number family.** The last stage moves 7 normal-move harmonics (`update_modes=3`: a0, a1 to a3, b1 to b3) and log permittivity. The warm-up moves 3 and log permittivity.
   The outline is stored with 17 complex numbers (band 2M+2 = 8), and every accepted step draws the 7 harmonics anew on the new outline. So the end of a fit depends on its path.
4. **The `checks/` scripts are not here.** I wrote what I needed.

**My first look at the stored misfits, named here and used for nothing:** the coordinator's count holds (of the 38 ambiguous cases, the nearest state 1.3 apart in area from the best lies more than 9.21 above it in 14, within in 21, none in 3).
Against the lowest stored passing S of its case, a passing state lies above 3.84 in 63% (FEW), 55% (MIDDLE) and 39% (MANY) of states, and above c95(8) = 15.51 in 2%, 8% and 15%.
Eleven ambiguous cases rest on one start of 200: MIDDLE 107, 108, 136, 148, 163, 168, 178; FEW 114, 116, 118; MANY 350.
The 38 ambiguous cases (20 FEW, 15 MIDDLE, 3 MANY) hold 5,119 passing ends: 3,100, 1,693 and 326.

## What the development seeds showed (25 December, six cases, 208 passing ends)

Seeds 0, 1 and 2 of the throwaway run `2026-12-23_dry_run_series_budget_throwaway` (40 starts a case): FEW 0 and 1 (both ambiguous by E2's rule on their 40 starts), MIDDLE 0 and 1, MANY 1 and 2.
Scripts: `experiments/quantify_shape_uncertainty/development_checks/`. Outputs: `results/shape_uncertainty/2026-12-25_development_checks/`. Commands at the end.

**1. The solver's J is exact** (one state, MIDDLE seed 0). Against central differences of F along the slider's own step, the worst column differs by 3.6e-4, 3.6e-6 and 7.5e-9 at steps of 1e-4, 1e-5 and 1e-6 m.
At twice the resolution J differs by 4e-14. One J takes 0.1 s.

**2. The default refit does not lead to one minimum.** I refitted every passing end with the default method's last stage, discrepancy stop off (`gaps.py`'s setting, permittivity free): 1.35 s a state.
- Every refit ends where its own 7 harmonics can do no more: the predicted further drop of S is 1e-10.
- **But the ends of one case are different states with different S:** MANY seed 1, 84.18 to 95.34 at areas within 1.6%; MIDDLE seed 0, 36.84 to 49.84; FEW seed 0, 12.43 to 31.40.
- **They are not minima of one model.** With one more harmonic the predicted drop is 0.6 to 21. The outlines of the lowest and the highest S of a case lie 2.6 to 10.7 mm apart, at a radius of 25 to 30 mm.
- So S after such a refit still carries 10 units or more of path. A weight exp(-S/2) would mostly measure the path. A side reached by one start would be judged by one path, and so understated.
- **On FEW seed 1 these ends stay 2.57 apart in area at S 9.61 to 12.53.** Outlines outside any small family fit about as well there with another area. See check D.

**3. In one fixed family of outlines the ends fall onto one minimum.** The family: `z(t) = c0 + r e^{it} + c_-1 e^{-it} + c_-2 e^{-2it}`, r real. Seven numbers: centre (2), radius, ellipse part (2), three-lobed part (2).
On a circle they are exactly the fit's 7 normal-move harmonics. With log permittivity, p = 8. I minimised S in it with a plain damped Gauss-Newton loop and the solver's exact derivative.
- **All 208 ends reach one minimum a case**: S agrees to 1e-8, and the ends lie within 1e-4 standard deviations of each other. In the mean of a case: 3 to 5 steps, 41 to 63 solves, 0.5 to 0.8 s.
- **The family's J agrees with central differences of F** (three states): the outline columns to 1e-8 at a step of 1e-6 m, falling with the square of the step. The permittivity column agrees to 2e-6: my first test code used a one-sided step there. The run uses a central one.
- **Both FEW cases, ambiguous by E2's rule with stopped ends 1.96 and 2.38 apart in area, have one answer.** The stopped ends sit at different places of one wide valley, or outside the family.
- **The 9-number family that the objects were drawn from** (with c_2) gives one minimum too on MIDDLE and MANY, 0.7 to 2.6 lower in S. Its weakest direction is far weaker: smallest scaled eigenvalue of H 3e-4 to 1e-3, against 0.05 to 0.23.
  **On FEW none of its 75 refits reaches a minimum.** In seed 0 all 37 run to one outline with a cusp, 1.4 lower in S, at the edge of crossing itself; one direction there is blind (a slide along the outline). Seed 1: 35 end with a smallest eigenvalue of 1e-9, 3 cannot start.

**4. Spread and linearity at those six minima** (7-number family; the truth read on development seeds only):

| Case | N | S at the minimum | 95% half-width of log area | 95% range of the area | Passing areas from width alone | Correlation, area and permittivity | Growth | Rise at 2 sd over the predicted, 16 probes |
|---|---|---|---|---|---|---|---|---|
| FEW 0 | 20 | 11.56 | 0.100 | 1.22 apart | **1.57 apart** | -0.97 | 4.2 | 0.88 to 1.29 |
| FEW 1 | 20 | 10.07 | 0.168 | **1.40 apart** | **2.21 apart** | -0.98 | 5.4 | 0.94 to **27.9** |
| MIDDLE 0 | 40 | 30.43 | 0.029 | 1.06 | 1.16 | -0.89 | 2.2 | 0.95 to 1.04 |
| MIDDLE 1 | 40 | 28.46 | 0.032 | 1.07 | 1.19 | -0.81 | 1.7 | 0.94 to 1.59 |
| MANY 1 | 80 | 84.67 | 0.019 | 1.04 | 1.08 | -0.75 | 1.5 | 0.96 to 1.04 |
| MANY 2 | 80 | 67.51 | 0.015 | 1.03 | 1.09 | -0.62 | 1.3 | 0.96 to 1.03 |

- **"Passing areas from width alone"** is the coordinator's number: the areas that one valley holds below c95(N), by the linear formula. **On FEW one valley alone gives E2's label "ambiguous".**
  On FEW seed 1 the formula is not to be trusted: at the 95% end points of the area S rises 12 to 21 times what it predicts. So the true range there is narrower than 2.21.
- The true area lies inside the 95% range in all six.
- The stored passing ends lie from 1.5 below to 19.8 above that minimum (median 5.5 to 7.6 a case): 162 of 208 above 3.84, 8 above 15.51. Two lie below it (MIDDLE seed 1): a stored outline has 34 numbers, the family 7.
- **Six cases are not a result.** They fix the method and its costs.

**5. The start of the refit.** Two starts were tried, both without a solve; from both, every end reaches the same minimum.
- **The stored outline cut to the family's orders:** S at the start is 77 to 625 in the median of a case, against stored values of 10 to 100.
- **The family outline nearest to the stored one** (closest points, then least squares, repeated): S at the start is 0.4 to 45 above the stored S in the median; 3 to 5 steps, 40 to 57 solves, about 1 s a state with the search for the outline.
  For 5 ends of FEW seed 1 that outline is not an allowed state; the cut one is.
- **A stored end can lie far from the family:** its gap to the nearest family outline is 0.6 to 2.7 mm in the median of a MIDDLE or MANY case and 4 mm on FEW; at most 10 mm and 11 mm. The radius is 25 to 30 mm.
  A FEW end of area 9.4 cm2 passes with S = 14.4; its answer has area 21.5 cm2 and S = 10.1. With 20 data, 34 stored numbers can fit much that 7 cannot.

**6. Check D, tried here first as the coordinator asked:** the family plus `c_-3 e^{-3it}`, the next normal-move harmonic on a circle. Nine outline numbers, p = 10. Every passing end, both starts.
- **MIDDLE and MANY: one minimum a case, from all 133 ends.** S is 0.9 to 2.3 lower than in the 7-number family; the area differs by at most 0.6%, against 95% half-widths of 1.5% to 3.2%. Well conditioned (weakest scaled singular value of J 0.13 to 0.25). 1.3 to 2.1 s a state.
- **FEW: no minimum from any of the 75 ends; it runs to an edge as C does.** Seed 0: all 37 end on one outline with a cusp (slowest point 1e-4 of the mean speed), S 9.79 against 11.56. Seed 1: 37 stall without a minimum at S 9.99 and above, with areas 8.5 to 19.3 cm2 and slowest points of 3e-4 to 0.014; 1 has no allowed start. 24 to 41 s a state.
- **So with 20 data the 7-number family is the widest of the three tried that has a minimum inside the allowed outlines.** D can test the family on MIDDLE and MANY. I expect it cannot on FEW.

## What an answer is (decided)

The source defines an answer as "a local minimum of S that passes the data check" and assumes one family of p unknowns. The stored fits have no such family.

| Option | What it is | Status |
|---|---|---|
| **A** | The minima of S in the fixed 7-number family, reached from each passing end | **Accepted by the coordinator.** The run's definition |
| B | The default method's refit with the stop off, each end in its own 7 harmonics | Dropped: its ends depend on the path |
| C | The 9-number family of the truth (with c_2) | A check on MIDDLE and MANY; runs to a cusp on FEW |
| D | The 7-number family plus c_-3 | The coordinator's check on the 38 ambiguous cases |

- **Nothing in `solvers/` changes.** The loop calls `modal_muller.forward_solve` and the solver's reciprocal derivative with its own coefficient directions.
- **Rule 1 of the source** asks for H "in the normal-move harmonics" and forbids a covariance of stored Fourier coefficients, because points can slide. In the 7-number family the start-point shift is fixed and no other slide exists. **The coordinator accepted this reading.**
  Checked at every answer: the 7 directions give 7 independent normal moves. Reported: their rank, and the smallest over the largest of their singular values, measured along the arc length. On a circle that ratio is 0.71; below 0.05 the answer is flagged as near a slide.

## Definitions

- **q**: the 7 outline numbers in metres and log permittivity. **p = 8**, so c95(p) = 15.51. N = 20, 40, 80.
- **S, sigma**: E2's M and its known eta. The data check is E2's: valid, and S at most c95(N) at the fit's resolution and at twice it.
- **H = J^T J / sigma^2**, no damping, no scaling. **C = H^-1**. No weak prior is added.
- **The outcome of one refit** is one of five:
  1. **Answer:** the predicted further drop of S, `g^T H^-1 g`, is at most 1e-6; H is positive definite (weakest scaled singular value of J above 1e-4; development answers have 0.05 or more); the state passes the data check.
     That drop is also the squared distance to the minimum of the linear model, in standard deviations.
  2. **A minimum that fails the check:** the same, but S is above c95(N) at one of the two resolutions.
  3. **Edge:** no minimum, and the loop ends at the edge of the allowed outlines: its last step was refused as not allowed, or the outline's slowest point is below 0.05 of its mean speed (near a cusp; development answers have 0.4 to 0.7, development stalls 0.014 or less).
  4. **No minimum:** anything else: the loop stalls, or reaches 200 steps.
  5. **No allowed start:** neither start is an allowed state.
  A refit that does not end in an answer from its first allowed start is run from the other start; the better outcome counts, and the record keeps both.
- **Same answer**: two answers whose distance in the lower one's H is at most 0.1 standard deviations. The results give the largest distance inside an answer and the smallest between two (development: at most 1e-4 inside).
- **Differ**: E2's rule, unchanged: areas 1.3 apart.
- **A case is resolved** when every one of its passing ends ends in an answer. **One other outcome makes the case "unresolved in this family"**, whatever its other refits show.
  A failed refit may hide the rival, so such a case is never counted as "one answer". Its reasons are listed.
- **Weight**: `log w = -S/2 - 0.5 log det H + log prior(q)`, normalised over the answers of the case. All answers of a case live in one space, so one prior density serves them all.
- **Three priors, the same density for every answer of a case:**
  1. **Flat, the main one:** flat in the family's 7 numbers in metres over the allowed outlines, flat in log permittivity over E2's 4.2 to 60. One box for the whole case. The prior cancels between answers.
  2. **The source's box scaled by each answer's own radius** (my reading of its "within 30% of the mean radius"): density proportional to radius^-7.
     By itself it gives 2.5 to 1 for the smaller body when areas are 1.3 apart, and 225 to 1 at 4.7 apart. Kept as the second for that reason.
  3. **As the objects were drawn** in `draw_truth`: centre, radius and permittivity uniform over their ranges; the ellipse part uniform in a disc of 0.35 radius, the three-lobed part in a disc of 0.15 radius.
     In q that is a density proportional to permittivity times radius^-4 inside those ranges, and 0 outside. Not modelled: the drawn c_2, and the redraw of outlines that cross.
     **This is knowledge that a real measurement would not give.** It is shown to bound what the best prior could do, and nothing rests on it.
  **The common measure** of all three is the volume of the 7 outline numbers in metres, times log permittivity. H is formed in the same numbers.
- **w2 of a case**: over all pairs of answers that differ, the largest value of the smaller weight of the pair; 0 without such a pair. "A rival with weight above 0.05" means w2 > 0.05.
- **The 95% range of the area** of an answer: 1.96 standard deviations of log area each way. It spans 1.3 when the half-width is 0.131 or more.
  For a case: from the lowest to the highest end of the ranges of its answers with weight above 0.05.
- **The passing range of an answer**: the areas its valley holds below c95(N), by the linear formula: `exp(2 sqrt(c95(N) - S) sd(log area))` apart.
- **Trusted local formula** (mine, accepted), at one answer: 16 probes, 2 standard deviations each way along the 8 principal axes. Trusted when every probe is an allowed state, none lies below the minimum, and each rise is between 0.5 and 2 times the predicted 4.
  Also required: 1.96 standard deviations of every normal move stay within 30% of the mean radius, and of log permittivity within 4.2 to 60.
  Four more probes test the 95% end points of log area and log permittivity. **Every table is given twice: all cases, and cases whose answers are all trusted.** FEW is always shown apart.

## Part A: from stored ends to answers

- **Which states:** every passing end, no representatives: the 16,975 of the label searches and the 4,907 of the rule. No choice of states, so nothing to tune. Failing ends are not refitted: E2's pool is its passing states.
- **Start of a refit:** the family outline nearest to the stored outline; where that is not an allowed state, the stored outline cut to the family's orders. No solve. Then the damped Gauss-Newton loop on S. The record says which start was used.
- **Grouping before the refit:** E2's, unchanged: a case is ambiguous when the extremes of its passing areas are 1.3 apart. No label changes.
- **Grouping after it:** "same answer" and "differ" as defined. Counted for each case: answers, differing pairs, the five outcomes, and refits whose area ends 1.3 away from their stored end.
  For every end: its gap to the nearest family outline. For the 11 one-start cases: the whole path of that one start.
- **Checks at every answer:** J against central differences in all 8 columns (flag above 1e-6); S and H at twice the resolution; the normal moves' rank and ratio; the 20 probes.
- **Check C**, from each answer on MIDDLE and MANY: the 9-number family with c_2. Its S and area beside A's. A difference in area above A's 95% half-width is reported as model error.
- **Check D**, on the 38 ambiguous cases, from every one of their 5,119 passing ends: the family plus c_-3, p = 10. The same loop, starts, outcomes and rules.
- **The source's five rules:** H as decided (rule 1). Every refit, probe and check records its factorisations and right-hand sides (2). E2's validity test checks self-crossing at 512 points before a state counts (3).
  Both of E2's resolutions are kept, and the weights are computed at both (4). Every result comes with its count (5).

## Part B: U1 read-outs

1. **Outcomes of the refits**, by data size and E2's label: the five outcomes in counts; resolved and unresolved cases; answers a case.
2. **Weights** of every answer under the three priors; odds of the best against the second best; w2.
3. **Every case with passing ends in one table** (step 4), the 38 ambiguous ones first. One row a case, by the main prior:

   | Row | When | What the results may say |
   |---|---|---|
   | 1. Separate answers, both carry weight | resolved; w2 above 0.05 | E2's label stands, with a weight |
   | 2. Separate answers, the rival weak | resolved; a differing pair, w2 at most 0.05. Split: 0.01 to 0.05, and at most 0.01 | the rival is weak, or negligible, in this family |
   | 3. One valley, wide | resolved; no differing pair; the 95% range of the area spans 1.3 | **the area is not known to 1.3: more data would still help** |
   | 4. One valley, narrower | resolved; no differing pair; the range does not span 1.3 | one answer in this family, with its range |
   | 5. Unresolved in this family | one refit or more is no answer | nothing about rivals; the reasons, in counts |

   - **No row says that a label was wrong.** E2's label reads passing states; the table says what stands behind them.
   - Rows 3 and 4 also give: how many have a passing range of 1.3 or more (one valley alone gives E2's label), and how many are trusted.
   - Per data size, and how many cases change row under priors 2 and 3.
   - Row 5 also says whether a differing pair of answers was found all the same.
4. **The rule read again** (step 5), at 10, 20 and 40 starts: the passing ends of its pool are refitted and weighed among themselves.
   - **The source's version:** "measure more" when two answers of the pool with weight above 0.05 differ. The rest of E2's table is unchanged.
   - **A second version, mine:** the same, or when the 95% range of the area of the pool's answers spans 1.3. It follows from row 3.
   - **An unresolved pool** (one refit or more is no answer): the rule answers as E2's rule did, from the stored ends. Such cases are counted, and every table is given with them and without them.
   - Reported as E2's tables against E2's labels as committed. Beside them, against the table of step 3: rows 1 and 3 read "measure more", rows 2 and 4 "stop", row 5 is left out and counted. **All of it is descriptive.**
5. **S - S_min** (step 6): for every stored passing state and every answer, against 3.84 and 15.51. S_min is the lowest answer of the case. A stored state can lie below it; those are counted.
6. **How far the family makes the result** (check D), for each of the 38 ambiguous cases:
   - **D is resolved and has no differing pair that A lacks:** the case's row holds with one more harmonic. Its areas and S beside A's.
   - **D has a differing pair of answers where A has none:** the reading depends on the family. **One such case, and the first lines of the results say so, with the count.**
   - **D is unresolved** (it runs to an edge): the case's reading is "within the 7-number family" and nothing wider. If that holds for most of FEW, FEW's whole U1 reading is stated so.
7. **Cost of the rule read again:** E2's own fits, plus its refits, plus the solves of J. The probes and checks are on their own line. Prices as in E2, unchanged.

## Part C: U2 read-outs

At the answer with the lowest S of each resolved case; all other answers beside it. Unresolved cases are shown apart. **Every number comes with the count of cases behind it, trusted and not.**
1. **Band:** standard deviation of the normal move at 512 nodes, from C and the 7 normal moves.
2. **Whole-curve multiplier** from the level-crossing formula, and its check by 20,000 draws from C: the share of draws whose whole outline stays inside, at the formula's multiplier and at 1.96.
3. **Standard deviations of log area and log permittivity, and their correlation.**
4. **Growth factors.** With the other quantity held exactly, both grow by the same factor, 1/sqrt(1 - correlation^2): reported once. Beside it: the growth of the permittivity's spread against a fully known outline.
5. **Per data size:** the 95% half-width of log area next to log(1.3) = 0.262; how often the 95% range spans 1.3; how often the passing range does. The same by E2's label.

## Readings, fixed before the run

**The source gives expected outcomes, not pass lines. None of these is a test of E2's rule.**

| Reading | From |
|---|---|
| U1: "Many passing rivals sit far above S_min + c95(p) and carry weight below 0.01. Some ambiguous labels become one answer. The middle-group score of the rule changes." | The source |
| U2: "Half-width of log area of a few percent when N is at least four times p, against 26%. Multiplier near 3. Strong negative correlation." | The source |
| An ambiguous label "becomes one answer" only in row 4, or in row 2 with w2 at most 0.01 under all three priors. Never in rows 3 and 5 | Mine, after the coordinator's changes 1 and 2 |
| **For U4:** of the 11 ambiguous cases that rest on one start (5 of them among the source's 7 for U4), how many are in row 1 under all three priors, and how many in row 5. None in row 1 and none in row 5: the rare second answers carry no real weight in this family. That removes one of U4's two reasons. The other, the 87 stuck cases, is not touched here | Mine, worded as the coordinator asked |
| "A few percent" holds for a data size when the half-width is below 0.10 in 90% of its trusted answers | Mine |
| The multiplier holds when the draws stay inside in at least 94.5% at an answer; counted over answers | Mine |
| The reading "depends on the family" on one case or more where D has a differing pair and A has none | The coordinator |

**What I expect, written before the run:**
- Most FEW cases labelled ambiguous fall in row 3 or row 5, few in row 1. Where E2 saw areas 2 or more apart on MIDDLE and MANY (seed 117 MIDDLE, 4.7), I expect row 1 or row 2.
- Half-widths of 1% to 4% on MIDDLE and MANY, 10% to 20% on FEW. The local formula will be not trusted in a good share of FEW.
- D settles the 18 ambiguous cases of MIDDLE and MANY and runs to an edge on most of the 20 of FEW.
- The rule read again will call fewer cases "measure more" than E2's labels do in the source's version, and about as many in mine. That says what a weight does to E2's reading; it does not say the rule got worse.

## Limits on what it can show

- **E2 is closed.** No label, answer or pass line changes. The cases have all been seen, so this is a second reading, not a test. Coverage is U5.
- **The answers are those of the 7-number family.** The objects have one more pair of numbers (c_2). Check C bounds that on MIDDLE and MANY, check D the next harmonic; neither is expected to work on FEW.
- **So a row can differ from E2's label for two reasons:** the weight, or the family. E2's fit can pass with outlines that the family does not hold. The results keep the two apart: outcomes and answers first, weights after, D beside them.
- **Only what E2's starts reached is weighed.** An answer no passing end leads to is not there. Weights say nothing about answers not found.
- **Weights depend on the prior.** Three are given. The local formula assumes a valley of Gaussian shape; the probes say where that fails.
- **One noise draw a case.** The truth is read by the report only, to describe: the area of each answer over the true area, and whether the heavier of two differing answers is the nearer one.

## Run budget

- **Refits:** 21,882 states at about 1 s and 50 solves (development): about 6 core-hours and 1.1 million factorisations. E2's label fits used 17.5 million and its rule 4.6 million.
- **Per answer:** 36 probe and check evaluations (180 solves), twice the resolution (15), check C (about 100 to 400). The number of answers is not known; at 1,500 it is under 1 million solves.
- **Check D:** 2,019 ends of MIDDLE and MANY at about 2 s; 3,100 ends of FEW at up to 40 s and 1,200 solves if they run to an edge as in development: about 35 core-hours and 4 million factorisations at most.
- **At 14 workers: about three hours, most of it D on FEW.** I time the first cases before I quote more. **No stop on time.**
- Workers by plan 02's rule: 23 minus the other user's threads at the launch, at most 20; `nice -n 10`; one thread a worker; the memory guard. Local records under 300 MB; committed tables under 8 MB. Free disk was 14 GB at 14:25 UTC.

## Code, commands and outputs

- **Code:** new folder `experiments/quantify_shape_uncertainty/`, with tests. E2's package is imported and not changed. `builder-opus`, restarted fresh, writes it on my brief; I read it whole.
  Parts: the family and its fit; J, H and the probes; answers and weights (pure functions of records); the rule read again (E2's own tables, imported); the spread; the report; a launcher like E2's.
  **The coordinator allowed the first two parts now, on development seeds; the readings wait for the review.**
- **Order after the go:** the rest of the code and its tests; a dry run on development seeds; the commit is frozen; one launch on the 271 cases; the report; `results.md`; then the review.
- **Run folder:** `results/shape_uncertainty/<launch date>_weigh_answers_and_measure_local_spread/`. Committed: one line a refit, the answers with H, the weights, the rule's tables, the spreads, check D's lines, the summary. Step records and J stay local with checksums.

```bash
# after the coordinator's go; detached, one launcher a folder, "already running, do not relaunch"
setsid nohup nice -n 10 experiments/quantify_shape_uncertainty/launch.sh <launch date> <workers> >/dev/null 2>&1 &
# last, the only step that reads the truth
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.quantify_shape_uncertainty.report \
    --out <run> --figures docs/iterations/quantify_shape_uncertainty/01_weigh_answers_and_measure_local_spread/figures
```

```bash
# the development checks of 25 December (seeds below 100 only); P = the EMNerf python, D = the throwaway run, R = the outputs' folder
E=experiments/quantify_shape_uncertainty/development_checks
PYTHONPATH=solvers:. $P $E/check_jacobian.py $D 0 middle 1
PYTHONPATH=solvers:. $P $E/refit_timing.py $D refits_dev.jsonl 8 200 0:few 1:few 0:middle 1:middle 1:many 2:many   # then read_refits.py, frozen_content.py
PYTHONPATH=solvers:. $P $E/family_refit.py $D family_dev.jsonl 8 40 0:few 1:few 0:middle 1:middle 1:many 2:many    # then read_family.py, probe_family.py
PYTHONPATH=solvers:. $P $E/nearest_start.py $D nearest_dev.jsonl 8 0:few 1:few 0:middle 1:middle 1:many 2:many
PYTHONPATH=solvers:. $P $E/check_family_jacobian.py $D $R/family_dev.jsonl.gz
PYTHONPATH=solvers:. $P $E/wider_family.py $D wider_dev.jsonl 8 0:few 1:few 0:middle 1:middle 1:many 2:many         # check D; then read_wider.py
```

- State, log, stop file and lock as in E2's launcher. Every part refuses uncommitted code. Nothing is tuned after the first answer of a test case is seen.

## My choices

| # | Choice | Why | Status |
|---|---|---|---|
| 1 | Answers are minima in the fixed 7-number family (option A) | The only one of the four with isolated minima on all six development cases | Accepted |
| 2 | Every passing end is refitted | Cheap; no rule for representatives | Accepted |
| 3 | Minimum: predicted further drop at most 1e-6 | One number, the same in any coordinates; development ends reach 1e-9 | Accepted |
| 4 | Same answer: within 0.1 standard deviations | Development ends agree to 1e-4; separate minima of a Gaussian valley lie standard deviations apart | Accepted |
| 5 | w2 as the reading of "a rival with weight above 0.05" | Treats the answers alike; it is E2's rule applied to the answers above a weight | Accepted |
| 6 | Trust by 16 probes at 2 standard deviations, rise within 0.5 to 2 | Direct; it found FEW seed 1 (27.9) and passed the other five | Accepted |
| 7 | Growth factor reported once | With the area held exactly, the two factors are equal by algebra | Accepted |
| 8 | A case is unresolved on one refit that is no answer; the other start is tried first | The strictest reading of the coordinator's change 1; no rule is needed for which end is "the rival" | New, mine |
| 9 | The edge: a refused last step, or a slowest point below 0.05 | Development stalls have 0.014 or less, answers 0.4 to 0.7. Edge or no minimum, the case is unresolved either way | New, mine |
| 10 | Row 2 keeps the source's two classes (0.01 to 0.05, at most 0.01) | The source asks for all three weight classes | New, mine |
| 11 | Rows 3 and 4 also give the passing range | It says whether one valley alone gives E2's label; the 95% range alone would hide FEW seed 0 (1.22 against 1.57) | New, mine |
| 12 | A second version of the rule that also measures more on a wide valley | Row 3 says more data would help there; the source's version would read "stop" | New, mine |
| 13 | An unresolved pool: the rule answers as E2's did | The rule must always answer; this adds no new choice | New, mine |
| 14 | D's three readings a case, and "most of FEW" for the wider statement | The coordinator's change 3, made countable | New, mine |

## Left out

- U3 to U8, and E3 and E4 of the old list.
- End-point searches with constrained refits, and coverage counts.
- Refits of failing ends, new starts, any new search.
- Option B on the test cases. The development numbers above stand for it.
