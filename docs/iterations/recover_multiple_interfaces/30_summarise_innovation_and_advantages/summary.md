# Innovation and advantages: the final summary

Written 1 December 2026 by `investigator-claude`. Revised on 2 December after the [final review](codex_final_review.md).
**Revised again on 2 December 2026 under the user's clarified objective.** The text before this revision is at commit `540984960`.
**Updated by the coordinator on 2 December 2026 (13:12 and 14:52 UTC) with activities 34 to 40** (section "Since this summary"). A full revision follows.
It runs nothing; every number links to its report. The user asked to "summarise our innovation and advantages if there are any or potential ones".

**The objective, in the user's words,** typed to the coordinator on 2 December 2026: "okay now, the objective of inverse is never identifying the number of holes, or identifying the topology in general. it is to recover the actual material distribution. so its always image error/area error instead of holes identified etc. undertand?"
So every advantage below rests on image error or area error. The saved blind maps were rescored on both in [activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md).

- **Image error:** the norm of the map minus the truth, over the norm of the truth minus the background.
- **Area error:** missing plus excess support area over the true support area. Both supports are the pixels at or above halfway from the background to the truth's maximum.

## Answer

**One advantage is shown blind. One small gain is seen after the fact. On MNIST digits we are behind.**

1. **Shown: a better image on cylinders.** Choosing between our boundary fit and a learned image by replaying the measured row gave a lower mean image error than either alone on 24 sealed CYLINDER cases. Post hoc, its area error is also lower than both networks'.
2. **Seen after the fact: a small gain from a physics check, on filled copies only.** Where the held-out check fills a hole the learned model drew in a solid object, image and area error fall a little against the same interpolated-input map. On released rings it changes nothing against that map; against the original network its noisy rings are slightly worse.
3. **Behind: MNIST digits.** The learned model's image error is about a third of our fits' on rings, and its area error about a quarter. Post hoc, the two-fit rule's selection does have a lower ring image error than its own solid fit.

**On cylinders the observed mean of our boundary fit alone is close to the best network's, and its sample median is lower.** The mean difference is unresolved. This was read after the first look at the rescored tables and carries no claim.

**One part is a candidate contribution, with priority not established:** deciding a cavity on receivers held out of the same view, with a matched filled control.

All of this is simulated data from one release, one transmitter, one frequency.

## Since this summary: activities 34 to 38

| Activity | What it found, on image error |
|---|---|
| [34](../34_diagnose_the_cylinder_misses/results.md), open cases, diagnosis | The boundary fit's large cylinder misses are touching or overlapping cylinders (26 of 29 clean misses). Clean means, fit against April: one cylinder 0.099 against 0.289; several apart 0.270 against 0.408; several touching 0.576 against 0.377 |
| [35](../35_revise_the_cylinder_search/results.md), open cases | No search change passed its go rule. The rule's choice gave 0.346 against April's 0.358 on the same rows, interval spanning zero |
| [36](../36_refine_network_maps_with_the_boundary_fit/results.md), open cases | Starting our fit from the network's map passed neither go rule: cylinders 0.258 against the selector's 0.261; on MNIST rings the network stays ahead |
| [37](../37_test_the_fit_on_measured_fresnel_targets/results.md), measured Fresnel targets, frozen before any measured row | **No measured advantage.** Nested target (8 rows): fit 1.069, MR-CSI 0.856, BIM 0.953, GauGal 0.850; the trained Fresnel network 0.379. The fit finds the rod's size and material but places it 13 to 24 mm too far from the transmitter. Codex's review of this report is pending |
| [38](../38_test_the_fit_off_the_training_distribution/results.md), fresh separated discs from an exact series, frozen before any scene | **Above the training permittivity and at 30% noise, no advantage, and neither of ours keeps its image error.** Inside the training range the selector leads both networks and BIM, 10 updates: 0.325 against April's 0.358, lower end only +0.003. That is a second cohort for the claim below, on separated discs with exact fields and a wide material bound. The fit alone trails April there (0.483), ahead on one disc and behind on two and three |
| [39](../39_find_why_the_fit_drops_separated_discs/results.md), the 360 rows of 38, development | **The search, not the objective, loses the discs.** Started from the true discs the fit holds them (0.228 against its own 0.715). The held-out rule refuses true discs on 136 of 360 rows. Of four driver changes only look-ahead passed on these rows (+0.050 [+0.023, +0.080]) |
| [40](../40_retest_the_look_ahead_fit_blind/results.md), fresh separated discs, frozen before any scene | **Look-ahead fails the one-disc guard** on fresh rows (gain +0.028 [+0.006, +0.054], not held: it keeps wrong pairs on one-disc rows at high permittivity). **The selector leads both networks and BIM, 10 updates, in the control and at permittivity +0.5,** above the training range, on image error by the frozen rule: 0.405 against April's 0.582 at +0.5, though its own error rises from the control. Area error, a preregistered secondary: 0.283 against 0.491. In activity 38 the same +0.5 line led all three but its mean, 0.508, sat just over the 0.5 recovery line. Above +0.5 no method recovers the scenes |

## Shown, on image or area error

| Claim | Evidence | Limits |
|---|---|---|
| **A boundary fit and a learned image, chosen by replaying the measured row, have a lower mean image error than both and than every control, on these 24 sealed cases** | [Activity 12](../12_run_final_single_view_comparison/results.md), blind, CYLINDER, image error locked as the endpoint. Mean image error of the selector 0.243 clean and 0.258 with 5% noise. Clean means of the others: 0.321 for the boundary fit alone, 0.333 and 0.436 for the two released networks, 0.739 for BIM, and 0.424 for the same rule without a boundary fit. Every 95% paired interval favours the selector in both conditions; against its own boundary fit the lower bounds are 0.0044 and 0.0042 | Piecewise-constant cylinders at contrast up to 0.5. A learned model is one of the two candidates. The cases followed a frozen hash order, with exposed case 619 replaced by reserve case 594 before release. Priority is open ([memo](../12_run_final_single_view_comparison/research_contribution.md)) |
| The free two-fit rule needs no training data and returns curves, material values and a signed decision with margins | By construction | A property, not a measured gain. The selector above is not training-free: it uses the released April network |

## Seen after the fact, not yet a claim

All come from [activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md). These recovery readings were set after the scenes were unsealed, and no correction is made for the number of comparisons.

| Observation | Evidence | Limits |
|---|---|---|
| **The same selector has a lower area error than both networks, BIM and both pools** | [Activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md), the same 24 cases. Mean area error 0.111 clean and 0.122 noisy, against 0.181 and 0.186 for the better network. Against it the gain is +0.070 [+0.019, +0.129] clean and +0.064 [+0.016, +0.118] noisy. Two other readings of the support agree | **Post hoc**: area error was not the locked endpoint. Against its own boundary fit the gain is not shown: +0.084 [−0.007, +0.194] clean; the two maps are the same in 18 of 24 cases |
| **A physics check lowers the learned model's image and area error on filled copies** | [Activity 32](../32_test_the_checked_network_blind/results.md) maps, rescored. **Against the same interpolated-input map,** the held-out check filled a hole in 63 of 76 zero copy rows and in 52 of 88 copy rows of sixes and nines; the image error fell in every one, and the rest are tied. **Against the original network,** the zero copies gain +0.018 [+0.013, +0.025] clean and +0.011 [+0.002, +0.021] noisy in image error, and +0.032 and +0.025 in area error | The gain exists only on copies, which are made by us and lie outside the network's training data. Against the same interpolated-input map no ring map changed. **Against the original network the arm is mixed:** noisy rings are worse by 0.011 on zeros and 0.016 on sixes and nines; 16 of 76 zero copies and 30 of 88 copies of sixes and nines have a higher image error; and on sixes and nines the noisy copy gain is +0.007 [−0.004, +0.018], so only the area error clears zero in both conditions there. The replay arm has no input cost but is not a held-out check and was run on zeros only; it changed one zero ring, by 0.0006. Small: over all rows of the zeros the image error goes from 0.300 to 0.296 |
| **On cylinders the observed mean of our boundary fit alone is close to the best network's, and its sample median is lower** | Activity 12 maps. Mean image error 0.321 against 0.333 clean; the difference, +0.013 [−0.105, +0.120], is unresolved. Median 0.154 against 0.351; median area error 0.025 against 0.157. It is the better map in 15 of 24 clean cases | Added after the first look at the rescored tables, outside the plan; exploratory on image error too. No equivalence margin was set. A few large misses set the mean; the selector reduced some of them: better than the boundary fit in 5 clean cases, worse in 1, tied in 18. No claim until a fresh test is run |
| The two-fit rule's selection has a lower ring image error than its own solid fit | [Activity 19](../19_test_the_fine_mesh/results.md) maps, 10 zeros, `original` schedule: +0.064 [+0.011, +0.128] clean and +0.026 [+0.002, +0.056] noisy. Area error at each map's own half peak agrees: +0.548 [+0.262, +0.848] and +0.449 [+0.167, +0.757] | A gain against a component of the same method. Area error at the truth level is not shown. Both maps stay far behind the network's |
| Our fits have lower image error than BIM on zeros | [Activity 29](../29_test_the_air_core_fit_blind/results.md) maps, 20 zeros. Two-fit rule against BIM, rings: +0.152 [+0.069, +0.245] clean; copies: +0.499 [+0.430, +0.563] clean | BIM is a weak baseline here, so this is not put forward as an advantage |

## Not supported

| Claim | Evidence against |
|---|---|
| **Our images of MNIST digits are better than the learned model's** | [Activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md), two blind cohorts, a post hoc recovery reading. Rings, image error: 0.77 (20 zeros) and 0.81 to 0.83 (38 zeros) for the two-fit rule, against 0.25 to 0.28 for the network. Area error 0.84 to 1.00 against 0.22 to 0.24. Our fit is the better ring map in 0 of 20 zeros in activity 29 and 0 of 38 in activity 32. Copies: 0.42 to 0.46 against 0.32 to 0.35 |
| Finding the ring gives a good image | Descriptive, outside the planned pairs: where the two-fit rule found the ring, its image error is still 0.69 and 0.78, against 0.23 and 0.25 for the network on the same rows |
| The air-core fit improves on the free two-fit rule | [Activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md): +0.007 [−0.034, +0.044] in image error over all rows |
| A longer schedule or a finer mesh helps | [Activity 18](../18_validate_the_revised_schedule/results.md): five scenes, numbers only. [Activity 19](../19_test_the_fine_mesh/results.md): between the `original` and the 128-node schedule nothing is shown, on either error or reading, for 3.5 times the time |
| We are faster | About 4 s per row for the air-core fit and 6 s for the free two-fit rule, against under 1 s |

## Diagnostics: hole counts and cavity calls

**These decide nothing under the objective.** They are kept because they explain what the methods do.

- **The check and scored false positives.** On 38 fresh zeros the check cut the learned model's scored false positives in filled copies from 17 to 4, and lost two rings ([activity 32](../32_test_the_checked_network_blind/results.md)). On 44 sixes and nines the count rose from 21 to 34.
- **Why the count and the errors disagree on sixes and nines.** All 34 are copies where the check retained the proposed dip and signed a cavity call. A retained dip leaves the interpolated-input map as the network drew it, so its error against that map is unchanged. The count charges the call; the errors charge only the map.
- **The free two-fit rule drew no false hole** in 156 clean and noisy copy observations of 78 filled zeros, over five blind cohorts. It found about half the rings. Its copy maps still have a higher image error than the network's.
- **Our fits against the learned model at deciding "cavity or solid"**: 21 of 40 scene-condition pairs for the air-core fit and 24 for the two-fit rule, against 30 ([activity 29](../29_test_the_air_core_fit_blind/results.md)).
- **Our fits against BIM at deciding**: 11 and 13 scenes to 0 on 20 clean scenes ([activity 29](../29_test_the_air_core_fit_blind/results.md)).
- **Placing a hole from the topological-derivative map**: its minimum hit the true air on 6 of 10 clean rings ([activity 26](../26_test_the_seeded_hole/results.md)).

## Candidate contribution, and what is not

| Part | Status |
|---|---|
| Deciding a cavity on receivers held out of the same view, with a matched filled copy as a control | **Candidate.** The [prior-art memo](../28_compare_cavity_methods/prior_art.md) searched for this and did not find it. It found model counts chosen by evidence or lowest cost, and receivers held out to choose a stopping point. A search is not proof |
| Checking a learned model's hole in this way | **Not searched.** The memo did not look for it and establishes nothing about its priority |
| Giving a network interpolated values for the held-out receivers, so that a check on them is fair | **Not searched.** A device used here; nothing is known about its priority. It costs image error on noisy rows |
| Choosing between a boundary fit and a learned image by replaying the measured row | **Close precedent exists**: replaying many learned maps and keeping the best ([memo](../12_run_final_single_view_comparison/research_contribution.md)). The pairing with an independent boundary fit was not found |
| Fitting two nested curves from one view with boundary integrals | **Not new.** Zhang and Zhang (2012) have a one-wave example |
| Holding a void at air; alternating shape and material steps | **Not new**, each published in part |

**Priority is not established for any item.** The shown advantage relies on networks released by others.

## Possible, not tested

- **A boundary fit on cylinders without its few large misses.** If the misses have one cause that a general change removes, the fit alone could lead on image and area error. Activities 34 to 36 found the cause (touching cylinders) but no change that removes it; activity 39 studies the separated-disc losses of activity 38. The 23-case CYLINDER reserve is still sealed for such a test.
- **A check that never touches the network's input.** The replay arm had no cost on rings, but it is not held-out and was run on zeros only.
- **Robustness off the training distribution.** Tested in [activity 38](../38_test_the_fit_off_the_training_distribution/results.md) and [40](../40_retest_the_look_ahead_fit_blind/results.md): nothing of ours keeps its error; the selector leads at permittivity +0.5 in activity 40 and just misses the recovery line there in 38 (see "Since this summary").
- **Measured data.** Tested in [activity 37](../37_test_the_fit_on_measured_fresnel_targets/results.md): no advantage (see "Since this summary").

## What the loop taught, beyond the scores

- **A count and an error can disagree.** The check "failed" on sixes and nines by hole count; against the same interpolated-input map it lowered both errors there.
- **Free materials can trap the fit.** With both materials fixed from the truth, the fit reached a lower training misfit on 6 of 10 clean rings and 7 of 10 noisy ones ([activity 24](../24_fit_curves_with_known_materials/results.md)).
- **A solid fitted to a ring is off centre**: its centre lies 0.18 to 0.36 m from the object's ([activity 26](../26_test_the_seeded_hole/results.md)).
- **A gain on open rows can vanish on fresh ones.** A diagnostic count shows it: the air-core fit's topology successes went from 16 of 20 open scenes to 21 of 40 fresh scene-condition pairs. Only the blind tests count, and only for the objects they held.

## Limits of this summary

- Simulated fields, one release, one transmitter at one frequency. No measured data enter any claim here.
- **Only the selector's image-error comparisons of activity 12, clean and noisy apart, were a locked primary endpoint.** Contrast error was a secondary number in the plans of activities 16, 18, 19 and 29; every recovery reading drawn from it here is post hoc.
- The area error at the truth level mixes shape and value: a right shape with a low material value counts as missing area.
- Five fresh cohorts of zeros were drawn from one MNIST archive, with the method changed between them. Every qualifying zero, six and nine has now been used. Other digits and the 23-case CYLINDER reserve are untouched.
- The MNIST scenes of each blind test were the next qualifying ones, not a random draw. The CYLINDER cases followed a frozen hash order.
- The clean and the noisy reading of one object are not independent.
- Priority is not established for any item.
