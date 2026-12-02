# Test the boundary fit on the measured Fresnel targets, one transmitter at a time

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists and before any measured row is read for it.
It follows activities [33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md) to [36](../36_refine_network_maps_with_the_boundary_fit/results.md): the boundary fit leads on solid, uniform bodies that stand apart, and loses where bodies touch.

**Nothing is run yet.** This plan fixes the method, the comparators and the scoring. A synthetic test run comes first. The measured rows are scored once, after a freeze and the coordinator's go.

## Questions

1. From one transmitter's measured row at 5 GHz, does the training-free boundary fit recover the published material map with a lower image error than BIM and CSI on the identical row?
2. On the same views, how does it compare with the released Fresnel networks, which were trained on simulated scenes in this layout?
3. Do the two targets with touching bodies behave differently from the one whose bodies do not touch?

The answer covers three measured targets at one frequency. It is not a general claim about measured data.

## Can the released networks take Fresnel geometry?

**Partly, and never without training.** I read this in the release files; nothing was run.

| Network | Takes a Fresnel row? | Evidence |
|---|---|---|
| The CYLINDER and MNIST networks used in activities 12 to 36 | **No.** They expect 32 receivers on a 3 m ring at 0.4 GHz over a 2 m box | `experiments/reconstruct_single_view/neutral_inputs.py`; the release manifest gives `receivers: 32` |
| April release, Fresnel networks | **Yes, the three foam targets at 5 GHz.** One network per transmitter: 8 for FoamDielInt and FoamDielExt, 18 for FoamTwinDiel. Output clamped to 1 to 3.2 | `/home/Haibing/projects/Gussian-scattering/baselines/SingleTX-EISP/model/FDI/FDI_0..7.pth`, `model/FTD/FTD_0..17.pth`, `config/IF_*.yaml` |
| October release, one-transmitter Fresnel network | **Yes, transmitter 0 of FoamDielInt and FoamDielExt only.** No one-transmitter checkpoint for FoamTwinDiel is in `models_2d.zip` | `~/neural_bem_external/SingleTX-EISP-release-2026-10/runs/if8_noise00_N1/last.pt`, `runs/models_2d_manifest.json` |
| Any released network on the 2001 tables (one rod, two rods) | **No.** Those tables have 49 receivers at other radii | The same manifest: every Fresnel network expects 241 receivers |

The Fresnel networks are **not training-free**. The April config trains on `IF_train_data_10000_ch0_grid224.pkl`, 10,000 simulated scenes in this layout. They are run here as a labelled, trained comparator, apart from the training-free ones.

## Who chose what

| Choice | Who |
|---|---|
| The objective: image error or area error of the material map; hole counts and topology are diagnostics | The user, 2 December 2026 |
| Keep iterating overnight | The user, 2 December 2026: "yes keep iterating overnight, you have all my permission and 'go's" |
| This activity and its terms: measured Fresnel targets, one transmitter, training-free; a real comparator on identical rows such as BIM and CSI or GauGal; say if the released networks cannot take the geometry; image and area error against the published geometry; method fixed before any measured row is scored; touching targets as their own group | The coordinator, 2 December 2026 |
| Plan first and pushed; Codex reviews the plan before the measured rows are released; a report of at most eight lines | The coordinator, standing limits |
| Go for the code, the synthetic run and the freeze; the measured rows wait for Codex's review and the coordinator's go; leaving out the 2001 rods is fine; the nested check in the go-rule record | The coordinator, on reading this plan, 2 December 2026 |
| The three targets and 5 GHz; every transmitter as its own case; the fit's settings; the material range; the comparators' entry points and how their settings are picked; the synthetic test run and its go rule; the metrics' supports; the reading rule; the registered reading; what is left out | Mine, fixed here |

This work is outside TG-002. It is the one-transmitter, one-frequency setting of activities 06 to 36, on measured data.

## What has been opened before

Nothing here is sealed: the tables and the target geometry are public. **"Blind" in this activity means one thing: the method and every setting are frozen and pushed before the first measured row is scored, and the rows are scored once.**

| Earlier work | What it saw |
|---|---|
| [Activity 05](../05_compare_held_out_views/results_measured_circular_models.md) | `FoamDielIntTM` at 5 GHz, all eight views, fitted with exact circle models. A nested circle model reaches 8% to 10%. The fitted target sits about 2.4 mm from its published place |
| CC-CSI runs of 17 November (`results/csi/examples/`) | `FoamTwinDielTM` with 18 views at 7 to 10 GHz, and a TE table. Not one view, not 5 GHz |
| Any free-shape single-view fit on a foam table | **None.** `FoamDielExtTM` and `FoamTwinDielTM` at 5 GHz have not been fitted with our solver |

The fit used here is the committed code, unchanged. So what activity 05 saw cannot steer it.

## Rows

All three dielectric foam targets of the 2005 Fresnel database, TM, at 5 GHz. **Each transmitter is its own one-transmitter case: 34 rows.**

| Target | Table, SHA-256 | Transmitters | Receivers per row | Bodies | Group |
|---|---|---|---|---|---|
| FoamDielInt | `FoamDielIntTM.txt`, `fc12518b…9b3a6b` | 8, every 45° | 241 | A plastic rod inside the foam. Walls 19.5 mm apart | **Not touching** |
| FoamDielExt | `FoamDielExtTM.txt`, `178de5c1…fb46c96` | 8, every 45° | 241 | A plastic rod against the foam | **Touching** |
| FoamTwinDiel | `FoamTwinDielTM.txt`, `d2949c59…fba32d` | 18, every 20° | 241 | One rod inside, one against the foam | **Touching** |

The tables are in `~/neural_bem_external/CC-CSI/FresnelData/The_second_opus/`. Receivers sit 60° to 300° from the transmitter, 1° apart, at 1.67 m.

- **Why 5 GHz.** It is the frequency of the release's Fresnel networks, so the trained comparator can run on the same views. The box is 2.5 wavelengths wide, close to the 2.67 of the CYLINDER setting the fit was built in.
- **Why every transmitter.** One view per target would give three cases. Each transmitter sees the same target from another side, which is a different one-view problem. Views of one target are not independent scenes, and the report says so.

## Published geometry and the truth image

From the measurement paper, section 3.2, section 4 and Figure 5 (`The_second_opus/pdf2II.pdf`, pages S123 and S124). Transmitter 1 is on the positive x axis.

| Body | Radius | Permittivity | Centre |
|---|---|---|---|
| Foam cylinder | 40 mm | 1.45 ± 0.15 | (0, 0) |
| Plastic rod, inside (FoamDielInt, FoamTwinDiel) | 15.5 mm | 3 ± 0.3 | (−5, 0) mm |
| Plastic rod, outside (FoamDielExt, FoamTwinDiel) | 15.5 mm | 3 ± 0.3 | (−55.5, 0) mm |

- **The sign of x.** Figure 5 draws x pointing left, so the rods are on the negative side. The release's truth images, GauGal's loader and the saved activity 05 fit (core 4.2 mm towards negative x) agree.
- **Truth image.** The circles above, sampled at pixel centres on the release's 64 × 64 grid over the published 0.15 m box (pixel 2.38 mm). Values 1, 1.45 and 3. After the export, a check compares it with the release's own `epsilon_gt` and the release's transmitter positions with ours (review fix F4 below).
- **The published place is not exact.** The saved six-view fit of activity 05 puts the whole FoamDielInt target about 2.4 mm from its published place. **A perfect map shifted by 2.4 mm scores an image error of 0.33 to 0.37** (computed from the truth images alone). Every method carries this. A second reading below shows how much of each score is placement.

## Input: the same row for every training-free method

- **Reader.** [`measured_rows.py`](../../../../experiments/compare_measured_circular_models/measured_rows.py) of activity 05, with FoamDielExt and FoamTwinDiel added (the 20° step for 18 transmitters). Every value is conjugated once.
- **Layout and calibration.** The incident-only rule of activity 05, applied to each table at 5 GHz: the layout (`labels` or `cc_csi`) whose line source is closer to the measured incident field, a tie going to `labels`; then one complex factor per table, set at the receiver opposite transmitter 1. No scattered field and no target is used. Data = (total − incident) ÷ factor.
- **One file per row**, schema `fresnel-observation/1`: the transmitter position, the 241 receiver positions, the wavenumber, the calibrated scattered values, the box, the grid axes and the material range. No truth, no other transmitter. **The fit, BIM, CSI and GauGal read these files and nothing else.**
- **The networks read the release's own processed rows**, since they need the release's scaling: `/home/Haibing/projects/Gussian-scattering/data/eisp_clean/data/test/IF/{FDI,FDE,FTD}_test.pkl`, pinned by SHA-256 (`376a2fce…`, `e743cf31…`, `c97403a2…`), read only. After the freeze, each release row is compared with our row for the same transmitter: one complex factor per target, then the relative misfit. Under 5%, they are the same data. Above it, the network's result is labelled "the release's own preprocessing".

## Methods

### The boundary fit (ours, training-free)

The committed single-view fit, with no change under `solvers/` (last solver commit `20c1257fb`):

```python
reconstruct_single_view(observation, bounds_m=((-0.075, -0.075), (0.075, 0.075)), background=1.0,
                        arm="bounded_raw", budget_endpoint="last_accepted", material_bounds=(1.0, 3.2))
```

| Setting | Value here | Where it comes from |
|---|---|---|
| Box | The published 0.15 m square | The measurement paper |
| Material range | 1.0 to 3.2 | The range the Fresnel literature here already uses: the April network's clamp and GauGal's `contrast_max` 2.2. **Every method gets the same range** |
| Bodies | At most three, each born on a 49 × 49 grid with radius 12 mm (a fifth of a wavelength) | Fixed in `single_view.py`; unchanged |
| Curve | 64 nodes, shape order 2; each fit at most 16 steps and 160 work units | Fixed in `single_view.py`; unchanged |
| Acceptance | Every fourth receiver is kept out of the fit; a new body must cut the error on both held-out halves | Fixed in `single_view.py`; unchanged |
| Map | `rasterize_scene` on the 64 × 64 grid. No accepted body gives the background map | As activity 12 |

This is the opt-in region path of the [solver README](../../../../solvers/bem_inverse/README.md) (`fit_regions`: the slider on each free interface and one joint step for curves and materials). It is not the default `modal_muller` + `slider` path of TG-002.

**What the solver cannot draw.** Two walls must stay apart by two node spacings of the larger curve: **7.85 mm around a body of the foam's size**, plus a hundredth of a wavelength. I computed this from the solver's own clearance rule with the published circles; no data was used.

- FoamDielInt is inside the limit: its walls are 19.5 mm apart.
- FoamDielExt and FoamTwinDiel are outside it: the rod touches the foam. **A map with both bodies perfect but 8.5 mm apart would score 0.66 on FoamDielExt and 0.50 on FoamTwinDiel.** So I expect the fit to do poorly on the touching group unless it gives up some shape. That is the reason the group is reported apart.

### Comparators

| Method | Kind | Entry point | Settings |
|---|---|---|---|
| **BIM** | Training-free, classical. **Required** | `eispy2d`'s Born iterative method through the adapter of activities 07 to 12 ([`classical.py`](../../../../experiments/single_view_development_baselines/classical.py), [`classical_geometry.py`](../../../../experiments/single_view_development_baselines/classical_geometry.py)), with a new reader for this layout. 64 × 64 grid over the box, real contrast in 0 to 2.2 | Updates from {10, 30} and spectral cutoff from {0.02, 0.05, 0.1}, picked on the synthetic rows |
| **MR-CSI** | Training-free, classical. **Required** | The CC-CSI package's own Fresnel driver (`~/neural_bem_external/CC-CSI/Inv_Fresnel_II.m`, `MR_CSI_Brent`), cut to one transmitter and 5 GHz. The package ran here on 17 November on foam tables with all views and several frequencies. If it cannot run one transmitter, `eispy2d`'s CSI through the BIM adapter takes its place, and the report says so | Iterations from {512, 2048}, picked on the synthetic rows; the rest as shipped |
| **GauGal** | Training-free, a collaborator's method. Reported apart, origin stated | `~/Gau-Gal` at commit `3ec2627`, its Fresnel solver with the data and mask cut to one transmitter | Its authors' 5 GHz settings for each target (`configs/fresnel_{int,ext,twin}_5ghz.json`). They differ by target and were made with all transmitters. I change nothing |
| **April Fresnel networks** | **Trained** on 10,000 simulated scenes in this layout. Reported apart | One network per transmitter, all 34 rows | As released |
| **October Fresnel network** | **Trained**, as above | `if8_noise00_N1`, transmitter 0 of FoamDielInt and FoamDielExt: 2 rows | As released |

Rules for every method:

- No per-row tuning. One setting per method for all 34 rows (GauGal: its authors' one setting per target).
- Every map is clipped to 1.0 to 3.2. A map on another grid is sampled at the 64 × 64 pixel centres by bilinear interpolation.
- A run that fails or returns nothing is scored as the background map, as in activity 33, and counted.
- A comparator that cannot be made to run is reported as "not run" with the error. BIM must run. If neither MR-CSI nor GauGal runs, I stop and tell the coordinator before the measured step.

**A caveat on fairness, as in activity 06.** The comparators' settings are picked on synthetic rows with the truth in hand, and GauGal's were made on these very targets. The fit gets no such pick. Both lean towards the comparators.

## Synthetic test run, before any measured row

Its purpose: prove the reader, the frame and every pipeline in this layout, pick the comparators' settings, and stop a broken or weak method before it meets measured data.

**Scenes.** Circles that are not the published targets, computed with the exact series of activities [02](../../../../experiments/predict_separated_rods/cylinder_series.py) and [03](../../../../experiments/verify_nested_forward/nested_cylinder_series.py), which share no code with the solver.

| Scene | Bodies (radius, permittivity, centre in mm) |
|---|---|
| One disk | 22, 2.2, (18, −12) |
| Nested | Host 34, 1.6, (−8, 6); core 11, 2.7, (2, 12) |
| Two apart | 13, 2.8, (−32, 14) and 24, 1.5, (22, −10) |

- Transmitters 1 and 4 of the eight-view layout: **6 synthetic rows.**
- Complex Gaussian noise at 5% of the row's root-mean-square value, fixed seed.
- The rows are written as a table in the measured format with a known factor, then read through the same reader, as the dry run of activity 05 did.

**What is fixed from it.** The BIM and MR-CSI settings: the choice with the lowest mean image error over the six rows; a tie goes to the choice listed first. Nothing of the fit.

**Go rule for the measured step.** All three must hold.

1. Every required pipeline runs on all six rows.
2. **Frame check.** On the one-disk rows the fit's map has an image error under 0.5 and its centre of mass is within two pixels of the truth's. A flipped or rotated frame fails this.
3. **The fit is not behind.** Its mean image error over the six rows is no higher than the better of BIM and MR-CSI.

If rule 3 fails, I stop and report to the coordinator before any measured row. A change to the method would be made on synthetic rows only, and this plan would be edited before the freeze.

**Nested check, recorded with the go rule** (added on the coordinator's reading of this plan, 2 December 2026, before any code existed). FoamDielInt is a rod inside the foam. So the go-rule record states, for each of the two nested rows, whether the fit's final scene holds a body inside another body, with that body's radius, material and place beside the true core's. If neither row does, the record says "the fit did not place a body inside another" and the report to the coordinator leads with it.

## Change before the freeze: one candidate, P+B

Written 2 December 2026, after the six plain synthetic fits (commit `41581b8fb`) and **before any fit with a switch**. No measured scattered value has been parsed.

**What the plain fit showed on the six synthetic rows.** One disk: image error 0.006 and 0.086. Two apart: 0.148 and 0.854. Nested: 0.651 and 0.592. Mean 0.390. **The nested check is negative on both rows.** On one nested row the fit proposed a body inside the host, but the fit pressed it onto the host's wall and the endpoint rule threw the update away. On the other it only proposed bodies outside. The second body of one two-apart row was thrown away the same way.

**The coordinator's decision, 2 December 2026, in its words:**

> B, with these rules so the six synthetic rows do not become a tuning set:
> 1. The one candidate is P+B, the variant activity 35's own rule chose on the 128 open cylinder rows. Run P and B alone too if cheap, as diagnostics only; they cannot be chosen.
> 2. Write this into the 37 plan before the fits: if P+B passes the synthetic go rule (all three rules, and the nested rows place a body inside the host), the frozen method is the committed fit with your activity 35 driver switches P+B, hash-frozen as experiment code. It needs no solvers/ change before the measured rows; the solver port goes to Codex later for maintenance. If P+B fails, freeze the plain fit as is and we take the negative.
> 3. Either way the measured rows wait for Codex's review of the plan (after 09:54 UTC) and my go.

**The rule, fixed here.**

- **The candidate is `P+B` and nothing else.** It is the search loop of [activity 35](../35_revise_the_cylinder_search/results.md) ([`search.py`](../../../../experiments/revise_cylinder_search/search.py), `reconstruct(..., pressed=True, look_ahead=True)`), built on the solver's own pieces with nothing under `solvers/` changed. **P**: an endpoint pressed to the solver's wall limit is not thrown away. **B**: after a refusal by the held-out rule, one more body is tried on the refused scene, and both are kept only if the pair passes the same rule. Every other setting is the plain fit's.
- **`P+B` is frozen as the method if all of these hold on the six synthetic rows:** go rules 1 to 3 with `P+B` as the fit, **and on both nested rows its final scene holds a body inside another**. I read the coordinator's "the nested rows" as both rows, the stricter reading.
- **Otherwise the plain committed fit is frozen**, and the measured result is taken as it comes.
- `P` alone and `B` alone are run as diagnostics. They cannot be chosen. No other variant, switch or setting is tried on these rows.
- The frozen method's code is pinned by SHA-256 in `freeze.json` as experiment code. A port into `solvers/` goes to Codex later, for maintenance.
- This adds 18 synthetic fits: three variants on six rows.

## Comparator note before the freeze: the scale GauGal is given

Written 2 December 2026, before the freeze, from the build of the GauGal runner on synthetic rows only.

- **GauGal's result depends on the absolute size of the data.** Its update is a fixed step times a gradient that grows with the amplitude squared, and its linear solver has an absolute floor. At a unit source its maps stay at background (image error 0.986 on the six rows). This is a property of the method, read in its code and measured on synthetic rows; the adapter's forward check is at the noise level (0.056).
- **So a scale must be chosen, and the rule is fixed here with no truth in it.** Each of GauGal's 5 GHz configs was set for every transmitter of its table, at that table's own scale. The measured tables' incident-only factor has size 22.8 at 5 GHz, the same for all three. One transmitter is therefore given at **22.8 × √(transmitters of that config's table)**: 64.5 for FoamDielInt and FoamDielExt, 96.7 for FoamTwinDiel. That keeps the amplitude squared times the number of transmitters, which is what the config's step was made for.
- GauGal's config, step, iterations and regulariser are untouched.
- The unit-source run and one earlier run at another scale stay in the records as diagnostics. They are not GauGal's result.
- GauGal remains reported apart. It does not enter go rule 3 or the measured call.

## Freeze, then the measured rows

1. `freeze.json`: the commit, the SHA-256 of every code file and input table, each method's settings, and the synthetic scores. Committed and pushed.
2. **The coordinator's go**, after Codex's review of this plan.
3. Export the 34 rows. This is the first time this activity parses a measured scattered value.
4. Each method runs once on each row. The method runners never import the scoring code or the truth.
5. Scoring, once. Reruns follow review fix F3 below, which replaces the earlier one-line rule.

## Scoring

All on the 64 × 64 map of relative permittivity. Lower is better.

| Metric | Definition |
|---|---|
| **Image error (primary)** | The norm of the map minus the truth, over the norm of the truth minus the background. As activities 12 and 33 ([`rescore.py`](../../../../experiments/rescore_blind_tests/rescore.py)) |
| **Area error, rod** | Missing plus excess area over the true area. Truth: the plastic pixels. Map: contrast at or above 1.0, half the plastic's. This is the truth-level reading of activity 33 |
| **Area error, whole target** | The same. Truth: every pixel above background. Map: contrast at or above 0.225, half the foam's. This is the every-cylinder reading of activity 33 |
| Image error, registered (sensitivity) | The lowest image error over shifts of the published circles by up to 5 mm in x and y, on a 0.5 mm lattice. The shift is reported |

Diagnostics only: the number of bodies, their fitted radii and materials, the fit's held-out receiver error.

**Reporting.**

- One table per target: each method's mean, lowest and highest score over the views, and the per-view scores in a CSV.
- **Two groups, never pooled: not touching (FoamDielInt, 8 rows) and touching (FoamDielExt and FoamTwinDiel, 26 rows).** No mean over all 34 rows is reported (review fix F5 below).
- Training-free methods in one block. GauGal and the trained networks in their own blocks, labelled.

**Reading rule, per target and per comparator.** On one reading, the fit *leads* if its mean is lower and it is lower on at least 7 of 8 views (13 of 18 for FoamTwinDiel). The comparator leads by the same rule the other way. Anything else is "no clear difference". Views share one target, so this rule measures consistency across views, not across targets.

**Two readings, and both must agree** (review fix F1 below; this replaces the earlier wording). The rule is applied to the image error and to the registered image error. A lead stands only if both readings give it. If both say "no clear difference", that is the verdict. **Any other pair is "unresolved".**

**What would count as a measured advantage.** The verdict is "the fit leads" against both BIM and MR-CSI on FoamDielInt: on the image error and on the registered image error alike. The touching group and the trained networks are reported beside it and do not enter this call. There is no pooled verdict over the three targets.

## Review fixes before the go

Written 2 December 2026, after the freeze and **before any measured row is exported**. No fit ran for them. `freeze.json`, the frozen method, every comparator setting and every frozen runner are unchanged.

[`reviewer-claude`'s review](review_reviewer_claude.md) said hold until five fixes land. **The coordinator's decision, 2 December 2026, in its words:** "Decided: accept F1 to F5, in one commit that touches nothing else (no fit, no freeze.json change, no frozen runner)".

**F1. A lead needs both readings.** The coordinator: "the stricter reading. A comparison counts towards the advantage only if both the main and the registered reading say the fit leads; any other pair with a lead on one side is 'unresolved'." The reading rule above now says so, and [`report.py`](../../../../experiments/test_measured_fresnel_targets/report.py) implements it. The reason: the published place is off by 2 to 3 mm, so a lead on the main reading alone may come from placement.

**F2. A freeze addendum.** `freeze_addendum.json`, beside `freeze.json`, made by [`freeze_addendum.py`](../../../../experiments/test_measured_fresnel_targets/freeze_addendum.py). `freeze.py` is not rerun.

- It holds the SHA-256 of what the freeze did not hash: `report.py` (after F1), `check_before_report.py`, `check_release_frame.py`, `plot_results.py`, `freeze_addendum.py`, the shared reader `measured_rows.py`, and the BIM operator files `classical_geometry.py` and `2D-MOM-ESI/src/mom_esi/solver.py`.
- It holds the external code named by the frozen synthetic comparator runs: the eispy2d files, the CC-CSI commit with its local edits and files, GauGal's commit and core files.
- It holds the size of each table's incident-only factor at 5 GHz, under both layout rules.
- **The results step must pass a guard before the reading rule runs** ([`check_before_report.py`](../../../../experiments/test_measured_fresnel_targets/check_before_report.py), called by `report.py`): the addendum is committed, its hashed files are unchanged, and every measured BIM, MR-CSI and GauGal record names the same external code as the synthetic runs.

**F3. Reruns.** This replaces "a rerun is allowed only after a recorded code fix".

1. The reading rule uses each method's first complete output.
2. A rerun is allowed only for a run with status `failed`, or for a fault found by a check that uses no score, such as an input-hash mismatch.
3. Rerun outputs are reported beside the first. A verdict that changes is shown both ways.
4. No change to the fit after the export counts towards the call.

**F4. The release's frame against ours.** [`check_release_frame.py`](../../../../experiments/test_measured_fresnel_targets/check_release_frame.py) runs after the export and before any network map is made. The release files hold measured rows, so it cannot run before the go.

- **Truth.** The release's `epsilon_gt`, placed by its own `x_dom` and `y_dom`, against our truth image. It passes if the differing pixels are at most 5% of the truth's pixels above background. The count is reported, with the counts a mirrored or turned frame would give.
- **Transmitters.** The direction of each release position `xy_t[i]` against our transmitter of label i+1. It passes if every one agrees within 1°. Our layout rule may add 0.5°. Radii are reported.
- The export's comparison of the rows themselves, with its best convention, is reported beside them.
- **If a target fails either check, its network maps are not made into the scored folder.** Its network rows are reported as "not scored: the release frame does not match ours".

**F5. No pooled mean.** `score.py` is frozen and its `summary.json` holds an `all` entry over every row of a method. **That entry is not reported for measured rows.** Target means and group means come from `per_row.csv`, with the group taken from the manifest; `report.py` writes them.

**The measured step, in order.** The exact lines for steps 1, 3 and 4 are in `freeze.json` under `measured_commands`.

1. `export_rows.py`, with the coordinator's go in its words.
2. `check_release_frame.py --inputs RUN/inputs --output RUN/inputs/release_frame_check.json`.
3. The runs: the fit, BIM, MR-CSI, GauGal, and the networks for the targets that passed step 2 (`run_networks.py --targets …`).
4. `score.py`, once.
5. `report.py --scores RUN/scores --manifest RUN/inputs/manifest.json --addendum RUN/freeze_addendum.json --maps RUN/maps --output RUN/scores`. It runs the guard first.

**To carry into the results, from the review's lower findings.**

- N1: the dry network runs before the freeze unpickled the release files, which hold the release's processed rows and the truth. Both were dropped unread. `measured_scattered_values_parsed: 0` counts our reader only.
- N2: by the reviewer's run, a perfect map shifted 2.4 mm scores 0.33 to 0.34 on FoamDielInt, 0.40 to 0.42 on FoamDielExt and 0.38 to 0.39 on FoamTwinDiel. The 0.33 to 0.37 above came from one shift direction.
- N3: BIM's best setting lies on the edge of its list (fewest updates, smallest cutoff), and MR-CSI's on the other edge (most iterations). The lists are not widened.
- N6: FoamDielInt is a rod inside the foam. The results call its group "nested, walls 19.5 mm apart" and lead with the failed nested check.
- The measurement paper's section 5.1 gives its authors' own correction for FoamDielExt: the target 2 mm towards +x and 1 mm towards +y, and a rod permittivity of 3.3. The results cite it. The registered reading's ±5 mm covers the shift, not the 3.3.

## Budget

| Runs | Count |
|---|---|
| Single-view fits, synthetic | 6 |
| Single-view fits, measured | 34 |
| Reruns of the fit | At most 40, only after a recorded code fix |
| BIM | 36 on synthetic rows (6 settings), 34 measured |
| MR-CSI | 12 on synthetic rows (2 settings), 34 measured |
| GauGal | 6 synthetic (adapter check), 34 measured |
| Networks | 34 April, 2 October; inference only |

- The investigation has used 5,094 fits. This activity adds 40, or 80 with every rerun.
- At most 5 fit workers, under the 8 GB guard. One row is timed first and the total is quoted from it. No run is stopped for time.
- No branch, no worktree. Nothing under `solvers/` changes.

## Commands

The entry points below are planned; none exists yet.

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
RUN=results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1
$PY -m pytest experiments/test_measured_fresnel_targets -q
$PY experiments/test_measured_fresnel_targets/run_synthetic.py --output $RUN/synthetic
$PY experiments/test_measured_fresnel_targets/freeze.py --synthetic $RUN/synthetic --output $RUN/freeze.json
# commit and push; wait for the coordinator's go
$PY experiments/test_measured_fresnel_targets/export_rows.py --freeze $RUN/freeze.json --output $RUN/inputs
$PY experiments/test_measured_fresnel_targets/run_methods.py --freeze $RUN/freeze.json --inputs $RUN/inputs --output $RUN/maps
$PY experiments/test_measured_fresnel_targets/score.py --freeze $RUN/freeze.json --maps $RUN/maps --output $RUN/scores
```

## Outputs

- `results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets/`: `synthetic/`, `freeze.json`, `inputs/`, `maps/`, `scores/`. Run records are committed as `records.tar.gz` and `maps.tar.gz`, as in activities 34 to 36.
- `docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/results.md`, with figures in `figures/`.
- Code in `experiments/test_measured_fresnel_targets/`.

Code, documents and results are committed and pushed by path on `organised` after each step, failures included.

## Left out, and why

| Left out | Why |
|---|---|
| The 2001 tables (one rod, two rods apart) | The papers do not fix where those rods sit in the frame. A saved best circle for the single rod is 4.3 mm from the nominal place and scores a 37% area error there. Scores against "published geometry" would mostly measure placement. No released network takes them. They would be the "bodies apart" group; I can open them as the next activity with a placement-free score if the coordinator wants |
| Several frequencies on one transmitter | A training-free method could use them and the networks cannot. It changes the setting and the method, so it is a later question |
| 3 and 4 GHz, TE, FoamMetExt | Outside the release's network setting; TE and metal are outside the fit |

## What this cannot show

- Three targets from one laboratory at one frequency. Views of a target share the target.
- A defensible noise bound for these tables is still missing, as in activity 05. Scores are reported as measured, with no interval across targets.
- The pixel methods reconstruct on the scoring grid; the fit draws curves and is sampled onto it.
- A lead over BIM and MR-CSI is a lead over these two implementations at these settings.
