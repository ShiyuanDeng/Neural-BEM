# Plan: join views of the measured nested target

**Proposed on 20 December 2026 by `investigator-claude`. Approved by the user on 20 December 2026 (see "Who chose what"); an independent review by `reviewer-claude` runs while the driver is written, and no fit runs before its fixes are in.**
It follows the [assessment](../01_assess_what_to_borrow_from_fourier_shape_tracking/assessment.md) of the user's Fourier shape tracking doc, which names this as the one test worth opening.
**It needs the user's word.** It uses measured Fresnel rows, not TG-002, and it leaves the single-view rule of `recover_multiple_interfaces`. The coordinator asks the user.

## Why

- **From one view, no training-free method places the rod of FoamDielInt.** [Activity 37](../../recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/results.md): our fit scores 1.069 in image error, worse than an empty map. It finds a body of the rod's size and material, within 1 mm across the line of sight and 13 to 24 mm too far along it.
- **The eight views are eight frames of a target that turns by 45°.** That is the simplest case of the doc's experiment: rigid motion by a known angle.
- **Joined on paper, the saved maps gain a lot** ([check 5](../01_assess_what_to_borrow_from_fourier_shape_tracking/checks_output.txt)): the centre comes within 0.9 mm, and the image error falls to 0.566 with the eight maps averaged.
- **That is not a fit.** An average cancels eight equal range errors by symmetry. This test asks whether a joint fit of the rows fixes the range for real, and whether it then draws the foam.

**What a pass would lead to.** One proposal for the user: a blind comparison of "a few views" against MR-CSI and BIM run on the same rows together, on targets and frequencies not yet read. **What a fail would lead to.** The idea closes for this line, and check 5 stays a reading after the scores.

## Questions

1. **Does a joint fit fix the range?** Fitted to two, four and eight rows at once, how far is the densest body from the published rod centre?
2. **Does it beat joining on paper?** Is its image error below 0.566, its own eight maps averaged?
3. **Does it draw the host?** Is its image error below 0.475, the score of the published rod with no foam?

## Who chose what

| Choice | Who |
|---|---|
| Judge by image error and area error | The user, 2 December 2026: "its always image error/area error" |
| "If an idea turns out to be interestingf we can even change the problem for it" | The user, 19 December 2026 |
| Reading and small checks only in activity 01; any test in its own plan; a test off TG-002 needs the user's word | The coordinator, [plan 01](../01_assess_what_to_borrow_from_fourier_shape_tracking/plan.md) |
| This target, these arms, the reading rules and the budget below | `investigator-claude`, proposed |
| Go for this test, and keep the agents working: "keep it working. my presentation is on monday, i expect some visual results even preliminary. so keep them busy for like 3-4 hours. max is 8 hours but you dont kill it after that time, just a rough budget for you to keep track of" | The user, 20 December 2026, about 04:00 UTC |

## Settings

| Item | Value |
|---|---|
| Rows | The eight saved rows of FoamDielInt from activity 37: TM, 5 GHz, 241 receivers, one transmitter each. No new export |
| Truth | The published circles, as in activity 37: foam of radius 40 mm and permittivity 1.45, rod of radius 15.5 mm and permittivity 3 at (−5, 0) mm |
| Start of a joint fit | A saved single-view scene of activity 37, as discs from its fit record. Not rerun |
| Joint fit | `fit_regions` on k rows at once, materials 1.0 to 3.2, box ±75 mm, the other settings as frozen in activity 37 |
| Scoring | Activity 37's scorer, unchanged: image error, registered image error, rod area error, whole-target area error; and the densest body's distance from the rod centre |
| Code under `solvers/` | Unchanged. **If `fit_regions` cannot take several rows of one frequency, stop and report** |

## Arms

Views are numbered 1 to 8, 45° apart.

| Arm | Rows fitted together | Start | Fits |
|---|---|---|---|
| `one` | View j alone | The saved scene of view j | 8, a base check: each must repeat its saved map |
| `two` | Views j and j+2, 90° apart | The saved scene of view j | 8 |
| `four` | Views j, j+2, j+4, j+6 | The saved scene of view j | 8 |
| `eight` | All eight | The saved scene of view j | 8 |

32 fits. The `eight` arm has one data set and eight starts, so it also shows how much the start decides.

## Reading rules, fixed before any fit

- **Base check.** If an `one` fit moves its saved map by more than 0.01 in image error, stop and report before the other arms.
- **"Joining fixes the range"**: in the `eight` arm the densest body lies within 3 mm of the rod centre in at least six of the eight fits. Each view alone: 13.3 to 23.7 mm.
- **"The joint fit beats joining on paper"**: the mean image error of the `eight` arm is below 0.566.
- **"It draws the host"**: the mean image error of the `eight` arm is below 0.475.
- **"No gain from joining"**: the first rule fails.
- The `two` and `four` arms are reported by the same numbers and enter no rule.
- **No lead over any comparator is read here.** These rows were scored on 2 December and are development rows. The comparators' joined maps are quoted beside ours as they stand in check 5: the April network 0.300, GauGal 0.692, MR-CSI 0.706, BIM 0.863.

## Run budget

- 32 fits and up to three throwaways, on the CPU. A single-view fit took 1 to 33 s in activity 37; the time of a joint fit is not known, so one `eight` fit is timed before the total is quoted.
- Ask the coordinator before 40 fits. No comparator is run.

## Commands and outputs

- Driver, to be written and pushed with its tests before any fit: `experiments/join_measured_views/run.py`.
- Raw fits: `results/multiple_interfaces/<run date>_join_measured_views/`, one record per fit, failed ones included.
- Report: `results.md` in this folder, with one figure of the eight `eight` maps beside the truth.

## Limits known beforehand

- **One measured target, eight rows, already scored.** Nothing here can be an advantage.
- **The rod sits 5 mm from the centre the transmitters circle.** A second target off that centre would be a harder test; FoamDielExt has one, and its rows are development rows too.
- **The two sets of rows of activity 37 do not share a transmitter radius.** If the range error comes from that, a joint fit will show it as a residual that no scene removes.
