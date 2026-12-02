# Results: on fresh rows look-ahead fails the one-disc guard; under the selector its gain is not shown (−0.001 [−0.018, +0.016])

Run on 2 December 2026 by `investigator-claude`, under the [plan](plan.md) and after the [review](review_reviewer_claude.md).
Freeze `ab305521e` at 14:08 UTC, scenes at 14:09, data-format check passed at 14:09, fits from 14:11 to 14:33, outputs locked at `7e7526dd9`, scored once at 14:34.
**Every setting was fixed and pushed before any test scene existed.** Each arm ran once per row. No run failed and nothing was rerun. Nothing under `solvers/` changed.

## Answer

**Primary: "Look-ahead fails the one-disc guard."** By the rule fixed before the run, the gain does not count as held.

| Activity 39's rule on the 360 fresh rows | Value | Limit | |
|---|---|---|---|
| Gain: committed fit minus look-ahead fit, image error | **+0.028** [+0.006, +0.054] | lower end above zero | met |
| Guard: one-disc rows, all 120 | **+0.0102** | at most +0.010 | **broken**, by 0.0002 |
| Guard: one-disc rows, worst group (+2.0) | **+0.035** | at most +0.020 | **broken** |

- **The gain is about half the development gain** (+0.050 [+0.023, +0.080] in activity 39). Mean image error falls from 0.664 to 0.636.
- **Four one-disc rows break the guard**, all above the training permittivity: `g005` at +1.0, and `g015`, `g018`, `g021` at +2.0. On each the committed fit returned nothing (1.000) and look-ahead kept a pair that is worse than an empty map (1.20 to 1.39).
- I do not round the 0.0002 down. The group part is broken by a clear margin either way.
- **Secondary: "Not shown under the selector."** The selector on the committed fit minus the selector on the look-ahead fit is −0.001 [−0.018, +0.016]: 0.584 against 0.585.

**Activity 38's readings, the look-ahead fit and its selector side by side.** Mean image error over the 72 geometries of each group; an empty map scores 1.000.

| Group | Look-ahead fit | Selector on the look-ahead fit |
|---|---|---|
| **Control** (1.001 to 1.5, 5% noise) | **No advantage shown.** 0.366; no clear difference from the April network (0.387) | **Ours leads on separated discs under the wide bound.** 0.287 against 0.387, 0.493 and 0.741 |
| **Permittivity +0.5** (1.5 to 2.0) | **Ours does not recover these scenes.** 0.506, above the 0.5 line by 0.006 | **Ours leads there, but its own error rises.** 0.405 against 0.582, 0.705 and 0.848 |
| **Permittivity +1.0** (2.0 to 2.5) | **Ours does not recover these scenes.** 0.809 | **Ours does not recover these scenes.** 0.775 |
| **Permittivity +2.0** (3.0 to 3.5) | **Ours does not recover these scenes.** 0.906 | **Ours does not recover these scenes.** 0.905 |
| **Noise 30%** | **Ours does not recover these scenes** (against the 5%-trained weights; the release's 30%-trained weights were not run). 0.594 | **Ours does not recover these scenes** (against the 5%-trained weights; the release's 30%-trained weights were not run). 0.554 |

- **The two leads are the selector's, not look-ahead's.** The headline above rests on the look-ahead pair alone. In the repeat of activity 38, which enters no headline, the selector on the committed fit reads the same on these rows: 0.293 in the control and 0.423 at +0.5, ahead of all three comparators in both.
- **"Keeps its image error": no, in any shifted group.** Both of ours are unresolved at +0.5 and lose in the other three.
- **From +1.0 up no method recovers the scenes.** Every mean lies between 0.76 and 0.99.

![Each geometry under the committed fit and under the look-ahead fit](figures/fits_paired_by_group.png)

![Image error of every geometry, by group and method](figures/image_error_by_group.png)

## Settings as run

| Item | Value |
|---|---|
| Scenes | 72 geometries from **seed 20261240**: 24 each with one, two and three separated discs. Radius 0.16 to 0.39 m, inside ±0.92 m, permittivity 1.001 to 1.5 as drawn, every pair at least two pixels apart |
| Groups | The same 72 geometries in each: control; every disc raised by 0.5, by 1.0, by 2.0; noise 30%. 5% noise elsewhere |
| Forward model | The exact cylinder series, order 42 to 46. At most 19 draws for a separated scene |
| Material bound | 1.0 to 5.0 for both fits, BIM, 10 updates, and both selectors |
| Committed fit | `bounded_raw`, `last_accepted`, through activity 38's runner, unchanged |
| Look-ahead fit | Activity 39's driver, `switch="look_ahead"`, unchanged |
| Selectors | The activity 12 rule with the April map, once on each fit's map |
| April and October networks; BIM, 10 updates | As in activity 38 |
| Pipeline | Activity 38's files, all 94 with their frozen hashes, driven by `experiments/retest_look_ahead_fit_blind/pipeline.py` |
| Resampling | 10,000 resamples of the 72 geometries, seed 20261202, in both rules |

## Before any score

- **Freeze before scenes.** `freeze.json` was pushed at `ab305521e`; the first test scene was made after it. 102 files are hashed. Every setting block equals activity 38's freeze but for the seed.
- **Activity 39's 24 check rows, made before the driver's commit, are what the committed driver returns**: 24 of 24 maps identical. This was run before the freeze.
- **The data-format check passed, before any fit.**

| Check | Result | Limit |
|---|---|---|
| Field: series row against the pixel solver, control median | 0.017. With the row conjugated 1.35; with the receivers reversed 1.20 | 0.10 |
| April network, 24 one-disc control rows against 20 release rows | 0.300 against 0.296: +0.004 | 0.15 |
| October network, 24 one-disc control rows against 12 release rows | 0.468 against 0.425: +0.043 | 0.15 |

- **Twin rows, deciding nothing.** A network's error on the series row minus on the pixel solver's row: April −0.001 [−0.003, +0.001], October −0.001 [−0.002, +0.001].
- The field difference grows with the permittivity: median 0.020, 0.025 and 0.042 in the three shifted groups, largest 0.173. The pixel solver never failed.
- **The outputs were locked before the scores**: 2,664 maps, none missing. The tests ran again after the run: 16 pass, and nothing under activity 38's run folder was created or changed.

## The primary rule

| | Committed fit | Look-ahead fit | Gain, with its interval |
|---|---|---|---|
| **All 360 rows** | 0.664 | 0.636 | **+0.028** [+0.006, +0.054] |
| Control | 0.418 | 0.366 | +0.052 [−0.002, +0.110] |
| +0.5 | 0.574 | 0.506 | +0.068 [+0.021, +0.123] |
| +1.0 | 0.812 | 0.809 | +0.002 [−0.047, +0.054] |
| +2.0 | 0.911 | 0.906 | +0.005 [−0.021, +0.035] |
| Noise 30% | 0.607 | 0.594 | +0.012 [−0.004, +0.033] |
| One disc, 120 rows | 0.406 | 0.416 | −0.010 |
| Two discs, 120 rows | 0.706 | 0.625 | +0.081 |
| Three discs, 120 rows | 0.880 | 0.867 | +0.013 |

The lines by group and by discs are descriptions; only the first line and the guard are the rule.

**The guard, on the one-disc rows.** Look-ahead's mean minus the committed fit's:

| Control | +0.5 | +1.0 | +2.0 | Noise 30% | All 120 |
|---|---|---|---|---|---|
| 0.000 | 0.000 | +0.016 | **+0.035** | 0.000 | **+0.0102** |

- On the development rows the same numbers were 0.000, 0.000, 0.000, +0.004, 0.000 and +0.0007.
- **Area error (secondary):** the gain is +0.055 [+0.027, +0.087]. It enters no rule.
- **Rows:** 30 better, 24 worse, 306 the same. On the development rows it was 47, 18 and 295.

**The four rows that break the guard:**

| Row | Committed fit | Look-ahead fit | What look-ahead drew |
|---|---|---|---|
| +1.0, `g005` | 1.000, no body | 1.377 | A pair kept from nothing, then a third body |
| +2.0, `g015` | 1.000, no body | 1.201 | A pair kept from nothing, then a third body |
| +2.0, `g018` | 1.000, no body | 1.264 | A pair kept from nothing |
| +2.0, `g021` | 1.000, no body | 1.386 | A pair kept from nothing, then a third body |

On all four the selector also took the look-ahead map, so its error rose with it (1.20 to 1.39 against 0.98 to 1.00 with the committed fit).

## Each group

Mean image error, with the median in brackets. Lower is better.

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| **Look-ahead fit (ours)** | 0.366 (0.204) | 0.506 (0.225) | 0.809 (1.000) | 0.906 (1.000) | 0.594 (0.472) |
| **Selector on the look-ahead fit (ours, with the April network)** | **0.287** (0.204) | **0.405** (0.225) | 0.775 (0.941) | 0.905 (1.000) | 0.554 (0.459) |
| Committed fit | 0.418 (0.207) | 0.574 (0.351) | 0.812 (1.000) | 0.911 (1.000) | 0.607 (0.472) |
| Selector on the committed fit | 0.293 (0.207) | 0.423 (0.296) | 0.761 (0.902) | 0.908 (1.000) | 0.534 (0.459) |
| April network | 0.387 (0.378) | 0.582 (0.604) | 0.857 (0.904) | 0.989 (0.998) | 0.545 (0.536) |
| October network | 0.493 (0.475) | 0.705 (0.712) | 0.848 (0.834) | 0.919 (0.910) | 0.588 (0.563) |
| BIM, 10 updates | 0.741 (0.748) | 0.848 (0.810) | 0.915 (0.899) | 0.978 (0.979) | 0.885 (0.859) |
| *Truth cut off at 1.6 (the April network's ceiling)* | 0.000 | 0.220 | 0.520 | 0.733 | 0.000 |

**Area error at the truth level** (secondary):

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| Look-ahead fit | 0.226 | 0.400 | 0.743 | 0.847 | 0.440 |
| Selector on the look-ahead fit | 0.135 | 0.283 | 0.698 | 0.847 | 0.383 |
| Committed fit | 0.312 | 0.494 | 0.775 | 0.881 | 0.469 |
| Selector on the committed fit | 0.147 | 0.314 | 0.737 | 0.881 | 0.375 |
| April network | 0.238 | 0.491 | 0.924 | 1.000 | 0.402 |
| October network | 0.366 | 0.656 | 0.943 | 1.205 | 0.476 |
| BIM, 10 updates | 0.822 | 1.002 | 1.075 | 1.032 | 1.045 |

**Absolute error norm** (diagnostic), with the norm of the truth minus the background, which the image error divides by:

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| *Truth's contrast norm* | 5.46 | 15.41 | 25.52 | 45.79 | 5.46 |
| Look-ahead fit | 2.42 | 9.05 | 22.50 | 43.49 | 3.61 |
| Selector on the look-ahead fit | 1.80 | 7.25 | 21.74 | 43.42 | 3.26 |
| Committed fit | 2.76 | 10.06 | 22.39 | 43.55 | 3.71 |
| Selector on the committed fit | 1.84 | 7.50 | 21.24 | 43.45 | 3.11 |
| April network | 2.09 | 9.60 | 22.67 | 45.37 | 3.05 |
| October network | 2.55 | 11.58 | 21.92 | 41.89 | 3.13 |
| BIM, 10 updates | 3.99 | 13.40 | 23.85 | 44.92 | 4.88 |

## The advantage rule, for the look-ahead fit and its selector

Comparator's image error minus ours, with the paired 95% interval over the 72 geometries. Positive favours ours.

| Group | Ours | April network | October network | BIM, 10 updates | Our mean | Reading |
|---|---|---|---|---|---|---|
| Control | Look-ahead fit | +0.021 [−0.064, +0.098] | +0.127 [+0.035, +0.214] | +0.375 [+0.284, +0.455] | 0.366 | No advantage shown |
| Control | Its selector | **+0.100** [+0.047, +0.149] | **+0.206** [+0.141, +0.271] | **+0.454** [+0.396, +0.504] | 0.287 | **Ours leads** on separated discs under the wide bound |
| +0.5 | Look-ahead fit | +0.077 [−0.007, +0.157] | +0.200 [+0.121, +0.275] | +0.343 [+0.258, +0.422] | 0.506 | Ours does not recover these scenes |
| +0.5 | Its selector | **+0.178** [+0.124, +0.230] | **+0.301** [+0.248, +0.353] | **+0.444** [+0.389, +0.494] | 0.405 | **Ours leads there, but its own error rises** |
| +1.0 | Look-ahead fit | +0.048 [−0.043, +0.140] | +0.038 [−0.060, +0.138] | +0.105 [+0.012, +0.202] | 0.809 | Ours does not recover these scenes |
| +1.0 | Its selector | +0.082 [−0.004, +0.167] | +0.072 [−0.023, +0.168] | +0.140 [+0.049, +0.231] | 0.775 | Ours does not recover these scenes |
| +2.0 | Look-ahead fit | +0.083 [+0.014, +0.157] | +0.013 [−0.066, +0.096] | +0.072 [+0.002, +0.146] | 0.906 | Ours does not recover these scenes |
| +2.0 | Its selector | +0.084 [+0.015, +0.158] | +0.015 [−0.064, +0.097] | +0.074 [+0.004, +0.147] | 0.905 | Ours does not recover these scenes |
| Noise 30% | Look-ahead fit | −0.049 [−0.112, +0.011] | −0.007 [−0.079, +0.067] | +0.290 [+0.223, +0.354] | 0.594 | Ours does not recover these scenes (against the 5%-trained weights; the release's 30%-trained weights were not run) |
| Noise 30% | Its selector | −0.009 [−0.064, +0.044] | +0.034 [−0.033, +0.102] | +0.331 [+0.268, +0.388] | 0.554 | Ours does not recover these scenes (against the 5%-trained weights; the release's 30%-trained weights were not run) |

- No comparator failed numerically on any row, so that rule was not used.
- Ten lines were possible; two are an advantage, both the selector's. No correction for their number was planned.
- **At +2.0 both of ours are ahead of the April network and of BIM, and that is not a recovery.** A perfect shape under the April network's clamp would score 0.733 there; ours score 0.906.

**The selector adds to its own fit in every group**: the look-ahead fit's error minus its selector's is +0.079 [+0.029, +0.141] in the control, +0.101 at +0.5, +0.034 at +1.0, +0.002 at +2.0 and +0.040 at 30% noise.

## Keeps its image error?

Change from the control, paired by geometry. "Keeps" needs an upper end of at most 0.10; "loses" a lower end above 0.10. The change of the absolute error norm stands beside it.

| Method | +0.5 | +1.0 | +2.0 | Noise 30% (5%-trained weights; 30%-trained not run) |
|---|---|---|---|---|
| **Look-ahead fit** | +0.140 [+0.054, +0.230] unresolved; norm +6.63 | +0.444 [+0.334, +0.555] **loses**; +20.08 | +0.541 [+0.431, +0.644] **loses**; +41.07 | +0.229 [+0.147, +0.304] **loses**; +1.19 |
| **Its selector** | +0.118 [+0.059, +0.180] unresolved; +5.45 | +0.489 [+0.392, +0.584] **loses**; +19.94 | +0.618 [+0.530, +0.702] **loses**; +41.62 | +0.267 [+0.222, +0.315] **loses**; +1.46 |
| April network | +0.196 [+0.148, +0.241] loses; +7.51 | +0.470 [+0.421, +0.517] loses; +20.59 | +0.602 [+0.565, +0.639] loses; +43.29 | +0.158 [+0.130, +0.189] loses; +0.97 |
| October network | +0.213 [+0.139, +0.278] loses; +9.03 | +0.355 [+0.293, +0.412] loses; +19.38 | +0.426 [+0.368, +0.479] loses; +39.35 | +0.095 [+0.075, +0.116] unresolved; +0.58 |
| BIM, 10 updates | +0.108 [+0.070, +0.148] unresolved; +9.41 | +0.174 [+0.142, +0.206] loses; +19.86 | +0.237 [+0.219, +0.255] loses; +40.93 | +0.144 [+0.118, +0.173] loses; +0.89 |

**Nothing "keeps".**

## The repeat of activity 38: the committed fit and its selector

Read by the same code. **It enters no headline of this activity.** Activity 38's own numbers, on its 72 geometries, stand beside.

| Group | Committed fit here | In activity 38 | Its selector here | In activity 38 |
|---|---|---|---|---|
| Control | 0.418, no advantage shown | 0.483, the April network led | **0.293, ours leads** (April +0.094 [+0.050, +0.137]) | 0.325, ours led (April +0.033 [+0.003, +0.060]) |
| +0.5 | 0.574, does not recover | 0.644, does not recover | **0.423, ours leads there, but its own error rises** | 0.508, does not recover |
| +1.0 | 0.812, does not recover | 0.861 | 0.761, does not recover | 0.820 |
| +2.0 | 0.911, does not recover | 0.952 | 0.908, does not recover | 0.949 |
| Noise 30% | 0.607, does not recover | 0.637 | 0.534, does not recover | 0.532 |

- **The selector's control lead repeats**, on a third set of scenes after activities 12 and 38, and by a wider margin here.
- **At +0.5 the two sets of scenes fall on either side of the 0.5 line.** The selector on the committed fit is ahead of all three comparators in both; its mean is 0.508 on activity 38's scenes and 0.423 on these.
- At +1.0 the selector on the committed fit is ahead of all three comparators with intervals clear of zero, at a mean of 0.761. By the rule that is not a recovery.
- At +2.0 and at 30% noise no network leads either of ours on these scenes. In activity 38 the October network led at +2.0 and both networks led the fit at 30% noise.

## By the number of discs

A description; no interval was planned for it. Mean image error over the 24 geometries of each count.

| Group | Discs | Look-ahead fit | Its selector | Committed fit | Its selector | April | October | BIM, 10 updates |
|---|---|---|---|---|---|---|---|---|
| Control | 1 | 0.153 | 0.153 | 0.153 | 0.153 | 0.300 | 0.468 | 0.748 |
| Control | 2 | 0.385 | 0.288 | 0.468 | 0.297 | 0.379 | 0.459 | 0.747 |
| Control | 3 | 0.559 | 0.419 | 0.632 | 0.429 | 0.481 | 0.551 | 0.727 |
| +0.5 | 1 | 0.172 | 0.157 | 0.172 | 0.157 | 0.402 | 0.496 | 0.762 |
| +0.5 | 2 | 0.416 | 0.314 | 0.613 | 0.376 | 0.592 | 0.746 | 0.817 |
| +0.5 | 3 | 0.929 | 0.744 | 0.937 | 0.737 | 0.753 | 0.874 | 0.966 |
| +1.0 | 1 | 0.573 | 0.531 | 0.557 | 0.515 | 0.724 | 0.768 | 0.831 |
| +1.0 | 2 | 0.789 | 0.746 | 0.857 | 0.773 | 0.886 | 0.889 | 0.909 |
| +1.0 | 3 | 1.066 | 1.049 | 1.020 | 0.994 | 0.961 | 0.886 | 1.004 |
| +2.0 | 1 | 0.820 | 0.820 | 0.785 | 0.785 | 0.982 | 0.884 | 0.973 |
| +2.0 | 2 | 0.900 | 0.897 | 0.949 | 0.943 | 0.990 | 0.961 | 0.984 |
| +2.0 | 3 | 0.998 | 0.997 | 0.998 | 0.996 | 0.995 | 0.913 | 0.978 |
| Noise 30% | 1 | 0.364 | 0.364 | 0.364 | 0.364 | 0.471 | 0.561 | 0.872 |
| Noise 30% | 2 | 0.636 | 0.607 | 0.645 | 0.593 | 0.551 | 0.571 | 0.879 |
| Noise 30% | 3 | 0.783 | 0.691 | 0.811 | 0.645 | 0.613 | 0.631 | 0.904 |

- **Look-ahead helps where the scene has two discs**, in the control and at +0.5. That is the case it was made for: one missing partner.
- **One disc: both fits are ahead of every comparator in the control and at +0.5**, as in activities 34 and 38.
- Three discs stay far behind at +0.5 and above.

## What the fits drew

From their own records. Diagnostics.

| | Committed fit | Look-ahead fit |
|---|---|---|
| Rows with no body kept | 118 of 360 | 73 |
| One, two, three bodies | 144, 80, 18 | 135, 111, 41 |
| Maps worse than an empty map | 41 | 59 |
| Work units | 113,104 | 156,991 |
| Seconds, summed over the rows | 2,991 | 4,820 |

- **Look-ahead tried a pair on 235 rows and kept it on 54.** Of those 54, 30 maps got better and 24 got worse.
- **23 of the 24 worse maps are worse than an empty map.** The pair passed the held-out rule and is still the wrong picture. In all, 24 of the 54 kept pairs score above 1.000.
- **The identity check holds.** On all 306 rows where no pair was kept, the look-ahead map equals the committed fit's map exactly. So every difference between the two fits is a kept pair.

**Where the kept pairs sit** (outside the plan's readings; made after the scores, from the records):

| The pair was kept | Groups | Kept pairs | Better | Worse |
|---|---|---|---|---|
| From nothing: the fit held no body | Control, +0.5, noise 30% | 25 | 18 | 7 |
| From nothing | +1.0, +2.0 | 20 | 9 | 11 |
| Beside one kept body | Control, +0.5, noise 30% | 5 | 3 | 2 |
| Beside one kept body | +1.0, +2.0 | 4 | 0 | 4 |

- Above the training permittivity a kept pair makes the map worse more often than better: 15 of 24.
- Activity 39 found that there the first body is born outside every true disc on 67 of 72 rows. A pair built on a misplaced first body may still pass the held-out rule. That link is a reading; it was not measured here.
- **The selectors chose** the committed fit's map on 52, 44, 44, 61 and 57 of the 72 rows of the five groups, and the look-ahead fit's map on 61, 53, 54, 66 and 63.

## Report items carried from activity 38

- **Clamp line.** A perfect shape under the April network's ceiling of 1.6 would score 0.220, 0.520 and 0.733 in the three permittivity groups. At +0.5 the selector on the look-ahead fit (0.405) is 0.185 above that line, and the April network (0.582) 0.362 above it: most of that network's loss there is shape, not the clamp. At +2.0 the lead of ours over the April network is the clamp; see the advantage rule.
- **Twin rows.** Exact fields cost the networks nothing measurable here: −0.001 for each, intervals through zero.
- **Pairs closer than 0.08 m**, which the fit cannot draw apart: 3 of the 48 geometries of several discs. In the control, on those three and on the other 45: look-ahead fit 0.588 and 0.464; its selector 0.447 and 0.347; April network 0.455 and 0.428; October network 0.481 and 0.507; BIM, 10 updates, 0.691 and 0.740. Three scenes settle nothing.
- **Near-invisible discs.** 13 control geometries hold a disc below 1.05. On them and on the other 59: look-ahead fit 0.176 and 0.407; its selector 0.171 and 0.312; April network 0.436 and 0.376; October network 0.609 and 0.467; BIM, 10 updates, 0.727 and 0.744. A description, on 13 scenes and with no interval: here such scenes favour ours and cost the networks, unlike in activity 38. The selector is ahead of the April network on the other 59 as well (0.312 against 0.376).
- **Area error with every disc counted**, control: selector on the look-ahead fit 0.196, look-ahead fit 0.278, April network 0.341, October network 0.543, BIM, 10 updates, 1.372.
- **The fit's own starting limit.** A new body starts at 2.5 or less in air, so at +2.0 every body starts below the truth. The committed fit's maps reach the bound's top, 5.0, in three of the five groups, and the look-ahead fit's in four.
- **No inverse crime.** Fields from the exact series; the fits solve with boundary elements; BIM and the replay with the pixel solver. Two leanings remain: the scenes are true circles, the fits' own shape class; and the pixel methods meet exact fields.

## Checks and failures

- **2,664 maps, every one written**: 360 for each fit, each selector and BIM, 432 for each network. No row was run twice; each state file holds one start.
- **No numerical failure.** BIM's largest forward solve took 80 steps, the replay's 26, the field check's 100. The limit is 4,000.
- **Fits.** 720 in the main run, all with a record. With the 24 test fits and the 30 throwaway fits this activity used **774, as planned**. The investigation stands at 8,225.
- **Time.** The committed fit took 8.6 minutes and look-ahead 13.6, with six workers.
- **Tests.** 16 pass, before the freeze and again after the run.
- **A wrong number in a commit message, mine.** The lock commit `7e7526dd9` says "2,232 maps". The manifest it commits holds 2,664, which is right.
- **A code fault before the freeze, told in the plan.** `read.py` stopped on a key named twice during the throwaway run; fixed before the freeze, and no setting changed.
- **The kept-pairs table was made after the scores.** It is outside the plan's readings and marked so.

## Limits

- **The same generator as the development rows.** This tests whether the gain was fitted to those 72 geometries. It says nothing about other shapes, touching bodies or measured data.
- **Separated true circles, simulated, one transmitter, one frequency.**
- **A gain over our own fit is not an advantage.** The primary compares two of our fits. Only activity 38's rule speaks about the networks and BIM.
- **A small true gain can be missed.** With 72 geometries an interval reaches about 0.03 either side. That bears on the secondary line: "not shown under the selector" does not rule out a gain up to +0.016.
- **The guard's overall part is broken by 0.0002**, on four rows. Another draw could have fallen on the other side of that part. The group part, at +2.0, is not close.
- **The 0.5 line decides the +0.5 readings**, and two sets of 72 scenes fall on either side of it for the selector on the committed fit. No pooled reading of the two sets was planned.
- **The noise group ran the 5%-trained weights.** The October release's 30%-trained weights were not run.
- **The wide bound is one value, 1.0 to 5.0.**
- **The control's size and position ranges** are those activity 38 measured on 64 open test scenes.
- The splits by group, by discs and by kept pairs are descriptions outside the planned comparisons.
- Every limit of the [activity 38 results](../38_test_the_fit_off_the_training_distribution/results.md) holds here too.

## What this adds up to

1. **Look-ahead is not confirmed.** The gain is reported, +0.028 [+0.006, +0.054], about half the development gain. By the frozen rule it does not count as held, because the guard fails.
2. **Wrong pairs were already there in development; on fresh rows more of them fell on one-disc rows.**
   - On activity 39's rows look-ahead made 18 maps worse. 17 of those were worse than an empty map, and 13 of the 17 sat above the training permittivity.
   - What changed on the fresh rows: fewer repairs (30 rows against 47, a summed gain of 15.8 against 22.8); a few more wrong pairs (24 against 18); and four of them on one-disc rows against one. The development one was +2.0 `g006`, 1.000 to 1.089.
   - The one-disc rows are what broke the guard.
   - From the table of kept pairs, **which was made after the scores**: 24 of the 54 kept pairs score above an empty map, 15 of 24 above the training permittivity, and on 18 of the 24 the committed fit had returned nothing.
3. **Under the selector the gain is not shown: −0.001 [−0.018, +0.016].** The interval reaches +0.016, so a gain of that size is not ruled out. Two halves cancel; **they were counted after the scores**, from `per_row.csv` and the records:
   - On the 30 rows look-ahead repairs, the selector on the look-ahead fit kept look-ahead's map on 29. It gained 5.87 there in all, +0.016 on the mean over 360 rows. The selector on the committed fit had taken the April network's map on 29 of those 30 rows.
   - On the 24 rows look-ahead made worse, the selector on the look-ahead fit took the wrong pair on 19. It lost 6.33 there, −0.018 on the mean.
   - So the selector shrinks look-ahead's repairs, from the fit's +0.044 on the mean to +0.016, and it does not catch look-ahead's wrong pairs. The second half is the one that matters for any next change to the selector or the stopping rule.
4. **The selector's lead inside the training range repeats**, on a third set of scenes: the selector on the look-ahead fit scores 0.287 against the April network's 0.387. In the repeat, which enters no headline, the selector on the committed fit scores 0.293.
5. **At +0.5 the selector on the look-ahead fit is ahead of all three comparators, at 0.405.** By this activity's frozen rule the line reads "ours leads there, but its own error rises". Whether that counts as a recovery turns on the 0.5 line. In the repeat, which enters no headline, the selector on the committed fit scores 0.423 here; on activity 38's scenes it scored 0.508. So the lead is the selector's, not look-ahead's.
6. **From +1.0 up nothing of ours recovers**, as in activity 38.

Not started, for the coordinator to decide:

- **Look-ahead as it stands is not a candidate for `solvers/`.** A changed switch would be a new method: development on open rows first, then another fresh seed.
- The two `solvers/` matters of activity 39 stand: a start that finds dense bodies, and a stopping rule made for several bodies at once. The wrong pairs above the training permittivity point at the first.
- Whether the summary should carry the selector's repeat in the control, and the two sets of scenes at +0.5. A pooled reading of the two sets would need its own rule before anyone computes it.

## Evidence

- Plan, review: [plan.md](plan.md), [review_reviewer_claude.md](review_reviewer_claude.md)
- Run folder: `results/multiple_interfaces/2026-12-02_retest_look_ahead_fit_blind/`
  - `freeze.json`, `inputs/manifest.json`, `format_check.json`, `outputs_manifest.json`
  - `scores/per_row.csv` (every row and method), `scores/primary.json` (the primary rule, the secondary line, what the fits drew), `scores/reading.json` (activity 38's readings for the look-ahead pair), `scores/reading_committed.json` (the repeat), `scores/reading.txt`
  - `inputs.tar.gz`, `maps.tar.gz`, `records.tar.gz`; `fit_state.jsonl`, `look_ahead_state.jsonl` and the logs
  - `truth_scoring_only/scenes.json` (the discs); `tests/`; `throwaway/`
- Code: `experiments/retest_look_ahead_fit_blind/`
- Figures: [the two fits, paired](figures/fits_paired_by_group.png), [image error by group](figures/image_error_by_group.png)
