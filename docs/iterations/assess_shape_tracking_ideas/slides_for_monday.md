# Slides for Monday

Index of the slide-ready figures made this week for [assess_shape_encoding_ideas](../assess_shape_encoding_ideas/) and [assess_shape_tracking_ideas](./). Each is 16:9 in the house style, drawn from saved data with no new fits. They are listed in a suggested order. Each figure's script sits next to its activity's records.

Written 20 December 2026; activity 02 added the same day. Activity 03's results figures will be added when they land. `reviewer-claude` is still reviewing activity 02's results, so slide 3's wording may change.

## Slide-ready

| # | Figure | Takeaway | Say aloud |
|---|---|---|---|
| 1 | [slide_starts_and_ends.png](../assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/figures/slide_starts_and_ends.png) | At contrast 13.3 the fit holds the truth from every entry point (15 of 15). A disc start is too far on all cases but kite. Band-4 outline starts recover four of the six cases that have one. | **Diagnostic: every start is read from the truth**, with the true area, centre and contrast. Clean data, one fit per start. The plan's rule read "mixed". The benchmark's own centred circle misses all nine. |
| 2 | [check5_joined_views_foamdielint.png](01_assess_what_to_borrow_from_fourier_shape_tracking/figures/check5_joined_views_foamdielint.png) | Measured nested target: each single view puts the rod 13 to 24 mm too far in range. Averaged over the eight views, our fit places it within 1 mm and its image error falls from 1.07 to 0.57, first of the four training-free methods. | **Preliminary: read after the scores**, on one target. Averaging maps is not a joint fit. MR-CSI, BIM and GauGal were not run jointly. The trained network stays ahead at 0.30. A rod-only map cannot score below 0.475. |
| 3 | [joined_views.png](02_join_views_of_the_measured_nested_target/figures/joined_views.png) | Eight views of the measured rod in foam, fitted together. From each view's own bodies they gain nothing: the bodies collide, and the rod lands within 3 mm in 1 of 8 fits. A lone dense body lands within 0.5 mm in 8 of 8. With a host offered, all eight starts end at one scene: image error 0.32, against 1.07 for one view. | **Development rows, scored before** (2 December). **The host is offered by a rule chosen after seeing the target class: a diagnostic.** The comparators' numbers are averaged single-view maps, not joint runs. **By the plan's fixed rule the own-bodies arm reads "no gain from joining".** |
| 4 | [host_fit_eight_views.mp4](02_join_views_of_the_measured_nested_target/figures/host_fit_eight_views.mp4) ([GIF](02_join_views_of_the_measured_nested_target/figures/host_fit_eight_views.gif), [last frame](02_join_views_of_the_measured_nested_target/figures/host_fit_eight_views_final.png)) | One host fit, step by step: the rod moves 15 mm onto its place during the warm-up on view 1's row alone. The eight rows then trim the foam, and the misfit on all eight ends at 0.087. | **Diagnostic, as slide 3: host offered, development rows.** One of eight fits is shown. In 3 of the 8 host fits the one-view warm-up left the rod 19 to 28 mm off; all 8 end 1.9 mm off. Saved steps only; playback speed is not solve time. Both stages stopped on their 16-move limit. |
| 5 | [tracking_schematic.png](03_test_tracking_a_turning_target_from_a_known_first_frame/figures/tracking_schematic.png) | Tracking idea: turn the last answer by the known angle, then let our fit correct it on the new frame's data. At 5° and 15° the turned start is exact. The unturned one is off by 8% and 23%, the cold circle by 139% and 142%. | **Schematic: no fits.** Activity 03 is proposed, not run. Frame n is taken as exact, so the turned start is exact by construction. The 185% is the saved cold fit of this case at 0° (19 November). |

## Backup, not slide-ready

| Figure | Use |
|---|---|
| [starts_and_ends.png](../assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/figures/starts_and_ends.png) | Every arm of every case behind slide 1, in portrait. For questions only |

## To come

| From | Owner | Status |
|---|---|---|
| [Activity 03](03_test_tracking_a_turning_target_from_a_known_first_frame/plan.md): moved starts (Part A) and turning sequences (Part B) | `investigator-codex` | Expected within hours; slide version to follow |
