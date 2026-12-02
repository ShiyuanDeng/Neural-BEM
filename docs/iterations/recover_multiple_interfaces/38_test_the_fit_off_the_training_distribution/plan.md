# Test the boundary fit and the selector on cylinder scenes outside the networks' training distribution

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists and before any scene is made.
It follows the [summary](../30_summarise_innovation_and_advantages/summary.md), which lists "robustness off the training distribution" under "Possible, not tested", and [activity 37](../37_test_the_fit_on_measured_fresnel_targets/results.md), where one view without a learned prior was weak.

**Nothing is run yet, and nothing runs before the coordinator's go.** This plan fixes the scenes, every method's settings, the checks and the reading rules.

## Questions

1. **Data format.** On fresh, separated discs inside the training ranges, made with an exact series, do the released networks score as they do on release cases? If not, the test stops.
2. **Keeping the error.** When the permittivity rises above the training range, or the noise above the training level, does the boundary fit keep its image error? Does the activity 12 selector?
3. **Advantage.** In each shifted group, is the fit, or the selector, better on image error than both released networks and BIM?

The answer covers separated circular discs, simulated, one transmitter at one frequency. It is not a claim about touching bodies or measured data.

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by image error or area error of the material map | The user, 2 December 2026: "it is to recover the actual material distribution. so its always image error/area error" |
| The aim: "test whether our boundary fit, and the activity 12 selector, keep their image error when cylinder scenes leave the released networks' training distribution", and "test where a prior can mislead" | The coordinator, 2 December 2026 |
| Fresh scenes from a seed fixed in the plan, made with an independent forward model such as the exact multi-cylinder series, "not our BEM, so there is no inverse crime". Separated discs only if the series allows no more, stated as a limit | The coordinator |
| "First a data-format check: in-distribution series scenes must give the networks errors close to their errors on release cases. Otherwise stop and report" | The coordinator |
| Shifts picked "from the release's documented training ranges, not from any network output"; an in-distribution control group; each group reported apart | The coordinator |
| "Fix every method's settings before any scene is made. The fit's material bound must not use the test range: one wide bound for all groups." Comparators: "the April and October networks, BIM, the selector, and the fit alone" | The coordinator |
| "Image error is primary, area error at the truth level secondary, with paired 95% intervals per group. Write the advantage rule and the 'no advantage' rule before running" | The coordinator |
| A budget in fits; ask before going over 1,000. "If the release's training ranges cannot be found in this checkout, say so; do not read outside it" | The coordinator |
| Step 0 may read the truth of the 64 open scenes through `neutral_inputs.load_archive`, "as activity 34 did; index the 64 open scenes only". Go for steps 0 to 2, hold at the freeze | The coordinator, on plan `5d0ae96d4` |
| Report each method's absolute error norm per group beside the image error. Name BIM "BIM, 10 updates" | The coordinator |
| Accept the review's five must-fix findings "as the review writes them", and its notes 6, 7, 8, 11, 12, 13 and 14. The rule for a comparator that failed numerically: more than 3 of 72 rows. Do not retrieve the 30%-noise weights ("that needs the user"). The freeze may hash the outside code the runners already import; "no other outside reads" | The coordinator, on the [review](review_reviewer_claude.md) |
| The seed, the scene rule, the shift sizes, the wide bound, the check limits, the pixel solver's step limit, the reading rules, the budget | Mine, in this plan |

## What the checkout says about the training distribution

I searched this checkout only. I did not open the release's code, its paper or the web for this.

| Quantity | Documented here | Where |
|---|---|---|
| Permittivity of CYLINDER scenes | **1.001 to 1.5.** "The SingleTX authors specify cylinder permittivity between 1 and 1.5"; the archive's range settings are 1.001 and 1.5 | [Activity 08 plan](../08_bound_material_and_inclusion_updates/plan.md), [activity 14 plan](../14_reconstruct_a_released_ring/plan.md) |
| The same, seen on the 64 open scenes | 137 cylinders from 1.003 to 1.500, quartiles 1.11, 1.23 and 1.34: flat over the range | `true_values` in the [activity 34 rows](../../../../results/multiple_interfaces/2026-12-02_diagnose_the_cylinder_misses/per_row.csv) |
| Permittivity of MNIST scenes | 1 to 2.5, graded; each digit peaks between 1.95 and 2.50 | [Activity 14 plan](../14_reconstruct_a_released_ring/plan.md) |
| What the April network was trained on | CYLINDER scenes only, 5% noise, 10,000 scenes by the config's file name. It clamps its output to 1 to 1.6 | [Activity 09 report](../09_correct_learned_images_with_boundary_fits/results_april.md) |
| What the October network was trained on | **CYLINDER and MNIST together**, 5% noise. So it has seen values up to 2.5, on digits | `release_difference` in the [retrieval record](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/october/retrieval.json), [activity 28 plan](../28_compare_cavity_methods/plan.md) |
| Other noise levels | The October release also has weights trained at 30% noise. They were never retrieved for our comparisons | [Activity 06 plan](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md) |
| Layout | 0.4 GHz, a 2 m square on a 64 × 64 grid, 32 receivers on a 3 m ring, transmitter 0 at (3, 0) m | [Activity 06 plan](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md) |
| **Number of cylinders** | **Not found.** Only "Circular varies cylinder count, size, position and material", with a link to the paper's appendix, which is not in the checkout. The 64 open test scenes hold 1 to 5 | [Data set note](../01_design_pipeline_extensions/dataset.md), [activity 34](../34_diagnose_the_cylinder_misses/results.md) |
| **Cylinder radius and position** | **Not found** | |

**What follows from this.**

- **The shifts are permittivity and noise.** Both have a documented training value.
- **No shift in count or size.** Their training ranges are not in this checkout. Also, the fit draws at most three bodies, so "more than three cylinders" is a known limit of the fit and not a test.
- **The two networks leave their training data at different points.** A disc between 1.5 and 2.5 is above everything the April network saw. The October network saw such values, but on graded digits and never on a uniform disc. Above 2.5 both are outside.

## Scenes

**Seed 20261202. One set of 72 geometries, reused in every group.** So each group differs from the control in one thing only, and every comparison between groups is paired by geometry.

| Item | Rule |
|---|---|
| Geometries | 72: numbers 0 to 23 hold one disc, 24 to 47 two discs, 48 to 71 three discs. The open release scenes hold one, two and three cylinders in near-equal shares (20, 20 and 21 of 64) |
| Draw | `numpy.random.default_rng([20261202, 38, geometry])`. Per disc: radius uniform in the control's radius range; centre uniform so that the disc stays inside the control's extent; permittivity uniform from 1.001 to 1.5 |
| Separation | Every two discs of a scene are at least two pixels apart, edge to edge (0.0635 m). A scene that breaks this is drawn again whole, up to 1,000 times |
| Noise | The release's definition, exactly as [activity 06](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md) coded it: to the real and to the imaginary part of every entry, Gaussian noise of standard deviation **level × the root-mean-square size of the scene's clean field over all 32 receivers and 16 transmitters ÷ √2**. One draw per geometry, `default_rng([20261202, 38, geometry, 1]).standard_normal((2, 32, 16))`, scaled per group. Transmitter 0's column is kept |
| Truth map | A grid node takes the permittivity of the disc it lies in, else 1. The same raster rule as the fit's own maps |

**Why two pixels.** The discs then never touch on the 64 × 64 truth grid. The series converges well inside the double range even there: see "Forward model". The solver keeps its own bodies about 0.08 m apart, so a few scenes will sit just under what the fit can draw; they are counted and reported apart.

**The control's radius range and extent** are not documented (see the table above). **Step 0, before any scene is made,** measures them on the 64 open release scenes, with no fit, no network and no forward solve:

- Take the true cylinders of the 64 open scenes that touch no other cylinder, with the rule of [`diagnose.py`](../../../../experiments/diagnose_cylinder_misses/diagnose.py). Equivalent radius: the radius of the circle with the cylinder's pixel area.
- Radius range: the 5th to the 95th percentile, rounded to 0.01 m. Extent: the 95th percentile of the largest of |x| and |y| of the centre plus the radius, rounded to 0.01 m and capped at 1.0 m.
- The numbers go into `control_ranges.json` and into the freeze.

**This reads the truth of the 64 open scenes from the release archive**, through the committed hash-checked loader, as activity 34 did. The coordinator allowed it. **Measured: radius 0.16 to 0.39 m, extent 0.92 m**, from the 60 of 137 open cylinders that touch no other. The fallback first written here (0.10 to 0.25 m, 0.85 m) is not used.

### Groups

Every group holds the same 72 geometries. Each is reported apart; no number is pooled across groups.

| Group | Permittivity of each disc | Noise | Against the documented training data |
|---|---|---|---|
| **Control** | As drawn: 1.001 to 1.5 | 5% | Inside, for both networks |
| **Permittivity +0.5** | As drawn, plus 0.5: 1.5 to 2.0 | 5% | Above the cylinder range. Inside the values the October network saw on digits |
| **Permittivity +1.0** | Plus 1.0: 2.0 to 2.5 | 5% | The same, at the top of the digits' range |
| **Permittivity +2.0** | Plus 2.0: 3.0 to 3.5 | 5% | Above every value either network was trained on |
| **Noise 30%** | As drawn: 1.001 to 1.5 | 30% | Six times the training level **of the weights that are run**. The October release also has weights trained at 30%, which are not run. So for that release this group is **not** called outside its training distribution |

The shift sizes are mine. They come from the documented ranges in the table above and from nothing a method produced.

### Forward model

[`cylinder_series.py`](../../../../experiments/predict_separated_rods/cylinder_series.py): the exact series for line sources and separate penetrable circular rods. It uses numpy and scipy only and shares no code with our BEM or with the release's pixel solver.

- Wavenumber 2π ÷ 0.75 m. The field is scaled by the release's line-source strength, i·k·η₀. All 16 transmitters are computed, for the noise scale.
- Per scene the order is raised by 20 until the field changes by less than 1e-9, relative, and the jump of the field and of its normal derivative across every circle is below 1e-8.
- **The order cannot pass what the double range allows.** The series moves a wave between two discs with Hankel functions of up to twice the order, and those overflow first: at order **93** for two 0.16 m discs two pixels apart, **103** for a 0.16 m and a 0.39 m disc, **111** for two 0.39 m discs. The limit is computed per scene (`scenes.finite_order`). The "140" first written here could not be reached.
- **Worst cases, run before the freeze on hand-made scenes** ([`worst_cases.json`](../../../../results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/worst_cases/worst_cases.json)): two 0.39 m discs, a 0.16 and a 0.39 m disc, three 0.39 m discs and three 0.16 m discs, every pair two pixels apart, at 1.5 and at 3.5. **All eight converge at order 42 to 67.** So the rule stands unchanged.
- **If a scene fails after the freeze** (no separated draw in 1,000 tries, or a series that does not converge), `make_scenes.py` stops and has written no input file. The run stops there. A new draw rule or seed is frozen before any method sees a row.

**The series cannot do touching or overlapping discs.** So every scene here is of separated discs. That is a limit of this test: see "What this cannot show".

**A change of footing from activity 12.** There the fields came from a pixel solver on the 64 × 64 grid, the same grid BIM, the replay and the networks' training used. Here the fields are exact for true circles, so no method works with the generator's own discretisation.

## Data-format check, before any fit

Run on the control group, after the scenes are made and before any fit. **If it fails, nothing else runs and I report.**

| Check | What is compared | Passes if |
|---|---|---|
| **Field** | Each control scene's clean transmitter-0 row from the series, against the release's kind of forward solve ([`NativeOperator`](../../../../experiments/single_view_development_baselines/classical_geometry.py)) on the scene's truth map | The median relative difference over the 72 scenes is at most 0.10, and it is lower than with the series row conjugated and lower than with the receivers in the opposite order |
| **Networks** | Each network's mean image error on the 24 one-disc control rows, against its mean on the open one-cylinder release rows at 5% noise | For the April and for the October network: the two means differ by at most 0.15 |

**The reference numbers, from saved scores.** April network, 20 open one-cylinder rows at 5% noise: mean 0.296, standard deviation 0.194. October network, **12 rows**: the 10 one-cylinder rows of the activity 12 cases and the two one-cylinder development rows, `c0008` and `c0471`: **mean 0.425, standard deviation 0.186**.

**Why these limits.**

- A wrong convention (a conjugate, a receiver order, a scale) gives a field difference near or above 1 and network errors near or above 1. A circle against its pixel raster gives a few percent.
- 0.15 is about 2.6 standard errors of the difference for the April network and 2.3 for the October network, from the saved spreads. The samples cannot resolve less. So this check catches a flip, a swap or a scale; the field check carries the convention; the two tests below cover what neither sees.
- One-disc rows decide, because a lone cylinder is the same object in the release and here. The release's scenes of several cylinders often touch; ours cannot.

**Two tests for what the check cannot see** ([`test_pipeline.py`](../../../../experiments/test_off_distribution_cylinders/test_pipeline.py)), both passing:

- **Noise.** For one clean 32 × 16 block and one seed, the generator's noisy row equals `neutral_inputs.noisy` of activity 06 exactly: the ÷ √2 split, `standard_normal((2, 32, 16))`, column 0 kept. Without the split the control would carry 7.1% noise.
- **Everything but the field.** Every entry of an input file except the case name, the data set label, the archive hash, the field and the noise record is byte-identical to an activity 06 development export: grid, receivers, source, strength, frequency, wavenumber, background, box, and the time, incident and axis conventions.

The pixel solver in the field check runs with this activity's step limit (see "Methods"). A control scene on which it does not converge fails the check.

**Reported with the check, deciding nothing.**

- **Twin rows.** For each control scene, the same noise added to the pixel solver's row instead of the series row. Both networks are run on both. The paired difference shows what exact data, against the release's own discretisation, costs a network.
- The networks' errors on the two-disc and three-disc control rows, beside their errors on the open release rows of "several cylinders, none touching" (April: 0.410 on 14 rows).
- The field check's numbers for the shifted groups. The pixel solver is the selector's replay, so this shows how well the replay can judge at high contrast.

## Methods and settings, fixed now

**Every setting below is fixed by this plan, before any scene exists.** No method is told a scene's group: the case name and the data set label in a file are the same in every group. The noise record does state its level, as in activity 06, so the 30% rows can be told apart; no method reads it. Every method reads the observation file only: the 32 complex values of transmitter 0, the acquisition, the range and the noise record.

**One wide material bound for every group: 1.0 to 5.0.** It is given to the fit, to BIM and to the selector. The lower end is air. The upper end is well above the largest test value, 3.5, and was not taken from it.

| Method | Settings | Differs from activity 12 in |
|---|---|---|
| **Boundary fit (ours)** | The committed single-view fit: `reconstruct_single_view(arm="bounded_raw", budget_endpoint="last_accepted")`, run through [`run.py`](../../../../experiments/reconstruct_single_view/run.py), unchanged. Box ±1 m. At most three bodies; it holds out every fourth receiver. **Nothing under `solvers/` changes** | The material bound: 1.0 to 5.0 instead of 1.0 to 1.5 |
| **Selector (ours, with the April network)** | The activity 12 rule: replay the April network's map and the fit's map through the pixel solver; keep the one with the lower relative residual on all 32 receivers; a tie goes to the network; a failed replay drops that map. The fit's map is the row's one fit | The April map enters as released, not clipped to 1.5. A fit map above 1.5 is accepted |
| **April network** | The transmitter-0 CYLINDER network, trained at 5% noise, as released, with its own clamp of 1 to 1.6 | Nothing |
| **October network** | `cylinder_noise05_N1`, as released, no clip | Nothing |
| **BIM, 10 updates** | `eispy2d`, 10 updates, cutoff 0.05, started from the empty map. The results name it "BIM, 10 updates", never "classical methods" | Contrast limited to 0 to 4.0 instead of 0 to 0.5; the step limit above |

**The networks cannot be given another range.** Their prior is in their weights, and the April network cannot return a value above 1.6. That is what the test is about, and it also fixes part of the outcome: see the reference lines under "Scoring".

**One step limit for the pixel solver in this activity: 40 × 100 GMRES steps to 1e-9.** BIM's forward solve, the selector's replay, the field check and the twin rows all use it. The release code stops at 40 × 10, set for contrast up to 0.5. The restart of 40 is kept, so every solve that converged before is unchanged, and the saved maps are still reproduced exactly.

| Worst case, hand-made, before the freeze | Steps |
|---|---|
| Two 0.39 m discs at 3.5, two pixels apart | 101 |
| One 0.39 m disc at contrast 4.0, BIM's limit | 50 |
| Three 0.39 m discs at 3.5, each two pixels from the others | 273 |
| Three 0.39 m discs at 5.0, the top of the wide bound: a map the fit may draw | 1,338: above the release code's 400, inside the new 4,000 |
| BIM itself on the series rows of the first three | It finishes; its largest forward solve took 53, 34 and 35 steps |

- A solve that still does not converge is a **numerical failure**. BIM then writes no map and is scored as the empty map. A failed replay drops that map from the selection. Both are recorded per row.
- **Numerical failures are reported per method and group**, for BIM, for the selector's replay and for the field check.
- A whole grid at contrast 4.0 does not converge in any number of steps. BIM's iterates did not come near that on the worst cases or the throwaway rows.

**New code is thin and stays in `experiments/`.** The locked runners of activity 12 refuse any noise level but 0 and 5% and any map outside 1 to 1.5. So the network, BIM and selector runners here call the same frozen cores (`april_run.predict`, `october.reconstruct`, the `eispy2d` adapter, `prior_correction.NativeTX0`) with those two checks widened. No pinned file is edited.

**Tests of the new runners, on saved release rows, before the freeze.** With the range set back to 1 to 1.5, the selector must return the saved activity 12 selector map on all 48 saved rows, from the saved maps (replays only, no fit). The BIM, April and October runners must return the saved maps on four open release rows each.

**Diagnostics on the control group only, outside every rule:** the locked activity 12 package, which knows the range 1 to 1.5: the fit with that bound, BIM with its 0.5 limit, and the selector on those. It shows what knowing the range is worth, and whether activity 12's picture holds on independent data. It uses the true range of the control, so it never counts as a comparator.

**Left out:** the two replay pools of activity 12, GauGal and MR-CSI. The coordinator named five methods.

## Order of work

1. **Step 0.** Measure the control's radius range and extent on the 64 open scenes (or take the fallback).
2. **Code and tests.** The generator, the runners, the scorer, the report with the rules below as code. A test run on **three throwaway geometries from seed 38000001**, in every group. Their scores are never results. No setting changes after them; a code fault found on them is fixed and listed in the results.
3. **Freeze.** `freeze.json`: this plan's commit, the seed, the control ranges, every setting, the hashes of the code, weights and external sources, and the reference numbers of the network check. Committed and pushed. **No test scene exists before this commit.**
4. **Scenes.** Make the 360 rows and the 72 twin rows. Commit the manifest of input hashes.
5. **Data-format check.** Stop and report if it fails.
6. **Runs.** Every method on every row, once. A row is run again only if its process died before writing an output; the first output always stands.
7. **Lock the outputs.** One manifest of every map's hash, with failures, committed and pushed.
8. **Score once**, then the report script, then `results.md`.

Truth is mine by construction, so the lock is the order above: settings before scenes, maps before scores. The runners read `inputs/` only; the discs are kept in `truth_scoring_only/`.

## Scoring

- **Primary: image error.** The norm of the map minus the truth, over the norm of the truth minus the background, on the 64 × 64 grid. An empty map scores 1.
- **Secondary: area error at the truth level.** Missing plus excess support area over the true support area; both supports are the pixels at or above halfway from the background to the truth's maximum. Both from [`rescore.py`](../../../../experiments/rescore_blind_tests/rescore.py), unchanged.
- **Diagnostic: absolute error norm.** The norm of the map minus the truth, in permittivity units, with the norm of the truth minus the background beside it. The image error divides by the second, which grows with the permittivity. So a method can "keep" its image error while its absolute error grows. Both are reported per group and method; the absolute norm enters no rule.
- **Failures.** A missing or invalid map is scored as the empty map and counted.
- **Per group and method:** mean and median, every scene listed, and the split by one, two and three discs as a description.
- **Paired difference of two methods in a group:** the mean over the 72 scenes of one error minus the other, with the 95% percentile interval of 10,000 paired resamples of scenes, seed 20261202.
- **Change of one method from the control to a shifted group:** its error in the shifted group minus its error in the control, paired by geometry, same interval.

**Two reference lines, not methods.** The empty map, 1.000. And the truth map cut off at 1.6, the April network's ceiling: the lowest error any map under that clamp can have. For a disc at 2.0 that is 0.40, and at 3.0 it is 0.70. It shows how much of the April network's loss is the clamp alone.

## Reading rules, written before any run

"Ours" is the fit alone or the selector; each is read on its own. Each shifted group is read on its own. The lower and upper end are those of the paired 95% interval.

**Advantage in a group.** All of these hold on image error:

1. The data-format check passed.
2. The comparator's error minus ours has a lower end above zero against the April network, against the October network and against BIM, 10 updates.
3. **No comparator failed numerically on more than 3 of the 72 rows of that group.** A lead over one that did reads "the comparator failed numerically", not an advantage.
4. Our mean image error in that group is below 0.5. Above that a map is not a recovery, however far ahead it is; activity 37 read its numbers the same way. **This floor holds in the control group too.**

**No advantage in a group.** Any interval of point 2 includes zero, or our mean is 0.5 or more: "no advantage shown". If an interval's upper end is below zero, "that comparator leads".

**Keeps its image error.** For one method and one shifted group, the change from the control:

- upper end at most 0.10: **keeps**;
- lower end above 0.10: **loses**;
- otherwise: unresolved.

0.10 is the size activity 34 called a large miss. The rule is applied to every method, the networks included.

**"Keeps" is never read off the image error alone.** Each "keeps" line in the results carries the change of the absolute error norm beside it (see "Scoring"). The rule itself is unchanged.

**What the report will say, by case.**

| Outcome in a shifted group | Wording |
|---|---|
| Advantage, and ours keeps | "Off the training distribution, ours leads and keeps its error" |
| Advantage, and ours loses or is unresolved | "Ours leads there, but its own error rises" |
| No advantage, ours below 0.5 | "No advantage shown" |
| Ours at or above 0.5 | "Ours does not recover these scenes", whatever the comparators do |

**The noise group has its own wording**, because the release also offers weights trained at 30%:

- an advantage there reads "At 30% noise, ours leads the 5%-trained weights and keeps its error" (or "but its own error rises");
- every reading of that group ends "against the 5%-trained weights; the release's 30%-trained weights were not run";
- the group is never called "off the training distribution" for the October release.

**Both of ours in every summary line.** Each group's line in the results names the fit and the selector side by side, so that no headline comes from the better one alone.

**The control group** is read with the same points 2 to 4. A lead there holds for separated discs under the wide bound, and is reported as that.

**The selector against its own fit:** "the selector adds to the fit" needs the lower end of the fit's error minus the selector's above zero. It is a separate line.

**No correction for the number of comparisons.** Four shifted groups and two methods of ours give eight chances. Each group stands alone, and the report gives all eight.

Area error is reported with the same intervals and enters no rule.

**Report items, beside the rules and deciding nothing** (from the review):

- **The clamp line beside every lead over the April network at +1.0 and +2.0**: the clamp line's error minus ours, with its interval. That lead is largely the clamp.
- **The twin-row difference beside every lead over a network**: what exact fields, against the pixel solver's, cost that network on the control scenes.
- **Pairs closer than 0.08 m**, which the fit cannot draw apart: how many geometries hold one, and every method's error on them apart.
- **Near-invisible discs.** The noise follows each scene's own field, so a control disc below 1.05 is seen at full signal-to-noise. That favours the fit and raises the networks' control error. The count of such geometries and the errors on them are given apart.
- **Area error with every disc counted**, down to half the weakest disc's contrast. The truth-level support changes with the group: a weak disc outside it in the control is inside it at +0.5.
- **The fit's own starting limit.** A new body starts at most 1.5 times its host above the host, so at 2.5 or less in air, before the bound. In the +2.0 group every body starts below the truth. The fit's gain thresholds and work limits were set on scenes at 1 to 1.5. If the fit loses there, the results name this.
- **No inverse crime**, and the two leanings that remain: the fit's shape class is the scenes' class, and the pixel methods meet exact fields.

## Budget

| Fits | Count |
|---|---|
| Test run: 3 throwaway geometries × 5 groups, and 3 with the locked range | 18 |
| The fit with the wide bound: 72 geometries × 5 groups | 360 |
| The fit with the locked range, control group | 72 |
| **Total** | **450** |

- **I stop and ask before fit 501.** The coordinator's line is 1,000. The investigation stands at 5,153 fits.
- One fit took 1 to 33 s and under 1 GiB in activities 34 to 37. The first test-run fit is timed before any total is quoted.
- Other runs: 432 BIM runs (360 wide, 72 locked), 360 passes of each network on the series rows and 72 on the twin rows, 432 selections of two replays each, 360 series scenes of 16 transmitters. None is a fit.
- Parallel fits are limited by free memory under the 8 GB guard, as before. Batches run detached, with a state file and no time stop.

## Commands

All from the repository root, with `PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1` and `/home/drdeng/miniconda3/envs/EMNerf/bin/python`. The scripts do not exist yet; these names are fixed here and the exact lines go into `freeze.json`.

```bash
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
E=experiments/test_off_distribution_cylinders
RUN=results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders
$PY $E/measure_control_ranges.py                 # step 0: the 64 open scenes, no fit
$PY -m pytest $E/test_pipeline.py -q             # generator, runners, saved-map reproduction
$PY $E/make_scenes.py --throwaway                # the test run's three geometries, seed 38000001
$PY $E/check_worst_cases.py && $PY $E/run_bim.py --files $RUN/worst_cases/inputs/*.npz --output $RUN/worst_cases/bim
$PY $E/freeze.py                                 # commit and push
$PY $E/make_scenes.py                            # the 360 rows and the twin rows
for N in april october; do $PY $E/run_networks.py --release $N --groups control control_twin; done
$PY $E/check_format.py                           # stop here if it fails
for N in april october; do $PY $E/run_networks.py --release $N; done
$PY $E/run_bim.py; $PY $E/run_fit.py --workers 6; $PY $E/run_selector.py
$PY $E/lock_outputs.py                           # commit and push
$PY $E/score.py && $PY $E/report.py && $PY $E/plot_results.py
```

## Outputs

- Run folder: `results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/`
  - `control_ranges.json`, `acquisition.json`, `freeze.json`, `inputs/manifest.json`, `format_check.json`, `outputs_manifest.json`
  - `scores/per_row.csv`, `scores/reading.json`
  - The inputs, maps and records as `inputs.tar.gz`, `maps.tar.gz` and `records.tar.gz`. A rebuild from the seed gives the same arrays in files with other dates, so the files the methods read are kept
  - `worst_cases/` for the hand-made worst cases
  - `throwaway/` for the test run
- Code: `experiments/test_off_distribution_cylinders/`
- Report: `results.md` here, figures in `figures/`

## Changes before the freeze

Listed as the coordinator asked. None changes a rule.

**The coordinator's decisions on this plan, 2 December 2026** (plan `5d0ae96d4` "checked; it meets my terms"):

1. **Step 0: yes.** "Read the 64 open scenes' truth through the committed hash-checked loader (neutral_inputs.load_archive, the archive every activity since 06 uses), as activity 34 did; index the 64 open scenes only." The term "no reads outside the checkout" covers training-range documents (paper, release code) and still stands for those. The fallback numbers are not used.
2. **Go for steps 0 to 2**: step 0, code, tests, the throwaway run. **Hold at step 3, the freeze.** A fresh reviewer reads the plan meanwhile; the freeze go follows its verdict.
3. Two additions, "wording and one diagnostic, no rule change":
   - "image error is relative to the truth's contrast, so its denominator grows with permittivity. Report each method's absolute error norm per group beside it, as a diagnostic, so 'keeps' is never read off a larger denominator alone." Added under "Scoring" and under "Keeps its image error".
   - "In results, name BIM as 'BIM, 10 updates', not classical methods in general." Added in the methods table.

**The coordinator's decisions on the [review](review_reviewer_claude.md) (verdict: hold), 2 December 2026.** "Accept must-fix 1 to 5 as the review writes them." What was done, in one commit with the tests:

| Finding | Done |
|---|---|
| 1. The pixel solver's step limit | One limit, 40 × 100 steps, for BIM, the replay, the field check and the twin rows. Worst cases run: 50 to 273 steps on the review's cases, 1,338 on three 0.39 m discs at 5.0. Failures are recorded per row and reported per method and group. The rule, in the coordinator's words: "a lead over a comparator that failed numerically on more than 3 of 72 rows in a group reads 'the comparator failed numerically', not an advantage" |
| 2. The series' order limit | The review's estimate holds: the double range ends at order 93 to 111 for discs two pixels apart, not 140. The generator's own loop converges on all eight worst cases at order 42 to 67, so the order and tolerance rule is unchanged. The limit is now computed per scene. A scene failure after the freeze stops the run with no input written |
| 3. Noise and grid | Two tests added, both passing: the noise equals the activity 06 rule exactly, and every entry but the field is byte-identical to an activity 06 export. The plan now writes the ÷ √2 |
| 4. The noise group's wording | Written under "Reading rules". The 30% weights are not retrieved |
| 5. Decisions and numbers in the plan | "Who chose what", step 0's ranges and October's reference (12 rows, 0.425, 0.186) are in place |

**Adopted notes:** 7 (the case name and data set label are the same in every group; a test checks it), 13 (both of ours in every summary line; the 0.5 floor in the control too; the clamp line beside leads over the April network), 14 (pairs closer than 0.08 m counted and reported apart), and 6, 8, 11 and 12 as report items. All are under "Reading rules".

**The freeze may hash outside code**: `freeze.py` records the hashes of the `eispy2d` files, the April release's files and the October release's files and checkpoint, which each runner checks at every start, and the archive hash that step 0's loader checked. No other outside read is made.

**Mine, found while preparing the code:**

- **The acquisition is the release's own arrays**, taken once through `neutral_inputs.acquisition` in step 0 and saved as `acquisition.json`. The release's grid differs from an evenly spaced one by 6e-8 m, and the frozen BIM and April operators are built on the release's grid. No scene is read for this.
- **The extent is rounded to 0.01 m**, like the radius range.
- **The run folder's name is fixed**: `2026-12-02_test_off_distribution_cylinders`, the day of step 0.
- **Command order**: the networks run on the control and twin rows first, since the network check needs their maps. `check_format.py` follows, before any fit.
- **Step 0's numbers**: 137 cylinders in the 64 open scenes, 60 of them touching no other. Radius range **0.16 to 0.39 m**, extent **0.92 m** ([`control_ranges.json`](../../../../results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/control_ranges.json)). The release's cylinders are larger than the fallback guess, which is not used.
- **The October network's reference** is 12 rows by the plan's rule, the 10 of activity 12 and 2 development rows: mean **0.425**. The April network's stays 0.296 on 20 rows.
- **A row whose fit writes no map**: the selector returns the network's map, and its record says so. This follows "a failed replay drops that map".
- **Scripts as written.** Step 7 is `lock_outputs.py`. `run_networks.py` takes `--release april` or `--release october`. The exact lines are in the list `freeze.py` records.

## Throwaway run, 2 December 2026

Three geometries from seed 38000001, one each with one, two and three discs, in every group. **Their scores are not results** and no setting changed after them. Files: [`throwaway/`](../../../../results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/throwaway).

| Check | Outcome |
|---|---|
| Tests | 27 pass ([`test_pipeline.py`](../../../../experiments/test_off_distribution_cylinders/test_pipeline.py)); 14 before the review |
| Saved activity 12 maps through the new runners, with the release's range | Identical: the April and October networks and BIM on 4 release rows each, the selector on all 48 saved rows |
| Runs | 18 fits, 18 rows of each network, 18 of BIM, 18 selections: every one wrote a map. 90 maps locked, 120 rows scored, the reading rules ran |
| After the review | BIM and the selector were run again on the 18 rows with the new step limit: all 36 maps are identical to the first ones. The first run's files are in `throwaway/before_review/`. The fits and the network maps were not rerun; their code did not change |
| **The first fit** | **4.6 s in the fit, 5.3 s with start-up, 0.51 GiB peak**, one thread. The 18 fits took 1.1 to 18.8 s, median 4.6 s |
| Other times per row | April network 0.04 s, October network 0.11 s, BIM 0.13 s, one selection 0.03 s |
| Series | Converged at order 43 to 46 on these scenes; 45 to 67 on hand-made worst cases (two discs of radius 0.39 m at the smallest gap) |
| Field check | Control median 0.018 against the pixel solver; 1.37 with the row conjugated, 1.11 with the receivers reversed. Shifted groups: 0.016 to 0.030, largest 0.056 |

**One thing the three scenes showed, told here so that it is not a surprise later.** The fit kept no body on 8 of its 15 rows: the three-disc geometry in all five groups, two of three rows at +1.0, and all three rows at +2.0. In the +1.0 and +2.0 rows the first body's fit ran to its work limit, the held-out receivers showed no gain, and the body was refused. The wide bound was in force in every record (1.0 to 5.0).

- This is the committed fit behaving as built, not a fault of the new runners.
- Three scenes prove nothing about a group. But they make "ours does not recover these scenes" a likely reading at +1.0 and +2.0.
- **The plan stands as written.** Changing a shift or a setting now, after these rows, would break its own rule.


## What this cannot show

- **Separated discs only.** Half of the release's scenes have touching cylinders, and that is where the fit loses ([activity 34](../34_diagnose_the_cylinder_misses/results.md)). Nothing here speaks to them.
- **The scenes are the fit's best case in shape.** A true circle is what the fit draws at birth. The networks were trained on pixel discs that may overlap.
- **Two shift directions.** Count, size, shape, loss and layout are not shifted.
- **Part of the April network's loss is its clamp.** The reference line separates that part; it does not remove it.
- **Simulated fields, one transmitter, one frequency.** Activity 37 showed how little carries over to measured targets.
- **The control's size and position ranges are measured on 64 test scenes, or guessed.** The network check is what tests them.
- **The wide bound is one value, 1.0 to 5.0, chosen once.** Another bound could give another result.
- **The October release's 30%-noise weights are not run.** The noise group tests the 5% weights only, and its readings say so. Retrieving them is for the user.
- **Whether the release draws its truth maps by "grid node inside the disc"** is not known here. It sets the networks' best possible error on our truth maps.
