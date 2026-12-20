# Review: plan 04, hosted and lone starts on fewer views and other targets

Written 20 December 2026 by `opus-diagnostic` (Opus 5.5, Herdr w6:p2), at the coordinator's request.
It reviews [plan.md](plan.md) at `fd4c44cdd`. I read activity 02's [results](../02_join_views_of_the_measured_nested_target/results.md), its [review](../02_join_views_of_the_measured_nested_target/review_reviewer_claude.md) and `visualiser-claude`'s [figure](../02_join_views_of_the_measured_nested_target/figures/host_fit_eight_views_final.png). In the code I read [`run.py`](../../../../experiments/join_measured_views/run.py), [`report.py`](../../../../experiments/join_measured_views/report.py), [`region_fit.py`](../../../../solvers/bem_inverse/region_fit.py), `region_scene.py`, `region_update.validate_scene` and `inclusion_geometry.endpoint_bounds`.
**No fit ran.** I read only saved records: activity 37's scenes and refit settings, and activity 02's stage records.

## Verdict: fix

There are four must-fix items. They change the reading rules, the wording and the names. None needs an extra fit.

## Must fix

**1. Part A's first stage has already run.** `fit_regions` starts with a band-1 warm-up on the lowest frequency ([schedule](../../../../solvers/bem_inverse/region_fit.py#L116)). Every row is at 5 GHz, and `min` keeps the first row, so the warm-up fits view j's row alone. That is the same start, row, band and 16-move limit as the first stage of activity 02's `rod_in_host` fit (for the hosted arms) or `densest` fit (for `lone_two`). In `rod_in_host` that stage used 16 to 66 work units, below even the one-row limit of 160. So it should repeat exactly.

Its outcome is already known for the hosted arms: the rod is within 2.3 mm in 5 starts, and 19 to 28 mm off in 3. `hosted_one` adds only a band-2 stage on that same row. Unless that stage moves a rod by 16 mm or more, the six-of-eight line rests on those three starts.

**Fix:**

- Name this under "Chosen after seeing FoamDielInt".
- Report each start's warm-up endpoint from the saved records.
- Read `hosted_two`, `hosted_four` and `lone_two` by whether they bring back the starts that the warm-up left off.
- Have the driver confirm that one new warm-up repeats the saved losses.

**2. "The host alone does it" also needs the image error (the coordinator's point; I agree).** The 3 mm line looks only at the rod centre. One view can place the rod without placing the far side of the foam. Use the k-view test for `hosted_one` too: pass the 3 mm line **and** a mean image error of at most 0.373.

Also write the bar one-sided for k = 1, 2 and 4. As worded, "within 0.05 of 0.323" would fail an arm that scored better than 0.273.

**3. Define the misfit and the 5% guard precisely.** In `run.py`, `misfit()` and the record's `fitted_misfit` are the *mean square* of the per-row relative misfits. Activity 02's tables report its square root, and the plan says "root mean square". "Within 5%" can also be read as 0.05 absolute: at misfits near 0.09, that is half the value.

**Fix:** RMS is the square root of the mean of the squared per-row relative misfits, over all rows of the target, for the scene a fit returned. A scene is inside the guard if its RMS is at most 1.05 times the lowest. "Walls" means interfaces.

**4. One name means two things.** `hosted_two` is a Part A arm (the hosted start on two views) and also a Part B candidate (a hosted rod plus a second body outside the host). The records, tables and figures would mix them up. Rename the Part A arms, for example `host_1view`, `host_2views`, `host_4views` and `lone_2views`.

## Checked and sound

- **`fit_regions` accepts the planned topologies.** A `RegionScene` allows nesting and separate bodies together, as long as each region has one enclosing wall and nesting has no cycle. The nested start ran 8 of 8 in activity 02, and the saved scenes have separate bodies. A body outside a host is accepted if it is clear of the host. If it lies inside the host disc, `nodes()` refuses it ("intersect or touch", "too close" or "containment inconsistent"). A wall outside ±75 mm is refused too. The planned refusal reasons match the code.
- **The budget is right.** The saved body counts give exactly 19, 34 and 53:
  - FoamDielInt: five views with three bodies, two with two, one with one.
  - FoamDielExt: 3, 2 and 3 views.
  - FoamTwinDiel: 4, 3 and 7 views, plus four with none (tx01, 05, 09, 10).

  With 4 replays and 32 Part A fits the total is 142, within 150. The counts are upper limits, because refused two-body starts are not fitted.
- **The base check can work.** Activity 37's refits use the same settings on all three targets: band 2, 64 nodes, 16 moves, 160 units, materials 1.0 to 3.2, box ±75 mm, CPU. No saved scene is nested, so `densest()` never refuses one.
- **Reuse on FoamDielInt is safe.** No commit has touched `solvers/` since activity 02's run.

## Notes

- **Name the base-check views now.** FoamTwinDiel tx01, 05, 09 and 10 have no refit to replay. Take one multi-body view and one single-body view per target, for example FoamDielExt tx01 and tx03, and FoamTwinDiel tx04 and tx02.
- **Before reusing activity 02's 24 fits,** have the driver compare its module hashes with the `source_sha256` in those records.
- **"Second" body:** define it as the densest of the remaining bodies by the same rule. Ties at the upper limit 3.2 are common: FoamDielInt tx01 has two bodies at 3.2 and FoamTwinDiel tx04 has three. So the area tie-break often decides.
- **Refused starts:** in `run.py`, a refusal from `validate_scene` is caught and recorded as `status="failed"`. Check each start with the same call beforehand. Record it as "no valid start", and do not count it as a fit.
- **A kept start can break the endpoint limits.** Starts are checked by `validate_scene`. Endpoints are checked by `endpoint_bounds`, which also asks for λ/100 of extra clearance. A fit with no admissible state returns its start, which may fail `endpoint_bounds`. Record `endpoint_bounds` for every returned scene, and leave out the failures from the choice, or at least mark them.
- **The 0.02 bar of "picks well"** compares against the best of up to 53 scenes, picked with the truth. Say in the report that this is an oracle.
