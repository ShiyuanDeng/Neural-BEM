# Plan: test the frozen joined fit on unopened frequencies

**Proposed on 20 December 2026 by `investigator-claude`, on the coordinator's word.**
**Revised the same day, before any row was opened, after `opus-diagnostic`'s [review](review_opus_diagnostic.md)** (`8c2f60dd3`, verdict: fix). The coordinator accepted all four must-fix findings and gave the go. Each change is listed at the end; the first text is at commit `b07b90095`.
It follows activities [02](../02_join_views_of_the_measured_nested_target/results.md) and [04](../04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/results.md), whose rows had all been scored before.

## Is there a blind test?

**Yes, in a limited sense: rows that none of our runs has opened, of targets we know.** They are not rows no method has seen: the database has been published on at many frequencies, and GauGal's authors tuned 4 GHz settings on these very rows.

- **The 2005 foam tables hold nine frequencies, 2 to 10 GHz. We have opened one.** Every fit, comparator and network of ours used 5 GHz ([activity 37](../../recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md), activities 02 and 04). The reader keeps the other values closed: [`FoamTable`](../../../../experiments/test_measured_fresnel_targets/fresnel_rows.py) parses a scattered value only when a step opens the table.
- **What else was opened, by the records in this checkout:**

| Rows | Opened by | Still unopened |
|---|---|---|
| FoamDielInt, 5 GHz, all eight views | [Activity 05](../../recover_multiple_interfaces/05_compare_held_out_views/results_measured_circular_models.md) of `recover_multiple_interfaces`, 1 December: exact circle models; a nested circle model reached 8 to 10% misfit, 2.4 mm from the published place. Then activities 37, 02 and 04 | 2, 3, 4, 6, 7, 8, 9, 10 GHz. Activity 05 planned refits at 4 and 6 GHz; they "did not run" |
| FoamDielExt, 5 GHz | Activities 37 and 04 | 2, 3, 4, 6, 7, 8, 9, 10 GHz |
| FoamTwinDiel, 5 GHz | Activities 37 and 04 | 2, 3, 4, 6 GHz. The CC-CSI package ran on 7 to 10 GHz with all 18 views on 17 November |
| `twodielTM_8f`, two separate rods, 1 to 8 GHz | A legacy fit of 2 October; forward residuals on every row on 1 December | Nothing: opened at every frequency |
| `dielTM_dec8f`, one rod | Scored by CSI and by our single-object fit | Nothing |

- **No unopened dielectric target exists.** The other tables are metal or TE, which the fit cannot model.
- **The tables are not inside the checkout.** They sit in the CC-CSI package's data folder on this machine, `~/neural_bem_external/CC-CSI/FresnelData/The_second_opus/`, where activity 37 read them. Nothing is downloaded. The checkout holds the reader, its seal, and the 34 exported 5 GHz rows.
- **So "blind" means what activity 37 meant:** the targets and their geometry are public and known to us; the method and every setting are frozen and pushed before the first new row is opened by any of our runs, and the rows are scored once.
- **The seal holds inside our own reader only.** Copies of the tables also sit in the CC-CSI and GauGal folders. The evidence is the count of parsed values, 241 for each view of a block, and the order of the commits.

## Questions

1. **On rows unopened by any of our runs, does the frozen joined fit with the misfit choice recover the nested target?**
2. **Does the lowest misfit still pick well, and does it still say "not explained" on a touching target?**
3. **How does it stand against MR-CSI, BIM and GauGal run on the same rows together?**

## Who chose what

| Choice | Who |
|---|---|
| Judge by image error and area error | The user, 2 December 2026 |
| A blind test if unscored rows exist; "the joined fit with the misfit choice frozen exactly as in 04 (no tuning)"; "the comparators run on the same rows together if they can take several views (MR-CSI, BIM, GauGal) as in activity 37"; "a sealed scoring step after the fits"; "up to 150 of our fits; comparator runs counted separately" | The coordinator, 20 December 2026 |
| The frequencies, the order of the blocks, the reading rules | `investigator-claude`, proposed |
| "Accept all four and apply to plan.md and the driver, one resolution line each [...] Time GauGal with all views on an opened 5 GHz block first; if it would take more than about an hour per block, report it apart or leave it out and say so. Then the go" | The coordinator, 20 December 2026, on the review |

## Rows

- **Frequencies: 4 and 6 GHz.** They are the two unopened frequencies nearest the one every setting was fixed at, and the two activity 05 named before any row was read. The box is 2.0 and 3.0 wavelengths wide, against 2.5 at 5 GHz.
- **A block is one target at one frequency, all its views.** In this order:

| Order | Block | Views | Why |
|---|---|---|---|
| 1 | FoamDielInt, 4 GHz | 8 | The positive finding of activities 02 and 04 |
| 2 | FoamDielInt, 6 GHz | 8 | The same |
| 3 | FoamDielExt, 4 GHz | 8 | A touching target: the "not explained" reading |
| 4 | FoamDielExt, 6 GHz | 8 | The same |
| 5 | FoamTwinDiel, 4 GHz | 18 | The same |

- **Export, block by block.** Activity 37's export step with the frequency changed and without its check against the release's 5 GHz rows: the same layout rule from the incident field alone, and one complex factor per table and frequency, set at the receiver opposite transmitter 1. This is the only step that opens scattered values. It records how many it parsed; that must be 241 for each view of the block.

## The method, frozen

Nothing is tuned. Each step is the committed code of the activity named.

| Step | From | Setting |
|---|---|---|
| One scene per row | Activity 37's single-view fit, [`run_fit.py`](../../../../experiments/test_measured_fresnel_targets/run_fit.py), plain variant | `bounded_raw`, `last_accepted`, materials 1.0 to 3.2, box ±75 mm |
| Six candidate starts from each scene | Activity 04, [`candidates.py`](../../../../experiments/join_measured_views/candidates.py): `own`, `lone`, `hosted`, `two`, `hosted_two`, `two_hosted` | The host rule: twice the area radius, permittivity 1.5. Refused starts are recorded, not fitted |
| The joined fit of all views | Activity 02, [`run.py`](../../../../experiments/join_measured_views/run.py) | `fit_regions`, band 2, 64 nodes, 16 moves per stage, 160 work units for each row, the start's view first, the endpoint rule |
| The choice | Activity 04 | Lowest root-mean-square misfit over all rows; within 1.05 times it, the fewest walls; a scene failing the geometry check is left out |

- **New code, all of it frozen and pushed before any row is opened:**
  - the export at a given frequency, in [`unopened.py`](../../../../experiments/join_measured_views/unopened.py);
  - the folders of the new rows and single-view scenes, in the same file. It imports the builders, the fit call and the choice unchanged, compares its module hashes with those in activity 04's records, and checks that nothing under `solvers/` changed since `20c1257fb`;
  - the three comparators on several views, in [`comparators.py`](../../../../experiments/join_measured_views/comparators.py): activity 37's runners with every view of the block as one more source;
  - the scoring step, `score_unopened.py`.
- **The gate.** The export refuses unless the freeze file is committed, **pushed** and unchanged, the code matches it, and the coordinator's go is given in its words.
- **Each several-view comparator runs once on the opened 5 GHz rows of FoamDielInt** before any 4 or 6 GHz row is exported.
- **64 nodes and band 2 are kept at 6 GHz**, where a wall holds more wavelengths. That is part of the test.

## The comparators, on the same rows together

Each gets all views of a block at once, on the same exported rows, with activity 37's entry points and settings. Their runs are counted apart from our 150.

| Method | Entry | Setting |
|---|---|---|
| **MR-CSI** | The CC-CSI package's Fresnel driver, as in activity 37, with all transmitters of the block | 2,048 iterations; the package at the commit and with the two local edits of activity 37 |
| **BIM** | `eispy2d`, as in activity 37, with all transmitters | 10 updates, cutoff 0.02 |
| **GauGal**, reported apart | `~/Gau-Gal` at `3ec2627`, its Fresnel solver with all transmitters | **At 4 GHz: its authors' 4 GHz config for the target, as it is, labelled "tuned by its authors on these rows". At 6 GHz: its authors' 5 GHz config with only the frequency changed, labelled "our transfer".** The source scale is the table's own incident-only factor at that frequency, activity 37's rule with all transmitters |

- **If a comparator cannot take several views or another frequency without a choice that activity 37's rules do not cover, it is left out of that block and the results say so.** No setting is picked by looking at a map.
- **MR-CSI's 2,048 iterations and BIM's 10 updates with cutoff 0.02 were picked on synthetic one-transmitter 5 GHz rows.** They were not picked for several views or for 4 and 6 GHz; carrying them over makes no new choice.
- **If GauGal with all views takes more than about an hour a block**, it is left out or reported apart, and the results say so.

**What several views needed, fixed before any row is opened** ([`comparators.py`](../../../../experiments/join_measured_views/comparators.py)):

- **MR-CSI.** Activity 37's wrapper with the number of sources taken from the block; the package's own configuration and solver are unchanged.
- **BIM.** Each update solves one least squares over the receivers of all rows, stacked row after row. The cutoff 0.02 is relative to that stacked matrix. Each row keeps activity 37's operator and forward solve; a one-row call repeats activity 37's saved map to the last bit.
- **GauGal.** The frequency comes from the rows. The source scale is the size of the rows' table factor times the square root of the config's transmitters over the rows given, which with all views is the table's own factor. The config must be an unchanged, committed file of the GauGal checkout for the rows' table.

**Each ran once on the eight opened 5 GHz rows of FoamDielInt** ([records](../../../../results/multiple_interfaces/2026-12-20_test_unopened_frequencies_throwaway/comparator_timing/)): MR-CSI 394 s, BIM 138 s on one thread, GauGal 11 s on the GPU. None comes near an hour.

- **Known before any row is opened: BIM with these settings does not fit eight views.** Its own residual ends at 1.30 on that block, with the map at both bounds; one row alone ended at 0.34. On made-up rows it fits a weak disc and not a strong one, so this is the method with these settings, not the stacking. **It runs as fixed.** The results give its residual on every block, and a lead over BIM alone will be read with that beside it.
- **The trained April networks cannot run**: they exist for 5 GHz only.
- Every map is on the 64 × 64 grid over ±75 mm and is clipped to 1.0 to 3.2, as in activity 37.

## Sealed scoring

1. Block by block: export its rows, run our fits. Then the comparators on every block that ran. No runner imports the scorer or the published circles.
2. **Freeze the maps**: commit every record and map with its hash, and push.
3. **Score once**, with activity 37's scorer against the published circles: image error, registered image error, area error of the dense bodies, area error of the whole target. The scorer refuses unless the freeze of the maps is committed, pushed and unchanged.
4. Nothing is rerun after the scores. A failed run stays failed.

## Reading rules, fixed before any row is opened

Per block. Our answer is the scene the choice returns.

- **"Explained"**: our answer's misfit is at most 0.15. That line is new. It was set after activity 04, between the nested target's 0.09 and the touching targets' 0.41 and 0.44.
- **"The joined fit recovers the nested target"**, FoamDielInt: our answer's image error is at most 0.373, the bar of activity 04. **"It replicates"** needs both frequencies.
- **"The lowest misfit picks well"**: our answer's image error is within 0.02 of the best among all returned scenes of the block. That best is an oracle.
- **"The misfit warns"**, touching targets: our answer is not "explained". **It is read at a frequency only if the nested target's answer at that frequency is explained.** Otherwise the reading is "line not confirmed at this frequency". No recovery is read on a touching target, whatever its image error.
- **A lead is read per target, the same way for both sides.**
  - On a block, ours is ahead if its image error is strictly lower than MR-CSI's and BIM's; a comparator is ahead if its image error is strictly lower than ours.
  - **"Ours leads"** on a target: ours is ahead on every block of that target that ran. **"The comparator leads"**: that comparator is ahead on every block of the target that ran. Anything else, an equal score included, is "no lead".
  - **A block counts only if MR-CSI and BIM both ran on it.** If either is missing, no lead is read on that block, and the results name it. A target with no counting block has no reading.
  - **Leads are read on the nested target and on the touching targets alike**; on a touching target a lead says nothing about recovery.
  - GauGal is reported beside them with its label and enters no rule. The area errors are reported with the same comparison and enter no rule.
  - **The size of every difference is reported beside its reading.**
- **No interval can be given**: one scene per method and block. The results say so beside every reading.

## Run budget

- **Up to 150 of our fits**: the single-view fits and the joined fits.
  - A block of eight views costs 8 single-view fits and at most 48 joined fits; activity 04's two eight-view targets needed 40 and 20.
  - Blocks 1 and 2 cost at most 112.
  - **A later block runs only if it fits whole into what is left**, counted after its single-view fits list its valid starts. A block that does not fit is left out and named. Its rows were opened and its single-view fits spent; the results say so. **The blocks after it are still tried, in order.** Block 5 costs at least 18 and at most 126.
- **Comparators**: three runs per block that ran, counted apart.
- No throwaway. The joined-fit call is checked by comparing module hashes with activity 04's records, whose replays were exact.
- Four fits at a time on the CPU. A run is launched detached, with its PID and log, and is not relaunched while it runs.

## Commands and outputs

- Driver and comparators with their tests, pushed before any row is opened: `experiments/join_measured_views/unopened.py`, `comparators.py`, `score_unopened.py`. The freeze commit is recorded in the run folder's `freeze.json`.
- Raw runs: `results/multiple_interfaces/<run date>_test_unopened_frequencies/`, one record per run, failed ones and refused starts included; maps and receipts in archives.
- `results.md` here, with one figure per block: the truth, our answer, each comparator's map, and every candidate's misfit against its image error.

## Limits known beforehand

- **The targets are not new.** We know their geometry and how every method behaved on them at 5 GHz. Only the rows and the scores are new.
- **Two frequencies, next to the one the settings were fixed at.** 2, 3 and 7 to 10 GHz stay unopened.
- **One laboratory, one polarisation, at most three targets.**
- **Two of the three targets are outside the scene model**: a rod touches the foam.
- **GauGal's settings come from its authors' 5 GHz files**, so it may be at a disadvantage away from 5 GHz. That is why it is reported apart.
- **One run per method and block.** A lead here is a count over two to five blocks, not an interval.
- **The tables are read from outside the checkout**; the exported rows are local files, kept as an archive in the run folder.

## Changes after the review

`opus-diagnostic` reviewed the plan at `b07b90095` ([review](review_opus_diagnostic.md), `8c2f60dd3`, verdict: fix). It found the method frozen: the module hashes of activities 37 and 04 match today's files. The coordinator accepted all four must-fix findings.

| Finding | Resolution |
|---|---|
| **1.** GauGal's authors tuned 4 GHz configs on these rows, so "rows no method has scored" is not true | The plan says "unopened by any of our runs". GauGal's setting is fixed now: its authors' 4 GHz config at 4 GHz, labelled as tuned on these rows; at 6 GHz its 5 GHz config with only the frequency changed, labelled as our transfer; the scale is the table's incident-only factor |
| **2.** The export and the three comparator runners are new code | Named under "The method, frozen". They are written, tested and pushed, and the freeze commit is recorded, before any 4 or 6 GHz row is exported. The gate checks that the freeze is pushed. Each block records its count of parsed values. Each several-view comparator runs once on the opened 5 GHz rows first |
| **3.** The lead rules were lopsided and left cases undefined | One rule per target for both sides: a lead needs every block of the target that ran; a block counts only if MR-CSI and BIM both ran; an equal score is no lead; the size of every difference is reported |
| **4.** The 0.15 line may not carry over to other frequencies | "The misfit warns" is read at a frequency only if the nested target's answer there is explained; otherwise "line not confirmed at this frequency" |
| Strict check of `solvers/` | The driver checks `git diff --quiet 20c1257fb -- solvers/` |
| MR-CSI and BIM settings | The plan says they were picked on synthetic one-transmitter 5 GHz rows |
| The block rule spends rows and fits on a dropped block | Said under "Run budget"; later blocks are still tried; the export is block by block |
| Scoring guard | The scorer refuses unless the freeze of the maps is committed, pushed and unchanged |
| Margins | The size of every difference is reported beside its reading |
| Time GauGal with all views first (the coordinator) | 11 s on the opened 5 GHz block; it stays in. BIM's poor fit on eight views is recorded before any row is opened |
