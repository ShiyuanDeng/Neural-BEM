# Assessment: what to borrow from Fourier shape tracking

Written 20 December 2026 by `investigator-claude` (Fable 5.2), under the [plan](plan.md).
It assesses the user's doc, [Fourier shape representations in motion capture](source_fourier_shape_representations_in_motion_capture.md).
**Reading and six small numeric checks on saved records only. No solver ran, no fit ran, and nobody's code was fetched.** No paper was read again, so the doc's "not found" claims stand unchecked.
Every idea is judged by the standing objective: the image error or area error of the recovered material map.

## Answer

1. **On our two static lines, none of the doc's filter ideas lowers the image or area error.** A filter gains from new data in each frame and from a rule for how the state moves between frames. Our stages refit the same, growing data of one fixed shape, so the fit already holds what a filter would carry.
2. **The doc's link to our solver is right as algebra and wrong as a description.** Its equation 11 holds for our step with a different prior (check 2). But our damping weighs a thousandth of the data or less and starts afresh in every stage, so it states no trust (check 3). And the default update does not keep equal spacing along the curve, so the stored coefficients of two fits cannot be compared one by one (check 4).
3. **The ideas become real once there are frames, and our records already hold one set.** The measured nested target was scanned from eight transmitter positions 45° apart, and we used them one at a time. Seen from the target, that is a target turning between frames.
4. **There the saved maps show a large effect (check 5, read after the scores).** Each view alone puts the rod 13 to 24 mm too far along its own line of sight and within 1 mm across it. Joined over the eight views, our fit's centre is 0.9 mm off, and its image error falls from 1.069 to 0.566. Under the same joining the fit goes from last to first of the four training-free methods; the trained network stays ahead at 0.300.
5. **Top-ranked: a few frames of a turning target, joined with one trust level per direction.** It is the doc's main suggestion in its simplest case: rigid motion by a known angle, range not trusted, cross-range trusted. It serves the several-body line. Its first test is proposed in [activity 02](../02_join_views_of_the_measured_nested_target/plan.md) and needs the user's word.
6. **Changing the problem: one small change is worth asking the user about, from one view to a few views of one turning target.** Tracking a deforming object is not: it needs a first frame the static fit cannot supply at contrast 13.3, and we hold no measured data for it.
7. **Plan 02 fits the view in one rule only: a stage should not hold less data than the start it is given.** No trust carried between stages would have kept plan 02's lost starts, because their outline was never earned from data.

## The doc's statements about our solver

Each row names the place in the A1 to C12 chain of the [information chain](../../../reference/inverse_information_chain.md) and whether the code is on the default path.

| The doc says | What the code does | Where |
|---|---|---|
| "The sensitivity of the data to the coefficients plays the role of H" | **The unknowns are not the stored coefficients.** B6 to B8 build the Jacobian for 2M+1 normal-move harmonics along arclength, plus the logarithm of the contrast. The slider turns those into a coefficient change, with a new matrix at every accepted curve. A full-catalog stage stores 770 real numbers and moves 23 to 183 | [`fit_stage.linearize`](../../../../solvers/bem_inverse/fit_stage.py#L142), [`SliderUpdate.prepare`](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92). Default path |
| "The damped step and the Kalman update are the same formula" with the identity metric (equation 11) | **True with another prior.** C9 solves with the metric `D`, the diagonal of `H_GN` with a floor of 1. That is a Kalman update whose prior covariance is `D` inverted over the damping: each coordinate is trusted in proportion to how well the data sees it (check 2) | [`damping_matrix`](../../../../solvers/bem_inverse/c9_lm.py#L42), [`solve_proposal`](../../../../solvers/bem_inverse/c9_lm.py#L49). Default path, and the several-body fit uses the same two functions ([`region_fit.propose`](../../../../solvers/bem_inverse/region_fit.py#L230)) |
| "Damping is a statement of how much the starting shape is trusted" | **Ours states almost none.** It starts at 0.001 in every stage, falls by 0.3 after each accepted step and rises tenfold on a retry. In 6,445 saved accepted steps its median is 0.00009 and it is at or below 0.001 in 86% (check 3). What limits a step is the loss test: 37% were halved at least once, and a clip set 9% | C9 and C12: [`fit_stage`](../../../../solvers/bem_inverse/fit_stage.py#L254), [`scheduled_damping`](../../../../solvers/bem_inverse/c12_iteration.py#L10), [`control_step`](../../../../solvers/bem_inverse/geometry_update_methods/__init__.py#L5), [C11 test](../../../../solvers/bem_inverse/fit_stage.py#L407). All default. The Hanke rule and the `agreement` rule are not |
| "A filter replaces the single number with one trust level per coefficient" | **We already have one level per coordinate; what is missing is memory.** Nothing but the curve and the contrast passes from stage to stage | [`runner.fit`](../../../../solvers/bem_inverse/runner.py#L200). Default path |
| "Storing the curve with equal spacing along its length pins the parameter" | **The default does not store it that way.** The slider asks that the relative speed change of a step be even, so it keeps whatever unevenness the curve had. Between stages `resize` pads or crops coefficients with no refit. Over the saved steps the largest speed along a curve is 1.29 times the smallest at the median and up to 18 times (checks 3 and 4) | Geometry update: [`slider`](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L152), [`resize`](../../../../solvers/bem_inverse/continuation/geometry.py#L44). Default. The `spectral` update, which does reset arclength, is not |

**What follows for a filter on our curve.** Plan 02's kite recovered to 0.09% area error from a disc, yet its stored coefficients differ from the truth's by 51% of the radius, and by 14% after the best shift of the start point (check 4). So a covariance per stored coefficient has no fixed meaning here. A filter would need the parameter pinned first, or a state in normal-move coordinates that is carried along with the curve.

**Damping and a prior are different in kind.** Damping is tied to the current curve and fades as the fit converges, so it does not move the answer. A Kalman prior is tied to the predicted curve and stays, so it pulls the answer towards the start. Equation 11 equates one step, not the fit. (The iterated Kalman update is a Gauss-Newton fit of data misfit plus prior misfit: Bell and Cathey 1993, quoted from memory.) From our one centred start, a disc 1.6 to 5.7 times the target's area, a prior at the start would pull the wrong way.

## The ranking

Ranked by what each idea could change in the image or area error.

| Rank | Idea | Single-object line (TG-002) | Several-body, single-view line | Cost | First falsifiable test | Verdict |
|---|---|---|---|---|---|---|
| 1 | **Frames of a moving target, joined with trust per direction** (the doc's experiment, rigid case) | Little: its 24 source-receiver pairs already surround the target | **The range error of every training-free method on the measured nested target.** Saved maps joined: 1.069 to 0.566 | Small. Joint fits of rows we hold; no change under `solvers/` expected | [Activity 02](../02_join_views_of_the_measured_nested_target/plan.md), proposed. Check 5 is its paper version | **Ask the user** |
| 2 | **Carrying trust from stage to stage** | None from the centred start: with the true contrast supplied, 1 of 10 recovers at 13.3. Could keep a near start; not tested | The same step, in one or two stages | None for the limiting case; a true prior needs a change in `fit_stage` | Hold the contrast through the warm-up and ladder on plan 02's lost starts: about 10 fits | **Not now.** Only if a source of near starts appears |
| 3 | **Tracking a deforming object from a known first frame** | Would keep 13.3 cases that the cold fit loses, if frames differ by about 2% area error or less | None shown | A new synthetic data set; a schedule that skips the ladder | Moved-truth starts on TG-002 data: about 63 fits | **Do not change the problem for it** |
| 4 | **One trust level per coefficient inside the step** | None | None | A change on the default path | Checks 2 to 4, done | **Do not build** |
| 5 | **A prediction model per harmonic** | None: nothing moves | The similarity rule is what joins the frames of rank 1 | None | None of its own | **Folded into rank 1** |

## Idea by idea

### 1. Frames of a moving target, joined with trust per direction

**What the doc proposes.** "A sequence of scans of a moving or slowly deforming object, with each frame's inversion started from the predicted coefficients and damped by the predicted uncertainty."

**We hold such a sequence, measured.** FoamDielInt is a 31 mm rod of permittivity 3 inside an 80 mm foam cylinder. It was scanned at 5 GHz from eight transmitter positions 45° apart, 241 receivers each. [Activity 37](../../recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/results.md) fitted each row alone. Turning the transmitter is turning the target, so the eight rows are eight frames of a target that turns by 45°. The doc's similarity rule predicts such a turn exactly.

**What each frame alone gets right and wrong.** The fit finds a body of the rod's size and material in all eight views, within 1.0 mm across the line of sight and 13.3 to 23.7 mm too far along it. That is a state known well in one direction and badly in the other: the case for one trust level per direction.

**What joining does, from saved maps and records only (check 5).**

| Reading | Each view alone | Joined over eight views |
|---|---|---|
| Rod centre, our fit | 13.3 to 23.7 mm off | **0.9 mm** (mean of the eight centres); **0.7 mm** (cross-range only) |
| Rod centre from two views 90° apart, cross-range only | | 0.3 to 1.3 mm |
| Image error, our fit | 1.069 | **0.566** (maps averaged); 0.588 (one disc at the joined centre) |
| Rod area error, our fit | 1.400 | 0.677 (maps averaged); **0.223** (one disc) |
| Whole-target area error, our fit | 0.911 | 0.278 (maps averaged); 0.819 (one disc, no foam) |
| Image error, GauGal / MR-CSI / BIM | 0.850 / 0.856 / 0.953 | 0.692 / 0.706 / 0.863 (maps averaged) |
| Image error, the trained April network | 0.379 | 0.300 (maps averaged) |

**Slide figure of check 5, preliminary:** [check5_joined_views_foamdielint.png](figures/check5_joined_views_foamdielint.png), drawn from saved maps and records by [plot_joined_views.py](plot_joined_views.py).

- **The order among training-free methods turns over.** Alone, our fit is last of four. Averaged over eight views it is first. Its single-view answer is sharp and wrong in one direction only, so joining repairs it; the pixel maps are smeared along range and gain less.
- **The trained network stays ahead.** And a map of the published rod alone, with no foam, scores 0.475: no rod-only answer can go below that. Our 0.566 and 0.588 are near that floor. Going under it needs the foam.

**What this does not show.**

- **It is a reading after the scores**, on rows scored on 2 December. Averaging maps was fixed in no plan.
- **Averaging is not a joint fit.** MR-CSI, BIM and GauGal can take all views at once and were not run that way. Their averaged maps understate them.
- **The mean cancels by symmetry.** The rod sits 5 mm from the centre the transmitters circle, so eight equal range errors cancel whatever their cause. The cross-range reading does not lean on that: two views 90° apart already give 0.3 to 1.3 mm.
- **The cause of the range error is not known.** Activity 37 left two readings open: the foam delays the rod's wave, or one view does not fix range. Its rows also differ from the release's in transmitter radius.
- **It is the classical multi-view setting.** More views help every method. What is ours to test is whether a boundary fit gains more than the others, and whether it then draws the foam.

**Which line.** The several-body, single-view line. TG-002 gains little: its 24 pairs already surround the target.

**Cost.** Small. The rows and the eight single-view scenes are saved. `fit_regions` takes several observations ([`region_fit.py`](../../../../solvers/bem_inverse/region_fit.py#L362); not on the TG-002 default path).

**First falsifiable test.** [Activity 02](../02_join_views_of_the_measured_nested_target/plan.md): fit two, four and eight rows of FoamDielInt at once. It fails if the joint fit does not place the rod within 3 mm, or does not beat its own averaged maps.

### 2. Carrying trust from stage to stage

**What is carried today.** The curve and the contrast. The damping restarts at 0.001, and no Jacobian or covariance passes on ([`runner.fit`](../../../../solvers/bem_inverse/runner.py#L200), C12, default path).

**Why a filter adds nothing in a static fit.** A filter uses each frame's data once and then keeps a summary. Our stages keep the data itself. The four ladder stages fit 0.5 GHz, then add 0.75, 1.0 and 1.25; the full-catalog stages fit all 19 frequencies ([`RealOnlyPolicy.operations`](../../../../solvers/bem_inverse/real_only_policy.py#L87), default path). Carrying a summary of a stage into a stage that refits the same data counts that data twice.

**The one place data is dropped.** The warm-up fits 0.25 GHz alone, and the ladder then starts at 0.5 GHz without it. The exact way to "carry the warm-up's trust" is to keep 0.25 GHz in the ladder. That is a change of two policy fields, and it is a schedule question, not a filter.

**Evidence that forgetting hurts.**

- **Plan 02, check 6.** The first ladder stage fits 0.5 GHz alone at band 3 with the contrast free. Of 26 starts that were not the truth, it raised the area error in 21 and moved the contrast away from 13.3 in 21. Of the 12 that entered at 20% or less it raised all 12, by 1.1 to 2.4 times; six of those still ended within 5%.
- **The measured cylinder, 19 November.** A circle settled on all frequencies scored 36.6%. Returning to the low-frequency shape ladder "undoes it within one stage": 60.7% ([record](../../investigate_bem_stage_scheduling/03_compare_schedule_effects/results.md)).

**Evidence that trust would not rescue the benchmark.**

- **Supplying the true contrast does not rescue 13.3 from the centred start**: 1 of 10, the same as with the contrast fitted, and seven of nine get worse ([record](../../investigate_bem_stage_scheduling/04_adopt_warmup_and_supply_contrast/results.md)). A held contrast is a contrast prior with no spread, so no weaker prior can do better there.
- **The benchmark has nothing to trust.** One centred start, a disc 1.6 to 5.7 times the target's area. Trust in it holds the fit at the wrong place.

**Which line.** TG-002. The several-body fit has one or two stages and the same step.

**Cost.** None for the limiting case: `MaterialUnknown(held_stages=...)` holds the contrast in named stages ([`material.py`](../../../../solvers/bem_inverse/material.py#L19); off by default). A true prior on the shape needs a change in `fit_stage`: its penalty hook refuses to run together with a fitted contrast ([`fit_stage.py`](../../../../solvers/bem_inverse/fit_stage.py#L68)).

**First falsifiable test.** Plan 02's lost starts again, with the contrast held at 13.3 through the warm-up and the ladder: about 10 fits on the plan 02 driver. It fails if the area error still rises in the first ladder stage. **Not proposed now**: it would matter only for a source of near starts, and none exists.

### 3. Tracking a deforming object from a known first frame

**What it could show that the static problem cannot.** That a 13.3 case stays recovered from frame to frame, where the cold fit recovers 1 of 10.

**What plan 02 already says about it.**

- **A start at the truth is held**: 15 of 15, at 0.000%.
- **A start within 2.2% is held**: 3 of 3, entering at the ladder. Of the two from 7.8% and 9.2%, one recovered and one did not finish, at 54%.
- **A warm start must skip the ladder** (check 6). Entering at the full catalog was tested at the exact truth only.
- **2% is a small move.** For a disc of 40 mm radius, a shift of 0.6 mm is already 2% area error.

**Why not change the problem for it.**

- **The first frame.** At 13.3 the static fit cannot supply it, so it must be known from elsewhere. That is a monitoring problem, and it sets our weakest point aside.
- **No measured data.** Every frame would be simulated.
- **No gain where the cold fit works.** At contrasts 0.5 and 4 it recovers 19 of 20; a warm start saves time, not error.
- **The doc's own verdict.** A random walk "only smooths", and no deformation model beyond it has been shown to work.
- **The speed does not carry over.** The doc's 0.55 ms is a linear update with matched points. Our frame is a set of forward solves: a plan 02 fit started at the truth took 3 to 7 s to do nothing.

**First falsifiable test, if the user wants it.** Start from the truth moved rigidly, entering at the full catalog, on today's clean 13.3 data: shifts of 1, 2, 4 and 8 mm and turns of 5°, 15° and 45° on nine cases, 63 fits. It fails if the fit does not return from 2 mm. No new data is needed: for rigid motion, a frame started from the last answer is the same test as a moved start.

### 4. One trust level per coefficient inside the step

**Do not build.** The table under "The doc's statements" gives the three reasons:

- **Our metric is per coordinate already**, and scales with what the data sees.
- **A static fit has nothing to fill a carried covariance with** beyond its own data.
- **The stored coefficients are not a stable state** (check 4).

It would also change C9 on the default path of both lines.

### 5. A prediction model per harmonic

- **Similarity rule.** It is the engine of rank 1. For one static object it is the band-1 warm-up, which shifts and scales a circle; a `similarity` update exists and is not on the default path.
- **Decay per harmonic.** As a prior on a static shape it is a pull of fine detail towards zero. Our schedule already gives each stage a hard band limit M, which is that pull at full strength.
- **Random walk and fitted autoregression.** They need motion.

## Plan 02 and the filter view

| Plan 02 finding | What the view says |
|---|---|
| The fit held the truth from every entry point, 15 of 15 | No trust is needed there. On clean data the gradient at the truth is zero in every stage |
| Near starts were lost in the first ladder stage, with the contrast drifting | That stage holds less data than a near start stands for: one frequency (check 6). My reading, not tested: it lowers its loss by trading size against contrast |
| Band-3 and band-4 outline starts recovered 4 of 6 | Not explained by the view. Closeness is not one number, and the view offers no number either |
| The contrast ended between 15 and 66 in ten of the fourteen fits that missed | A prior on the contrast is the direct remedy. Its limit, a held contrast, is ready in the solver and untested from near starts |

**Would trust carried across stages keep the lost starts?** No, not trust earned from data. What a filter would carry into the first ladder stage is the warm-up's knowledge: one frequency, three shape numbers and the contrast. The outline of a band-3 or band-4 start came from the truth, not from data, so no carried covariance can vouch for it. Only an outside prior strong enough to overrule the stage's own data would hold it, and that is the same as skipping the stage. Plan 02's `truth` arm did skip it, and held 9 of 9.

**How fixing the material relates.** It is the contrast prior at its limit, and so the upper bound of what any contrast prior can do. From the centred start the answer is known: no rescue. From near starts it is open, and it is the first test of rank 2.

**The rule the view does give.** A stage should not hold less data than the start it is given was fitted to. The default breaks it once, when the ladder drops 0.25 GHz. A warm start breaks it whenever it re-enters the ladder. Rank 1 is the same rule read forwards: join the frames, do not refit each alone.

## Changing the problem

**One change is worth putting to the user: from one view to a few views of one turning target.**

- **Which problem.** Several single-view scans of one target that turns by a known angle between scans. Each scan stays as thin as today's: one transmitter, one frequency.
- **What it shows that one static scan cannot.** Range. From one view our fit has cross-range within 1 mm and range off by 13 to 24 mm; the other training-free methods are off by 21 to 74 mm in range. Two views 90° apart fix both.
- **Why it suits a boundary fit.** Its answer is a body with a centre, a size and a material, and joining views needs exactly those. Check 5 shows it gaining more than the pixel methods under the same crude joining.
- **Why it may still not give a lead.** It is the classical multi-view setting, where CSI methods are strong and were not run jointly here. The trained network is ahead even of our joined maps, 0.300 against 0.566.
- **First test.** Activity 02, on rows we hold. It leaves the single-view rule of `recover_multiple_interfaces` and is not TG-002, so it waits for the user.

**Not worth it: tracking a deforming object.** The reasons are under idea 3.

**Not touched by anything in the doc: rings and touching bodies.** The doc says so itself: a closed curve "cannot follow" a change of topology.

## The numeric checks

[checks.py](checks.py) reads saved records and runs no solver. Its full output is [checks_output.txt](checks_output.txt).

| Check | What it reads | Result |
|---|---|---|
| 1. The doc's own numbers | Nothing of ours | All eight agree: the turned ellipse, the speed bound 2.236 against 2.0, the Kalman scalars, the limb weights, the decay factors, 705,600 multiply-adds |
| 2. Equation 11 against our C9 step | A random 48 by 7 matrix | Our step equals the Kalman update with prior covariance `D` inverted over the damping, to 5 × 10⁻¹³. At damping 0.001 the prior weighs 0.001 to 0.002 of the data on every coordinate, and the step is within 0.13% of the undamped one |
| 3. What holds our steps back | 93 saved fits that kept per-step records: 6,445 accepted steps | Damping: median 0.00009, at or below 0.001 in 86%, raised by a retry in 11%. A clip set 9% of steps; 37% were halved at least once. The contrast clip set 5% of 5,258 steps |
| 4. Is the curve parameter pinned? | The 19 plan 02 fits that ended within 5% | No. Kite from a disc: 0.09% area error, coefficients 51% of the radius from the truth's, 14% after the best start shift. Speed ratio 1.47 against the truth's 4.60. Nine other recoveries differ by 0.4% to 8% |
| 5. Eight views of the measured nested target, joined | Activity 37's saved maps and fit records, scored by its own scorer | The table under idea 1 |
| 6. Plan 02's first ladder stage | The 26 plan 02 fits not started at the truth | Area error rose in 21 and the contrast moved away from 13.3 in 21. All 12 that entered at 20% or less got worse, by 1.1 to 2.4 times |

## Limits

- **Check 5 is a reading after the scores** on eight rows of one target. It is not blind, the joining is crude, and the comparators were not run jointly.
- **Check 3 leans on other groups' data layouts.** 92 of its 93 fits are our solver on CSI, BRG and Fresnel-style data; one is a default TG-002 fit. All use the same C9 step.
- **Check 2 is a random matrix**, not a saved Jacobian: no Jacobian is saved, and computing one would be a solver run.
- **Plan 02's stage readings are descriptions.** Why the first ladder stage moves a near start was not tested, and each line marked "my reading" is untested too.
- **No literature was read.** The doc's survey and its "open ground" list are taken as given, and the one reference of mine is from memory.
- **One reader.** Nobody has reviewed this file.
