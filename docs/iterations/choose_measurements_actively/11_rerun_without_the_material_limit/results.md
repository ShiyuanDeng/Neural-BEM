# Removing the material limit frees the nearby shapes but barely changes the results

Run on 29 December 2026 from 17:39 to 17:41 UTC, in 113 seconds on one CPU thread. [Plan](plan.md).

## Answer

The user was right that one nearby shape kept being rejected. The limit held the fitted contrast at 4 or below,
and 4 is also the true value. When a fit sat on the limit, the code shortened the step on **both** sides until neither
crossed it. Both nearby shapes ended on the fit and added nothing to the score.

Without the limit, this no longer happens. Placement and accuracy hardly move.

| Original rule | With limit (28 Dec) | Without limit |
|---|---:|---:|
| Choices with both nearby shapes back on the fit | 35 of 72 | 0 of 72 |
| Highest fitted contrast | 4.00 | 4.35 |
| Mean area error, grid | 14.71% | 14.82% |
| Mean area error, free | 17.59% | 17.72% |
| Without the C shape, grid / free | 13.68% / 13.65% | 13.80% / 13.80% |
| Fits that pass the data check, grid / free | 12 / 12 of 36 | 12 / 12 of 36 |

- 32 of 36 grid pairs are the same as before, including all twelve fourth pairs.
- At pair four, free scores higher in all twelve matched starts and has the lower error in seven.
- The C shape loss is unchanged. The free fit still gets stuck at pair four in both draws.
- The step to the nearby shapes was still shortened in 8 of 72 choices, to keep the outline valid. In two of them
  (circle, second draw, pair four) it was divided by 64, so the nearby shapes stay close to the fit.
- The checked policies behave as before: they use the fixed pair for all 24 fits that fail the data check.

## What this does not show

The change affects the fits and the scores together, so this run cannot separate the two. Six simulated shapes with two
noise draws cannot say which placement is better in general. The later rule of
[activity 09](../09_replay_grid_choices_after_a_failed_fit/results.md) was not rerun without the limit.

## Evidence

- [Run folder](../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/): `steps.jsonl`, `summary.json`, `checks.json`, `run.json` with file hashes.
- `source.patch` there is the exact code change, on top of commit `7edd73431`. It belongs to another session and was not committed when this ran.
- All 48 tests of the changed code passed before the run: checked fit, checked rule, fits, provisional grid, continuous and rules.
- A first launch stopped before any fit, because the frozen copy of the code lacked the TG-002 input files.
- The run is filmed in [activity 10](../10_visualise_grid_and_free_placement/results.md).
