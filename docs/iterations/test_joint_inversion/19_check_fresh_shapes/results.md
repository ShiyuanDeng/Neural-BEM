# A crossed start reduced mean loss on 32 fresh shapes

1 January 2027 · [Plan](plan.md) · [All methods, intervals and 384 fits](tables.md) ·
[Inputs](../../../../results/joint_inversion/2027-01-01_fresh_validation/contours/manifest.csv) ·
[Run state and recorded errors](../../../../results/joint_inversion/2027-01-01_fresh_validation/state.json)

**The method starting with three crossed pairs had the lowest mean
loss.** Each receiver initially heard a transmitter 120° away.
Against five evenly spaced same-site pairs, mean loss fell by 30.81
percentage points, a 54.0% reduction. The paired 95% interval was
16.30 to 45.56 points. The gain was largest on fine lobes.

![Representative outlines and mean losses across four families](figures/validation.png)

| Initial layout or rule | Mean loss | Median loss | Failures / 64 | No valid answer |
|---|---:|---:|---:|---:|
| Crossed start, adaptive positions | 26.28% | 8.94% | 20 | 10 |
| Uniform fixed | 57.09% | 97.13% | 37 | 18 |
| Quadrants plus 45° | 56.40% | 96.35% | 37 | 24 |
| Same with frequency choice | 56.56% | 96.35% | 39 | 24 |
| Uniform in stages | 67.27% | 100% | 45 | 32 |
| Joint adaptation | 67.55% | 100% | 43 | 32 |

**The evidence points to the starting arrangement.** The crossed
method acquired only the initial three pairs in 62 of 64 fits.
One fit reached four and one reached five. Fitting time also differed.
We cannot attribute the gain to adaptive selection. Joint adaptation
lost to both fixed controls by about 11 points and missed the target.

The crossed start improved 30 paired cases, worsened 25 and tied 9.
Large failures drove the difference. On smooth case 28, draw 1, uniform
lost 2.09% and the crossed start lost 100%. On notch case 30, draw 1,
loss fell from 100% to 1.16%. Both failed to return a fit in the
illustrated notch case. [Plot source](plot.py) selects the example
nearest each family's median paired gain. The numbers below each
example describe the full family.

## Limits and checks

All 72 shapes across [smoke](../17_test_supplied_contours/results.md),
[development](../18_screen_new_shapes/results.md) and validation had
different file hashes. We froze validation before smoke. Two paired
draws per validation shape, same contrast 4, 55–75 mm equivalent
radius range, independent poses, one centred start. Online limits
were five pairs, 25 readings and 0.9265184944 s. Scores use the
original transformed polygons. Timings are exploratory with 16
concurrent CPU workers, one thread per worker. Wall time 46.94 s.

The error state includes 133 interrupted warm-ups and six exits
outside the ring limits. Each counted as a failure with loss one.
The report checked all acquisition records, noise, work counters,
answers and caps. No overrun. Maximum forward refinement change was
below 4.1e-9 noise standard deviations on the checked initial probes.
The launch shell exited with status 143 after writing the table.
All 64 paired blocks and the final state were present. Rebuilding the
whole table from disk reproduced it byte for byte. No fits repeated.

**Keep the crossed start as a control.** Reliability remains limited.
Only simulated families are covered. No final test or shifted split
opened. Stop here. An equal-time comparison against three permanently
fixed crossed pairs would isolate the value of subsequent choices.

Rebuild the table from the repository root with
`bash experiments/joint-inversion/local/cpu.sh report_fresh.py validation`.
