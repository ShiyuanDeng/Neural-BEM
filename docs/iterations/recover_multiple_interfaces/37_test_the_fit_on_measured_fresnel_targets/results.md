# Results: on the measured Fresnel targets the boundary fit does not lead, and scores worse than an empty map

Run on 2 December 2026 by `investigator-claude`, under the [plan](plan.md).
Freeze `92de46450`, review fixes `af92fb2a2`, then the coordinator's go. Export at 10:21 UTC, the runs until 11:13, scored once at 11:56.
**The method and every setting were fixed and pushed before the first measured row was read.** Each method ran once per row. No run failed and nothing was rerun. Nothing under `solvers/` changed.

## Answer

**No measured advantage. The fit is behind on all three targets.**

- **FoamDielInt, the group "nested, walls 19.5 mm apart".** The fit did not place a body inside another on the synthetic rows before the freeze (the nested check was negative, with and without the P+B switches). **It did not on any measured row either.** Its mean image error is **1.069**, above the 1.000 of an empty map. MR-CSI has 0.856 and BIM 0.953.
- **The call, by the plan's rule:** against MR-CSI "the comparator leads" on both readings; against BIM "unresolved" (BIM leads on the image error, no clear difference after registration). The advantage needed "the fit leads" against both.
- **Touching group.** Fit 1.161 on FoamDielExt and 1.090 on FoamTwinDiel. BIM leads on both; MR-CSI leads on FoamDielExt and shows no clear difference on FoamTwinDiel. With the paper's own correction of the FoamDielExt geometry, BIM's lead there becomes "unresolved": see "Carried from the review".
- **None of the four training-free methods tested here is far from an empty map, from one transmitter.** MR-CSI, BIM and GauGal lie between 0.80 and 0.98 on every target. The plan set a comparative rule and no absolute line for a recovery, and four methods scoring poorly do not show that every method without a learned prior must.
- **The trained April network is far ahead**: 0.379, 0.400 and 0.520. A perfect map misplaced by 2.4 mm would score 0.33 to 0.42 here, over the four cardinal shifts tested.
- **What the fit does find on FoamDielInt:** in all eight views a body of the rod's size and material (radius 16.5 to 17.2 mm against 15.5; permittivity 2.85 to 3.20 against 3), within 1 mm across the line of sight, but **13 to 24 mm too far from the transmitter**. It never draws the foam around it.

![Measured rows, transmitter 1](figures/measured_rows_tx01.png)

Maps for transmitter 1; the dots are all transmitters. [Transmitter 5](figures/measured_rows_tx05.png) is drawn the same way.

## Settings as run

| Item | Value |
|---|---|
| Rows | 34: FoamDielInt 8, FoamDielExt 8, FoamTwinDiel 18. TM, 5 GHz, 241 receivers, one transmitter per row |
| Layout rule, chosen from the incident field alone | `cc_csi` for all three tables. Factor size 22.8 (21.9 under `labels`) |
| Boundary fit | The committed single-view fit, plain: `bounded_raw`, `last_accepted`, range 1.0 to 3.2, box ±75 mm |
| BIM | `eispy2d`, 10 updates, cutoff 0.02 |
| MR-CSI | CC-CSI package at `73a64e163` with its two local edits of 17 November, 2,048 iterations |
| GauGal | Commit `3ec2627`, its authors' 5 GHz config per target, source scale 64.5 (FoamDielInt, FoamDielExt) and 96.7 (FoamTwinDiel) |
| April networks | One per transmitter, 34 rows, fed the release's own rows |
| October network | `if8_noise00_N1`, 2 rows, fed the April release's rows |
| Scoring | 64 × 64 map, clipped to 1.0 to 3.2, against the published circles |

## Before any score

- **Export.** 34 row files. Scattered values parsed for the first time: 1,928, 1,928 and 4,338.
- **The release's rows are our rows.** After one complex factor per target, the misfit is 3.6e-16 (FoamDielInt), 1.2e-16 (FoamDielExt) and 1.7e-5 (FoamTwinDiel), in the stored convention. So the networks and the training-free methods saw the same data.
- **Frame check: all three targets pass.** 0 truth pixels differ from the release's own truth. A frame mirrored in x would differ in 108, 264 and 372 pixels. Transmitter directions agree within 0.5°, which is our layout rule's own offset.
- The truth check cannot see a mirror in y, since all three targets are symmetric about the x axis. The transmitter directions cover that case.
- **The two sets of rows do not share a transmitter radius.** The release uses 1.670 m and our neutral rows 1.81407 m (`radius_difference_m` of −0.144 in the [frame check](../../../../results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/inputs/release_frame_check.json)). The directions pass the 1° test and the scattered samples agree after one factor per target. By Codex's reading of the same file, the chosen layout's incident field still differs from the release's by a relative 2.120 to 2.122. **So the samples agree; the acquisition geometry does not.** Read every statement about range below with that in mind.

## FoamDielInt: nested, walls 19.5 mm apart (8 rows)

Mean over the eight transmitters, with the lowest and highest in brackets. Lower is better. An empty map scores 1.000 on the image error and on both area errors. **On the registered image error it scores below 1**: 0.984 on FoamDielInt, 0.984 on FoamDielExt and 0.991 on FoamTwinDiel (Codex's check after the scores). The frozen code shifts the raster and keeps the unshifted truth's norm; with the shifted norm two registered view counts change and no verdict does. The answer's comparison with an empty map is on each target's mean image error.

| Method | Image error | Image error, registered | Area error, rod | Area error, whole target |
|---|---|---|---|---|
| **Boundary fit (ours)** | **1.069** [0.979, 1.176] | 0.937 [0.867, 1.031] | 1.400 [1.269, 1.777] | 0.911 [0.778, 1.027] |
| MR-CSI | 0.856 [0.813, 0.916] | 0.777 [0.740, 0.828] | 1.233 [0.977, 1.600] | 0.741 [0.635, 0.823] |
| BIM | 0.953 [0.875, 1.022] | 0.919 [0.839, 0.992] | 1.006 [1.000, 1.038] | 1.177 [0.885, 1.448] |
| *GauGal (apart: authors' config)* | 0.850 [0.804, 0.900] | 0.771 [0.740, 0.817] | 1.562 [1.408, 1.654] | 0.493 [0.352, 0.758] |
| *April network (apart: trained)* | 0.379 [0.268, 0.520] | 0.341 [0.266, 0.404] | 0.486 [0.254, 0.731] | 0.049 [0.014, 0.093] |

## FoamDielExt: touching (8 rows)

| Method | Image error | Image error, registered | Area error, rod | Area error, whole target |
|---|---|---|---|---|
| **Boundary fit (ours)** | **1.161** [0.917, 1.363] | 1.113 [0.848, 1.357] | 2.796 [1.000, 4.697] | 0.834 [0.592, 1.158] |
| MR-CSI | 0.859 [0.705, 1.172] | 0.818 [0.698, 1.147] | 1.126 [0.864, 2.371] | 0.907 [0.519, 1.210] |
| BIM | 0.940 [0.818, 1.110] | 0.909 [0.783, 1.059] | 1.005 [1.000, 1.038] | 1.231 [0.884, 1.508] |
| *GauGal (apart: authors' config)* | 0.884 [0.663, 1.231] | 0.834 [0.545, 1.197] | 1.094 [0.689, 2.061] | 1.007 [0.394, 1.292] |
| *April network (apart: trained)* | 0.400 [0.347, 0.460] | 0.318 [0.265, 0.373] | 0.265 [0.182, 0.409] | 0.085 [0.048, 0.135] |

## FoamTwinDiel: touching (18 rows)

| Method | Image error | Image error, registered | Area error, rods | Area error, whole target |
|---|---|---|---|---|
| **Boundary fit (ours)** | **1.090** [0.745, 1.484] | 1.043 [0.724, 1.458] | 1.448 [1.000, 2.603] | 0.920 [0.574, 1.346] |
| MR-CSI | 0.975 [0.829, 1.342] | 0.937 [0.756, 1.314] | 1.270 [0.969, 2.168] | 1.087 [0.737, 1.316] |
| BIM | 0.960 [0.861, 1.052] | 0.934 [0.835, 1.039] | 1.016 [1.000, 1.103] | 1.309 [0.965, 1.593] |
| *GauGal (apart: authors' config)* | 0.796 [0.484, 1.036] | 0.761 [0.475, 1.015] | 0.951 [0.336, 1.302] | 0.867 [0.315, 1.713] |
| *April network (apart: trained)* | 0.520 [0.378, 0.691] | 0.459 [0.335, 0.670] | 0.530 [0.256, 1.008] | 0.159 [0.086, 0.277] |

**The two groups, never pooled.** Mean image error over the group's rows:

| Group | Rows | Fit | MR-CSI | BIM | GauGal | April network |
|---|---|---|---|---|---|---|
| Nested, walls 19.5 mm apart (FoamDielInt) | 8 | 1.069 | 0.856 | 0.953 | 0.850 | 0.379 |
| Touching (FoamDielExt, FoamTwinDiel) | 26 | 1.112 | 0.939 | 0.954 | 0.823 | 0.483 |

No mean over all 34 rows is formed. The `all` entry in `scores/summary.json` is the frozen scorer's and is not a result.

## The reading rule

Per target and comparator. A lead needs the lower mean and the lower score on 7 of 8 views (13 of 18), on both readings. "Fit lower on" counts the views.

| Target | Comparator | Image error: fit lower on | Registered: fit lower on | Verdict |
|---|---|---|---|---|
| FoamDielInt | **MR-CSI** | 0 of 8 | 0 of 8 | **The comparator leads** |
| FoamDielInt | **BIM** | 1 of 8 | 3 of 8 | **Unresolved** (comparator leads / no clear difference) |
| FoamDielInt | GauGal | 0 of 8 | 0 of 8 | The comparator leads |
| FoamDielInt | April network | 0 of 8 | 0 of 8 | The comparator leads |
| FoamDielExt | MR-CSI | 0 of 8 | 0 of 8 | The comparator leads |
| FoamDielExt | BIM | 1 of 8 | 1 of 8 | The comparator leads |
| FoamDielExt | GauGal | 0 of 8 | 1 of 8 | The comparator leads |
| FoamDielExt | April network | 0 of 8 | 0 of 8 | The comparator leads |
| FoamTwinDiel | MR-CSI | 6 of 18 | 6 of 18 | No clear difference |
| FoamTwinDiel | BIM | 5 of 18 | 5 of 18 | The comparator leads |
| FoamTwinDiel | GauGal | 2 of 18 | 3 of 18 | The comparator leads |
| FoamTwinDiel | April network | 0 of 18 | 0 of 18 | The comparator leads |

**Measured advantage: no.** It needed "the fit leads" against both BIM and MR-CSI on FoamDielInt.

The area errors do not enter the call and do not change it. On the whole-target area the fit is lower than BIM on most views of every target, and lower than MR-CSI on 14 of 18 FoamTwinDiel views. Every such value is still above 0.5, which is not a recovery.

## The October network: two rows, and why

`maps/network_october/` holds two folders because **the October release has one Fresnel network, and it takes transmitter 0 only, in the eight-transmitter layout.** That is transmitter 1 of FoamDielInt and of FoamDielExt. The release has no one-transmitter network for FoamTwinDiel.

| Row | October network | April network | Fit | MR-CSI | BIM | GauGal |
|---|---|---|---|---|---|---|
| FoamDielInt, transmitter 1: image error | 0.314 | 0.268 | 1.055 | 0.813 | 0.901 | 0.804 |
| the same, registered | 0.245 | 0.266 | 0.946 | 0.759 | 0.866 | 0.740 |
| FoamDielExt, transmitter 1: image error | 0.511 | 0.412 | 1.257 | 1.172 | 1.110 | 1.231 |
| the same, registered | 0.309 | 0.265 | 1.156 | 1.147 | 1.059 | 1.197 |

- One shared view is "numbers only" under the plan's rule. No call is made for the October network.
- **Eligibility: the October network's three machine verdicts are not eligible for reuse.** `per_row.csv` holds two measured October outputs and 32 background placeholders, and the machine report counts all 34. There is one shared view on FoamDielInt, one on FoamDielExt and none on FoamTwinDiel. The frozen files are kept as they are; [`scores/october_eligibility.md`](../../../../results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/scores/october_eligibility.md) says the same beside them.
- **Do not read the October lines in `scores/reading.json` or `scores/summary.json`.** The frozen scorer fills each of the 32 rows without an October map with an empty map, so those lines compare the fit with 7 or 18 empty maps. The two rows above are its only results.
- The October network was fed the April release's processed rows. October's own Fresnel test files are not on this machine.
- It is left out of the figure for the same reason: the frozen figure script would draw the 32 empty rows as dots.

## What the fit drew

From the saved records and maps. Diagnostics, outside the call.

- **Bodies.** Zero to three separate bodies per row, never one inside another; the four rows with none are on FoamTwinDiel. Share of bodies at the upper material limit of 3.2: 6 of 20 on FoamDielInt, 3 of 16 on FoamDielExt, 14 of 25 on FoamTwinDiel. A fourth FoamDielExt body, the first of transmitter 1, ended just under the limit, at 3.195.
- **Four FoamTwinDiel rows kept no body** (transmitters 1, 5, 9 and 10): the first body did not cut the held-out error enough. Their map is the empty map, 1.000.
- **Why each fit stopped.**

| Target | Three bodies kept, the limit | Next body gave too little held-out gain | Next body's fit ended at an endpoint the solver refuses |
|---|---|---|---|
| FoamDielInt | 5 | 3 | 0 |
| FoamDielExt | 3 | 0 | 5 |
| FoamTwinDiel | 4 | 9 | 5 |

- **The fit explains the row while drawing the wrong map.** Its held-out receiver error ends at 0.08 to 0.25 on FoamDielInt (mean 0.12), 0.20 to 0.47 on FoamDielExt, and 0.08 to 0.86 on the 14 FoamTwinDiel rows with a body. MR-CSI's own residual is 0.014 to 0.040 on every row, with image errors of 0.71 to 1.34. **For these methods a low residual did not mean a right map.**
- **Views that mirror each other give nearly mirrored maps** (transmitters 2 and 8, 3 and 7 of FoamDielInt). So the miss is not a flipped frame.

**Every training-free method puts the dense part of FoamDielInt too far from the transmitter.** A check written after the scores ([`locate_dense_region.py`](../../../../experiments/test_measured_fresnel_targets/locate_dense_region.py), `scores/dense_region.json`): the centre of each map's dense region, measured from the published rod along the line from the transmitter.

| Method | Dense region, downstream of the rod, eight views | Across the line of sight, at most |
|---|---|---|
| Boundary fit | +16 to +24 mm (the densest fitted body itself: +13 to +24 mm) | 3.8 mm (the body: 1.0 mm) |
| GauGal | +21 to +27 mm | 1.0 mm |
| MR-CSI | +25 to +59 mm | 26.8 mm |
| BIM | +38 to +74 mm | 1.5 mm |
| April network (trained) | −7 to +2 mm | 3.2 mm |

- On the synthetic one-disk rows, read through the same reader, the fit, MR-CSI and GauGal place the disk within 1.5 mm. So the reader does not push a lone body downstream. BIM is 6 and 18 mm downstream even there.
- **The offsets show where these methods put the rod. They do not show what caused the displacement.**
- **Why downstream is not tested here.** One reading: the foam delays the rod's wave, and a body in air mimics that delay by sitting further away. The other: one view does not fix range. The synthetic nested rows cannot tell these apart, because no method found the core there.

## Checks and failures

- **172 runs, all with status `ok`**: 34 each for the fit, BIM, MR-CSI, GauGal and the April networks, 2 for the October network. **No rerun**, so review rule F3 was not used.
- **The guard passed before the reading rule ran**: the addendum is committed, its 8 hashed files are unchanged, and the 102 measured BIM, MR-CSI and GauGal records name the same external code as the synthetic runs.
- **Time per row.** Fit 1 to 33 s at 0.53 GiB. BIM 1.2 s. MR-CSI 346 to 404 s (six rows at a time, four threads each). GauGal 36 to 208 s on the GPU. Networks under 0.2 s.
- **Fits.** 34 measured fits, 15,120 work units. With the 6 plain synthetic fits, 1 smoke fit and 18 switched fits, this activity adds 59 fits to the investigation's 5,094.
- **Codex's review reproduced the scores** ([codex_review.md](codex_review.md)): every image and area column within 7e-16, all 180 values of the target tables, the view counts and the 12 printed verdicts; all 172 archived maps equal the run's outputs.
- **A fault in the figure, left as it is.** On FoamTwinDiel one fit dot (1.48) sits under the printed mean. The figure script is hashed in the freeze addendum, so I did not edit it after the scores.

## Carried from the review

- **N1.** The dry network runs before the freeze unpickled the release files, which hold the release's processed rows and the truth. Both entries were dropped unread. `measured_scattered_values_parsed: 0` in the freeze counts our reader only.
- **N2.** By the reviewer's run over the four cardinal shifts, a perfect map shifted 2.4 mm scores 0.33 to 0.34 on FoamDielInt, 0.40 to 0.42 on FoamDielExt and 0.38 to 0.39 on FoamTwinDiel. The plan's 0.33 to 0.37 came from one shift direction.
- **N3.** BIM's chosen setting lies on the edge of its list (fewest updates, smallest cutoff) and MR-CSI's on the other edge (most iterations). The lists were not widened, so neither is shown to be at its best.
- **N6.** FoamDielInt is called "nested, walls 19.5 mm apart" here, and the answer leads with the failed nested check.
- **The paper's own correction.** Section 5.1 of the measurement paper moves FoamDielExt 2 mm towards +x and 1 mm towards +y, and gives the rod a permittivity of 3.3. The registered reading's ±5 mm covers the shift, not the 3.3. **This leaves the frozen FoamDielInt headline as it is. It changes one secondary verdict.** In Codex's check after the scores, on the eight saved FoamDielExt maps, with both circle centres moved by (+2, +1) mm and the rod at 3.3: the fit and BIM score 1.096 and 0.939, and 1.042 and 0.895 after registration about the corrected centres. BIM is lower on seven views before registration and on six after. So against BIM the FoamDielExt verdict becomes "unresolved", where the table above says "the comparator leads". The frozen scores and verdicts above use the published geometry and are not changed.
- **GauGal's scale** is the truth-free rule of the plan: 22.8 times the square root of the transmitters its config was made for. GauGal stays reported apart.

## Limits

- Three targets from one laboratory at one frequency. Views of a target share the target; the view counts measure consistency across views, not across targets.
- No noise bound for these tables exists, so scores have no interval.
- None of the three targets is the case the fit is good at, solid bodies standing apart. The 2001 two-rod tables would be that case and were left out, as the plan says.
- The comparators' settings were picked on six synthetic rows with the truth in hand, and GauGal's on these targets. The fit got no such pick. Both lean towards the comparators.
- A lead of BIM or MR-CSI here is a lead of these two implementations at these settings.
- I have not opened the networks' training set. How close its 10,000 simulated scenes are to these three targets is not known here.

## What this adds up to

1. **The claim "the fit leads training-free methods on measured data" is not supported.** On the one measured target without touching bodies it is behind MR-CSI on every view.
2. **The synthetic go rule did not warn of this; the nested check did.** A synthetic test declared beforehand chose between the plain fit and P+B. On its six rows the fit led MR-CSI 0.390 to 0.653. The largest lead was on the single disks (0.046 against 0.619); it also led on the two disks apart (0.501 against 0.623) and on the nested disks (0.622 against 0.717), where it placed no inner body. The measured nested target shows that gap, larger.
3. **The gap between the four training-free methods tested and the trained network is the main measured fact**: 0.80 to 1.16 against 0.38 to 0.52. It is a fact about these four methods at these settings. It does not show that one view carries too little for every method without a learned prior.
4. **What the fit has is a part of the answer**: the rod's size, material and cross-range, in every FoamDielInt view. What it lacks is the host and the range.

Not started, for the coordinator to decide: a synthetic copy of the published nested geometry to test the foam-delay reading; the 2001 two-rod tables with a placement-free score as the "bodies apart" measured group; a way for the fit to keep a body inside a host, which the P+B switches of activity 35 did not give.

## Evidence

- Plan and reviews: [plan.md](plan.md), [review_reviewer_claude.md](review_reviewer_claude.md), [codex_review.md](codex_review.md)
- Run folder: `results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/`
  - `freeze.json`, `freeze_addendum.json`
  - `inputs/manifest.json`, `inputs/release_frame_check.json`
  - `scores/per_row.csv` (every row and method), `scores/reading.json` (the rule's verdicts, target and group means), `scores/summary.json`, `scores/dense_region.json`
  - `measured/boundary_fit_records.tar.gz`, `measured/boundary_fit_maps.tar.gz`, `measured/comparator_records.tar.gz`, `measured/comparator_maps.tar.gz`
  - `logs/mrcsi.log`
  - `synthetic/`: the six synthetic rows, their scores, records and maps
- Code: `experiments/test_measured_fresnel_targets/`
- Figures: [transmitter 1](figures/measured_rows_tx01.png), [transmitter 5](figures/measured_rows_tx05.png), [the synthetic rows](figures/synthetic_rows.png)
