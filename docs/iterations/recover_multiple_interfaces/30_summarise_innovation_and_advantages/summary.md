# Innovation and advantages: the final summary

Written 1 December 2026 by `investigator-claude`, and made final after the blind test of [activity 32](../32_test_the_checked_network_blind/results.md), where the coordinator stopped the loop. It runs nothing; every number links to its report.
The user asked to "summarise our innovation and advantages if there are any or potential ones".

## Answer

**Two advantages are shown blind. Both come from pairing our physics with a learned model, and both are narrow.**

1. **A better image, on cylinders.** Choosing between our boundary fit and a learned image by replaying the measured row gave a lower image error than either alone on 24 sealed CYLINDER scenes.
2. **Fewer false holes, on centred zeros.** A physics check on receivers the network never saw removed most of the learned model's false holes on 38 fresh zeros, and lost two rings.

**The second does not transfer.** On sixes and nines the same check added false holes.

**Our fits alone show no advantage over the learned model at deciding "cavity or solid".** They do have one solid property: the free two-fit rule has never drawn a hole in a solid object.

**One part looks new in print, with priority not established:** deciding or checking a cavity on receivers held out of the same view.

All of this is simulated data from one release, one transmitter, one frequency. The archive's fresh zeros are now used up.

## Shown

| Claim | Evidence | Limits |
|---|---|---|
| **A boundary fit and a learned image, chosen by replaying the measured row, beat both and every control on image error** | [Activity 12](../12_run_final_single_view_comparison/results.md), blind, 24 sealed CYLINDER scenes. Mean contrast error 0.243, against 0.321 for the boundary fit alone, 0.333 and 0.436 for the two released networks, 0.739 for BIM, and 0.424 for the same rule without a boundary fit. Every 95% paired interval lies above zero, clean and with 5% noise | Piecewise-constant cylinders at contrast up to 0.5. A learned model is one of the two candidates. The measure is image error. Priority is open ([memo](../12_run_final_single_view_comparison/research_contribution.md)) |
| **A physics check on held-out receivers reduces the learned model's false holes on centred zeros, without losing rings beyond a fixed limit** | [Activity 32](../32_test_the_checked_network_blind/results.md), blind, 38 fresh zeros, rule fixed before release. Ring-sized holes in the 76 filled copies fall from 17 to 4. The scene scores sum to +13; exact two-sided test 0.017. Rings found fall from 74 to 72 of 76. The same maps before and after the check give +15, test 0.004, so the gain is the check's own | Zeros only. The filled copies are made by us and lie outside the network's training data. The idea was formed on rows opened by earlier looks. The pair uses the released network. An observed tolerance on rings, not a population claim |
| **The free two-fit rule draws no hole in a solid object** | 156 of 156 filled copies kept solid over five blind cohorts: 80 in activities 16, 18, 19 and 29 ([recount](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/recount.json)) and 76 in [activity 32](../32_test_the_checked_network_blind/results.md) | It finds only about half the rings: 39 of 78 clean and 37 of 78 noisy over the same cohorts. Zeros and their filled copies only |
| It needs no training data and returns curves, material values and a signed decision with margins | By construction | A property, not a measured gain |
| It decides better than BIM at this contrast | [Activity 29](../29_test_the_air_core_fit_blind/results.md): 11 scenes to 0, exact test 0.001 | BIM found no ring on any open or blind row. A weak baseline, so not put forward as an advantage |

## Where the check fails, and why

On 44 sixes and nines, a separate stratum never pooled with the zeros, the check gave **no reduction**: the scene scores sum to −13, with 10 false holes removed and 23 added. For nines alone the exact test is 0.028 on the wrong side ([activity 32](../32_test_the_checked_network_blind/results.md)).

**The likely mechanism: an accepted dip becomes a full air hole.** This was read from the frozen files after unsealing and is not a tested claim.

- The check has two answers, "air cavity" or "fill it".
- In a filled six or nine the network draws a small enclosed dip, a quarter the size of a zero's hole. It is too small to be charged to the network as a hole.
- Keeping that dip lowers the held-out misfit a little, enough to pass the two margins thinly: by 0.001 to 0.065.
- The call "cavity" is then scored as a hole. 21 of the 23 added holes arose this way. The other two are ring-sized holes the network drew only when given the interpolated inputs, which the check accepted.

So the check is not a general verifier. Activity 31 had seen this weak point on open rows, and it was frozen in as it stood.

## Candidate innovation, and what is not

| Part | Status |
|---|---|
| Deciding or checking a cavity on receivers held out of the same view, with a filled copy of each object as a control | **Candidate.** The [prior-art memo](../28_compare_cavity_methods/prior_art.md) found model counts chosen by evidence or lowest cost, and receivers held out to choose a stopping point, but not this. A search is not proof |
| Giving a network interpolated values for the held-out receivers, so that a check on them is fair | **Candidate**, as a device. Not searched for on its own |
| Choosing between a boundary fit and a learned image by replaying the measured row | **Close precedent exists**: replaying many learned maps and keeping the best ([memo](../12_run_final_single_view_comparison/research_contribution.md)). The pairing with an independent boundary fit was not found |
| Fitting two nested curves from one view with boundary integrals | **Not new.** Zhang and Zhang (2012) have a one-wave example |
| Holding a void at air; alternating shape and material steps | **Not new**, each published in part |

**Priority is not established for any item.**

## Not supported

| Claim | Evidence against |
|---|---|
| Our fits decide "cavity or solid" better than the learned model | [Activity 29](../29_test_the_air_core_fit_blind/results.md), blind: scenes succeeding 21 and 24 of 40 for our two versions, 30 for the learned model |
| The check is a general verifier | [Activity 32](../32_test_the_checked_network_blind/results.md), transfer stratum: it adds false holes on nines |
| The air-core fit improves on the free two-fit rule | Open rows 16 against 11 of 20 ([activity 27](../27_test_the_air_core_fit/results.md)); fresh rows 21 against 24 of 40, with 3 false holes |
| Our images of these objects are better | Contrast error 0.59 against 0.30 for the learned model, blind |
| We are faster | About 4 to 6 s per row against under 1 s |
| A hole can be seeded from the topological-derivative map of one view | [Activity 26](../26_test_the_seeded_hole/results.md) stopped at its own rule: the map missed the hole on 4 of 10 rings |
| A longer schedule or a finer mesh helps | [Activity 18](../18_validate_the_revised_schedule/results.md): worse blind. [Activity 19](../19_test_the_fine_mesh/results.md): one scene of ten for 3.5 times the time |

## Possible, not tested

- **A check with a third answer.** A check that could keep a shallow dip without calling it air might transfer to small holes. Any such change needs fresh blind scenes, and no fresh zero is left in this archive.
- **Robustness off the training distribution.** Filled copies are the only such case tested.
- **Measured data.** Nothing here has been tried on measured fields.

## What the loop taught, beyond the scores

- **Free materials trap the fit.** With both materials fixed the fit ended lower on 6 of 10 rings ([activity 24](../24_fit_curves_with_known_materials/results.md)).
- **A solid fitted to a ring sits in the wrong place**, 0.18 to 0.36 m from the object ([activity 26](../26_test_the_seeded_hole/results.md)).
- **A gain on open rows can vanish on fresh ones.** The air-core fit went from 16 of 20 to 21 of 40. The checked network held on zeros and reversed on nines. Only the blind tests count, and only for the objects they held.

## Limits of this summary

- Simulated fields, one release, one transmitter at one frequency. No measured data enter any claim here.
- Five fresh cohorts of zeros were drawn from one archive, with the method changed between them. **No fresh zero remains**: every qualifying zero, six and nine has now been used.
- The scenes of each blind test were the next qualifying ones, not a random draw.
- Priority is not established for any item.
