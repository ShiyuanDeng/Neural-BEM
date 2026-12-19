# Assessment: what to borrow from XShapeEnc

Written 19 December 2026 by `investigator-claude` (Fable 5.2), under the [plan](plan.md).
It assesses the user's doc, [What to borrow from XShapeEnc](source_what_to_borrow_from_xshapeenc.md).
**Reading and five small numeric checks only. No solver ran, no network was trained, and the author's code was not fetched.** The paper was read again online.
Every idea is judged by the standing objective: the image error or area error of the recovered material map.
**Changed on 19 December 2026, after the coordinator accepted it:** only the two lines that describe activity 02, whose arms were redesigned and then reviewed. The first text is at commit `5dbdda186`.

## Answer

1. **Run none of E0 to E6 as written.** The doc was written for the single-object benchmark as it stood on 1 November. Its four failed cases, its background medium and its "no solver for several objects" are out of date, and the experiments are built on them.
2. **No idea in the doc lowers the image or area error where we are weakest.** On rings and on the measured nested target the methods ahead of us are trained networks, and no training-free method tested does well there from one view. Touching bodies are a limit of our scene model. My reading: a shape code supplies no prior, no data and no shared edge.
3. **One idea aims at a gap we have measured: idea 6, an unknown of fixed length whatever the number of bodies.** The doc ranks it last. But the Zernike mask code cannot be that unknown: it needs more than 500 numbers to draw three discs as well as our fit already recovers them, and one view gives 64 (check 4).
4. **One test is worth opening, and it is a gate, not a fix.** It is the doc's "oracle start" test, corrected, on today's nine misses at contrast 13.3. It is proposed in [activity 02](../02_test_how_close_a_dense_start_must_be/plan.md) and serves the single-object line only.
5. **E1 and E2 are answered from saved evidence.** The E1 decision rule cannot do its job (check 3). The E2 rule is the ladder the default already uses (check 5).
6. **Nothing here is worth changing the problem for.**

## The doc's project facts against today's records

| The doc says | Today | Record |
|---|---|---|
| 26 of 30 recovered from the circle start | **20 of 30** on clean data under the default: 10, 9 and 1 at contrasts 0.5, 4 and 13.3. A recovery is an area error of 5% or less | [Schedule effects](../../investigate_bem_stage_scheduling/03_compare_schedule_effects/results.md), [rerun under the default](../../investigate_bem_stage_scheduling/05_rerun_original_misses_under_default/results.md) |
| The four failures are Aphex Twin at all three contrasts and the hook at 13.3 | **The misses are `c_shape__c4` and nine of the ten cases at 13.3** (all but the circle). Aphex Twin recovers at 0.5 and at 4, with 0.64% and 0.22% | The same two records |
| (Its source) notes of 1 November | The 26 of 30 is run NR-001 of 25 October: the earlier `modal_fixed` pipeline with damped stages. Today's default is real data only, `slider`, with a band-1 warm-up at 0.25 GHz | [NR-001](../../../../../Neural_SDF_BEM_AD/development_results/NR-001/README.md) (legacy workspace), [benchmark](../../../../experiments/benchmark/README.md) |
| "The failures are local minima reached from a circle start" | At 13.3 the first fit, at the lowest frequency, ends at the wrong size and material. From a disc of nearly the right size and material, 1 of 4 cases recovers; cog gets worse through the outline stages, 17% to 43% | [Schedule effects](../../investigate_bem_stage_scheduling/03_compare_schedule_effects/results.md), [failures and passes](../../investigate_bem_stage_scheduling/02_compare_clean_failures_and_passes/results.md) |
| Free space; 2ka is 0.68, 2.7 and 6.8 | **The background has permittivity 6.00.** For the 65 mm start circle 2ka is 1.67, 6.67 and 16.68 at 0.25, 1 and 2.5 GHz | Check 5, from the [sealed inputs](../../../../development_results/TG-002/inputs/circle/c4/damped.json) |
| a = 65 mm | 65 mm is the start. The true circle has 50 mm; kite and Aphex Twin have 1/4.6 and 1/5.9 of the start's area | [Scenes](../../../../experiments/benchmark/scenes.py), [schedule effects](../../investigate_bem_stage_scheduling/03_compare_schedule_effects/results.md) |
| Contrast 0.5 is the weak-scattering case | The contrast is the squared wavenumber inside over outside. 0.5 is an object lighter than the ground, not a weak one | [Scenes](../../../../experiments/benchmark/scenes.py) |
| A sensitivity atlas with saved Jacobians | The solver measures its own "observable frontier": the highest boundary harmonic whose data sensitivity is at least 1% of the largest. Saved for five scenes on 19 November | [Stage frontiers](../../investigate_bem_stage_scheduling/02_compare_clean_failures_and_passes/stage_frontiers.md) |
| "A forward solver for several objects, which Neural-BEM does not have yet" | **It has one since 1 December**, for separated and nested regions, checked against a series to 8 × 10⁻¹⁴. A whole second line of work rests on it | [Nested forward check](../../recover_multiple_interfaces/03_verify_nested_forward/results.md), [summary](../../recover_multiple_interfaces/30_summarise_innovation_and_advantages/summary.md) |
| 48 ms per solve | Not found in today's records. A default fit took 23 to 65 s in the four fits of 19 November | [Rerun under the default](../../investigate_bem_stage_scheduling/05_rerun_original_misses_under_default/results.md) |

## Where the doc misreads our setting

- **It speaks to one of our two lines.** The single-view, several-body line is where we are behind, and the doc does not mention it.
- **E3 is a grid search.** Its blind step ranks 16,000 starts by data misfit. The user retired grid-search starts on 4 October; the benchmark has one centred start.
- **E3's blind step begins with the stage that fails.** It takes centre and area from "the existing low-frequency stage from the circle". At 13.3 that stage is what ends at the wrong size and material.
- **The E1 decision rule reads every sharp-edged error as "fine scale".** A thin mismatch puts its area at high radial orders whatever its cause (checks 2 and 3).
- **The E2 picture of the data does not fit the benchmark.** Each of the 24 readings pairs a source with a receiver 11.5° away on the same 0.30 m ring. At 0.25 GHz that ring is 0.6 of a wavelength from the centre.
- **Idea 4's "ambiguous target" is half true.** The stored outline coefficients do depend on the start point. The area error and the solver's update directions (harmonics of the normal move along arclength) do not.
- **E4's count.** 5,000 shapes at 19 frequencies are 95,000 solves for one contrast each. "At the three contrasts" would be 285,000.

## The ranking

Ranked by what each idea could change in the image or area error.

| Rank | Idea | Single-object line (TG-002) | Several-body, single-view line | Cost | First falsifiable test | Verdict |
|---|---|---|---|---|---|---|
| 1 | **A better start** (ideas 3 and 4, E3 and E4) | Up to nine cases at 13.3, if a start can help at all. Not known | None. Starting the fit from a learned map was tested: no gain. Our birth is already a library scan | E3 as written: 48,000 solves and the benchmark rule. The gate: 41 fits | [Activity 02](../02_test_how_close_a_dense_start_must_be/plan.md), proposed | **Gate first.** Not E3 or E4 as written |
| 2 | **A fixed-length unknown** (idea 6, E6) | None; one object has a fixed topology | Aims at the largest gap we have measured, the search over bodies | A new inverse method | Check 4, done on analytic shapes: failed | **Closed as a Zernike code** |
| 3 | **The visibility limit** (idea 2, E2) | None: the default ladder already follows it | None | None further | Check 5, done from saved frontiers | **Answered.** One by-product |
| 4 | **The error split** (idea 1, E0 and E1) | None: a diagnostic | None: a diagnostic | Half a day, no runs | Check 3, done: the rule fails | **Do not run** |
| 5 | **Region queries** (idea 5, E5) | None: it returns a fraction, not a map | None | A new learned model and its training set | The doc's own first step | **Do not run** |

## Idea by idea

### 1. A better start (ideas 3 and 4)

**The records agree with the doc on one point: contrast 13.3 needs a different start, not a different schedule.** They say so in point 3 of the [schedule results](../../investigate_bem_stage_scheduling/03_compare_schedule_effects/results.md). They disagree on which part of the start.

- **Size and material come first.** A truth-free search over exact discs at 0.25 GHz found a disc within 1.3 mm, 10% in radius and 15% in material for four of the nine misses ([record](../../investigate_bem_stage_scheduling/02_compare_clean_failures_and_passes/results.md)). A shape library does not search these.
- **Then the outline stages fail too.** From those four discs only kite recovered. Cog went from 17% to 43% through the ladder; star's first ladder stage went from 31% to 130%.
- **So it is not known whether any start short of the truth helps at 13.3 on real data.** That is the one question worth a test. The gate starts the fit at the true size, place and contrast, from the equal-area disc, from the truth's own outline cut to bands 3, 4 and 8, and from the truth. The default itself keeps at most band 4 of any start, so the two finer starts enter after the stages that would crop them. No library shape is closer than these at the same level of detail.
- **If the gate fails, ideas 3 and 4 close for this line**, and 13.3 needs another objective. The earlier pipeline recovered 8 of 10 there with damped data, which the default excludes.
- **In the several-body line both ideas are already tested in a stronger form.**
  - The repaired birth scans an exact library of discs. Its gain carried over to ellipses unchanged: +0.219 on discs at +1.0 and +2.0, and +0.235 on ellipses at +1.0 ([activity 44](../../recover_multiple_interfaces/44_test_the_repaired_birth_blind/results.md)). The shape of the library is not what limits it.
  - The fit started from the April network's map, added to the selector, gave 0.258 against 0.261; alone it gave 0.347 against the network's 0.357 ([activity 36](../../recover_multiple_interfaces/36_refine_network_maps_with_the_boundary_fit/results.md), open rows). A small network of ours would not draw a better map than that one.
- **Idea 4's target is too coarse for our scenes.** A 66-number code has a floor of 0.58 on three discs and 0.80 on a small one (check 4). The April network scores 0.386 with a pixel map.

### 2. A fixed-length unknown (idea 6)

**This is the only idea pointed at something we have measured.** In the several-body line the search loses bodies and the objective would keep them: from the true discs the fit holds 0.228, against 0.715 for the committed fit on the same open rows ([activity 39](../../recover_multiple_interfaces/39_find_why_the_fit_drops_separated_discs/results.md)). On fresh rows the repaired fit scores 0.31 to 0.70 by group ([activity 44](../../recover_multiple_interfaces/44_test_the_repaired_birth_blind/results.md)). An unknown with no body count would have no bodies to lose.

**The Zernike mask code cannot be it.**

- **It cannot draw our scenes with the numbers one view can fix.** One view gives 32 complex readings, 64 real numbers. With 66 numbers the code's best map of three discs has image error 0.58. It reaches 0.33 at 496 numbers and 0.23 at 2,016 (check 4). Three discs as curves are 12 numbers with no such floor.
- **So the inversion would need a prior to fill the gap**, which makes it a pixel method on a smooth basis. BIM is the pixel method we already compare with: 0.75 on the fresh discs of activity 44.
- **Cutting the map at one half rescues the picture, not the count.** After the cut the area error is 0.07 at 231 numbers, but 0.21 at 66, where a small disc is lost whole. That reading is a level set of a smooth function, a known method family (parametric level sets; cited from memory, not re-read). It would be a new inverse method with no part of our node-free forward, and nothing in the records says it would search better.
- **The cheap half was tested.** Reading bodies off a soft map and starting the fit there is activity 36: the seeds were worse than the map they came from, 0.422 against 0.357.

The doc's own expectation for E6 ("it will likely not reach it") holds, and for the reason it gives.

### 3. The visibility limit (idea 2)

**The measurement the doc asks for exists, in a better form.** The solver's observable frontier is exact, not weak-scattering, and is on the axis the fit steps along. It was saved on 19 November for five scenes at every catalog frequency.

- **The doc's rule, with the right background, is the default ladder.** For the 65 mm start, 2ka − 1 at the top frequency of each ladder stage is 0.7, 2.3, 4.0, 5.7 and 7.3. The default bands are 1, 3, 5, 7 and 9 (check 5d).
- **The saved frontiers lie well above the rule.** On the circle at contrast 4 by 5.8 harmonics on average; on kite, C-shape and Aphex Twin by more (check 5c).
- **What is visible does not decide what to release.** Capping bands at the measured frontier failed on the measured cylinder (87.4%). Widening the ladder by two recovered `c_shape__c4` and lost both Aphex Twin fits ([schedule results](../../investigate_bem_stage_scheduling/03_compare_schedule_effects/results.md)). A closed-form limit would meet the same wall.
- **A Zernike axis would blur the atlas.** One boundary harmonic spreads over every radial order (check 3).
- **One by-product, an observation only.** On three saved circle states the frontier follows (k outside + k inside) × radius, with slope 0.90 to 1.05 and an offset of 1.2 to 2.8. Two layouts, contrasts 1.76, 3.05 and 4. It is not a tested rule.

### 4. The error split (idea 1)

**The formulas are right and the split is exact** (checks 1 and 2). It still decides nothing.

- **Its question is answered.** E1 asks whether the failed cases are wrong at coarse or at fine scale. Today's misses go wrong in the first stages: size and material at 13.3, and the opening of the C-shape at band 3. Both are coarse.
- **Its rule cannot tell the two apart.** A pure radius error of 20% keeps 80% of its area above order 4. A 10% bend at boundary harmonic 2, plainly a coarse error, has 5.7% of its area at orders up to 4. The rule asks for "more than about half".
- **The several-body line already splits its error by cause**: place (registered image error, [activity 37](../../recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/results.md)), count and birth ([activity 39](../../recover_multiple_interfaces/39_find_why_the_fit_drops_separated_discs/results.md)), material at the bound ([activity 44](../../recover_multiple_interfaces/44_test_the_repaired_birth_blind/results.md)).
- **The one way a linear mask code could lower the error itself is by averaging maps, and that is tested.** On 24 development scenes, clean, a half blend of our map and the April map beat both parts, 0.318 against 0.384 and 0.354. Choosing by replay beat the blend, 0.246; a fitted weight matched the choice, 0.252 ([activity 09](../../recover_multiple_interfaces/09_correct_learned_images_with_boundary_fits/results.md)). On a common pixel grid no code is needed for this.

### 5. Region queries (idea 5)

- **It does not return a map.** Asked on every pixel it becomes an image network, which our two learned comparators already are.
- **It gives up the boundary fit**, the part of our work that leads without a learned prior.
- **Its evidence is one audio table**, and the doc itself expects raw region parameters to do as well on simple regions.

## Changing the problem

**No.** The user allowed it: "if an idea turns out to be interestingf we can even change the problem for it."

- **E5 is the doc's candidate.** It would trade a physics method that leads in places for a learned one that starts behind two released networks.
- **Idea 6 would change the method, not the problem**, and its Zernike form fails before any inversion.
- **Outside the doc:** the records say our lead is largest with many views and frequencies ([final comparison](../../final_comparison_report.md)) and smallest with one view. The summary already lists "more than one transmitter or frequency" as untested. No shape code is needed for that step, and it is the user's to choose.

## The numeric checks

Script: [checks.py](checks.py). Full output: [checks_output.txt](checks_output.txt). Run once on 19 December 2026 in the EMNerf environment, 1 min 45 s on the CPU. Check 5 reads saved files and solves nothing.

| Check | What it tests | Result |
|---|---|---|
| 1 | E0: the code of a disc of radius 0.5, by a raster and by a boundary integral | Boundary route: 0.250000 and −0.562500, the doc's exact values. Raster at 300: 0.250291 and −0.562936. On a kite the two routes agree to 1 × 10⁻⁴ over orders 0 to 8 |
| 2 | E1: discs of radius 0.5 and 0.6 | Mismatch area 0.3456; order 0 carries 11.0% and order 2 carries 5.0%, as the doc says. Orders up to 4 carry 19.9%, up to 10 42.9%, up to 20 68.0% |
| 3 | E1's rule: a disc against the same disc bent by one boundary harmonic, equal area | Harmonic 2, 10%: 5.7% of the area at radial orders up to 4, 14.9% up to 10. Harmonic 8, 5%: 0.0% and 0.1%. By angular order the error starts at the harmonic itself: 42.4% there, nothing below |
| 4 | E6: image error of the code's best map, and area error after a cut at one half | Table below |
| 5a | E2: where the transform of a Zernike polynomial turns on | At half its peak near q = n, as the doc assumes |
| 5b | E2: the benchmark's medium | k = 12.83 rad/m at 0.25 GHz; permittivity 6.00 |
| 5c | E2: the doc's rule against the saved 1% frontiers | Circle truth at contrast 4: frontiers 4, 6, 9, 14, 20 at 0.25, 0.5, 1, 1.75 and 2.5 GHz against 0.3, 1.6, 4.1, 8.0, 11.8. Kite, C-shape and Aphex Twin at 2.5 GHz: 26, 43, 48 |
| 5d | E2: the default ladder against the doc's rule | Bands 1, 3, 5, 7, 9 against 0.7, 2.3, 4.0, 5.7, 7.3 |

**Check 4.** Shapes sized like our disc scenes, in the circle around the 2 m square. Each cell: image error of the decoded map / area error after the cut.

| Numbers in the code | 36 | 66 | 231 | 496 | 1,035 | 2,016 |
|---|---|---|---|---|---|---|
| One disc, radius 0.16 m | 0.88 / 1.00 | 0.80 / 1.00 | 0.50 / 0.02 | 0.40 / 0.12 | 0.36 / 0.01 | 0.30 / 0.04 |
| One disc, radius 0.39 m | 0.50 / 0.05 | 0.40 / 0.09 | 0.31 / 0.01 | 0.26 / 0.00 | 0.22 / 0.01 | 0.19 / 0.00 |
| Three discs | 0.76 / 0.69 | 0.58 / 0.21 | 0.39 / 0.07 | 0.33 / 0.03 | 0.27 / 0.02 | 0.23 / 0.01 |
| A ring, 0.25 to 0.45 m | 0.76 / 1.29 | 0.75 / 1.24 | 0.47 / 0.13 | 0.32 / 0.02 | 0.31 / 0.04 | 0.27 / 0.02 |

For scale: on fresh discs the repaired fit scores 0.314 and the April network 0.386 (blind, activity 44). These floors are the drawing error alone, before any inversion.

## The paper, read again

Read on 19 December 2026 through a fetch agent: arXiv 2604.07522, version 2. Sections 1 to 4.2 came back verbatim; Section 4.3 on, with Tables 4 to 6, came back as a summary.

- **The doc's reading holds** on the code, its linearity, the rotation phase, FreqProp at 0.6, the pose and joint codes, the two opposite statements about β, and the three result tables.
- **Three small differences.**
  - The paper does not say in so many words that holes or several pieces are allowed. It says earlier methods assume shapes without holes and that it overcomes this.
  - The reconstruction test reports a mean squared error and gives no number per code length in the text. The cut at 0.2 is "for better visualization".
  - The arXiv text calls itself a technical report by one author; I did not check the conference page.
- **The doc's own cautions are sound**: not borrowing FreqProp or β, the note that codes of overlapping parts do not add, and its list of what was not verified.

## Limits

- **Reading and small checks.** The gate's outcome is not known; activity 02 is a proposal and nothing in it has run.
- **Check 4 uses four analytic scenes, not the scored truth files**, and the code's projection. A level-set function fitted for the cut could need fewer numbers than the projection does.
- **Check 5c sets an order-of-magnitude rule against a 1% threshold.** The circle observation rests on three saved states.
- **The rank-1 line counts nine cases as the most a start could give.** Nothing shows a start gives any.
- **I did not weigh the ideas against the measured targets beyond what activity 37 records.**
- **The paper's later sections reached me as a summary**, and the level-set citation is from memory.
