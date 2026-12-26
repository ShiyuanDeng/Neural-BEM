# The best fixed layout for each number of pairs

Written 26 December 2026, 04:20 UTC, by `layout-helper` for `investigator-pairs`. Brief: [`brief_find_the_best_fixed_layout.md`](brief_find_the_best_fixed_layout.md).
Layouts: [`fixed_layouts.json`](../../../../experiments/choose_next_pair/fixed_layouts.json). Code: [`layouts.py`](../../../../experiments/choose_next_pair/layouts.py).

A pair `0-2` is the antennas at grid angles 0 and 2; one grid step is 5 degrees.
The error is the mean area error of the answer (lowest misfit, chosen without the truth), cut at 2. "s.e." is its standard error over shapes.

## The layouts

Chosen on seeds 100 to 163 (64 shapes) and committed (`9f0cc796f`) before the check on seeds 164 to 199 (36 shapes) was read.

| Pairs | Free layout | Error, chosen on (s.e.) | Error, check (s.e.) | Median, chosen on / check | Below 0.10, chosen on / check | Image error, chosen on / check |
|---|---|---|---|---|---|---|
| 2 | 0-2, 18-20 | 0.289 (0.026) | 0.335 (0.033) | 0.281 / 0.346 | 0.20 / 0.17 | 0.513 / 0.563 |
| 3 | 0-2, 24-26, 48-50 | 0.117 (0.012) | 0.124 (0.019) | 0.095 / 0.076 | 0.53 / 0.53 | 0.324 / 0.328 |
| 4 | 0-2, 16-18, 24-26, 48-50 | 0.099 (0.010) | 0.098 (0.016) | 0.088 / 0.071 | 0.58 / 0.67 | 0.297 / 0.286 |
| 5 | 0-2, 6-8, 12-14, 24-26, 64-66 | 0.084 (0.008) | 0.078 (0.011) | 0.061 / 0.061 | 0.64 / 0.69 | 0.275 / 0.259 |
| 6 | 0-2, 6-8, 12-14, 18-20, 24-28, 32-34 | 0.074 (0.007) | 0.079 (0.014) | 0.057 / 0.061 | 0.72 / 0.75 | 0.258 / 0.259 |

**Kept**, from the main start 0-2, 24-26, one pair at a time: then 48-50, 16-18, 30-32, 8-10.

| Pairs | Pair added | Error, chosen on (s.e.) | Error, check (s.e.) | Image error, chosen on / check |
|---|---|---|---|---|
| 2 | (start) | 0.316 (0.037) | 0.364 (0.068) | 0.530 / 0.543 |
| 3 | 48-50 | 0.117 (0.012) | 0.124 (0.019) | 0.324 / 0.328 |
| 4 | 16-18 | 0.099 (0.010) | 0.098 (0.016) | 0.297 / 0.286 |
| 5 | 30-32 | 0.087 (0.008) | 0.092 (0.015) | 0.278 / 0.277 |
| 6 | 8-10 | 0.081 (0.008) | 0.073 (0.011) | 0.268 / 0.246 |

The start pairs cost little: the free and the kept layout are the same at 3 and 4 pairs, and at 5 and 6 they differ by less than 0.02 in both sets, with the sign changing at 6.

**Kept from the old start** 0-18, 36-54 (it has a mirror twin): stopped at 4 pairs, as `investigator-pairs` decided; there is no `kept_mirror` in the file.
With a third pair it reaches 0.256 (16-22) or 0.277 (16-18), and with 16-22 and 26-30 it reaches 0.149, against 0.117 and 0.099 from the main start.

## How they were found

1. A linear score at the truth (predicted area error, averaged over the 64 shapes and 12 turns of the ring), with an exchange search over the 630 pairs. It refuses layouts whose pairs all share one mirror line.
2. Real fits, 32 starts a shape: first 16 or 32 shapes, then 64 for the leaders. The linear score ordered the first 25 layouts almost as the fits did (rank correlation 0.97).
3. Tried by fits when the choice was made: 45 layouts, 19 of them on all 64 shapes. By number of pairs (2 to 6): 10, 13, 9, 7, 6. At each kept step the fits compared this many additions: 4, 3, 1, 1.

Runners-up on the same 64 shapes, and the difference from the chosen layout with its 95% interval over shapes:

| Pairs | Runner-up | Error | Difference |
|---|---|---|---|
| 2 | 0-2, 6-8 | 0.312 | +0.023 [-0.036, +0.078] |
| 3 | 0-2, 12-14, 24-26 | 0.133 | +0.016 [+0.003, +0.031] |
| 4 | 0-2, 6-8, 12-14, 24-26 | 0.103 | +0.004 [-0.007, +0.016] |
| 5 | 0-2, 6-10, 14-16, 22-24, 30-32 | 0.087 | +0.003 [-0.008, +0.013] |
| 6 | 0-2, 6-8, 12-14, 18-20, 24-26, 64-66 | 0.075 | +0.001 [-0.007, +0.010] |

All layouts and their errors: [`table_100_163.md`](../../../../results/active_sensing/2026-12-26_next_pair_on_a_circle/layouts/table_100_163.md); check: [`check_164_199.log`](../../../../results/active_sensing/2026-12-26_next_pair_on_a_circle/layouts/check_164_199.log).

## Does a wide pair belong in the kept order?

Asked because a greedy run that knows the truth picks wide pairs in about half of 16 shapes. Added on 26 December, 06:20 UTC.
The kept order with one wide pair in place of the fourth or of the sixth pair, by fits, seeds 100 to 163. For each width the linear score chose the pair, on a direction not used yet.
Cells: mean / median area error, then the difference in mean from the kept order with its 95% interval.

| In place of | Wide pair (width) | 4 pairs | 5 pairs | 6 pairs |
|---|---|---|---|---|
| nothing: the kept order | | 0.099 / 0.088 | 0.087 / 0.070 | 0.081 / 0.059 |
| fourth | 26-38 (60 degrees) | 0.134 / 0.080, +0.035 [-0.003, +0.100] | 0.101 / 0.078, +0.014 [+0.004, +0.025] | 0.112 / 0.068, +0.031 [-0.004, +0.094] |
| fourth | 22-40 (90) | 0.114 / 0.087, +0.015 [+0.003, +0.026] | 0.104 / 0.082, +0.017 [+0.008, +0.026] | 0.088 / 0.068, +0.008 [-0.001, +0.015] |
| fourth | 20-44 (120) | 0.131 / 0.086, +0.032 [+0.009, +0.068] | 0.133 / 0.086, +0.046 [+0.010, +0.110] | 0.087 / 0.069, +0.006 [-0.002, +0.014] |
| fourth | 4-34 (150) | 0.114 / 0.091, +0.015 [+0.003, +0.026] | 0.105 / 0.077, +0.018 [+0.007, +0.030] | 0.092 / 0.069, +0.011 [+0.004, +0.018] |
| sixth | 2-14 (60) | | | 0.077 / 0.063, -0.003 [-0.013, +0.004] |
| sixth | 0-18 (90) | | | 0.082 / 0.060, +0.001 [-0.008, +0.010] |
| sixth | 12-42 (150) | | | 0.083 / 0.063, +0.002 [-0.007, +0.010] |
| sixth | 20-68 (120) | | | 0.086 / 0.066, +0.005 [-0.004, +0.013] |

- No wide pair wins. In the fourth place every one has a higher mean, at all three numbers of pairs. In the sixth place a wide pair is as good as the close one, within noise.
- So `fixed_layouts.json` gets no new layout, and the check on seeds 164 to 199 was not run: there was no winner to check.
- What it does not rule out: other wide pairs (one was tried a width and place), a wide pair in the third or fifth place, or two wide pairs. A pick that suits one shape can still be wide; this test is on one order for all shapes.

## Do different axes explain it?

A close pair looks along one direction; its axis is that direction modulo 180 degrees.

- Fits, 6 close pairs, 64 shapes: half ring (6 axes) minus all round every 60 degrees (3 axes) = -0.009 [-0.021, +0.003]. The sign fits the idea, but zero is inside the interval.
- Linear score, 4 pairs: 2 axes 0.158; 4 axes all round 0.132; 4 axes on a half ring 0.124. More axes help.
- Linear score, 6 pairs: 3 axes 0.098; 6 axes all round 0.096; 6 axes on a half ring 0.088. Here the half ring brings most of the gain, not the axes.

So the number of axes matters at 4 pairs, and it is not the whole cause at 6. The all-round layouts with 4 and with 6 axes were not fitted.

## What this does not show

- That these are the best layouts of all. Several are within noise of each other from 4 pairs on, and the fits saw only what the linear score or a regular pattern proposed.
- Anything for other body sizes, positions, noise or start pairs. The linear score reads the development truths, so the layouts are tuned to this shape draw.
- The errors of a sequential run exactly: these fits have no warm start from the step before.
- A clean 2-pair result: on the check shapes the search was stuck in 31% of the cases for 0-2, 18-20 (6% on the chosen-on shapes).
