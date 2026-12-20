# Results: one view with a host is not enough by the rules; the choice by misfit is tested on two targets, fails on one and passes on the other only through its guard; no candidate explains the touching targets

Run on 20 December 2026 by `investigator-claude`, under the [plan](plan.md) at `285b51af7`, after `opus-diagnostic`'s [review](review_opus_diagnostic.md) and the coordinator's go.
Fits from 04:43:50 to 04:58:43 UTC, four at a time on the CPU. The rules were fixed before the run and are applied as written.
**Development rows: all three measured targets were scored on 2 December. Nothing here is an advantage.** Nothing under `solvers/` changed.
**Changed on 20 December 2026 after `reviewer-claude`'s [review](review_results_reviewer_claude.md)** (`b83944c90`, verdict: fix, wording and figures). Every reading recounted; no fit was run and no reading changed. Each change is listed at the end; the text before it is at commit `b07b90095`.

**Earlier work, added on 20 December 2026.** A nested model of this target was fitted before: [activity 05](../../recover_multiple_interfaces/05_compare_held_out_views/results_measured_circular_models.md) of `recover_multiple_interfaces`, 1 December, fitted exact circles to several views of FoamDielInt at 5 GHz and reached 8 to 10% misfit, 2.4 mm from the published place. So the hosted scene's 9% misfit on that target repeats that result. What is new here is the free-shape fit from starts built from single-view scenes, and the comparison of start topologies.

## Answer

**Part A, on the nested target FoamDielInt.**

1. **"Joining is needed."** One view with the host puts the rod within 3 mm in 4 of 8 starts, and its mean image error is 0.619. The rule needed six starts and at most 0.373.
2. **Where one row had already placed the rod, one view with the host ends at 0.40 to 0.43.** That is five starts, with the rod 1.8 to 3.1 mm off. The band-1 warm-up on that row had them at 0.33 to 0.39; the band-2 stage then overfits the one row, whose misfit falls to 0.05 to 0.08 while the misfit on all rows stays 0.12 to 0.18. The other three, views 3, 4 and 7, stay 18 to 27 mm off. So the eight views of activity 02 are worth those three starts and the last trim to 0.32.
3. **Two and four views are "not enough by the rule".** Two views land 7 of 8 at a mean of 0.425 and bring back two of the three starts; view 7 alone fails the bar, and the other seven average 0.358. Four views land 5 of 8 and bring back none. Eight brought back all three. More views did not help steadily: the two arms start from identical warm-ups, so the added rows decide.
4. **Two views do not fix the range of a lone body**: 4 of 8 within 3 mm. The four that land are the large weak blob; the four that keep a rod-sized body end 4.9 to 5.8 mm off.
5. **Every warm-up repeats activity 02's**: the same losses in 32 of 32 fits.

**Part B, the choice without the truth.**

6. **FoamDielInt is not a test of the choice: its outcome was known before the run.** Activity 02's hosted fits already had the lowest misfit of the known candidates, 0.087, and the pick could change only if a new two-body candidate went below it; the best reached 0.0869. The chosen scene is the hosted rod, at image error 0.326. **So the rule is tested on two targets: it fails on FoamDielExt, and passes on FoamTwinDiel only through the guard.**
7. **FoamTwinDiel: the chosen scene is the best one by the truth, 0.644, and the 5% guard decided it.** The lowest misfit itself, 0.435, belongs to a three-wall scene at image error 0.780; a two-wall hosted rod at 0.440 is inside the guard and was taken. It is below the averaged maps (0.810).
8. **FoamDielExt: the choice fails both rules.** The chosen scene scores 0.783. The best by the truth is 0.733, and the averaged maps score 0.770.
9. **On both touching targets no candidate explains the rows.** The lowest misfits are 0.41 and 0.44, against 0.09 on the nested target. So the misfit itself says, without the truth, that these scenes are not the target.
10. **The host rule does not carry over.** The solver refuses the hosted start on 7 of 8 views of FoamDielExt and 8 of 14 of FoamTwinDiel.

## Part A: fewer views on FoamDielInt

"After the warm-up" is where the rod stood after the band-1 stage on view j's row alone; it is the same as in activity 02.

| Arm | Rows | Within 3 mm at the end | Views within | Mean image error | Image error where the rod is placed | Views 3, 4, 7 brought back | Reading |
|---|---|---|---|---|---|---|---|
| After the warm-up, hosted (activity 02) | 1, band 1 | 5 of 8 | 1, 2, 5, 6, 8 | 0.586 | 0.33 to 0.39 | – | – |
| `host_1view` | 1 | **4 of 8** | 1, 5, 6, 8 | 0.619 | 0.402 to 0.424 | none | **"joining is needed"** |
| `host_2views` | 2 | 7 of 8 | all but 7 | 0.425 | 0.333 to 0.387 | 3 and 4 | "not enough by the rule" |
| `host_4views` | 4 | 5 of 8 | 1, 2, 5, 6, 8 | 0.581 | 0.318 to 0.386 | none | "not enough by the rule" |
| Eight views, hosted (activity 02) | 8 | 8 of 8 | all | 0.323 | 0.312 to 0.326 | all three | – |
| `lone_2views` | 2 | 4 of 8 | 3, 4, 7, 8 | 0.808 | 0.827 to 0.885 | – | "not shown" |

- **View 2 misses the line by 0.1 mm** in `host_1view`: 3.1 mm, at image error 0.433. With it, five of eight.
- **The band-2 stage on one row moves the placed rods a little outwards**: from 0.7 to 2.3 mm after the warm-up to 1.8 to 3.1 mm.
- **The three starts the warm-up left off stay off on one row**: 20.6, 26.8 and 18.4 mm.
- **View 7's start is never brought back by two or four views**; all eight views did it.
- Every fit is in the run's [summary](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/summary.md).

## Part B: the choice by misfit

The misfit of a scene is the root mean square of its per-row relative misfits over all rows of the target. The choice takes the lowest; within 1.05 times it, the fewest walls. No returned scene failed the geometry check.

| Target | Chosen | Walls | Misfit | Image error | Best scene by the truth | "Picks well" | Our single-view maps averaged | "Helps" | Each view alone |
|---|---|---|---|---|---|---|---|---|---|
| FoamDielInt | `hosted`, view 4 | 2 | 0.087 | **0.326** | 0.312 | yes | 0.566 | yes | 1.069 |
| FoamDielExt | `own`, view 8 | 3 | 0.413 | **0.783** | 0.733 | **no** | 0.770 | **no** | 1.161 |
| FoamTwinDiel | `hosted`, view 7 | 2 | 0.440 | **0.644** | 0.644 | yes | 0.810 | yes | 1.090 |

Area errors of the chosen scenes, strongest body and whole target: 0.138 and 0.082; 0.530 and 0.548; 0.664 and 0.454. Registered image errors: 0.195, 0.733 and 0.609.

![FoamDielInt](figures/FoamDielInt.png)

![FoamDielExt](figures/FoamDielExt.png)

![FoamTwinDiel](figures/FoamTwinDiel.png)

### Every candidate

Lowest misfit of each candidate, with the image error of that scene, and the range of image errors over its starts.

| Candidate | FoamDielInt | FoamDielExt | FoamTwinDiel |
|---|---|---|---|
| `own` | 0.311; 0.828; 0.828 to 1.012 | **0.413**; 0.783; 0.733 to 1.218 | **0.435**; 0.780; 0.666 to 1.196 |
| `lone` | 0.311; 0.829; 0.732 to 0.829 | 0.469; 0.733; 0.733 to 0.973 | 0.474; 0.716; 0.666 to 1.532 |
| `hosted` | **0.087**; 0.326; 0.312 to 0.326 | 0.937; 1.151; one start | 0.440; 0.644; 0.644 to 1.130 |
| `two` | 0.429; 0.786; 0.759 to 1.014 | 0.457; 0.771; 0.771 to 0.934 | 0.490; 0.824; 0.824 to 1.366 |
| `hosted_two` | 0.087; 0.344; 0.344 to 0.987 | 0.713; 1.048; one start | 0.694; 1.124; 1.124 to 1.175 |
| `two_hosted` | 0.537; 0.879; 0.879 to 1.049 | 0.649; 0.842; 0.842 to 0.871 | 0.727; 1.072; 1.072 to 1.285 |

| Starts | FoamDielInt | FoamDielExt | FoamTwinDiel |
|---|---|---|---|
| Fitted in this run | 17 | 20 | 36 |
| Shared with another candidate, or reused from activity 02 | 26 | 5 | 10 |
| Refused by the solver's scene check | 2 | 14 | 17 |

- **The 5% guard decided one of the three choices, FoamTwinDiel.**
  - FoamTwinDiel: without the guard the choice would be the three-wall `own` scene from view 4, at 0.780. That would still read "helps" and would fail "picks well".
  - FoamDielInt: the lowest misfit is already a two-wall scene, `hosted` from view 4 at 0.0867. A hosted rod with a spurious second body outside sits just above it, at 0.0869 and image error 0.344. The choice is the same with or without the guard.
- **A shared fit is counted under each candidate it serves.** FoamTwinDiel's `two` at 0.490, for one, is an `own` fit of a two-body scene.
- **What the chosen scenes draw.**
  - FoamTwinDiel: the inner rod, near its place, inside one large host that covers the foam and the outer rod. The outer rod is missed.
  - FoamDielExt: a dense body on the outer rod and two weak bodies inside the foam. Its rod area error is 0.530, against 1.000 for the averaged maps and 2.796 for one view; the foam is half drawn.
- **Why the host is refused so often on the touching targets.** The densest rule takes the highest permittivity first. On FoamDielExt views 1, 2 and 8 it picks a small body at the limit 3.2 over a rod-sized one at 3.0 to 3.19, and a host around a body near the box edge leaves the box. Elsewhere the densest body is a foam-sized blob, and a host of twice its size does not fit.

### Beside the comparators

Image error; the "joined" numbers of the comparators are pixel averages of their saved single-view maps. **MR-CSI, BIM and GauGal can take all views at once and were not run so.**

| Method | FoamDielExt: alone, joined | FoamTwinDiel: alone, joined |
|---|---|---|
| Our fit, all views at once, start chosen by misfit | 1.161, **0.783** | 1.090, **0.644** |
| Our single-view maps averaged | 1.161, 0.770 | 1.090, 0.810 |
| GauGal, maps averaged | 0.884, 0.776 | 0.796, 0.694 |
| MR-CSI, maps averaged | 0.859, 0.744 | 0.975, 0.857 |
| BIM, maps averaged | 0.940, 0.872 | 0.960, 0.892 |
| The trained April network, maps averaged | 0.400, 0.334 | 0.520, 0.407 |

No lead is read from this table.

## Chosen after seeing FoamDielInt

The plan's five items, with what each touched in this run.

| Chosen after seeing FoamDielInt | What it touched |
|---|---|
| The `lone` and `hosted` candidates and the host rule (factor two, permittivity 1.5), tried on FoamDielInt in activity 02 | FoamDielInt's Part B outcome was known before the run. It is not a test of the choice |
| Part A's warm-up outcomes, known from activity 02's saved states | The image bar of 0.373, which is activity 02's 0.323 plus 0.05, and the views 3, 4 and 7 in "brought back" were set knowing them |
| The three two-body candidates, written after reading the body lists of the other two targets' saved scenes | No choice: no two-body candidate won on any target |
| The endpoint rule's walk-back, written after an activity 02 throwaway | Which state each fit returned |
| All three targets were scored on 2 December | Every reading here is a development reading |

## Settings as run

| Item | Value |
|---|---|
| Rows | The saved measured rows of FoamDielInt (8), FoamDielExt (8) and FoamTwinDiel (18): TM, 5 GHz, 241 receivers, one transmitter each |
| Fit | As activity 02: `fit_regions`, shape band 2, 64 nodes, materials 1.0 to 3.2, box ±75 mm, 16 moves per stage, 160 work units for each row fitted, the start's view first |
| Driver | [`candidates.py`](../../../../experiments/join_measured_views/candidates.py) at `f89ebcecb`, 16 tests; report by [`report_candidates.py`](../../../../experiments/join_measured_views/report_candidates.py) |
| Launcher | [`launch.sh`](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/launch.sh), with its [state](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/launch.state) and [log](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/launch.log) |

- **The base check passed exactly**: the four replays (FoamDielExt views 1 and 3, FoamTwinDiel views 4 and 2) repeat activity 37's saved refits.
- **No fit failed.** 105 fits with status `ok`; 41 slots share a fit or reuse activity 02's; 33 starts were refused before any fit.
- **Time.** 3,221 s of fitting in 15 minutes on the wall. An 18-row fit took 34 s alone and up to 179 s beside others.
- **Budget.** 4 replays and 105 fits: 109 of the 150.

## Deviations from the plan

- **None in the arms, the candidates, the rules or the settings.**
- **No figure for Part A.** The plan asked for one figure per target; Part A is in the table above.

## Limits

- **Three targets, all scored before, one frequency.** Development readings throughout.
- **Two of the three targets are outside the scene model.** A rod touches the foam; our bodies must stay about 6 mm apart.
- **The misfit is read on the fitted rows**; no row is held out.
- **The choice is a search** over up to 53 scenes per target, and "picks well" compares with an oracle that uses the truth.
- **The 5% guard decided the one choice that passed on a new target.** It was fixed beforehand, with no evidence for the number.
- **The candidate rules lean on FoamDielInt.** `lone`, `hosted` and the host rule were tried there first. On the other two targets the host rule is refused on most starts.
- **A two-body start depends on what one view happened to find**, and the densest rule can pick a small body at the material limit.
- **Part A counts are over eight starts of one data set**, and no fit stops on convergence: 10 of the 32 stop on the work limit, the rest on the move limit or with no decreasing step. The ten are the five placed starts of `host_1view`, four fits of `host_2views` and one of `lone_2views`; no reading rests on them.
- **On the touching targets the saved single-view scenes explain even their own row poorly**: 0.19 to 0.46 on FoamDielExt and 0.08 to 0.85 on FoamTwinDiel, against 0.08 to 0.25 on FoamDielInt. So the joint misfits of 0.41 and 0.44 may come from the scene model itself.
- **`lone_2views` is read by the 3 mm line as coded.** The plan adds that every start must be brought back; it reads "not shown" either way.
- **No comparator was run on several rows at once.**

## What could follow

None of this is started; each needs the coordinator's word.

1. **A dense-body rule that takes size into account**, so that the host goes around a rod-sized body and stays in the box.
2. **A scene model with touching bodies**, or a start with the rod against the host wall. Without it the two touching targets cannot be drawn.
3. **The comparators on all rows at once.**

## Evidence

- Raw fits: [`results/multiple_interfaces/2026-12-20_test_start_topologies/`](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/), commit `a70cc9d37`. One record per slot; receipts and maps in archives.
- Scores and readings: [summary.json](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/summary.json), [summary.md](../../../../results/multiple_interfaces/2026-12-20_test_start_topologies/summary.md).
- Code: driver and tests at `f89ebcecb`; the report script with this file.
- The plan's [review](review_opus_diagnostic.md).

## Changes after the review

`reviewer-claude` reviewed this file at `2a9608237` ([review](review_results_reviewer_claude.md), `b83944c90`, verdict: fix, wording and figures). It recounted every reading. The coordinator accepted all items.

| Finding | Resolution |
|---|---|
| **1.** The 5% guard decided one choice, not two | Corrected under "Every candidate" and in the limits: it decided FoamTwinDiel only. On FoamDielInt the lowest misfit is already the two-wall scene |
| **2.** FoamDielInt's choice was known before the run, and the results dropped most of the plan's list | The title and answer 6 say the rule is tested on two targets: it fails on FoamDielExt and passes on FoamTwinDiel only through the guard. A new section carries the plan's five items with what each touched |
| **3.** The figures overstated in three places | FoamDielInt's figure says the hosted candidate and its rule were chosen after seeing this target and that its hosted fits are activity 02's. The subtitles are wrapped and no longer cut. FoamTwinDiel's figure says the guard decided and marks the lowest-misfit point |
| Note 1, ten Part A fits stopped on the work limit | In the limits, with which fits and that no reading rests on them |
| Note 2, two views come close to the bar | Answer 3 |
| Note 3, the one-row band-2 stage overfits its row | Answer 2 |
| Note 4, "the added rows decide" | Answer 3 |
| Note 5, single-view scenes explain their own row poorly on the touching targets | In the limits |
| Note 6, a shared fit is counted under each candidate | Under "Every candidate" |
| Note 7, `lone_2views` is read by the 3 mm line | In the limits |

