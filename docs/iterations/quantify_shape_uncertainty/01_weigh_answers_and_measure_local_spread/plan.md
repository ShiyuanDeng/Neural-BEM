# Plan: weigh the answers of E2's cases and measure the local spread (U1 and U2)

**Written on 25 December 2026 by `investigator-fable`, on the coordinator's [brief](../brief_investigator_fable.md) (`e8cae2d8b`).**
It plans U1 and U2 of the user's instructions (`../source_experiment_instructions.md`, local only) with their names: q, p, N, F(q), sigma, S(q), J, H, C, c95(k), answer.
**Not TG-002**: E2's simulated line array, by the user's source. **No fit, refit or derivative has been run on any of E2's 271 labelled cases.** Seeds below 100 are development seeds; everything measured so far is on them.
**One point needs the coordinator's decision before the run: what an "answer" is.** See "The decision asked".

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
| Everything under "My choices" | `investigator-fable`, for the coordinator's decision |

## What I checked in E2's stored fits (no refit)

The coordinator's four points, checked in `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/` and in the code:

1. **Most stored states are not at a minimum: confirmed.** 17,230 fits pass; 15,736 stopped on the discrepancy rule. In the 271 labelled cases: 16,975 pass, in 168 cases (103 are stuck and have none); 15,496 stopped on the rule.
   The rule's own pool: 4,907 of 14,890 fits pass (3,336 starts, 1,571 finite changes); 4,460 stopped on the rule.
2. **No derivatives are stored: confirmed.** A record holds the end state, its misfit and its work.
3. **p is 8 in one step, but a fit does not stay in one 8-number family.** The last stage moves 7 normal-move harmonics (`update_modes=3`: a0, a1 to a3, b1 to b3) and log permittivity. The warm-up moves 3 and log permittivity.
   The outline is stored with 17 complex numbers (band 2M+2 = 8), and every accepted step draws the 7 harmonics anew on the new outline. So the end of a fit depends on its path. This decides the plan; see the development seeds.
4. **The `checks/` scripts are not here.** I wrote what I needed.

**My first look at the stored misfits, named here and used for nothing:** the coordinator's count holds (of the 38 ambiguous cases, the nearest state 1.3 apart in area from the best lies more than 9.21 above it in 14, within in 21, none in 3).
Against the lowest stored passing S of its case, a passing state lies above 3.84 in 63% (FEW), 55% (MIDDLE) and 39% (MANY) of states, and above c95(8) = 15.51 in 2%, 8% and 15%.
Eleven ambiguous cases rest on one start of 200: MIDDLE 107, 108, 136, 148, 163, 168, 178; FEW 114, 116, 118; MANY 350.

## What the development seeds showed (25 December, six cases, 208 passing ends)

Seeds 0, 1 and 2 of the throwaway run `2026-12-23_dry_run_series_budget_throwaway` (40 starts a case): FEW 0 and 1 (both ambiguous by E2's rule on their 40 starts), MIDDLE 0 and 1, MANY 1 and 2.
Scripts: `experiments/quantify_shape_uncertainty/development_checks/`. Outputs: `results/shape_uncertainty/2026-12-25_development_checks/`. Commands at the end.

**1. The solver's J is exact** (one state, MIDDLE seed 0). Against central differences of F along the slider's own step, the worst column differs by 3.6e-4, 3.6e-6 and 7.5e-9 at steps of 1e-4, 1e-5 and 1e-6 m.
At twice the resolution J differs by 4e-14. One J takes 0.1 s.

**2. The brief's refit does not lead to one minimum.** I refitted every passing end with the default method's last stage, discrepancy stop off (`gaps.py`'s setting, permittivity free): 1.35 s a state.
- Every refit ends where its own 7 harmonics can do no more: the predicted further drop of S is 1e-10.
- **But the ends of one case are different states with different S:** MANY seed 1, 84.18 to 95.34 at areas within 1.6%; MIDDLE seed 0, 36.84 to 49.84; FEW seed 0, 12.43 to 31.40.
- **They are not minima of one model.** With one more harmonic the predicted drop is 0.6 to 21. The outlines of the lowest and the highest S of a case lie 2.6 to 10.7 mm apart, at a radius of 25 to 30 mm.
- So S after such a refit still carries 10 units or more of path. A weight exp(-S/2) would mostly measure the path. A side reached by one start would be judged by one path, and so understated.

**3. In one fixed family of outlines the ends fall onto one minimum.** The family: `z(t) = c0 + r e^{it} + c_-1 e^{-it} + c_-2 e^{-2it}`, r real. Seven numbers: centre (2), radius, ellipse part (2), three-lobed part (2).
On a circle they are exactly the fit's 7 normal-move harmonics. With log permittivity, p = 8. I minimised S in it with a plain damped Gauss-Newton loop and the solver's exact derivative.
- **All 208 ends reach one minimum a case**: S agrees to 1e-8, and the ends lie within 1e-4 standard deviations of each other. In the mean of a case: 3 to 5 steps, 41 to 63 solves, 0.5 to 0.8 s.
- **The family's J agrees with central differences of F** (three states): the outline columns to 1e-8 at a step of 1e-6 m, falling with the square of the step. The permittivity column agrees to 2e-6: my test code used a one-sided step there. The run uses a central one.
- **Both FEW cases, ambiguous by E2's rule with stopped ends 1.96 and 2.38 apart in area, have one answer.** The stopped ends sit at different places of one wide valley.
- **The 9-number family that the objects were drawn from** (with c_2) gives one minimum too on MIDDLE and MANY, 0.7 to 2.6 lower in S. Its weakest direction is far weaker: smallest scaled eigenvalue of H 3e-4 to 1e-3, against 0.05 to 0.23.
  **On FEW none of its 75 refits reaches a minimum.** In seed 0 all 37 run to one outline with a cusp, 1.4 lower in S, at the edge of crossing itself; one direction there is blind (a slide along the outline). Seed 1: 35 end with a smallest eigenvalue of 1e-9, 3 cannot start.

**4. Spread and linearity at those six minima** (7-number family; the truth read on development seeds only):

| Case | N | S at the minimum | 95% half-width of log area | Correlation, area and permittivity | Growth | Rise at 2 sd over the predicted, 16 probes | True area inside |
|---|---|---|---|---|---|---|---|
| FEW 0 | 20 | 11.56 | 0.100 | -0.97 | 4.2 | 0.88 to 1.29 | yes |
| FEW 1 | 20 | 10.07 | 0.168 | -0.98 | 5.4 | 0.94 to **27.9** | yes |
| MIDDLE 0 | 40 | 30.43 | 0.029 | -0.89 | 2.2 | 0.95 to 1.04 | yes |
| MIDDLE 1 | 40 | 28.46 | 0.032 | -0.81 | 1.7 | 0.94 to 1.59 | yes |
| MANY 1 | 80 | 84.67 | 0.019 | -0.75 | 1.5 | 0.96 to 1.04 | yes |
| MANY 2 | 80 | 67.51 | 0.015 | -0.62 | 1.3 | 0.96 to 1.03 | yes |

- The stored passing ends lie from 1.5 below to 19.8 above that minimum (median 5.5 to 7.6 a case): 162 of 208 above 3.84, 8 above 15.51. Two lie below it (MIDDLE seed 1): a stored outline has 34 numbers, the family 7.
- **Six cases are not a result.** They fix the method and its costs.

**5. The start of the refit.** Two starts were tried, both without a solve; from both, every end reaches the same minimum.
- **The stored outline cut to the family's orders:** S at the start is 77 to 625 in the median of a case, against stored values of 10 to 100.
- **The family outline nearest to the stored one** (closest points, then least squares, repeated): S at the start is 0.4 to 45 above the stored S in the median; 3 to 5 steps, 40 to 57 solves, about 1 s a state with the search for the outline.
  For 5 ends of FEW seed 1 that outline is not an allowed state; the cut one is.
- **A stored end can lie far from the family:** its gap to the nearest family outline is 0.6 to 2.7 mm in the median of a MIDDLE or MANY case and 4 mm on FEW; at most 10 mm and 11 mm. The radius is 25 to 30 mm.
  A FEW end of area 9.4 cm2 passes with S = 14.4; its answer has area 21.5 cm2 and S = 10.1. With 20 data, 34 stored numbers can fit much that 7 cannot.

## The decision asked

**What is an answer?** The source defines it as "a local minimum of S that passes the data check" and assumes one family of p unknowns. The stored fits have no such family.

| Option | What it is | For | Against |
|---|---|---|---|
| **A (my proposal)** | The minima of S in the fixed 7-number family, reached from each passing end | One model for every state and case; isolated minima, shown on 208 ends; p = 8 as in the update; cheap | A new small fit in `experiments/`; the family leaves out c_2; a stored end that passes with an outline far from the family is replaced by its answer |
| B | The brief's refit: default method, stop off, each end in its own 7 harmonics | No new fit code | The ends are path dependent by 10 units of S or more; weights would compare paths |
| C | The 9-number family of the truth | No model error in this simulation | A weak direction on MIDDLE and MANY; on FEW it runs to a cusp, H is singular and the local formula fails |

- **Under A nothing in `solvers/` changes.** The loop calls `modal_muller.forward_solve` and the solver's reciprocal derivative with its own coefficient directions.
- **Rule 1 of the source** asks for H "in the normal-move harmonics" and forbids a covariance of stored Fourier coefficients, because points can slide. In the 7-number family the start-point shift is fixed and no other slide exists.
  I check this at every answer: the 7 directions must give 7 independent normal moves (rank of their Gram matrix). All spreads are reported as normal moves, area and permittivity. **This is my reading of rule 1; it needs the coordinator's yes.**
- **C is run as a check under A**, from each answer on MIDDLE and MANY: its S and area beside A's. A difference in area above A's 95% half-width is reported as model error.

## Definitions (under option A)

- **q**: the 7 outline numbers in metres and log permittivity. **p = 8**, so c95(p) = 15.51. N = 20, 40, 80.
- **S, sigma**: E2's M and its known eta. The data check is E2's: valid, and S at most c95(N) at the fit's resolution and at twice it.
- **Answer**: a state where the predicted further drop of S, `g^T H^-1 g`, is at most 1e-6, H is positive definite, and the state passes the data check.
  That number is also the squared distance to the minimum of the linear model, in standard deviations. Reached from a stored passing end of the case.
- **Same answer**: two such states whose distance in the lower one's H is at most 0.1 standard deviations. The results give the largest distance inside an answer and the smallest between two (development: at most 1e-4 inside).
- **Differ**: E2's rule, unchanged: areas 1.3 apart.
- **H = J^T J / sigma^2**, no damping, no scaling. **C = H^-1**. No weak prior is added: a singular H is reported as not trusted.
- **Weight**: `log w = -S/2 - 0.5 log det H + log prior(q)`, normalised over the answers of the case. All answers of a case live in one space, so one prior density serves them all.
- **Three priors** (mine, except the first):
  1. **The source's simplest** (in my reading of it), the main one: flat in each of the 7 outline numbers within 30% of the answer's mean radius, flat in log permittivity over E2's 4.2 to 60. On a circle each number is the amplitude of one normal-move harmonic.
     The mean radius is that of the circle of the same area. A larger answer gets a lower density, by its radius to the power 7.
  2. **Flat in the family's own numbers** in metres, flat in log permittivity. The prior cancels between answers.
  3. **The distribution the objects were drawn from**: centre, radius, ellipse and three-lobed parts and permittivity uniform over `line_scene.py`'s ranges, without c_2. An answer outside them has weight 0.
  **The common measure** of all three is the volume of the 7 outline numbers in metres, times log permittivity. H is formed in the same numbers.
- **w2 of a case**: over all pairs of answers that differ, the largest value of the smaller weight of the pair; 0 without such a pair. "A rival with weight above 0.05" means w2 > 0.05.
- **Trusted local formula** (mine), at one answer: 16 probes, 2 standard deviations each way along the 8 principal axes. Trusted when every probe is an allowed state, none lies below the minimum, and each rise is between 0.5 and 2 times the predicted 4.
  Also required: 1.96 standard deviations of every normal move stay within 30% of the mean radius, and of log permittivity within 4.2 to 60.
  Four more probes test the 95% end points of log area and log permittivity. **Every table is given twice: all cases, and cases whose answers are all trusted.** FEW is always shown apart.

## Part A: from stored ends to answers

- **Which states:** every passing end, no representatives: the 16,975 of the label searches and the 4,907 of the rule. No choice of states, so nothing to tune. Failing ends are not refitted: E2's pool is its passing states.
- **Start of a refit:** the family outline nearest to the stored outline; where that is not an allowed state, the stored outline cut to the family's orders. No solve. Then the damped Gauss-Newton loop on S. The record says which start was used.
- **Grouping before the refit:** E2's, unchanged: a case is ambiguous when the extremes of its passing areas are 1.3 apart. No label changes.
- **Grouping after it:** "same answer" and "differ" as defined. Counted for each case: answers, differing pairs, refits that did not reach a minimum, refits that end on the edge of the allowed outlines, minima that fail the check, and refits whose area ends 1.3 away from their stored end.
  For every end: its gap to the nearest family outline. For the 11 one-start cases: the whole path of that one start.
- **Checks at every answer:** J against central differences in all 8 columns (flag above 1e-6); S and H at twice the resolution; the rank of the normal moves; the 20 probes; option C from that answer.
- **The source's five rules:** H as under "The decision asked" (rule 1). Every refit, probe and check records its factorisations and right-hand sides (2). E2's validity test checks self-crossing at 512 points before a state counts (3).
  Both of E2's resolutions are kept, and the weights are computed at both (4). Every result comes with its count (5).

## Part B: U1 read-outs

1. **Answers a case**, by E2's label and data size: one answer; several, none differing; differing answers.
2. **Weights** of every answer under the three priors; odds of the best against the second best; w2.
3. **The labels read again** (step 4): of the cases labelled ambiguous, how many have w2 above 0.05, between 0.01 and 0.05, at most 0.01, or no differing pair. Per data size, per prior, and how many readings change between priors.
4. **The rule read again** (step 5), at 10, 20 and 40 starts: its passing ends are refitted and weighed among themselves. It answers "measure more" when two answers with weight above 0.05 differ. The rest of E2's table is unchanged.
   Reported as E2's tables: against E2's labels as committed, and beside them against the labels read with weights. **Both are descriptive.**
5. **S - S_min** (step 6): for every stored passing state and every answer, against 3.84 and 15.51. S_min is the lowest answer of the case. A stored state can lie below it; those are counted.
6. **Cost of the rule read again:** E2's own fits, plus its refits, plus the solves of J. The probes and checks are on their own line. Prices as in E2, unchanged.

## Part C: U2 read-outs

At the answer with the lowest S of each case (168 cases at most); all other answers beside it.
1. **Band:** standard deviation of the normal move at 512 nodes, from C and the 7 normal moves.
2. **Whole-curve multiplier** from the level-crossing formula, and its check by 20,000 draws from C: the share of draws whose whole outline stays inside, at the formula's multiplier and at 1.96.
3. **Standard deviations of log area and log permittivity, and their correlation.**
4. **Growth factors.** With the other quantity held exactly, both grow by the same factor, 1/sqrt(1 - correlation^2): reported once. Beside it: the growth of the permittivity's spread against a fully known outline.
5. **Per data size:** the 95% half-width of log area next to log(1.3) = 0.262, and how often the whole 95% range spans 1.3 (half-width 0.131 or more). The same by E2's label.

## Readings, fixed before the run

**The source gives expected outcomes, not pass lines. None of these is a test of E2's rule.**

| Reading | From |
|---|---|
| U1: "Many passing rivals sit far above S_min + c95(p) and carry weight below 0.01. Some ambiguous labels become one answer. The middle-group score of the rule changes." | The source |
| U2: "Half-width of log area of a few percent when N is at least four times p, against 26%. Multiplier near 3. Strong negative correlation." | The source |
| An ambiguous label "becomes one answer" when the case has no differing pair, or w2 at most 0.01 under all three priors | Mine |
| **For U4:** of the 11 ambiguous cases that rest on one start, how many keep w2 above 0.05 under all three priors. None: the rare second sides carry no real weight in this family. One or more: they do, and U4 has a reason | Mine |
| "A few percent" holds for a data size when the half-width is below 0.10 in 90% of its trusted answers | Mine |
| The multiplier holds when the draws stay inside in at least 94.5% at an answer; counted over answers | Mine |

**What I expect, written before the run:**
- Most cases have one answer, also most of those labelled ambiguous on FEW. Where E2 saw areas 2 or more apart on MIDDLE and MANY (seed 117 MIDDLE, 4.7), I expect separate answers.
- Half-widths of 1% to 4% on MIDDLE and MANY, 10% to 20% on FEW. The local formula will be not trusted in a good share of FEW.
- The rule read again will call fewer cases "measure more" than E2's labels do. That says what a weight does to E2's reading; it does not say the rule got worse.

## Limits on what it can show

- **E2 is closed.** No label, answer or pass line changes. The cases have all been seen, so this is a second reading, not a test. Coverage is U5.
- **The answers are those of the 7-number family.** The objects have one more pair of numbers (c_2). The check with option C bounds that on MIDDLE and MANY, not on FEW.
- **So a label can change for two reasons:** the weight, or the family. E2's fit can pass with outlines that the family does not hold. The results keep the two apart: answers counted first, weights after.
- **Only what E2's starts reached is weighed.** An answer no passing end leads to is not there. Weights say nothing about answers not found.
- **Weights depend on the prior.** Three are given. The local formula assumes a valley of Gaussian shape; the probes say where that fails.
- **One noise draw a case.** The truth is read by the report only, to describe: the area of each answer over the true area, and whether the heavier of two differing answers is the nearer one.

## Run budget

- **Refits:** 21,882 states at about 1 s and 50 solves (development): about 6 core-hours and 1.1 million factorisations. E2's label fits used 17.5 million and its rule 4.6 million.
- **Per answer:** 36 probe and check evaluations (180 solves), twice the resolution (15), option C (about 100 to 400). The number of answers is not known; at 1,500 it is under 1 million solves.
- **At 14 workers: under an hour.** I time the first cases before I quote more. **No stop on time.**
- Workers by plan 02's rule: 23 minus the other user's threads at the launch, at most 20; `nice -n 10`; one thread a worker; the memory guard. Local records under 200 MB; committed tables under 5 MB. Free disk was 16 GB at 14:11 UTC.

## Code, commands and outputs

- **Code:** new folder `experiments/quantify_shape_uncertainty/`, with tests. E2's package is imported and not changed. `builder-opus`, restarted fresh, writes it on my brief; I read it whole.
  Parts: the family and its fit; J, H and the probes; answers and weights (pure functions of records); the rule read again (E2's own tables, imported); the spread; the report; a launcher like E2's.
- **Order after the go:** code and tests on development seeds; a dry run on development seeds; the commit is frozen; one launch on the 271 cases; the report; `results.md`; then the review.
- **Run folder:** `results/shape_uncertainty/<launch date>_weigh_answers_and_measure_local_spread/`. Committed: one line a refit, the answers with H, the weights, the rule's tables, the spreads, the summary. Step records and J stay local with checksums.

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
```

- State, log, stop file and lock as in E2's launcher. Every part refuses uncommitted code. Nothing is tuned after the first answer of a test case is seen.

## My choices

| # | Choice | Why |
|---|---|---|
| 1 | Answers are minima in the fixed 7-number family (option A) | The only one of the three with isolated minima on all six development cases |
| 2 | Every passing end is refitted | Cheap; no rule for representatives |
| 3 | Minimum: predicted further drop at most 1e-6 | One number, the same in any coordinates; development ends reach 1e-9 |
| 4 | Same answer: within 0.1 standard deviations | Development ends agree to 1e-4; separate minima of a Gaussian valley lie standard deviations apart |
| 5 | w2 as the reading of "a rival with weight above 0.05" | Treats the answers alike; it is E2's rule applied to the answers above a weight |
| 6 | Three priors, the source's as the main one | The brief asks for two or more; the third is the true one of this simulation |
| 7 | Trust by 16 probes at 2 standard deviations, rise within 0.5 to 2 | Direct; it found FEW seed 1 (27.9) and passed the other five |
| 8 | Growth factor reported once | With the area held exactly, the two factors are equal by algebra |
| 9 | The reading for U4 on the 11 one-start cases | The source makes U4 depend on it |

## Left out

- U3 to U8, and E3 and E4 of the old list.
- End-point searches with constrained refits, and coverage counts.
- Refits of failing ends, new starts, any new search.
- Option B's numbers on the test cases. The development numbers above stand for it.
