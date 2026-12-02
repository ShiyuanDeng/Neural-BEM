# Innovation and advantages: the final summary

Written 1 December 2026 by `investigator-claude`, and made final after the blind test of [activity 32](../32_test_the_checked_network_blind/results.md), where the coordinator stopped the loop. Revised on 2 December after the [final review](codex_final_review.md): wording and numbers only. It runs nothing; every number links to its report.
The user asked to "summarise our innovation and advantages if there are any or potential ones".

## Answer

**Two advantages are shown blind. Both come from pairing our physics with a learned model, and both are narrow.**

1. **A better image, on cylinders.** Choosing between our boundary fit and a learned image by replaying the measured row gave a lower mean image error than either alone on 24 sealed CYLINDER cases.
2. **Fewer scored false positives, on centred zeros.** A physics check on receivers the network never saw cut the learned model's scored false positives on 38 fresh zeros, and lost two rings.

**The second does not transfer.** On sixes and nines the checked arm scored worse.

**Our fits alone show no advantage over the learned model at deciding "cavity or solid".** They do have one solid property: the free two-fit rule drew no false hole in 156 blind copy observations.

**One part is a candidate contribution, with priority not established:** deciding a cavity on receivers held out of the same view, with a matched filled control.

All of this is simulated data from one release, one transmitter, one frequency. The archive's fresh zeros are now used up.

## Shown

| Claim | Evidence | Limits |
|---|---|---|
| **A boundary fit and a learned image, chosen by replaying the measured row, have a lower mean image error than both and than every control, on these 24 sealed cases** | [Activity 12](../12_run_final_single_view_comparison/results.md), blind, CYLINDER. Mean contrast error of the selector 0.243 clean and 0.258 with 5% noise. Clean means of the others: 0.321 for the boundary fit alone, 0.333 and 0.436 for the two released networks, 0.739 for BIM, and 0.424 for the same rule without a boundary fit. Every 95% paired interval favours the selector in both conditions; against its own boundary fit the lower bounds are 0.0044 and 0.0042 | Piecewise-constant cylinders at contrast up to 0.5. A learned model is one of the two candidates. The measure is image error. The cases followed a frozen hash order, with exposed case 619 replaced by reserve case 594 before release. Priority is open ([memo](../12_run_final_single_view_comparison/research_contribution.md)) |
| **A physics check on held-out receivers reduces the learned model's scored false positives on centred zeros, without losing rings beyond a fixed limit** | [Activity 32](../32_test_the_checked_network_blind/results.md), blind, 38 fresh zeros, rule fixed before release. Scored false positives in the 76 filled-copy observations fall from 17 to 4. The scene scores sum to +13; exact two-sided test 0.0166. Rings found fall from 74 to 72 of 76. The same maps before and after the check give +15, test 0.0043, so the gain is the check's own | The two arms are charged differently: the network for a ring-sized hole in its map; the checked network for a cavity call of any size or a ring-sized hole in the selected map. Of its 4, 2 are visible ring-sized holes. Zeros only. The filled copies are made by us and lie outside the network's training data. The idea was formed on rows opened by earlier looks. The pair uses the released network. An observed tolerance on rings, not a population claim |
| **The free two-fit rule drew no false hole in a filled zero** | 0 false holes in 156 clean and noisy copy observations of 78 filled zero controls, over five blind cohorts: activities 16, 18, 19 and 29 ([recount](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/recount.json)) and [32](../32_test_the_checked_network_blind/results.md) | A descriptive tally over five cohorts, not one test. It finds about half the rings: 39 of 78 clean and 37 of 78 noisy ring observations of the same 78 zeros |
| It needs no training data and returns curves, material values and a signed decision with margins | By construction | A property, not a measured gain |
| Our fits decide better than BIM at this contrast | [Activity 29](../29_test_the_air_core_fit_blind/results.md), 20 clean scenes: the air-core fit 11 scenes to 0, exact test 0.001; the free two-fit rule 13 to 0, exact test 0.0002 | BIM found no ring on any open or blind row. A weak baseline, so not put forward as an advantage |

## Where the check fails, and why

On 44 sixes and nines, a separate stratum never pooled with the zeros, **the checked arm scored worse on these transfer copies and failed its reduction criterion** ([activity 32](../32_test_the_checked_network_blind/results.md)).

- **The whole stratum:** the scene scores sum to −13, exact two-sided test 0.0855. Scored false positives rose from 21 to 34 of 88 copy observations, while visible ring-sized holes in the selected maps fell from 21 to 11.
- **The same maps before and after the check:** −12, test 0.12.
- **By digit, a prespecified breakdown with no verdict of its own:** nines −13 of 34 scenes, test 0.028; sixes 0 of 10.
- The evidence does not establish harm in a wider population.

**The likely mechanism: the check retains the dip and signs a cavity call.** This was read from the frozen files after unsealing and is not a tested claim.

- The check has two answers, "air cavity" or "fill it".
- In a filled six or nine the network often draws an enclosed dip smaller than ring size, which is not charged to the network alone.
- Keeping that dip lowers the held-out misfit a little, enough to pass the two margins thinly: the absolute margin by 0.0025 to 0.061 and the relative one by 0.0013 to 0.065.
- The signed call is then a scored false positive. 21 of the 23 added arose this way. The other two are ring-sized holes the network drew only when given the interpolated inputs, which the check accepted.

The true air regions of sixes and nines are about a quarter the size of the zeros' (median 83 and 82.5 pixels against 320). Whether size or position is the cause is a hypothesis.

So the check is not a general verifier. Activity 31 had seen this weak point on open rows, and it was frozen in as it stood.

## Candidate contribution, and what is not

| Part | Status |
|---|---|
| Deciding a cavity on receivers held out of the same view, with a matched filled copy as a control | **Candidate.** The [prior-art memo](../28_compare_cavity_methods/prior_art.md) searched for this and did not find it. It found model counts chosen by evidence or lowest cost, and receivers held out to choose a stopping point. A search is not proof |
| Checking a learned model's hole in this way | **Not searched.** The memo did not look for it and establishes nothing about its priority |
| Giving a network interpolated values for the held-out receivers, so that a check on them is fair | **Not searched.** A device used here; nothing is known about its priority |
| Choosing between a boundary fit and a learned image by replaying the measured row | **Close precedent exists**: replaying many learned maps and keeping the best ([memo](../12_run_final_single_view_comparison/research_contribution.md)). The pairing with an independent boundary fit was not found |
| Fitting two nested curves from one view with boundary integrals | **Not new.** Zhang and Zhang (2012) have a one-wave example |
| Holding a void at air; alternating shape and material steps | **Not new**, each published in part |

**Priority is not established for any item.** Both shown advantages rely on networks released by others.

## Not supported

| Claim | Evidence against |
|---|---|
| Our fits decide "cavity or solid" better than the learned model | [Activity 29](../29_test_the_air_core_fit_blind/results.md), blind, 20 zeros read clean and with noise: scene-condition pairs succeeding 21 of 40 for the air-core fit and 24 for the free two-fit rule, against 30 for the learned model |
| The check is a general verifier | [Activity 32](../32_test_the_checked_network_blind/results.md), transfer stratum: more scored false positives on sixes and nines |
| The air-core fit improves on the free two-fit rule | Open rows 16 against 11 of 20 ([activity 27](../27_test_the_air_core_fit/results.md)); fresh rows 21 against 24 of 40, with 3 false holes |
| Our images of these objects are better | [Activity 29](../29_test_the_air_core_fit_blind/results.md), mean contrast error over all rows: 0.591 for the air-core fit, 0.598 for the free two-fit rule, 0.298 for the learned model |
| We are faster | About 4 s per row for the air-core fit and 6 s for the free two-fit rule, against under 1 s |
| A hole can be placed reliably from the topological-derivative map of one view | [Activity 26](../26_test_the_seeded_hole/results.md): the map's minimum hit the true air on 6 of 10 clean rings. The stop rule then prevented any seeded fit, so the fit itself is untested |
| A longer schedule or a finer mesh helps | [Activity 18](../18_validate_the_revised_schedule/results.md): worse blind. [Activity 19](../19_test_the_fine_mesh/results.md): one scene of ten for 3.5 times the time |

## Possible, not tested

- **A check with a third answer.** A check that could keep a shallow dip without signing it as air might transfer to small holes. Any such change needs fresh blind scenes, and no fresh zero is left in this archive.
- **Robustness off the training distribution.** Filled copies are the only such case tested.
- **Measured data.** Nothing here has been tried on measured fields.

## What the loop taught, beyond the scores

- **Free materials can trap the fit.** With both materials fixed from the truth, the fit reached a lower training misfit on 6 of 10 clean rings and 7 of 10 noisy ones ([activity 24](../24_fit_curves_with_known_materials/results.md)).
- **A solid fitted to a ring is off centre**: its centre lies 0.18 to 0.36 m from the object's ([activity 26](../26_test_the_seeded_hole/results.md)).
- **A gain on open rows can vanish on fresh ones.** The air-core fit went from 16 of 20 to 21 of 40. The checked network held on zeros and reversed on sixes and nines. Only the blind tests count, and only for the objects they held.

## Limits of this summary

- Simulated fields, one release, one transmitter at one frequency. No measured data enter any claim here.
- Five fresh cohorts of zeros were drawn from one MNIST archive, with the method changed between them. **No fresh zero remains**: every qualifying zero, six and nine has now been used.
- The MNIST scenes of each blind test were the next qualifying ones, not a random draw. The CYLINDER cases followed a frozen hash order.
- Counts out of 40, 76, 88 and 156 are clean and noisy observations of 20, 38, 44 and 78 source objects. Ring counts out of 78 are one condition of the 78 zeros. The two readings of one object are not independent.
- Priority is not established for any item.
