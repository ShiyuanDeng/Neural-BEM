# Diagnose the cylinder misses of the boundary fit

Written 2 December 2026 by `investigator-claude`, before any diagnosis is run.
It follows [activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md): on cylinders our boundary fit alone equals the best network on the mean and beats it on the median, and a few large misses set its mean.

**Open cases only. No fit, no network run, no forward solve.** No sealed case is read. Nothing under `solvers/` is changed.

## Aim, set by the coordinator

The coordinator approved this step on 2 December 2026, under the user's words "yes keep iterating overnight, you have all my permission and 'go's":

> Aim: the boundary fit alone, with no training data, beating the released networks on cylinder image error blind; the selector improves with it.
> 1. Diagnose the large misses of the boundary fit on open cases only [...]. Say per miss what went wrong: start, count of cylinders, contrast bounds, local minimum, stopping.
> 2. Fix generally. No per-case or dataset tuning. [...]
> 3. Blind test, preregistered, judged on image error, with area error at the truth level as secondary.

This activity is step 1. The fix and the blind test are the next activities, each with its own plan.

## Questions

1. On the open cases, which rows does the boundary fit miss, and how much of its mean error do they carry?
2. For each miss, what went wrong: the start, the count of cylinders, the contrast bounds, a local minimum, or the stopping rule?
3. Which single cause, if removed by a general change, would move the mean most?

## The method being diagnosed

`reconstruct_single_view`, arm `bounded_raw`, in [`solvers/bem_inverse/single_view.py`](../../../../solvers/bem_inverse/single_view.py), exactly as run in activities 08 to 12:

- It starts from the empty box and adds up to three bodies, one at a time. Each is born as a disc of radius 0.15 m at the best site of a score map, then fitted on 24 of the 32 receivers.
- **The stopping rule:** a body is kept only if the error on both groups of the 8 held-out receivers drops by more than 0.02 and by more than a tenth. The first refusal ends the run, and the last kept scene is returned. If the first body is refused, the map is the background.
- Materials are bounded to 1.0 to 1.5. Each fit has a work cap.

## Cases and saved evidence

| Set | Rows | Saved fit records and maps |
|---|---|---|
| 16 development scenes | 32: clean and 5% noise | `results/multiple_interfaces/2026-12-01_bound_material_and_inclusion_updates/development_v3/` and `development_noise05_v3/` |
| 24 development cases of activity 09 | 48 | `results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/constituents/bem/` |
| 24 final cases of activity 12, now open | 48 | `results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/cases/` |

**128 rows of 64 scenes.** The April network's saved maps on the same rows give the comparison. The truth is read for these 64 scenes only. **The 23-case reserve and every unopened case stay sealed.**

All three sets were looked at in earlier activities, and I saw the per-case errors of the final 24 in activity 33. So this is a diagnosis, not a test. Nothing here is evidence of an advantage.

## Definitions, fixed here

- **A miss:** the boundary fit's image error is above the April network's on that row.
- **A large miss:** above it by more than 0.10.
- **Image error and area error:** as in activity 33, with the area error at the truth level.

**The cause of a miss**, assigned by these rules, in this order:

| Cause | Rule |
|---|---|
| **Stopping, nothing returned** | The first body was refused or ineligible, so the map is the background |
| **Stopping, too few bodies** | The fit returned fewer bodies than the truth has cylinders, and its last attempt was refused or ineligible |
| **Count** | The truth has more than three cylinders; or the fit returned more bodies than cylinders; or it used all three bodies and still has fewer than the truth |
| **Contrast bounds** | A returned body's material is at 1.0 or 1.5 to within 0.005, or a true cylinder lies outside 1.0 to 1.5 |
| **Start** | A returned body's centre lies outside every true cylinder |
| **Local minimum or shape** | None of the above: the count and the places are right and no bound is active |

A true cylinder is a connected region of one material value above the background. One row can carry more than one cause; the first that applies is its main cause, and the others are listed.

## What is computed

1. **A table of all 128 rows:** status, bodies kept, cylinders in the truth, the held-out errors at each attempt, image and area error of the fit and of the April map, miss or not, cause.
2. **The share of the mean:** the mean image error of the fit over each set, and what it would be with each cause's rows set to the April network's error. This sizes each cause; it is not a result.
3. **For every refused body, the map it would have given.** The refused scene is in the saved record. It is drawn on the grid with the solver's own `rasterize_scene` and scored. This shows whether the stopping rule threw away a better map than the one returned.
4. **A figure for each large miss:** truth, returned map, refused map if any, April map.

## Checks

1. The image error of each saved fit map reproduces the saved score of its set. Limit 1e-9.
2. Every row uses the same fit settings: one `settings_sha256` across the three sets, or the differences are listed.
3. A kept scene drawn with `rasterize_scene` reproduces its saved map. Limit 1e-9. This validates the drawing of refused scenes.
4. Each input and map matches its recorded hash where the set records one.

## Success

The diagnosis is done when every large miss has a cause from the table, the causes are sized, and one general change is named for the next activity, or the evidence says no single change exists.

## Budget

No fit, network run or forward solve. A few minutes on one CPU thread. Fits used so far stay at 704.

## Commands and outputs

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PYTHONPATH=solvers:. OMP_NUM_THREADS=1 /home/drdeng/miniconda3/envs/EMNerf/bin/python \
  -m experiments.diagnose_cylinder_misses.diagnose
```

| What | Where |
|---|---|
| Code | `experiments/diagnose_cylinder_misses/diagnose.py` |
| Per-row table, cause sizes, check record | `results/multiple_interfaces/2026-12-02_diagnose_the_cylinder_misses/` |
| Report and figures | `results.md` and `figures/` in this folder |

## Who chose what

| Choice | Who |
|---|---|
| The aim; open cases only; the three sets; the causes to name; a general fix and a preregistered blind test afterwards | The coordinator, 2 December 2026, under the user's overnight permission |
| The definitions of a miss and of each cause; reusing saved fits with no new run; scoring the refused bodies; the checks | Me, fixed here |
