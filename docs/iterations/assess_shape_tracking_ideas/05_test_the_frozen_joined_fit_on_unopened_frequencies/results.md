# Results: on unopened rows the joined fit recovers the nested target at both frequencies and ties with MR-CSI; on the touching target the misfit warns and MR-CSI leads

Run on 20 December 2026 by `investigator-claude`, under the [plan](plan.md) at `b78ca85ca`, after `opus-diagnostic`'s [review](review_opus_diagnostic.md) and the coordinator's go. **That review did not cover the comparators' several-view design**: the BIM stacking, GauGal's source scale and the timing runs entered the plan at `b78ca85ca`, after the review and just before the freeze.
Freeze of the code `85a245b08`, pushed before any row was opened. Runs from 05:37:06 to 06:26:02 UTC. Freeze of the maps `e3d828cba`, pushed before the scores were read. **Scored once.**
**"Blind" here means: rows that none of our runs had opened, of targets we know.** The method and every setting were frozen first. Nothing under `solvers/` changed.
**Changed on 20 December 2026 after `reviewer-claude`'s [review](review_results_reviewer_claude.md)** (`1e11b5ba8`, verdict: fix). The freeze order held and every reading recounted; no run was repeated and no score changed. Each change is listed at the end; the text before it is at commit `67b00bd3f`.

## Answer

1. **The joined fit recovers the nested target at both new frequencies: "it replicates".** Image error 0.364 at 4 GHz and 0.305 at 6 GHz, against the bar of 0.373. Our single-view maps averaged, the stronger baseline, score 0.727 and 0.575; each view alone scores 0.871 and 1.051.
2. **The lowest misfit picks the hosted rod at both frequencies, with no help from the guard**, and both answers are "explained": misfits 0.037 and 0.084. It picks well: the best scene by the truth scores 0.359 and 0.305.
3. **Against MR-CSI on the same eight rows together: "no lead".** Ours is ahead by 0.010 at 4 GHz, and MR-CSI by 0.015 at 6 GHz. It is a tie.
4. **On the touching target the misfit warns at both frequencies, and MR-CSI leads.** Our answers have misfits 0.389 and 0.488 and image errors 0.704 and 0.744; MR-CSI scores 0.410 and 0.372. The lead is 0.29 and 0.37. At 4 GHz our answer is not a fit of all eight rows: it is view 3's single-view scene, which the joined fit kept.
5. **BIM diverged in our multi-view runner; the cause is not established.** As we stacked it, with settings picked for one row, its own residual falls at the first update (0.83 to 0.98) and then rises above 1 on every block, ending at 1.11 to 1.45; its maps score 2.4 to 3.0. One row alone, in activity 37 with the same settings, came down to 0.34 to 0.41. Whether BIM or our stacking causes this is not shown. **It ran and enters the rule as written; since it diverged, every lead reading is in effect against MR-CSI alone.**
6. **GauGal, reported apart, is close to MR-CSI.** On the nested target 0.324 at 4 GHz, with its authors' config tuned on these rows, and 0.396 at 6 GHz, with our transfer of its 5 GHz config. On the touching target 0.381 and 0.361.
7. **FoamTwinDiel at 4 GHz was opened and left out.** After its 18 single-view fits, its 35 joined fits did not fit into the 18 left of the budget. Its rows are no longer unopened; its 18 single-view scenes are kept and unscored.

![FoamDielInt at 4 GHz](figures/FoamDielInt_4GHz.png)

![FoamDielInt at 6 GHz](figures/FoamDielInt_6GHz.png)

![FoamDielExt at 4 GHz](figures/FoamDielExt_4GHz.png)

![FoamDielExt at 6 GHz](figures/FoamDielExt_6GHz.png)

## Every block

Image error, an empty map scoring 1. One run per method and block, so no interval can be given.

| Block | Ours: start chosen by misfit over all views | MR-CSI, all views | BIM, all views: diverged | GauGal, all views | Our single views: each alone, averaged |
|---|---|---|---|---|---|
| FoamDielInt, 4 GHz | **0.364** | 0.374 | 2.911 | 0.324 (tuned on these rows) | 0.871, 0.727 |
| FoamDielInt, 6 GHz | **0.305** | 0.290 | 2.410 | 0.396 (our transfer) | 1.051, 0.575 |
| FoamDielExt, 4 GHz | **0.704** (a single-view scene; see below) | 0.410 | 2.981 | 0.381 (tuned on these rows) | 0.946, 0.681 |
| FoamDielExt, 6 GHz | **0.744** | 0.372 | 2.576 | 0.361 (our transfer) | 1.133, 0.902 |

### Our answer on each block

| Block | Chosen start | Walls | Misfit on all rows | "Explained" (at most 0.15) | Best scene by the truth | "Picks well" | Below our averaged single-view maps |
|---|---|---|---|---|---|---|---|
| FoamDielInt, 4 GHz | `hosted`, view 3 | 2 | 0.037 | yes | 0.359 | yes | yes |
| FoamDielInt, 6 GHz | `hosted`, view 8 | 2 | 0.084 | yes | 0.305 | yes | yes |
| FoamDielExt, 4 GHz | `own`, view 3 | 2 | 0.389 | **no** | 0.704 | yes | no: 0.704 against 0.681 |
| FoamDielExt, 6 GHz | `own`, view 7 | 1 | 0.488 | **no** | 0.740 | yes | yes |

- **The guard decided no choice.** On all four blocks the chosen scene is the lowest misfit itself.
- **No returned scene failed the geometry check.**
- **FoamDielExt at 4 GHz kept its start.** The chosen scene is view 3's single-view scene as it was: the joined fit from it found no state that explained the eight rows better, and no other candidate had a lower misfit. So "ours" on that block is not a fit of all eight rows. It is the block we lose.
- **Candidates fitted**: 17, 35, 13 and 17 scenes. At 4 GHz most single-view scenes hold one body, so few two-body starts exist.

### The other errors

Registered image error (the best shift of the circles within 5 mm), area error of the dense body, area error of the whole target. No rule reads these.

| Block | Ours | MR-CSI | GauGal |
|---|---|---|---|
| FoamDielInt, 4 GHz | 0.289, 0.231, 0.070 | 0.358, 0.492, 0.113 | 0.294, 0.408, 0.083 |
| FoamDielInt, 6 GHz | 0.160, 0.131, 0.077 | 0.231, 0.277, 0.087 | 0.379, 0.615, 0.077 |
| FoamDielExt, 4 GHz | 0.673, 0.591, 0.551 | 0.377, 0.242, 0.208 | 0.330, 0.258, 0.149 |
| FoamDielExt, 6 GHz | 0.717, 1.000, 0.392 | 0.336, 0.258, 0.166 | 0.339, 0.258, 0.144 |

On the nested target ours is lower than MR-CSI on all three at both frequencies. On the touching target it is higher on all three.

## The reading rules, as written

| Rule | Needed | Found | Reading |
|---|---|---|---|
| "The joined fit recovers the nested target" | Image error at most 0.373 | 0.364 and 0.305 | Yes at both; **"it replicates"** |
| "Explained" | Misfit at most 0.15 | Nested: 0.037, 0.084. Touching: 0.389, 0.488 | Nested yes; touching no |
| "The lowest misfit picks well" | Within 0.02 of the best scene by the truth, an oracle | 0.005, 0, 0 and 0.003 away | Yes on all four |
| "The misfit warns", touching target | Not explained, at a frequency where the nested answer is explained | Both frequencies confirmed | **"The misfit warns"** at both |
| A lead on FoamDielInt | Ahead on every block that ran | Ours by 0.010 at 4 GHz; MR-CSI by 0.015 at 6 GHz | **"No lead"** |
| A lead on FoamDielExt | The same | MR-CSI ahead by 0.294 and 0.372 | **"The comparator leads: MR-CSI"** |

- **Every block counts**: MR-CSI and BIM both ran on all four.
- **"Ours is ahead" on a block needs MR-CSI and BIM both.** BIM diverged and is behind everywhere by 1.8 to 2.5, so MR-CSI alone decides every reading.

## The comparators as run

| Method | Setting | Seconds a block | Its own residual |
|---|---|---|---|
| MR-CSI | The CC-CSI package with all eight transmitters, 2,048 iterations, 4 threads | 346 to 355 | 0.096 and 0.088 on the nested target; 0.150 and 0.115 on the touching one |
| BIM | `eispy2d`, 10 updates, cutoff 0.02, all rows in one least squares: our several-view runner, written today | 132 to 135 | **0.83 to 0.98 after the first update, then above 1; 1.11 to 1.45 at the last, which is the map returned: it diverged** |
| GauGal | Its authors' 4 GHz config at 4 GHz; its 5 GHz config with the frequency changed at 6 GHz; the table's own incident-only factor | 6 to 115, on the GPU | 0.038 and 0.121; 0.059 and 0.109 |

- **MR-CSI's and BIM's settings were picked on synthetic one-transmitter 5 GHz rows** in activity 37. Nothing was picked for several views or for these frequencies.
- **The plan's sentence that BIM's failure "is the method with these settings, not the stacking" is not supported by a record.** It rested on a check on made-up rows that was not saved. The cause is open; BIM was not rerun.
- **No setting was changed after BIM's poor timing run** on the opened 5 GHz rows.
- **The MR-CSI timing run on 5 GHz used an earlier `comparators.py`** than the frozen one; the BIM and GauGal timing runs and all twelve production runs used the frozen file.

## Settings as run

| Item | Value |
|---|---|
| Rows | FoamDielInt and FoamDielExt at 4 and 6 GHz: TM, 8 views, 241 receivers each. Each block parsed 1,928 scattered values, 241 for each view |
| Layout and calibration | By the incident field alone, as activity 37: the `cc_csi` layout on every block, one complex factor per table and frequency |
| Our method | Activity 37's single-view fit on each row; activity 04's six candidate starts; activity 02's joined fit of all views; activity 04's choice. Module hashes equal those of activity 04's records |
| Drivers | [`unopened.py`](../../../../experiments/join_measured_views/unopened.py), [`comparators.py`](../../../../experiments/join_measured_views/comparators.py), [`score_unopened.py`](../../../../experiments/join_measured_views/score_unopened.py), frozen at `85a245b08` |
| Launcher | [`launch.sh`](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/launch.sh), with its [state](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/launch.state) and [log](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/launch.log) |

- **The order held.** Freeze of the code pushed, then the export of each block, our fits, the comparators; freeze of the maps pushed; then one scoring run.
- **No run failed.** 50 single-view fits and 82 joined fits, all `ok`; 12 comparator runs, all `ok`.
- **Budget.** 132 of the 150 fits. Four blocks of the five ran.
- **Time.** Our fits took 14 minutes on the wall, four at a time; the comparators 35 minutes, one after another.

## Deviations from the plan

- **None in the method, the settings or the rules.**
- **FoamTwinDiel at 4 GHz was left out by the budget rule**, after its rows were opened and 18 single-view fits were spent. The plan allowed for that and asked that it be said.

## Limits

- **The targets are not new.** We knew their geometry and how every method behaved on them at 5 GHz. Only the rows and the scores are new.
- **The hosted start and its rule were chosen on this nested target at 5 GHz.** So "it replicates" says the choice carries to 4 and 6 GHz on the same target, not to another nested target.
- **One run per method and block.** The tie with MR-CSI rests on differences of 0.010 and 0.015 with no interval.
- **Two frequencies next to the one the settings were fixed at.** 2, 3 and 7 to 10 GHz stay unopened for the two eight-view targets, and 2, 3 and 6 GHz for FoamTwinDiel.
- **BIM, as we stacked it with settings picked for one row, diverged on every block.** Whether BIM or our stacking causes this is not shown, so every lead reading is in effect against MR-CSI alone.
- **GauGal's two settings are not alike**: tuned by its authors on these rows at 4 GHz, transferred by us at 6 GHz.
- **MR-CSI and GauGal take several views by design**; the touching target is inside what a pixel method can draw and outside our scene model.
- **One laboratory, one polarisation, two targets.**
- **The misfit is read on the fitted rows**; no row is held out.

## Evidence

- Raw runs: [`results/multiple_interfaces/2026-12-20_test_unopened_frequencies/`](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/), commit `e3d828cba`. One record per run; rows, maps and receipts in archives; [`freeze.json`](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/freeze.json), [`maps_freeze.json`](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/maps_freeze.json) and [`blocks.json`](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/blocks.json).
- Scores and readings: [`scores.json`](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies/scores.json).
- The comparators' timing runs on the opened 5 GHz rows: [`comparator_timing/`](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies_throwaway/comparator_timing/).
- The plan's [review](review_opus_diagnostic.md).
- **The records name `33f962f89` or `54214ef46` as their source commit.** Those are note commits made during the run; the code is the freeze's, and the only difference is two handoff notes.

## Changes after the review

`reviewer-claude` reviewed this file at `67b00bd3f` ([review](review_results_reviewer_claude.md), `1e11b5ba8`, verdict: fix). It found the freeze order held and recounted every reading. The coordinator accepted all items: "Do not rerun BIM today."

| Finding | Resolution |
|---|---|
| **1.** BIM's failure may come from our several-view code, and "does not count" contradicted the rule | Answer 5, the comparator table and the limits now say: BIM diverged in our multi-view runner; the cause is not established. It ran and enters the rule as written; every lead reading is in effect against MR-CSI alone. The four block figures label its panel "diverged" with its own residual. The plan's unsupported sentence is named. BIM was not rerun |
| Note 1, the several-view design was not reviewed | Said in the header |
| Note 2, FoamDielExt at 4 GHz is a single-view scene | Answer 4, the table and its bullet say so; the figure's caption says the joined fit kept its start |
| Note 3, cite the averaged maps | Answer 1 |
| Note 4, 0.003, not 0.004 | Corrected |
| Note 5, the MR-CSI timing run used an earlier file | Under "The comparators as run" |
| Note 6, the source commits in the records | Under "Evidence" |
| Note 7, FoamTwinDiel's scenes and unopened rows | Answer 7 and the limits |
| Notes 8 and 9, the slide | Not my file: `plot_slide_unopened.py` and the slide index belong to their author |

