# Results: one view with a host is not enough by the rules; the choice by misfit picks the hosted rod on the nested target; on the two touching targets no candidate explains the rows

Run on 20 December 2026 by `investigator-claude`, under the [plan](plan.md) at `285b51af7`, after `opus-diagnostic`'s [review](review_opus_diagnostic.md) and the coordinator's go.
Fits from 04:43:50 to 04:58:43 UTC, four at a time on the CPU. The rules were fixed before the run and are applied as written.
**Development rows: all three measured targets were scored on 2 December. Nothing here is an advantage.** Nothing under `solvers/` changed.
**Preliminary: nobody has reviewed this file.**

**Earlier work, added on 20 December 2026.** A nested model of this target was fitted before: [activity 05](../../recover_multiple_interfaces/05_compare_held_out_views/results_measured_circular_models.md) of `recover_multiple_interfaces`, 1 December, fitted exact circles to several views of FoamDielInt at 5 GHz and reached 8 to 10% misfit, 2.4 mm from the published place. So the hosted scene's 9% misfit on that target repeats that result. What is new here is the free-shape fit from starts built from single-view scenes, and the comparison of start topologies.

## Answer

**Part A, on the nested target FoamDielInt.**

1. **"Joining is needed."** One view with the host puts the rod within 3 mm in 4 of 8 starts, and its mean image error is 0.619. The rule needed six starts and at most 0.373.
2. **Where one row had already placed the rod, one view with the host ends at 0.40 to 0.43.** That is five starts, with the rod 1.8 to 3.1 mm off. The other three, views 3, 4 and 7, stay 18 to 27 mm off. So the eight views of activity 02 are worth the step from about 0.42 to 0.32, and the three starts.
3. **Two and four views are "not enough by the rule".** Two views land 7 of 8 at a mean of 0.425 and bring back two of the three starts. Four views land 5 of 8 and bring back none. Eight brought back all three. More views did not help steadily: the start decides.
4. **Two views do not fix the range of a lone body**: 4 of 8 within 3 mm. The four that land are the large weak blob; the four that keep a rod-sized body end 4.9 to 5.8 mm off.
5. **Every warm-up repeats activity 02's**: the same losses in 32 of 32 fits.

**Part B, the choice without the truth.**

6. **FoamDielInt: the lowest misfit picks the hosted rod**, at misfit 0.087 and image error 0.326. That is within 0.02 of the best scene by the truth (0.312), and below our single-view maps averaged (0.566). Three of the six candidates were known on this target beforehand.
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

- **The 5% guard decided two of the three choices.**
  - FoamDielInt: a hosted rod with a spurious second body outside has the same misfit, 0.0869 against 0.0867, at image error 0.344. The guard keeps the two-wall scene.
  - FoamTwinDiel: without the guard the choice would be the three-wall scene at 0.780. That would still read "helps" and would fail "picks well".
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
- **The 5% guard decided two of three choices.** It was fixed beforehand, with no evidence for the number.
- **The candidate rules lean on FoamDielInt.** `lone`, `hosted` and the host rule were tried there first. On the other two targets the host rule is refused on most starts.
- **A two-body start depends on what one view happened to find**, and the densest rule can pick a small body at the material limit.
- **Part A counts are over eight starts of one data set**, and the fits stop on the move limit, not on convergence.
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
