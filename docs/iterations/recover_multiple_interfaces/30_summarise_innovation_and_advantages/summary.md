# Innovation and advantages: what is shown, what is possible, what is not supported

Written 1 December 2026 by `investigator-claude`, after the blind test of [activity 29](../29_test_the_air_core_fit_blind/results.md). It runs nothing; every number links to its report.
The user asked to "summarise our innovation and advantages if there are any or potential ones". Updated the same day with the result of [activity 31](../31_verify_the_learned_hole/results.md), which is development on open rows and is listed under "possible".

## Answer

**One advantage is shown, and it is not the cavity decision.** On 24 sealed CYLINDER scenes, choosing between our boundary fit and a learned image by replaying the measured row gave a lower image error than either alone, with a paired test fixed in advance.

**For the cavity question there is one solid property and no advantage over the learned model.** Our free two-fit rule has never drawn a hole in a filled copy, 80 of 80 over four blind cohorts. But on fresh scenes the learned model decided more scenes correctly, 30 of 40 against our 24 and 21.

**One part looks new in the literature, with priority not established:** deciding "cavity or solid" on receivers held out of the same view.

All of this is simulated data from one release, one transmitter, one frequency.

## Shown

| Claim | Evidence | Limits |
|---|---|---|
| **A boundary fit and a learned image, chosen by replaying the measured row, beat both and every control** | [Activity 12](../12_run_final_single_view_comparison/results.md), blind, 24 sealed CYLINDER scenes. Mean contrast error 0.243, against 0.321 for the boundary fit alone, 0.333 and 0.436 for the two released networks, 0.739 for BIM, and 0.424 for the same rule without a boundary fit. Every 95% paired interval lies above zero, clean and with 5% noise | Piecewise-constant cylinders at contrast up to 0.5. The finalist uses a learned model as one of its two candidates. The measure is image error. Priority is open ([memo](../12_run_final_single_view_comparison/research_contribution.md)) |
| **The free two-fit rule draws no hole in a solid object** | 80 of 80 filled copies kept solid over the blind cohorts of activities 16, 18, 19 and 29 ([recount](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/recount.json)). On the same 40 fresh copies the learned model drew a ring-sized hole in 9 and a hole of some size in 28 | The copies are made by us and lie outside the network's training data. The rule finds only 25 of 40 clean rings and 22 of 40 noisy ones. On rings and copies together the learned model was still ahead |
| It needs no training data and returns curves, material values and a signed decision with margins | By construction | A property, not a measured gain |
| It decides better than BIM at this contrast | [Activity 29](../29_test_the_air_core_fit_blind/results.md): 11 scenes to 0, exact test 0.001 | BIM found no ring at any of eight settings. This is a weak baseline, so it is not put forward as an advantage |

## Possible, not yet shown

| Idea | Why it may hold | What is missing |
|---|---|---|
| **The decision step is a contribution** | The [prior-art memo](../28_compare_cavity_methods/prior_art.md) found the fit and its parts in print, but not a topology decided on held-out receivers of the same view with a filled-copy control | A search is not proof. Its measured benefit so far is the zero false holes above |
| **The learned model proposes, our check verifies** | [Activity 31](../31_verify_the_learned_hole/results.md), open rows, no fit. With the network kept from the 8 receivers the check uses, the pair has 33 scenes succeeding of 40 on the activity 29 rows, against 30 for the network alone, and 16 of 20 on the activity 19 rows, against 11. Its copy holes fall from 9 to 5 and from 9 to 3 | Open rows, and the idea came after seeing them. By the rule fixed in its plan it does not lead clearly: on the activity 19 rows it only ties the air-core fit. Some of its calls pass by a hair, one by 0.00006. No blind test has been run |
| Robustness off the training distribution | The filled copies are one such case, and there the network fails more than we do | Only that one case is tested. Other shapes and material ranges are not |
| The air-core fit with a wider margin | It found more rings on open rows and costs less | It failed blind, with three false holes passing by about 0.01. Any new margin needs a new blind test |

## Not supported

| Claim | Evidence against |
|---|---|
| We decide "cavity or solid" better than the learned model | [Activity 29](../29_test_the_air_core_fit_blind/results.md), blind: scenes succeeding 21 and 24 of 40 for our two versions, 30 for the learned model. No advantage under its locked reading; under no reading is there exact paired evidence |
| The air-core fit improves on the free two-fit rule | Open rows 16 against 11 of 20 ([activity 27](../27_test_the_air_core_fit/results.md)); fresh rows 21 against 24 of 40, with 3 false holes |
| Our images of these objects are better | Contrast error 0.59 against 0.30 for the learned model, blind |
| We are faster | About 4 to 6 s per row against under 1 s |
| Fitting two nested curves from one view is new | Published: Zhang and Zhang (2012), with a one-wave example ([memo](../28_compare_cavity_methods/prior_art.md)) |
| A hole can be seeded from the topological-derivative map of one view | [Activity 26](../26_test_the_seeded_hole/results.md) stopped at its own rule: the map missed the hole on 4 of 10 rings |
| A longer schedule or a finer mesh helps | [Activity 18](../18_validate_the_revised_schedule/results.md): worse blind. [Activity 19](../19_test_the_fine_mesh/results.md): one scene of ten for 3.5 times the time |

## What the loop taught, beyond the scores

- **Free materials trap the fit.** With both materials fixed the fit ended lower on 6 of 10 rings ([activity 24](../24_fit_curves_with_known_materials/results.md)).
- **A solid fitted to a ring sits in the wrong place**, 0.18 to 0.36 m from the object ([activity 26](../26_test_the_seeded_hole/results.md)).
- **A gain on open rows can vanish on fresh ones.** The air-core fit went from 16 of 20 to 21 of 40. Only the blind tests count.

## Limits of this summary

- Simulated fields, one release, centred objects, one transmitter at one frequency. No measured data enter any claim here.
- Four fresh cohorts were drawn from one archive, with the method changed between them.
- Priority is not established for any item.
