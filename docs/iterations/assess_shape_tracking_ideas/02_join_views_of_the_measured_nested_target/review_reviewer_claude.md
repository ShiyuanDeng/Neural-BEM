# Review of plan 02: join views of the measured nested target

- **Reviewer:** `reviewer-claude`, 20 December 2026, for the coordinator.
- **Reviewed:** [plan.md](plan.md) at `7c87133d8`, and check 5 of [assessment.md](../01_assess_what_to_borrow_from_fourier_shape_tracking/assessment.md) ([checks.py](../01_assess_what_to_borrow_from_fourier_shape_tracking/checks.py), [output](../01_assess_what_to_borrow_from_fourier_shape_tracking/checks_output.txt)).
- **How:** no fit and no forward solve. I recounted check 5 with my own script. It uses its own raster, score, geometry and transmitter directions, not `checks.py` or `truth.score`. It also tests what the bars mean for a sharp map, and reads the saved refits for the base check and the work limit: [review_checks_reviewer_claude.py](review_checks_reviewer_claude.py), [output](review_checks_reviewer_claude_output.txt).

## Verdict: fix

**Check 5 stands: every number recounts exactly.** `fit_regions` can fit several rows of one frequency, and nothing under `solvers/` needs to change.

Six things must change before any fit, because as written they would decide the readings:

- the work limit;
- the base check;
- the start;
- what the two bars can measure;
- which arm tests the range;
- the densest-body rule.

## Must fix

### 1. The frozen work limit is per fit, not per row: the `eight` arm would be cut after a step or two

The frozen fit gives each refit `max_work=160` and `max_iterations=16` ([single_view.py:168](../../../../solvers/bem_inverse/single_view.py#L168)).

- **The saved refits already hit that limit on one row.** 7 of the 8 stopped at 160 of 160 with the loss still falling. View 2's full stage lowered its loss by 17% in 12 moves before the limit stopped it.
- **A joint move costs about k times a one-row move.** Each move solves once per row for every trial, and linearizes once per row. A one-row move cost 4.9 to 12.8 units.
- **`fit_regions` warms up on one row first** ([region_fit.py:117-121](../../../../solvers/bem_inverse/region_fit.py#L117)). Whenever there is more than one row, it first runs band 1 on one row only. In the saved refits that warm-up took 25 to 102 units.
- **What is left for the full stage, estimated:** 2.8 to 12.5 moves for two rows, 1.4 to 6.2 for four and **0.7 to 3.1 for eight**.

So rule 1 would fail, or the `eight` arm would barely leave view j's start, because of the limit and not because of the data.

**Fix.**

- Give each fit 160 × k units and keep 16 moves per stage, so a joint fit gets the same work per row as a one-row fit.
- Record every stop reason.
- Say how a fit that hits the limit is read. Activity 37's rule ("offer the last accepted scene if its loss fell") cannot be reused as it is: [`_improved_accepted_endpoint`](../../../../solvers/bem_inverse/single_view.py#L157) compares a row's frequencies with one frequency, so with k rows it never offers the endpoint. The driver needs its own version, written down before any fit.

### 2. The base check tests whether the saved fits had converged, and they had not

The rule: a `one` fit from the saved scene must repeat its saved map within 0.01.

- **Seven saved refits stopped at the work limit** (finding 1). A restart gets a fresh budget and continues the fit.
- **View 6's refit endpoint was refused** for pair clearance: two bodies kept 5 × 10⁻⁹ m of slack against the 0.6 mm required. So view 6's saved scene is the scene before the refit, and a restart re-runs that refit.

The maps are therefore expected to move, whatever the driver does. The plan then stops before any joint arm.

**Fix.**

- **Make the base check a replay.** Start from the scene each saved `all_rows` refit started from (`receipts/all_rows/configuration.json`, `initial`), with the same call. Require the same final scene, stop reason and work units. That checks the driver's call of `fit_regions` exactly.
- **Keep `one` as an arm.** Run it from the saved scene under the same budget rule as the joint arms. It is the control for k = 1.
- **Read the joint arms against `one`**, not against the saved maps.
- **Apply activity 37's endpoint check to every fit** ([`endpoint_bounds`](../../../../solvers/bem_inverse/inclusion_geometry.py#L83), as in [single_view.py:173-176](../../../../solvers/bem_inverse/single_view.py#L173)), and say what a refused endpoint is recorded as.

### 3. Start from the exact saved scene, and fix which row the warm-up fits

**"As discs from its fit record"** ([plan.md:38](plan.md)) would change the starts.

- `record.json` holds only an area radius, the mode-0 centre and the material of each body. Discs would drop the fitted band-2 shapes, and the base check could not pass.
- The exact scene is saved in `receipts/inference.json` (`scene`, read with `RegionScene.from_record`). All eight saved maps equal its raster exactly.

**The warm-up row.** The warm-up fits `min(observations, key=frequency)`, which is the first row of the tuple when all rows share a frequency.

- If the driver orders the rows 1 to 8, every `eight` fit first refits its start to view 1.
- It must put view j first in every arm.
- The plan must say that every joint fit first refits view j alone at band 1.

### 4. Say what each bar can measure: 0.566 cannot be reached by fixing the range, and 0.475 can be passed without a host

**0.566 (rule 2).** The averaged map gains from the blur of eight displaced rods over the foam. The paper join already has the centre, 0.9 mm off.

- A sharp rod exactly at the published centre, at the fitted size (16.9 mm) and permittivity (3.15), scores **0.591**.
- Each saved scene with only its densest body moved onto the rod scores 0.622 to 0.738, mean **0.663**; that body alone scores 0.598 to 0.623.
- **None of the eight is below 0.566.** A joint fit passes rule 2 only if it also shrinks the rod towards 15.5 mm or draws foam.

**0.475 (rule 3).** `fit_regions` keeps the start's topology.

- No saved scene has a body inside another, and view 4's has one body only. So no fit here can draw a host around the rod.
- The bar can still be passed by separate foam-material bodies beside the rod. The published rod with one foam disc beside it scores 0.440; with three, 0.386.

**Fix.**

- Rule 2: say that a rod-only map at the fitted size cannot pass. Report the sharp paper bar 0.588 (one disc at the joined centre) beside 0.566.
- Rule 3: call it "draws foam-material bodies", not "draws the host". Name in the plan that a host is out of reach with these starts.

### 5. The `eight` arm cannot tell a real range fix from a cancellation; the `two` arm can, and it enters no rule

The plan's own reason for the test is that "an average cancels eight equal range errors by symmetry" ([plan.md:12](plan.md)). A joint fit of eight evenly spaced views balances in the same way.

- **If each row's range error is in the data** (the foam delay, or a calibration offset), the eight-row fit settles where the pulls cancel. That is near the rod, so rule 1 passes either way.
- **Two views 90° apart break that symmetry.** Each view's range is the other's cross-range.
  - On paper, the cross-range point of such a pair is 0.3 to 1.3 mm from the rod, but the mean of the pair is 10.6 to 15.0 mm off.
  - A two-row fit near 1 mm shows the fit takes range from the other view. One 10 to 15 mm off shows it splits the difference.

**Fix.**

- Apply rule 1 to the `two` arm as well, the 3 mm line in at least six of eight, and read "joining fixes the range" only if both arms pass.
- Report each row's residual in every joint fit against its `one` residual. A compromise raises the residual of every row, and that is the "residual that no scene removes" of [plan.md:81](plan.md).

### 6. Fix the densest-body rule before the fits

- **Ties.** View 1's start has two bodies at the upper limit 3.2: one of 17.2 mm, and one of 5.0 mm at (−64, −38) mm. Check 5's `max()` took the first by order. A joint fit can push more bodies to 3.2.
  - **Fix:** take the highest permittivity, break ties within 10⁻⁶ by the larger area, and write the rule down.
- **Centre.** Name which centre is used. In all eight saved scenes the mode-0 coefficient and the area centroid agree to 0.1 mm, so either works.

## Notes

1. **Check 5 recounts exactly.** All of these match:
   - every per-view offset, and 13.3 to 23.7 mm per view;
   - 0.9 mm for the mean and 0.7 mm cross-range only, with 0.3 to 1.3 mm for two views 90° apart and 0.6 to 0.8 mm for four;
   - all five before/after pairs (1.069 to 0.566, MR-CSI 0.856 to 0.706, BIM 0.953 to 0.863, GauGal 0.850 to 0.692, network 0.379 to 0.300), and 0.588 and 0.475.

   The saved maps equal the raster of the saved scenes and their recorded hashes, and the per-view image errors equal activity 37's `per_row.csv`.
2. **`fit_regions` and several rows of one frequency.** It forms one data block per row, each scaled by its own norm and weighted 1/k ([data_blocks.py:14-20](../../../../solvers/bem_inverse/data_blocks.py#L14), [region_fit.py:78-84](../../../../solvers/bem_inverse/region_fit.py#L78)). Every view counts equally. `validate_scene` pools all sources and receivers. Only findings 1 and 3 are traps.
3. **The base-check threshold.** Define "moves by more than 0.01" as the absolute change in image error against the published circles. Also give a limit on the densest body's centre, since image error changes little when a wrong map moves.
4. **The comparators' joined maps** (0.692, 0.706, 0.863, 0.300) are pixel averages. MR-CSI, BIM and GauGal can take all views at once and were not run so. Put that sentence beside them in the results and in the figure, since the figure will be shown on Monday.
5. **The 3 mm line is sound.** It is 1.3 pixels at 2.38 mm, about three times the paper's cross-range spread. A perfect map moved 2.4 mm already scores 0.33 (activity 37, N2).
6. **Calibration.** There is one complex factor per target, taken at the receiver opposite transmitter 1 ([fresnel_rows.py:129](../../../../experiments/test_measured_fresnel_targets/fresnel_rows.py#L129)). If the transmitters differ in strength or phase, the rows disagree in a joint fit. The per-row residuals of finding 5 would show it.
7. **Time.** The view 6 receipts give about 0.07 s per unit. At 160 × 8 units, an `eight` fit is about 90 s, and the 32 fits about an hour. Time one `eight` fit first, as planned.
8. **The `eight` arm's six-of-eight count** is over eight starts and one data set. It measures how much the start decides, not the views. The plan says so; the results should too.
