# Plan: weigh the answers of E2's cases and measure the local spread (U1 and U2)

**Written on 25 December 2026 by `investigator-fable`, on the coordinator's [brief](../brief_investigator_fable.md) (`e8cae2d8b`).**
**Revised twice the same day:** after the coordinator's [decision](decision_plan_coordinator.md) (`ce942c4d1`), and after Codex's [review](review_plan_codex.md) (`356dfaf80`) with the coordinator's second decision (`b36a83c43`). All seven fixes are in.
**Revised a third time** after Codex's [review of the code](review_code_codex.md) (`8ab8ed81d`, "fix") and the coordinator's third decision (`62e07c9fc`): all five items and the coordinator's addition are in.
It plans U1 and U2 of the user's instructions (`../source_experiment_instructions.md`, local only) with their names: q, p, N, F(q), sigma, S(q), J, H, C, c95(k), answer.
**Frozen again on 25 December** after the fixes and a second dry run on development seeds: code `d6a4171c9`, check D's list and the measured cost, in "Dry run and freeze" and "Run budget" below. Codex's look at the changes and the coordinator's go come next.
**Not TG-002**: E2's simulated line array, by the user's source. **No fit, refit or derivative has been run on any of E2's 271 labelled cases.** Seeds below 100 are development seeds; everything measured so far is on them.

**What this is: a study of the candidate answers found in one fixed family of outlines.** The family has 7 numbers, a restricted reading of the source's q.
On a circle its 7 directions are the source's normal-move harmonics. Elsewhere they span another space than the moving harmonics of E2's fit.
**Two departures from the source, both settled by the coordinator:** this family in place of "the normal-move harmonics", and E2's own pair of resolutions in place of 64 and 128 nodes.

**A finding that reaches beyond this activity: the end of the default fit depends on its path.** The fit moves 7 harmonics that it draws anew on each outline, and stores the outline with 34 numbers.
Stored S values on the same data stay comparable as misfits. But the ends are not isolated minima of one fixed model, and the determinant weight needs that.

## Questions

1. **U1.** Are the states that pass E2's data check comparably likely? Do E2's labels and its rule change when "passes" becomes a weight?
2. **U2.** How wide is the spread near one answer (band, area, permittivity, their trade-off), next to the 1.3 in area that makes two states differ in E2?
3. **Before both:** how many separate candidates does a case have at all, once its passing ends are refitted in the family?

## Who chose what

| Choice | Who |
|---|---|
| U1 and U2, their steps, the names, the five rules, the weight formula, the limits 0.05 and 0.01, c95(1) and c95(p), log(1.3) | The user, instructions of 25 December 2026 |
| "yes" to "Shall I have Fable plan U1 and U2, including the extra refits?" | The user, 25 December 2026, through the coordinator |
| One activity for both; plan first; refits and derivatives are new work and are counted; E2 stays closed; at least two priors; the truth is read by the report only | The coordinator, brief of 25 December 2026 |
| Option A; my reading of rule 1; every passing end refitted; the 1e-6 stop; "same answer" at 0.1; w2; the trust probes; the flat prior as the main one; check D with c_-3 | The coordinator, first decision |
| The seven fixes of the review; E2's pair of resolutions; check D on FEW cut to at most eight ends a case; the linear passing span as a diagnostic only | `reviewer-codex`, accepted by the coordinator, second decision |
| Everything else under "My choices" | `investigator-fable` |

## What I checked in E2's stored fits (no refit)

In `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/` and in the code:

1. **Most stored states are not at a minimum: confirmed.** 17,230 fits pass; 15,736 stopped on the discrepancy rule. In the 271 labelled cases: 16,975 pass, in 168 cases (103 are stuck and have none); 15,496 stopped on the rule.
   The rule's own pool: 4,907 of 14,890 fits pass (3,336 starts, 1,571 finite changes); 4,460 stopped on the rule. Its table leaves out start 0, which the rule also uses.
2. **No derivatives are stored: confirmed.** A record holds the end state, its misfit and its work.
3. **p is 8 in one step, but a fit does not stay in one 8-number family.** The last stage moves 7 normal-move harmonics (`update_modes=3`: a0, a1 to a3, b1 to b3) and log permittivity. The warm-up moves 3 and log permittivity.
   The outline is stored with 17 complex numbers (band 2M+2 = 8), and every accepted step draws the 7 harmonics anew on the new outline. So the end of a fit depends on its path.
4. **The `checks/` scripts are not here.** I wrote what I needed.
5. **E2's resolutions:** the fit uses modal cutoff 24 with workspace 48; its check at twice the resolution uses 48 and 96 (`line_fit.physics`). The modal solver has no node count.

**My first look at the stored misfits, named here and used for nothing:** the coordinator's count holds (of the 38 ambiguous cases, the nearest state 1.3 apart in area from the best lies more than 9.21 above it in 14, within in 21, none in 3).
Against the lowest stored passing S of its case, a passing state lies above 3.84 in 63% (FEW), 55% (MIDDLE) and 39% (MANY) of states, and above c95(8) = 15.51 in 2%, 8% and 15%.
Eleven ambiguous cases rest on one start of 200: MIDDLE 107, 108, 136, 148, 163, 168, 178; FEW 114, 116, 118; MANY 350.
The 38 ambiguous cases (20 FEW, 15 MIDDLE, 3 MANY) hold 5,119 passing ends: 3,100, 1,693 and 326.

## What the development seeds showed (25 December, six cases, 208 passing ends)

Seeds 0, 1 and 2 of the throwaway run `2026-12-23_dry_run_series_budget_throwaway` (40 starts a case): FEW 0 and 1 (both ambiguous by E2's rule on their 40 starts), MIDDLE 0 and 1, MANY 1 and 2.
Scripts: `experiments/quantify_shape_uncertainty/development_checks/`. Outputs: `results/shape_uncertainty/2026-12-25_development_checks/`. Commands at the end.
**These observations shaped the family, the probe limits, the width rule and the edge test. So every comparison below is descriptive.**

**1. The solver's J is exact** (one state, MIDDLE seed 0). Against central differences of F along the slider's own step, the worst column differs by 3.6e-4, 3.6e-6 and 7.5e-9 at steps of 1e-4, 1e-5 and 1e-6 m.
At twice the resolution J differs by 4e-14. One J takes 0.1 s.

**2. The default refit does not lead to one minimum.** I refitted every passing end with the default method's last stage, discrepancy stop off (`gaps.py`'s setting, permittivity free): 1.35 s a state.
- Every refit ends where its own 7 harmonics can do no more: the predicted further drop of S is 1e-10.
- **But the ends of one case are different states with different S:** MANY seed 1, 84.18 to 95.34 at areas within 1.6%; MIDDLE seed 0, 36.84 to 49.84; FEW seed 0, 12.43 to 31.40.
- **They are not minima of one model.** With one more harmonic the predicted drop is 0.6 to 21. The outlines of the lowest and the highest S of a case lie 2.6 to 10.7 mm apart, at a radius of 25 to 30 mm.
- So a determinant weight on such ends would mix the misfit with the path. A side reached by one start would be judged by one path.
- **On FEW seed 1 these ends stay 2.57 apart in area at S 9.61 to 12.53.** Outlines outside any small family fit about as well there with another area. See check D.

**3. In one fixed family of outlines the ends fall onto one point.** The family: `z(t) = c0 + r e^{it} + c_-1 e^{-it} + c_-2 e^{-2it}`, r real and positive. Seven numbers: centre (2), radius, ellipse part (2), three-lobed part (2).
With log permittivity, p = 8. I minimised S in it with a plain damped Gauss-Newton loop and the solver's exact derivative.
- **All 208 ends reach one point a case**: S agrees to 1e-8, and the ends lie within 1e-4 standard deviations of each other. In the mean of a case: 3 to 5 steps, 0.5 to 0.8 s.
- **The family's J agrees with central differences of F** (three states): the outline columns to 1e-8 at a step of 1e-6 m, falling with the square of the step.
- **Both FEW cases, ambiguous by E2's rule with stopped ends 1.96 and 2.38 apart in area, have one candidate in the family.**
- **The 9-number family that the objects were drawn from** (with c_2) gives one point too on MIDDLE and MANY, 0.7 to 2.6 lower in S. Its weakest direction is far weaker: smallest scaled eigenvalue of H 3e-4 to 1e-3, against 0.05 to 0.23.
  **On FEW none of its 75 refits reaches a minimum.** In seed 0 all 37 run to one outline with a cusp, 1.4 lower in S, at the edge of crossing itself. Seed 1: 35 end with a smallest eigenvalue of 1e-9, 3 cannot start.

**4. Spread and linearity at those six points** (7-number family; the truth read on development seeds only):

| Case | N | S | 95% half-width of log area | Full 95% width, as a ratio of areas | Linear passing span (diagnostic) | Correlation, area and permittivity | Growth | Rise at 2 sd over the predicted, 16 probes |
|---|---|---|---|---|---|---|---|---|
| FEW 0 | 20 | 11.56 | 0.100 | 1.22 | 1.57 | -0.97 | 4.2 | 0.88 to 1.29 |
| FEW 1 | 20 | 10.07 | 0.168 | 1.40 | 2.21 | -0.98 | 5.4 | 0.94 to **27.9** |
| MIDDLE 0 | 40 | 30.43 | 0.029 | 1.06 | 1.16 | -0.89 | 2.2 | 0.95 to 1.04 |
| MIDDLE 1 | 40 | 28.46 | 0.032 | 1.07 | 1.19 | -0.81 | 1.7 | 0.94 to 1.59 |
| MANY 1 | 80 | 84.67 | 0.019 | 1.04 | 1.08 | -0.75 | 1.5 | 0.96 to 1.04 |
| MANY 2 | 80 | 67.51 | 0.015 | 1.03 | 1.09 | -0.62 | 1.3 | 0.96 to 1.03 |

- **The linear passing span is a diagnostic only.** It is the local quadratic model carried to c95(N), beyond what the probes test: on FEW seed 0 that is over 4.4 standard deviations. It shows no actual passing end points.
- **On FEW seed 1 the local formula is not trusted:** at the 95% end points of the area S rises 12 to 21 times the prediction. A steep rise along a straight probe does not bound a curved valley, so no width is concluded there.
- The true area lies inside the 95% range in all six.
- The stored passing ends lie from 1.5 below to 19.8 above that point (median 5.5 to 7.6 a case): 162 of 208 above 3.84, 8 above 15.51. Two lie below it (MIDDLE seed 1): a stored outline has 34 numbers, the family 7. The two are different spaces.
- **Six cases are not a result.** They fix the method and its costs.

**5. The start of the refit.** Two starts were tried, both without a solve; from both, every end reaches the same point.
- **The stored outline cut to the family's orders:** S at the start is 77 to 625 in the median of a case, against stored values of 10 to 100.
- **The family outline nearest to the stored one** (closest points, then least squares, repeated): S at the start is 0.4 to 45 above the stored S in the median.
  For 5 ends of FEW seed 1 that outline is not an allowed state; the cut one is.
- **A stored end can lie far from the family:** its gap to the nearest family outline is 0.6 to 2.7 mm in the median of a MIDDLE or MANY case and 4 mm on FEW; at most 10 mm and 11 mm. The radius is 25 to 30 mm.
  A FEW end of area 9.4 cm2 passes with S = 14.4; its candidate has area 21.5 cm2 and S = 10.1. With 20 data, 34 stored numbers can fit much that 7 cannot.

**6. Check D, tried here first as the coordinator asked:** the family plus `c_-3 e^{-3it}`, the next normal-move harmonic on a circle. Nine outline numbers, p = 10.
- **MIDDLE and MANY: one point a case, from all 133 ends.** S is 0.9 to 2.3 lower than in the 7-number family; the area differs by at most 0.6%, against 95% half-widths of 1.5% to 3.2%. Well conditioned (weakest scaled singular value of J 0.13 to 0.25). 1.3 to 2.1 s a state.
- **FEW: no minimum from any of the 75 ends.** Seed 0: all 37 end on one outline with a cusp (slowest point 1e-4 of the mean speed), S 9.79 against 11.56. Seed 1: 37 stall at S 9.99 and above, with areas 8.5 to 19.3 cm2 and slowest points of 3e-4 to 0.014; 1 has no allowed start.
- **Its cost on FEW** (Codex's count of my records): 32.7 s in the mean, at most 63 s and 1,800 factorisations by my rough count. That run tried the second start only when the first was not allowed; a retry after a stall can nearly double it.

**7. Codex's checks on the same records** ([review](review_plan_codex.md), last section):
- The 7 normal moves have rank 7 at all six points; smallest over largest singular value 0.34 to 0.51.
- Whole-curve multiplier 2.93 to 3.06. Of 20,000 draws, 95.5% to 96.7% stay inside at the multiplier, and 57% to 68% at 1.96. FEW seed 1 passes this check although its probes fail: the two checks say different things.
- **Both FEW points lie outside the disc the three-lobed part was drawn from** (0.154 and 0.169 of the radius, against 0.15). Under prior 3 all 75 FEW refits have zero density.

## What an answer is (decided)

The source defines an answer as "a local minimum of S that passes the data check" and assumes one family of p unknowns. The stored fits have no such family.

| Option | What it is | Status |
|---|---|---|
| **A** | The candidates in the fixed 7-number family, reached from each passing end | **Accepted by the coordinator.** The run's definition |
| B | The default method's refit with the stop off, each end in its own 7 harmonics | Dropped: its ends depend on the path |
| C | The 9-number family of the truth (with c_2) | A check on MIDDLE and MANY; runs to a cusp on FEW |
| D | The 7-number family plus c_-3 | The coordinator's check on the 38 ambiguous cases, sampled on FEW |

- **Nothing in `solvers/` changes.** The loop calls `modal_muller.forward_solve` and the solver's reciprocal derivative with its own coefficient directions.
- **Rule 1 of the source** asks for H "in the normal-move harmonics" and forbids a covariance of stored Fourier coefficients, because points can slide. In the 7-number family the start-point shift is fixed (r real and positive) and no other slide exists. **Accepted as a restricted reading of q.**
  A full rank of the 7 normal moves checks for slides at that point. It does not show that their space is the fit's moving harmonics; it is not.
  Reported at every candidate: the rank, and the smallest over the largest singular value of the normal moves, measured along the arc length. On a circle it is 0.71; below 0.05 the candidate is flagged as near a slide.
- **A candidate is a numerical candidate for an answer.** A small predicted drop and a full rank show that the state is nearly stationary. They do not exclude a saddle. The probes and the small-step check below test that; they do not prove it.
- **C and D show how much the family matters. Neither bounds the model error.**

## Definitions

- **q**: the 7 outline numbers in metres and log permittivity. **p = 8**, so c95(p) = 15.51. N = 20, 40, 80. **r stays positive throughout:** a trial with r at or below 0 is refused.
- **S, sigma**: E2's M and its known eta. The data check is E2's: an allowed state, and S at most c95(N) at both resolutions.
- **The two resolutions** are E2's: cutoff 24 with workspace 48, and 48 with 96. The source's rule 4 names 64 and 128 nodes, which belong to E1's nodal solver. **A stated departure.**
  Reported at both: S, the gaps, the weights, the rows and the rule's changes.
- **H = J^T J**, with J divided by sigma once. No damping, no scaling. **C = H^-1**. Unit columns are used for diagnostics only. No weak prior is added.
- **The outcome of one refit** is one of five:
  1. **Candidate:** the predicted further drop of S, `g^T H^-1 g`, is at most 1e-6 at both resolutions; the weakest singular value of J with unit columns is above 1e-4, also at both; S and J are finite and no column of J is zero; the state passes the data check; the small-step check finds no descent.
  2. **A minimum that fails the check:** the same, but S is above c95(N) at one of the two resolutions. If S at twice the resolution cannot be computed, that is its own reason.
  3. **Edge:** no minimum, and a trial of the last step was refused as not allowed, or the outline's slowest point is below 0.05 of its mean speed (development candidates have 0.4 to 0.7).
  4. **No minimum:** anything else: the loop stalls without an edge, reaches 200 steps, a solve or a derivative fails, or the small-step check descends. A stall alone is not called an edge.
  5. **No allowed start:** neither start is an allowed state.
- **The small-step check:** 16 points, 0.1 standard deviations each way along the 8 principal axes. If one lies more than 1e-6 below the state's S, the state is no minimum and gets no weight.
- **The retry:** a refit that does not end in a candidate from its first allowed start is run from the other start. A candidate from either counts. The record keeps both, and both are charged.
- **Settling a pool, in rounds** (added after the code review). The conditions at both resolutions and the small steps are checked at a group's first member, after the refits. So:
  1. Group the pool's candidates. Check every first member.
  2. Where a first member is no minimum, every member of its group is affected. A member whose first refit left an allowed start untried is refitted from that start, and goes on with that end if it is a candidate.
     Any other affected member is "no minimum", with the check's reason and the retry's outcome beside it.
  3. If a group failed, group again and repeat; else the pool is settled.
  **Such a retry is stored apart from the first refit. A pool reads it, and pays for it, only when its own rounds asked for it;** so does each check. The same end can count with its first refit in one pool and with its retry in another.
  A known numerical failure at the centre is a failed check with its own reason. No weight is formed from a state whose S is not finite or whose H has no positive determinant: that raises an error.
- **Same candidate (grouping, fixed):** the candidates of a pool in order of rising S, then of the end's name. Each joins the first group whose first member lies within 0.1 standard deviations in that member's H; else it opens a group.
  A candidate that matches more than one group is recorded. A group counts once. The checks at a candidate are run at the first member.
- **Differ**: E2's rule, unchanged: areas 1.3 apart.
- **A pool** is the set of passing ends that one reading uses. **The label pool** of a case: its 200 starts. **The rule's pool** at a budget: start 0, that budget's other starts and its finite changes.
  **Each pool, each budget and each family is read on its own:** its own groups, weights, flags and fallback. Nothing is borrowed from the 200 starts or from a larger budget.
- **A pool is complete** when every one of its passing ends is a candidate; **partial** when one or more is not; **empty** when it has no passing end.
- **Weight**: `log w = -S/2 - 0.5 log det H + log density(q)`, normalised over the candidates found in the pool. **In a partial pool the weights are conditional on what was found**, and are shown as such.
- **Three densities, each one function for every candidate.** The common measure is the volume of the 7 outline numbers in metres, times log permittivity; H is formed in the same numbers.
  1. **Flat, the main one:** a constant relative density on the allowed states. E2's validity sets no box in x, so it has no total; only ratios are used, and it cancels between candidates.
  2. **Size-sensitive:** proportional to the equal-area radius to the power -7. My reading of the source's "within 30% of the mean radius"; no box is claimed around each candidate.
     By itself it gives 2.5 to 1 for the smaller body at areas 1.3 apart, and 225 to 1 at 4.7 apart.
  3. **The simulation's, an approximation with extra knowledge:** proportional to permittivity times r^-4 inside the drawn ranges of `draw_truth` (centre, r from 0.02 to 0.04, ellipse part within 0.35 r, three-lobed part within 0.15 r, permittivity 5 to 16), and 0 outside.
     It leaves out the drawn c_2 and the redraw of outlines that cross. **A real measurement would not give this knowledge.** No claim that it bounds what a prior can do.
- **No supported answer:** a pool whose candidates all have zero density under a prior has no weights, odds, w2 or row under that prior. Counted for each prior.
  Comparisons between priors use the pools that have a reading under all three; that count is given. A candidate within 2 standard deviations of a support edge is flagged: a point density can misstate the mass there.
- **w2 of a pool**: over all pairs of candidates that differ, the largest value of the smaller weight of the pair. Beside it, apart: the ordinary second weight, and the odds of the best against the second.
- **The width of a pool**: the full 95% width of log area of its best candidate, 2 times 1.96 standard deviations, against log(1.3) = 0.262, before rounding.
  The span of areas across the candidates of a pool is reported apart. Two narrow ranges can span 1.3 together; their envelope has no stated probability.
- **Trusted** (at one candidate): all 16 probes at 2 standard deviations along the principal axes are allowed states, none lies below the candidate, and each rise is between 0.5 and 2 times the predicted 4.
  Also: the 4 probes at the 95% end points of log area and log permittivity are allowed and rise by 0.5 to 2 times the predicted 3.84; 1.96 standard deviations of the normal move stay within 30% of the equal-area radius; the same of log permittivity within 4.2 to 60.
  A lower probe may sit in another valley: it makes the candidate untrusted, no more. **For an untrusted candidate no physical width is concluded, and its row is marked.**
  **Every table is given twice: all pools, and pools whose candidates are all trusted.** FEW is always shown apart.

## Part A: from stored ends to candidates

- **Which states:** every passing end of both pools, no representatives: the 16,975 of the label searches, the 4,907 of the rule's table, and start 0 where it passes. Failing ends are not refitted.
- **Start of a refit:** the family outline nearest to the stored outline; where that is not an allowed state, the stored outline cut to the family's orders. No solve. Then the damped Gauss-Newton loop on S, and the retry.
- **Grouping before the refit:** E2's, unchanged: a case is ambiguous when the extremes of its passing areas are 1.3 apart. No label changes.
- **Counted for each pool:** the five outcomes, candidates, groups, differing pairs, multiple matches, and refits whose area ends 1.3 away from their stored end. For every end: its gap to the nearest family outline.
- **Checks at the first member of every group:**
  - J against central differences in all 8 columns, flag above 1e-6. The permittivity column is built at a step of 1e-6 and checked at 1e-5.
  - S, J, H and the predicted drop at twice the resolution.
  - The normal moves' rank and ratio; the slowest point.
  - The small-step check; the 16 probes; the 4 end-point probes.
- **Check C**, from the best candidate of each MIDDLE and MANY case: the 9-number family with c_2. Its outcome, S, area and width beside A's.
- **Check D:** the family plus c_-3, p = 10; the same loop, starts, retry, outcomes, grouping and rows.
  - **MIDDLE and MANY:** every passing end of the 18 ambiguous cases, 2,019 ends.
  - **FEW, sampled:** at most eight ends in each of the 20 ambiguous cases, by Codex's rule. The ends of the lowest and the highest stored area and of the lowest stored S, ties by start number.
    Then filled to eight distinct ends at evenly spaced ranks among the rest, sorted by area and then start number, with both extremes of the rest. All ends if there are fewer.
    **The list is made from E2's stored table and committed before D runs.** At most 160 ends.
- **The source's five rules:** H as decided (1). Every refit, retry, probe, check and failed call records its factorisations and right-hand sides (2). E2's validity test checks self-crossing at 512 points before a state counts (3).
  E2's two resolutions, as stated (4). Every result comes with its count (5).

## Part B: U1 read-outs

1. **Outcomes of the refits**, by data size and E2's label: the five outcomes in counts; complete, partial and empty pools; groups a pool.
2. **Weights** of every candidate under the three densities, at both resolutions; w2; the second weight and the odds.
3. **Every label pool in one table** (step 4), the 38 ambiguous cases first. What the refits establish decides the row, in this order:

   | What the refits establish | Row | What the results may say |
   |---|---|---|
   | A differing pair of candidates was found, w2 above 0.05 | 1 | a differing pair with weight exists. Marked complete or partial |
   | A differing pair was found, w2 at most 0.05 | 2 | a differing pair exists; its weaker side is weak among the candidates found. Marked complete or partial. Not "one answer" |
   | No pair, and one end or more is no candidate | 5 | nothing about rivals; the reasons, in counts |
   | No pair, every end a candidate, the width is 0.262 or more | 3 | no differing pair; the area is not known to 1.3 by the local formula |
   | No pair, every end a candidate, the width is below 0.262 | 4 | no differing pair; the width, and the number of groups |
   | No passing end | empty | counted; no weight, no row, no U2 number. The 103 stuck cases |

   - **A pair found is a fact, also in a partial pool.** "No pair" needs every end to be a candidate. Partial and complete totals are both shown.
   - **Step 4's counts**, for the ambiguous cases, under each density. A pair found: w2 above 0.05; above 0.01 (cumulative, it holds the first); equal to 0.01; below 0.01 (a side with weight 0 is here).
     Then, each apart: no pair in a complete pool; **no pair found in a partial pool, which is never counted as "no pair"**; no supported answer; empty. Beside the pair counts: how many are in partial pools, so conditional.
     **Every class, row and flag is decided at full precision by the run and saved; the report counts what was saved.**
   - Row 2 also gives the width of its leading candidate. Rows 3 and 4 give the number of groups and the span of areas across them.
   - **"One answer" is written only where a complete pool has exactly one group.**
   - **No row says that a label was wrong, and none says that another measurement would settle the case.** Nothing here tests that.
   - Beside each row: trusted or not; the linear passing span, as a diagnostic column.
   - Per data size. How many pools change row between densities and resolutions, on one common set: the pools with a supported answer under all three densities. The others are counted beside it; the disagreements listed.
4. **The rule read again** (step 5), at 10, 20 and 40 starts. **E2's three actions and its order stay** (`checks.right_answer`): measure more if the pool's passing ends differ; else stop if start 0 passes; else compute more.
   - **Only the first question changes:** "does this pool hold a differing pair of candidates, both with weight above 0.05?" Main density, the fit's resolution; the changes under the other densities and at twice the resolution are counted.
   - **The second question keeps E2's bit:** whether start 0's stored end passed. A failed start 0 without a weighted pair still means "compute more".
   - **An empty pool** keeps E2's action. **A partial pool** answers as E2's rule did at that budget; counted apart, and every table is given with and without them.
   - **Scored against E2's labels and prices as committed**, in E2's tables. Each score is given four times: all pools and trusted pools, with and without the fallback rows.
     A trusted pool has candidates and all are trusted; an empty pool is in no trusted table and is counted beside it. Changes of the answer under another density or resolution are counted on the rows that rest on weights under all three densities.
   - **Beside it, a weighted reference:** the same three-way decision on the label pool alone. Partial label pools are left out of that score and counted. Empty label pools keep E2's reference.
   - **Cost:** E2's own cost at that budget, plus the new work of that budget's pool: its refits with retries, start 0's refit, J, the checks, failed calls. Charged once for each policy, also when the pool falls back. Start 0's original fit stays free, as in E2.
     Failed calls and fits with unknown work are priced by E2's own functions (every failed call at zero and at one factorisation), for the rule with weights as for E2's policies.
   - **Struck after the review:** my second version of the rule, and any "measure more" from the width. The width is a column, no action.
5. **The gaps** (step 6), against 3.84 and 15.51:
   - a stored passing end against the best stored passing S of its pool (one space);
   - a candidate against the best candidate of its pool;
   - a stored end against the best candidate, marked as a comparison of two spaces: a negative value is no contradiction. Not available where the pool has no candidate.
6. **How much the family matters** (check D), for each of the 38 ambiguous cases, both ways:
   - pairs found in A only, in D only, in both, in neither; a pair new in D is flagged even when another D refit failed;
   - on MIDDLE and MANY, D's own row, weights and width beside A's. "The row agrees" is written only where D's row was computed and is the same;
   - **FEW is sampled: no FEW case is called complete in D,** even if every sampled refit succeeds. A pair found there still counts.
   - **If D finds a pair that A lacks, or loses one that A has, the first lines of the results say so, with the counts.**
7. **The 11 one-start cases:** for each, the outcome of that rare end's own refit, the group it joins, that group's weight under each density, and the pool's flags. The rare end is followed by its start number, since another pair can set w2.
8. **Cost** of all new work, by part.

## Part C: U2 read-outs

At the best candidate of each complete label pool. **Partial pools apart, at the best candidate found.** Every number comes with the count of pools behind it, trusted and not. **Trusted is the pool's trust, as in U1:** every candidate of the pool, not the best one alone.
1. **Band:** the standard deviation of the normal move at 512 nodes, from C and the actual normal projections of the 7 directions.
2. **Whole-curve multiplier** from the level-crossing formula, on the closed curve with its last segment.
   **Its check by 20,000 draws** from C: the largest absolute standardised normal move of each draw; the share of draws that stay inside at the multiplier and at 1.96. The seed and the count are recorded.
   This checks the formula on the linear model. **It says nothing about coverage of the true shape.**
3. **Standard deviations of log area and log permittivity, and their correlation.**
4. **Both spreads with the other quantity held** (step 4): log area with log permittivity held; log permittivity with log area held through its gradient, the other shape directions free.
   Both ratios to the free spread are given; they agree, 1/sqrt(1 - correlation^2). Apart: the spread of log permittivity with the whole outline held.
5. **Per data size:** the actual full 95% widths of log area (smallest, quartiles, largest) next to 0.262, and the count at 0.262 or more. The same by E2's label.

## Readings, fixed before the run

**The source gives expected outcomes, not pass lines. Everything here is descriptive; none of it is a test of E2's rule.**

| Reading | From |
|---|---|
| U1: "Many passing rivals sit far above S_min + c95(p) and carry weight below 0.01. Some ambiguous labels become one answer. The middle-group score of the rule changes." | The source |
| U2: "Half-width of log area of a few percent when N is at least four times p, against 26%. Multiplier near 3. Strong negative correlation." | The source |
| "Becomes one answer" is counted only for a complete pool with exactly one group | The review |
| The half-widths are reported as they are, per data size. No line decides what "a few percent" is | The review |
| The multiplier and the share of draws inside are reported at each candidate, beside 94.5% as a check of the formula | Mine, narrowed by the review |
| The first lines of the results name every case where A and D differ in the pairs they find | The coordinator and the review |
| The 11 one-start cases are reported one by one. Nothing is concluded about U4's reasons | The review |

**What I expect, written before the run:**
- Most FEW cases labelled ambiguous fall in row 3, 4 or 5, few in row 1. Where E2 saw areas 2 or more apart on MIDDLE and MANY (seed 117 MIDDLE, 4.7), I expect row 1 or row 2.
- Half-widths of 1% to 4% on MIDDLE and MANY, 10% to 20% on FEW. Many FEW candidates will be untrusted, and many FEW pools will have no supported answer under density 3.
- D gives one group a case on most of the 18 ambiguous cases of MIDDLE and MANY, and edges on most sampled FEW ends.
- The rule read again will call fewer cases "measure more" than E2's rule did.

## Limits on what it can show

- **E2 is closed.** No label, answer or pass line changes. The cases have all been seen, so this is a second reading, not a test. Coverage is U5.
- **The candidates are those of the 7-number family, found from E2's passing ends.** A candidate that no passing end leads to is not there. Weights say nothing about what was not found.
- **A candidate is not a proven minimum,** and a partial pool's weights are conditional.
- **A row can differ from E2's label for two reasons:** the weight, or the family. The results keep them apart: outcomes and groups first, weights after, D beside them.
- **C and D show sensitivity to the family and bound nothing.** D is a sample on FEW.
- **Weights depend on the density.** Three are given. The local formula assumes a valley of Gaussian shape; the probes say where that fails, and there no width is concluded.
- **One noise draw a case.** The truth is read by the report only, to describe: the area of each candidate over the true area, and whether the heavier of two differing candidates is the nearer one.

## Dry run and freeze (25 December)

**The code is frozen at `d6a4171c9`** (`builder-opus`, on my three briefs; the first freeze was `8ccf9f579`). I read every module and every change against this plan; its 151 tests pass here. Only `report.py` reads the simulated object.
A refit reads a case's stored data and noise level from E2's `case.json`, and E2's stored end as its start; it writes nothing into E2's folder.
**The dry run** is the whole chain, launcher to report, on E2's 12 searched development cases (seeds below 100): `results/shape_uncertainty/2026-12-25_dry_run_throwaway/`, [summary](../../../../results/shape_uncertainty/2026-12-25_dry_run_throwaway/summary.md). It ran in 4 minutes on 8 workers.

**What it showed:**
- **Label pools:** 7 of the 12 cases have passing ends; 5 MANY cases have none (empty). All 237 passing ends are candidates, one group a pool, no retry.
- **Rows, flat density:** FEW seed 0 row 4 (width 0.199, trusted); FEW seed 1 row 3 (0.336, not trusted); the five MIDDLE and MANY pools row 4 (0.030 to 0.064). The same under the size-sensitive density and at twice the resolution.
- **The simulation's density supports neither FEW candidate** (both lie outside the three-lobed disc), so those two pools have no supported answer there.
- **The rule's pools:** only FEW seed 1 is partial, at each budget, by 1 or 2 ends without an allowed start; it falls back to E2's answer. E2's stored rows and costs are reproduced exactly.
- **Right answers of 12 against E2's labels,** E2's rule and the rule with weights: 12 and 11 at 10 starts, 11 and 11 at 20 and at 40. One answer changes: FEW seed 0 at 10 starts, from "measure more" to "stop".
- **All 20 local checks are minima.** Worst column of J against differences 9e-9; H at twice the resolution within 3e-10.
- **Check D:** on the five MIDDLE and MANY cases, 162 ends, all candidates, one group a case, the same row as A. Four of the five are not trusted in D (a probe rises up to 20 times the predicted), all five are in A.
  On FEW all 16 sampled ends are edges, so D has no candidate and says nothing of a pair there. The summary says so under its first line.
- **Check C:** 5 of 5 are candidates; S lower by 0.7 to 3.4; area within 3.5% of A's; width 1.08 to 1.8 times A's.
- **U2:** multipliers 2.93 to 3.06; 95.5% to 96.7% of the draws stay inside at the multiplier, 57% to 68% at 1.96; correlation -0.98 to -0.62.

**What it does not show.** No development case has a differing pair of candidates in A, and no label pool is partial.
So rows 1, 2 and 5, w2, the pair figure and "the heavier side is the nearer one" ran on made-up records in the tests only, never on real ones.
No development MIDDLE or MANY case is ambiguous: D ran there on cases named for the dry run. With test seeds that option is refused, and D's cases come from E2's labels alone.

**After Codex's code review** (five items, all accepted) the code changed as my [third brief](../brief_builder_opus_fixes.md) says:
- **The report writes with a pair;** pairs with equal weights are counted apart; the pair behind w2 is saved by the run.
- **"No pair" only from a complete pool;** the classes above, saved before the tables are packed. Only H is rounded in the packed tables.
- **Before any task, on every part and relaunch:** E2's case folders have the digests of its committed `local_records.sha256`; every case has all its label starts; the passing ends are those of E2's committed tables.
  A case is opened read-only. Check D's list is the one the rule gives and, with test seeds, the frozen file. The code and the list are pinned in `run.json`; a folder that began with other code is refused.
- **Settling in rounds, with the retry after a failed local check;** the stricter local check (definitions above).
- **The same pools in every comparison;** E2's pricing of failed calls.
- **A chain test on planted records** (the coordinator's addition): 15 cases written by E2's own functions, through the input checks, settling, tables and report to the written summary.
  It holds every row (1 and 2 each complete and partial, 3, 4, 5, empty, no support), a failed check settled by a retry, equal weights, infinite odds and a fallback, and asserts the counts.
- **The second dry run** (`results/shape_uncertainty/2026-12-25_dry_run_2_throwaway/`, 4 minutes on 8 workers): every measured number is that of the first, on all 752 refit lines; no check failed, so no retry ran. The numbers below stand.
  **It still shows no pair, no partial label pool and no failed check on real records;** these rest on the planted records. Two real retries run by hand by the builder reach the first refit's S to 1e-6.

**During the run nobody may change or add a file under** `experiments/quantify_shape_uncertainty/`, `experiments/tell_missed_from_ambiguous/`, `experiments/fit_space_time_shapes/parallel.py` or `solvers/bem_inverse/`: the next part would refuse the folder.

**Readings fixed in the code, accepted by me** (rows 14 to 28 of "My choices"). **One fault of the dry run:** the first launch stopped at the end of its first part, on a clash of two state keys; fixed with a test (`be24fbe6e`), relaunched, no refit lost.

**Check D's list is frozen:** [`d_list.json`](../../../../results/shape_uncertainty/2026-12-25_freeze/d_list.json), made from E2's committed tables alone (`labels.json`, `fits.csv.gz`).
38 cases and 2,179 ends: FEW 20 cases and 160 sampled ends; MIDDLE 15 and 1,693; MANY 3 and 326. SHA-256 `e6cb67e7032e0bfb303fed0a17feec02ba17afa87fac493195546983a905f5dd`.
I made the FEW sample twice, with the builder's function and with my own script written before I saw it: the same 160 ends. The launcher refuses a list that the rule does not give.
**The 11 one-start cases are found by the code's rule on E2's table** (an end without which no two passing areas differ): the 11 named above, 12 ends, since FEW 116 has two; none in the other 233 labelled cases.

## Run budget

**Measured in the dry run, priced on the counts of E2's committed tables.** A refit in A: 0.6 to 0.8 s, 81 to 105 factorisations at the fit's resolution and 5 at twice it. E2's label fits used 17.5 million factorisations and its rule 4.6 million.

| Part | Records | Seconds each | Factorisations each | Core-hours | Factorisations |
|---|---|---|---|---|---|
| Label ends in A | 16,975 (FEW 4,199; MIDDLE 7,070; MANY 5,706) | 0.61 to 0.82 | 81 to 105 | 3.4 | 1.62 million |
| The rule's other ends in A | 4,907 (FEW 1,209; MIDDLE 2,063; MANY 1,635) | 0.62 to 0.83 | 82 to 106 | 1.0 | 0.47 million |
| Local checks in A | about 480, at the dry run's 2.9 first members a case with ends | 2.2 to 2.6 | 290 | 0.3 or more | 0.13 million or more |
| Check C | 138 pools, a refit and its check each | 4.7 to 6.2 a pool | 620 to 800 a pool | 0.2 | 0.10 million |
| Check D, MIDDLE and MANY | 2,019 ends | 0.8 to 1.0 | 117 to 149 | 0.5 | 0.29 million |
| Check D, FEW | 160 ends, 67 of 75 development ends ran from both starts | 55 in the mean, 81 at most | 1,830 in the mean, 3,410 at most | 2.5 | 0.29 million |
| Local checks in D | about 27 | 2.8 | 350 | 0.02 | 0.01 million |
| **All** | | | | **about 8** | **about 2.9 million** |

- **Read it as a low estimate.** No refit in A needed a retry on development seeds, and a case with more groups needs more checks. The builder's range, each part at its cheapest and dearest data size, is 7.1 to 8.9 core-hours (`cost.json` in the dry run's folder).
- **A failed local check adds work that is not in the table:** one refit for each member of its group that has an untried start, and one more check. None failed on development seeds.
- **About an hour at 8 workers, 35 minutes at 14.** I time the first part before I quote more. **No stop on time.**
- Workers by plan 02's rule: 23 minus the other user's threads at the launch, at most 20; `nice -n 10`; one thread a worker; the memory guard. Local records about 150 MB; committed tables under 8 MB. Free disk was 20 GB at 15:20 UTC on 25 December.
- E2's local records of the 271 cases, which the refits start from, are on disk: 55,529 and 14,890 files.

## Code, commands and outputs

- **Code:** new folder `experiments/quantify_shape_uncertainty/`, with tests. E2's package is imported and not changed. `builder-opus` writes it on my briefs; I read it whole.
  Parts: the family and its fit; J, H and the probes; pools, groups and weights (pure functions of records); the rule read again (E2's own tables, imported); the spread; the report; a launcher like E2's.
- **Order:** code and tests; the dry run on development seeds; **the freeze commit with the measured cost**; Codex reviews that code (outcomes, grouping, weights, pools, the rule read again); the coordinator's go; one launch on the 271 cases; the report; `results.md`; the review of the results.
- **Run folder:** `results/shape_uncertainty/<launch date>_weigh_answers_and_measure_local_spread/`. Committed: one line a refit, the groups with H, the weights, the rule's tables, the spreads, check D's list and lines, the summary. Step records and J stay local with checksums.

```bash
# after the coordinator's go: the frozen list goes into the run folder unchanged and is committed, as the launcher requires
R=results/shape_uncertainty/<launch date>_weigh_answers_and_measure_local_spread
mkdir -p $R && cp results/shape_uncertainty/2026-12-25_freeze/d_list.json $R/ && sha256sum $R/d_list.json   # e6cb67e7...
git add $R/d_list.json && git commit -m "U1 and U2: check D's frozen list in the run folder" && git push
# detached, one launcher a folder, "already running, do not relaunch"; --test-seeds allows E2's labelled cases
setsid nohup nice -n 10 experiments/quantify_shape_uncertainty/launch.sh <launch date> <workers> --test-seeds >/dev/null 2>&1 &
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

- State, log, stop file and lock as in E2's launcher. Every part refuses uncommitted code. Nothing is tuned after the first candidate of a test case is seen.
- Parts, in order: `label_refits`, `rule_refits`, `settle`, `family_c`, `family_d`, `settle_d`, `tables`. Each begins with the checks of inputs, list and code, about 20 s on the 271 cases; a failed check starts nothing.

## My choices

| # | Choice | Why | Status |
|---|---|---|---|
| 1 | Candidates in the fixed 7-number family (option A) | The only one of the four with isolated minima on all six development cases | Accepted, as a restricted reading of q |
| 2 | Every passing end is refitted | Cheap; no rule for representatives | Accepted |
| 3 | Minimum: predicted further drop at most 1e-6 | One number, the same in any coordinates; development ends reach 1e-9 | Accepted; now at both resolutions, with the small-step check |
| 4 | Same candidate: within 0.1 standard deviations | Development ends agree to 1e-4 | Accepted; the order of grouping fixed by the review |
| 5 | w2 as the reading of "a rival with weight above 0.05" | Treats the candidates alike | Accepted; second weight and odds beside it |
| 6 | Trust by 16 probes at 2 standard deviations, rise within 0.5 to 2 | Direct; it found FEW seed 1 (27.9) and passed the other five | Accepted; the 4 end points now count too |
| 7 | One growth factor for both held spreads | They are equal by algebra | Accepted; both spreads are now given |
| 8 | A case is unresolved on one failed refit | My reading of the coordinator's first change | **Replaced by the review:** a pair found counts also in a partial pool; "no pair" needs every end |
| 9 | The edge: a refused trial in the last step, or a slowest point below 0.05 | Development stalls have 0.014 or less, candidates 0.4 to 0.7 | Kept; a stall alone is no edge |
| 10 | A second version of the rule that measures more on a wide valley | Row 3 | **Struck by the review** |
| 11 | A partial pool: the rule answers as E2's did | The rule must always answer | Kept by the review, for any partial pool |
| 12 | The small-step check at 0.1 standard deviations, with 1e-6 | The review asks for small local steps and the stop tolerance; the sizes are mine | New, mine |
| 13 | The support flag at 2 standard deviations from an edge | The review asks for a flag; the distance is mine | New, mine |
| 14 | A small-step point that is not allowed or not solved is counted and decides nothing | The check needs S there; the count of missing points is in the summary | The builder's, accepted by me |
| 15 | A group outside the simulation's support has weight 0 there; a pair with it still counts, as row 2 | A pair found is a fact; the density only weighs it | The builder's, accepted by me |
| 16 | Check C is one refit from A's best candidate, with c_2 = 0 at the start | Both starts of an end would be that one point | The builder's, accepted by me |
| 17 | Check D is read under the flat density only | The other two are defined for the 7 numbers of A | The builder's, accepted by me |
| 18 | "Rests alone": an end without which no two stored passing areas differ | It gives the 11 cases on E2's table, 12 ends | The builder's, checked by me |
| 19 | A candidate's gap is taken from the lowest S among the candidates at that resolution | At twice the resolution a member can lie 1e-9 below the first member | Mine, after the dry run |
| 20 | Settling in rounds: every first member checked; the members of a failed group retried from their untried start; then again | The plan's retry, carried to the checks that come after the refit | Mine, on the review's item 4 and the coordinator's wording |
| 21 | A failed group is rejected whole; its other members are not checked one by one | They lie within 0.1 standard deviations of the first member | Mine, kept from the first code |
| 22 | The inputs are checked against E2's committed `local_records.sha256`, beside the passing names of its tables | The strongest check that exists of E2's local records | Mine |
| 23 | The frozen list's SHA-256 is a constant in the code, required with test seeds | It ties the run to the freeze | Mine |
| 24 | Trusted tables of the rule leave out empty pools and count them beside | An empty pool has no candidate to trust | Mine |
| 25 | "Fallback" means a partial pool; empty pools stay in the tables without the fallback rows | The plan's two words | The builder's, accepted by me |
| 26 | An end whose retry fails keeps the check's reason; the retry's outcome stands beside it | The check is why it is no candidate | The builder's, accepted by me |
| 27 | A FEW sample in D has the class "no pair found", never "no pair" | A sample is never complete | The builder's, accepted by me |
| 28 | The tables also refuse unless E2's failed-call and unknown-work tables are reproduced exactly | The same guard as for E2's rows and costs | The builder's, accepted by me |

## Left out

- U3 to U8, and E3 and E4 of the old list.
- End-point searches with constrained refits, and coverage counts.
- Refits of failing ends, new starts, any new search.
- Option B on the test cases. The development numbers above stand for it.
- Check D on every FEW end: cut by the coordinator's second decision.
