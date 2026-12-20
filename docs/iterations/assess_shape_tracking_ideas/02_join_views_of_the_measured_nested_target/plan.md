# Plan: join views of the measured nested target

**Proposed on 20 December 2026 by `investigator-claude`. Approved by the user on 20 December 2026 (see "Who chose what"); an independent review by `reviewer-claude` runs while the driver is written, and no fit runs before its fixes are in.**
It follows the [assessment](../01_assess_what_to_borrow_from_fourier_shape_tracking/assessment.md) of the user's Fourier shape tracking doc, which names this as the one test worth opening.
**It needs the user's word.** It uses measured Fresnel rows, not TG-002, and it leaves the single-view rule of `recover_multiple_interfaces`. The coordinator asks the user.

**Revised on 20 December 2026, before any fit of the run**, after `reviewer-claude`'s [review](review_reviewer_claude.md) (`22323416a`, verdict: fix) and three throwaways. The coordinator accepted all six must-fix findings and added two arms. Each change is listed at the end; the first text is at commit `7c87133d8`.

## Why

- **From one view, no training-free method places the rod of FoamDielInt.** [Activity 37](../../recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/results.md): our fit scores 1.069 in image error, worse than an empty map. It finds a body of the rod's size and material, within 1 mm across the line of sight and 13 to 24 mm too far along it.
- **The eight views are eight frames of a target that turns by 45°.** That is the simplest case of the doc's experiment: rigid motion by a known angle.
- **Joined on paper, the saved maps gain a lot** ([check 5](../01_assess_what_to_borrow_from_fourier_shape_tracking/checks_output.txt)): the centre comes within 0.9 mm, and the image error falls to 0.566 with the eight maps averaged.
- **That is not a fit.** An average cancels eight equal range errors by symmetry. This test asks whether a joint fit of the rows fixes the range for real, and whether it then draws the foam.

**What a pass would lead to.** One proposal for the user: a blind comparison of "a few views" against MR-CSI and BIM run on the same rows together, on targets and frequencies not yet read. **What a fail would lead to.** The idea closes for this line, and check 5 stays a reading after the scores.

## Questions

1. **Does a joint fit fix the range?** Fitted to two, four and eight rows at once, how far is the densest body from the published rod centre?
2. **Does it beat joining on paper?** Is its image error below 0.566, its own eight maps averaged?
3. **Does it draw foam-material bodies?** Is its image error below 0.475, the score of the published rod with no foam?

## Who chose what

| Choice | Who |
|---|---|
| Judge by image error and area error | The user, 2 December 2026: "its always image error/area error" |
| "If an idea turns out to be interestingf we can even change the problem for it" | The user, 19 December 2026 |
| Reading and small checks only in activity 01; any test in its own plan; a test off TG-002 needs the user's word | The coordinator, [plan 01](../01_assess_what_to_borrow_from_fourier_shape_tracking/plan.md) |
| This target, the first four arms, the reading rules | `investigator-claude`, proposed |
| Go for this test, and keep the agents working: "keep it working. my presentation is on monday, i expect some visual results even preliminary. so keep them busy for like 3-4 hours. max is 8 hours but you dont kill it after that time, just a rough budget for you to keep track of" | The user, 20 December 2026, about 04:00 UTC |
| "Accept all six must-fix items and apply them to plan.md [...] and the driver, with one resolution line per finding" | The coordinator, 20 December 2026 |
| "Add the densest arm (eight rows from each view's densest body alone, 8 fits)" | The coordinator |
| "Add a rod_in_host arm only with a host taken from no truth: a fixed rule written before fits [...], labelled a diagnostic chosen after seeing the target class; if fit_regions cannot take a nested start, drop it and say so" | The coordinator |
| "Budget: up to 64 fits including replays, ask me beyond. Order: replay base check, one, two, four, eight, densest, rod_in_host" | The coordinator |
| The endpoint rule, the tie rule and the host rule below | `investigator-claude`, written before any fit of the run |

## Settings

| Item | Value |
|---|---|
| Rows | The eight saved rows of FoamDielInt from activity 37: TM, 5 GHz, 241 receivers, one transmitter each. No new export |
| Truth | The published circles, as in activity 37: foam of radius 40 mm and permittivity 1.45, rod of radius 15.5 mm and permittivity 3 at (−5, 0) mm. Read by the report script only, never by the driver |
| Start of a joint fit | **The exact scene activity 37 scored for view j**, read from `receipts/inference.json`. All eight rasterise to their saved maps exactly. Not rerun |
| Joint fit | `fit_regions` on k rows at once, with the arguments of activity 37's own last refit: shape band 2, 64 nodes, materials 1.0 to 3.2, box ±75 mm, 16 moves per stage |
| Work limit | **160 units for each row fitted**: 160, 320, 640 and 1,280. Activity 37 gave one row 160 |
| Row order | **View j first in every arm.** `fit_regions` warms up on its first row when all rows share a frequency |
| Scoring | Activity 37's scorer, unchanged: image error, registered image error, rod area error, whole-target area error; and the densest body's distance from the rod centre |
| Code under `solvers/` | Unchanged. `fit_regions` takes several rows of one frequency and a nested start; both are in the driver's tests |

## Rules of the driver, written before any fit

- **Every joint fit first refits view j alone.** With more than one row, `fit_regions` runs a band-1 stage on the first row before the stage on all rows. The first row is view j, whose saved scene is the start.
- **Which scene a fit returns (the endpoint rule).** It is truth-free.
  - A fit that completed, or ran into its work limit, offers its last accepted state that passes activity 37's geometry check (`endpoint_bounds`).
  - That state is taken if it explains the fitted rows better than the start does: a lower mean squared relative misfit over the k rows.
  - Otherwise the start is kept. The record says which state was taken, how many later states the check refused, and why.
- **Every stop reason is recorded**, with the stages, the work used and the misfit on each of the eight views before and after, fitted or not.
- **The densest body** is the one with the highest fitted permittivity. Among bodies within 10⁻⁶ of that, the largest area wins. Its centre is the curve's mode-0 coefficient, as in activity 37's records.
- **The `rod_in_host` start. A diagnostic, chosen after seeing the target's class.**
  - The rod is view j's densest body, as saved.
  - The host is a disc on the rod's centre, of twice the rod's area radius, with start permittivity 1.5.
  - No published value enters. Two is a round number. 1.5 is a round value inside the 1.36 to 1.71 that seven saved single-view scenes gave their weak bodies; it is also near the published 1.45, which is why the arm is a diagnostic.
  - Both walls and both materials are fitted, in 1.0 to 3.2.

## Arms

Views are numbered 1 to 8, 45° apart.

| Order | Arm | Rows fitted together | Start | Fits |
|---|---|---|---|---|
| 0 | Base check: `replay` | View j alone | Where activity 37's last refit of view j started | 8 |
| 1 | `one` | View j alone | The saved scene of view j | 8, the control for one view under the same rules |
| 2 | `two` | Views j and j+2, 90° apart | The saved scene of view j | 8 |
| 3 | `four` | Views j, j+2, j+4, j+6 | The saved scene of view j | 8 |
| 4 | `eight` | All eight | The saved scene of view j | 8 |
| 5 | `densest` | All eight | View j's densest body alone | 8 |
| 6 | `rod_in_host` | All eight | View j's densest body inside a host disc | 8, a diagnostic |

56 fits. The three eight-row arms have one data set and eight starts each, so they show how much the start decides, not the views.

## Reading rules, fixed before any fit

- **Base check.** Each replay must end at the saved refit's scene, with its stop reason and its work units. If one differs, stop and report before any arm.
- **The joint arms are read against `one`**, not against the saved maps. Seven of the eight saved scenes are work-limited, so a fit from one keeps moving.
- **"Joining fixes the range"**: the densest body lies within 3 mm of the rod centre in at least six of the eight fits, **in the `eight` arm and in the `two` arm**. Each view alone: 13.3 to 23.7 mm.
  - Eight evenly spaced views can balance eight equal range errors. Two views 90° apart cannot: each one's range is the other's cross-range.
  - If `eight` passes and `two` fails, the reading is "the eight-view fit balances; a range fix is not shown".
- **"The joint fit beats joining on paper"**: the mean image error of the `eight` arm is below 0.566.
  - **A rod-only map cannot pass.** A sharp rod at the published centre, at the fitted size and permittivity, scores 0.591. Passing needs a smaller rod or foam-material bodies.
  - The sharp paper bar, 0.588 for one disc at the joined centre, is reported beside 0.566.
- **"It draws foam-material bodies"**: the mean image error of the `eight` arm is below 0.475.
  - **A host around the rod is out of reach from the saved starts.** No saved scene has a body inside another, and `fit_regions` keeps the start's topology. The bar can be passed by separate foam-material bodies beside the rod.
- **"No gain from joining"**: the range rule fails.
- **Per-row misfit.** For every joint fit, each fitted row's misfit is reported beside the `one` fit's misfit on its own row. A compromise raises every row's.
- `four` is reported by the same numbers and enters no rule.
- **`densest`** is reported by the same numbers. The 3 mm line in six of eight is read as "joining fixes the range of a lone body". One of its eight fits was seen as a throwaway.
- **`rod_in_host`** is a diagnostic and enters no rule. It is reported by the same numbers, and by whether the rod is still inside the host at the end.
- **No lead over any comparator is read here.** These rows were scored on 2 December and are development rows. The comparators' joined maps are quoted beside ours as they stand in check 5: the April network 0.300, GauGal 0.692, MR-CSI 0.706, BIM 0.863. **Those are pixel averages of single-view maps.** MR-CSI, BIM and GauGal can take all views at once and were not run so.

## Run budget

- **Up to 64 fits including the replays**; 56 are planned. Ask the coordinator beyond 64. No comparator is run.
- The three throwaways the first plan allowed are used: see below.
- An eight-row fit took 8 to 21 s, so the run is minutes. Four fits at a time on the CPU, each on one thread.

## Commands and outputs

- Driver and its 12 tests: [`experiments/join_measured_views/run.py`](../../../../experiments/join_measured_views/run.py), `test_run.py`. Pushed before any fit.
- Run: `--replays`, then `--all`, from a launcher that records its PID and log and is not relaunched while it runs.
- Raw fits: `results/multiple_interfaces/<run date>_join_measured_views/`. One `record.json` per fit, failed ones included; the solver's receipts and the maps in one archive per arm, because `.npz` files under `results/` are not tracked.
- Report: `results.md` in this folder, from `experiments/join_measured_views/report.py`. One figure for a slide: the truth, the eight single-view maps, the joined fits and the averaged maps.

## Found on the throwaways, before the run

All three are in [`2026-12-20_join_measured_views_throwaway/`](../../../../results/multiple_interfaces/2026-12-20_join_measured_views_throwaway/) (`4cf7ebc71`).

| Throwaway | What it showed |
|---|---|
| A replay of activity 37's last refit of view 1 | **Exact**: the same scene and losses, 160 units, 11 s. So the driver's call is the frozen one |
| Eight rows from view 1's saved scene | **The fit jams.** The dense body and a foam-like body move towards each other until the scene model refuses every step. Its last state sat on the clearance limit, the geometry check refused it and the start was kept: image error 1.055. 21 s |
| Eight rows from view 1's densest body alone | **The rod lands 0.4 mm from the published centre**, from 15.0 mm. Its radius grows to 19.1 mm against 15.5, the image error is 0.735, and every view stays about 50% unexplained. 8 s |

- **The walk-back in the endpoint rule was written after the second throwaway.** That throwaway used "the last state or the start". The rule above offers the last state that passes the check, so a fit that jams keeps the ground it gained.
- **The `densest` and `rod_in_host` arms were proposed after these throwaways** and added by the coordinator. They are not blind to them.

## Limits known beforehand

- **One measured target, eight rows, already scored.** Nothing here can be an advantage.
- **The rod sits 5 mm from the centre the transmitters circle.** A second target off that centre would be a harder test; FoamDielExt has one, and its rows are development rows too.
- **The two sets of rows of activity 37 do not share a transmitter radius.** If the range error comes from that, a joint fit will show it as a residual that no scene removes.
- **One complex factor calibrates all eight rows.** If the transmitters differ in strength or phase, the rows disagree in a joint fit; the per-row misfits would show it.
- **Activity 37's unpacked maps, receipts and row files are local files.** Git holds them as archives under its `measured/` folder; the row files are re-exported from the Fresnel tables.

## Changes after the review

`reviewer-claude` reviewed the plan at `7c87133d8` ([review](review_reviewer_claude.md), `22323416a`, verdict: fix). It recounted check 5 exactly. The coordinator accepted all six must-fix findings.

| Finding | Resolution |
|---|---|
| **1.** The frozen work limit is per fit, so an eight-row fit would be cut after a step or two | The limit is 160 units for each row fitted, with 16 moves per stage. Every stop reason is recorded. The driver has its own endpoint rule, under "Rules of the driver" |
| **2.** The base check tested whether the saved fits had converged, and they had not | The base check is a replay of each saved last refit: the same scene, stop reason and work units. `one` stays as the control for one view, and the joint arms are read against it. Activity 37's geometry check runs on every fit |
| **3.** Discs from the fit record would change the starts; the warm-up row was not fixed | The start is the exact saved scene from `receipts/inference.json`. View j is the first row in every arm, and the plan says that every joint fit first refits view j alone at band 1 |
| **4.** 0.566 cannot be reached by fixing the range, and 0.475 can be passed without a host | The second rule says a rod-only map cannot pass, and 0.588 is reported beside 0.566. The third is renamed "draws foam-material bodies", and the plan says a host is out of reach from the saved starts |
| **5.** The `eight` arm cannot tell a range fix from a cancellation | The range rule must pass in the `two` arm as well. Each fitted row's misfit is reported beside its `one` misfit |
| **6.** The densest-body rule had no tie-break | Highest permittivity; within 10⁻⁶ of it, the largest area; the centre is the mode-0 coefficient. View 1's two bodies at 3.2 are in the tests |
| Notes 1, 2, 5 | Stand; no change |
| Note 3, the base-check threshold | Not needed: the replay must be exact |
| Note 4, the comparators' joined maps are pixel averages | Said in the reading rules; it will stand in the results and on the figure |
| Note 6, one calibration factor | Under "Limits known beforehand" |
| Note 7, time | Timed: 8 to 21 s for an eight-row fit |
| Note 8, the six-of-eight count is over eight starts | Under "Arms" |

**The coordinator's additions, 20 December 2026:** the `densest` arm, the `rod_in_host` arm as a labelled diagnostic, the budget of 64 fits including replays, and the order of the arms.
