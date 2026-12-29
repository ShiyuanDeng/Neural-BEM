# Rerun grid and free placement without the material limit

29 December 2026. Written by Claude before the run.

The user saw one of the two nearby shapes being rejected in half the filmed choices, and said:
"i thought i got rid of the rule which eliminatees candidates if its material value goes beyond 4".
The edit exists in the checkout, uncommitted since 16:19 today. The filmed run is from 28 December and still had the limit.

## Questions

1. Without the limit, do the two nearby shapes stay apart from the fit?
2. Does this change where pairs go, or the comparison of grid with free?

## Settings

Everything is as in [activity 08](../08_check_states_before_choosing_pairs/plan.md): six TG-002 shapes, contrast 4,
the same two noise draws, three fixed starting pairs, pairs 4 to 6 chosen, five policies, one centred start.
The runner `compare_checked.py` is unchanged. The one difference is the edit that removes the upper limit on the
fitted material, in `scene`, `rules`, `model`, `fitter`, `checked_fit` and `continuous_data`. The lower limit stays.

That edit belongs to another session, so I do not commit those files. The run uses a frozen copy of them.
The exact change is saved as `source.patch` beside the results, on top of commit `7edd73431`.

## Measures

- How many choices have nearby shapes collapsed onto the fit. Before: 35 of 72 (the original rule, grid and free).
- Mean area error over four, five and six pairs, grid against free, by shape. Before: 14.71% and 17.59%.
- The fitted contrast, now free to pass 4, and how many fits pass the data check.

This is the same small test as before. It cannot show which placement is better in general.

## Budget and command

One serial CPU process, the runner's own limit of 30 minutes. The earlier run took 113 seconds. No other start or draw.

```bash
python -m experiments.choose_next_pair.compare_checked --out results/active_sensing/2026-12-29_ring_pairs_no_material_limit
```

Then film the run for [activity 10](../10_visualise_grid_and_free_placement/results.md).
