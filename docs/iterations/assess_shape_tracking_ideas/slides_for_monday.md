# Slides for Monday

Index of the slide-ready figures made this week for [assess_shape_encoding_ideas](../assess_shape_encoding_ideas/) and [assess_shape_tracking_ideas](./). Each is 16:9 in the house style, drawn from saved data with no new fits. They are listed in a suggested order. Each figure's script sits next to its activity's records.

Written 20 December 2026. Results figures from activities 02 and 03 will be added when they land.

## Slide-ready

| # | Figure | Takeaway | Say aloud |
|---|---|---|---|
| 1 | [slide_starts_and_ends.png](../assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/figures/slide_starts_and_ends.png) | At contrast 13.3 the fit holds the truth from every entry point (15 of 15). A disc start is too far on all cases but kite. Band-4 outline starts recover four of the six cases that have one. | **Diagnostic: every start is read from the truth**, with the true area, centre and contrast. Clean data, one fit per start. The plan's rule read "mixed". The benchmark's own centred circle misses all nine. |
| 2 | [check5_joined_views_foamdielint.png](01_assess_what_to_borrow_from_fourier_shape_tracking/figures/check5_joined_views_foamdielint.png) | Measured nested target: each single view puts the rod 13 to 24 mm too far in range. Averaged over the eight views, our fit places it within 1 mm and its image error falls from 1.07 to 0.57, first of the four training-free methods. | **Preliminary: read after the scores**, on one target. Averaging maps is not a joint fit. MR-CSI, BIM and GauGal were not run jointly. The trained network stays ahead at 0.30. A rod-only map cannot score below 0.475. |
| 3 | [tracking_schematic.png](03_test_tracking_a_turning_target_from_a_known_first_frame/figures/tracking_schematic.png) | Tracking idea: turn the last answer by the known angle, then let our fit correct it on the new frame's data. At 5° and 15° the turned start is exact. The unturned one is off by 8% and 23%, the cold circle by 139% and 142%. | **Schematic: no fits.** Activity 03 is proposed, not run. Frame n is taken as exact, so the turned start is exact by construction. The 185% is the saved cold fit of this case at 0° (19 November). |

## Backup, not slide-ready

| Figure | Use |
|---|---|
| [starts_and_ends.png](../assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/figures/starts_and_ends.png) | Every arm of every case behind slide 1, in portrait. For questions only |

## To come

| From | Owner | Status |
|---|---|---|
| [Activity 02](02_join_views_of_the_measured_nested_target/plan.md): joint fits of two, four and eight views of FoamDielInt | `investigator-claude` | Expected within hours; slide version to follow |
| [Activity 03](03_test_tracking_a_turning_target_from_a_known_first_frame/plan.md): moved starts (Part A) and turning sequences (Part B) | `investigator-codex` | Expected within hours; slide version to follow |
