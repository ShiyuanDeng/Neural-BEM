# Results: above the training permittivity, and at 30% noise, neither the boundary fit nor the selector keeps its image error

Run on 2 December 2026 by `investigator-claude`, under the [plan](plan.md) and after the [review](review_reviewer_claude.md).
Freeze `265435c87` at 12:46 UTC, scenes at 12:47, data-format check passed at 12:48, fits from 12:48 to 12:57, outputs locked at `3334ddb75`, scored once.
**Every setting was fixed and pushed before any test scene existed.** Each method ran once per row. No run failed and nothing was rerun. Nothing under `solvers/` changed.

## Answer

**No advantage above the training permittivity or at 30% noise, and nothing of ours keeps its image error there.** The noise group is not called "off the training distribution": the October release also has 30%-trained weights, which were not run.

| Group | Boundary fit | Selector |
|---|---|---|
| **Control** (1.001 to 1.5, 5% noise) | **No advantage shown.** 0.483; the April network leads it | **Ours leads on separated discs under the wide bound.** 0.325 against 0.358, 0.459 and 0.752 |
| **Permittivity +0.5** (1.5 to 2.0) | **Ours does not recover these scenes.** 0.644 | **Ours does not recover these scenes.** 0.508, above the 0.5 line by 0.008 |
| **Permittivity +1.0** (2.0 to 2.5) | **Ours does not recover these scenes.** 0.861 | **Ours does not recover these scenes.** 0.820 |
| **Permittivity +2.0** (3.0 to 3.5) | **Ours does not recover these scenes.** 0.952 | **Ours does not recover these scenes.** 0.949 |
| **Noise 30%** | **Ours does not recover these scenes** (against the 5%-trained weights; the release's 30%-trained weights were not run). 0.637 | **Ours does not recover these scenes** (against the 5%-trained weights; the release's 30%-trained weights were not run). 0.532 |

Mean image error over the 72 geometries of each group; an empty map scores 1.000. The noise group is read against the 5%-trained weights; the release's 30%-trained weights were not run.

- **"Keeps its image error": no, for either of ours, in any shifted group.** The selector loses in all four. The fit loses in three and is unresolved at +0.5. The April network loses in all four. The October network loses in the three permittivity groups and is unresolved at 30% noise; BIM, 10 updates, is unresolved at +0.5 and loses in the other three.
- **In the +0.5 group the selector is ahead of all three comparators** (the April network by 0.112, interval 0.061 to 0.161). Its mean is 0.508, so by the plan's rule this is not a recovery and not an advantage. I do not round it down.
- **At +1.0 and +2.0 no method recovers the scenes.** Every mean lies between 0.82 and 0.99. At +2.0 the October network leads both of ours.
- **At 30% noise both networks lead the fit** (the April network by 0.102, interval 0.051 to 0.156; the October network by 0.063, interval 0.016 to 0.111). The selector shows no clear difference from the April network there.
- **The one lead is in the control, and it is the selector's.** The fit alone is behind the April network there.
- **The fit is ahead where the scene is one disc (a description, with no interval).** Its loss is in the scenes of two and three discs, where it often keeps too few bodies or none.

![Image error of every geometry, by group and method](figures/image_error_by_group.png)

Maps of the first geometry with [one disc](figures/maps_g000.png), [two discs](figures/maps_g024.png) and [three discs](figures/maps_g048.png).

## Settings as run

| Item | Value |
|---|---|
| Scenes | 72 geometries from seed 20261202: 24 each with one, two and three separated discs. Radius 0.16 to 0.39 m, inside ±0.92 m, permittivity 1.001 to 1.5 as drawn, every pair at least two pixels apart |
| Groups | The same 72 geometries in each: control; every disc's permittivity raised by 0.5, by 1.0, by 2.0; noise 30%. 5% noise elsewhere |
| Forward model | The exact cylinder series, order 42 to 47 on these scenes. All 16 transmitters for the noise scale; transmitter 0's row is the input |
| Material bound | 1.0 to 5.0 for the fit, BIM, 10 updates, and the selector, in every group |
| Boundary fit | The committed single-view fit, `bounded_raw`, `last_accepted`, unchanged |
| Selector | The activity 12 rule on the April network's map and the fit's map, range 1.0 to 5.0 |
| April and October networks | As released, 5%-trained weights |
| BIM, 10 updates | `eispy2d`, cutoff 0.05, contrast limited to 0 to 4.0 |
| Pixel solver | 40 × 100 steps at most, for BIM, the replay and the field check |

## Before any score

- **Freeze before scenes.** `freeze.json` was pushed at `265435c87`; the first test scene was made after it. 94 code files are hashed in it.
- **The data-format check passed, before any fit.**

| Check | Result | Limit |
|---|---|---|
| Field: series row against the pixel solver, control median | 0.018. With the row conjugated 1.32; with the receivers reversed 1.11 | 0.10 |
| April network, 24 one-disc control rows against 20 release rows | 0.242 against 0.296: −0.054 | 0.15 |
| October network, 24 one-disc control rows against 12 release rows | 0.355 against 0.425: −0.071 | 0.15 |

- **Twin rows, deciding nothing.** The networks' error on the series row minus on the pixel solver's row of the same scene: April +0.004 (interval +0.001 to +0.007), October +0.002 (−0.0005 to +0.004). Exact fields cost the networks 0.007 at most, at the upper end of the April network's interval.
- The field difference grows with the permittivity: median 0.021, 0.026 and 0.044 in the three shifted groups, largest 0.106. The pixel solver never failed.

## Each group

Mean image error, with the median in brackets. Lower is better.

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| **Boundary fit (ours)** | 0.483 (0.250) | 0.644 (0.811) | 0.861 (1.000) | 0.952 (1.000) | 0.637 (0.548) |
| **Selector (ours, with the April network)** | **0.325** (0.250) | 0.508 (0.574) | 0.820 (0.938) | 0.949 (1.000) | 0.532 (0.510) |
| April network | 0.358 (0.353) | 0.620 (0.626) | 0.877 (0.912) | 0.988 (0.997) | 0.534 (0.527) |
| October network | 0.459 (0.428) | 0.734 (0.737) | 0.852 (0.823) | 0.885 (0.876) | 0.574 (0.568) |
| BIM, 10 updates | 0.752 (0.752) | 0.829 (0.813) | 0.936 (0.940) | 0.982 (0.985) | 0.895 (0.886) |
| *Truth cut off at 1.6 (the April network's ceiling)* | 0.000 | 0.246 | 0.531 | 0.737 | 0.000 |

**Area error at the truth level** (secondary):

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| Boundary fit | 0.380 | 0.555 | 0.802 | 0.945 | 0.481 |
| Selector | 0.210 | 0.424 | 0.802 | 0.945 | 0.367 |
| April network | 0.212 | 0.539 | 0.996 | 1.000 | 0.384 |
| October network | 0.334 | 0.677 | 0.966 | 1.106 | 0.467 |
| BIM, 10 updates | 0.843 | 0.963 | 1.088 | 1.029 | 1.066 |

**Absolute error norm** (diagnostic), with the norm of the truth minus the background, which the image error divides by:

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| *Truth's contrast norm* | 5.86 | 15.75 | 25.81 | 45.97 | 5.86 |
| Boundary fit | 2.93 | 11.21 | 23.96 | 45.10 | 3.85 |
| Selector | 1.94 | 8.85 | 22.91 | 44.96 | 3.19 |
| April network | 2.10 | 10.30 | 23.25 | 45.51 | 3.23 |
| October network | 2.65 | 12.14 | 22.37 | 40.61 | 3.39 |
| BIM, 10 updates | 4.35 | 13.21 | 24.57 | 45.32 | 5.23 |

## The advantage rule

Comparator's image error minus ours, with the paired 95% interval over the 72 geometries. Positive favours ours.

| Group | Ours | April network | October network | BIM, 10 updates | Our mean | Reading |
|---|---|---|---|---|---|---|
| Control | Fit | **−0.124** [−0.196, −0.055] | −0.024 [−0.095, +0.044] | +0.269 [+0.177, +0.358] | 0.483 | No advantage shown; the April network leads |
| Control | Selector | **+0.033** [+0.003, +0.060] | **+0.133** [+0.098, +0.166] | **+0.426** [+0.375, +0.474] | 0.325 | **Ours leads** on separated discs under the wide bound |
| +0.5 | Fit | −0.024 [−0.102, +0.052] | +0.090 [+0.014, +0.163] | +0.185 [+0.095, +0.274] | 0.644 | Ours does not recover these scenes |
| +0.5 | Selector | +0.112 [+0.061, +0.161] | +0.225 [+0.172, +0.278] | +0.321 [+0.254, +0.387] | 0.508 | Ours does not recover these scenes |
| +1.0 | Fit | +0.016 [−0.056, +0.090] | −0.009 [−0.087, +0.072] | +0.074 [−0.004, +0.155] | 0.861 | Ours does not recover these scenes |
| +1.0 | Selector | +0.058 [−0.010, +0.128] | +0.032 [−0.046, +0.113] | +0.116 [+0.039, +0.195] | 0.820 | Ours does not recover these scenes |
| +2.0 | Fit | +0.036 [−0.012, +0.090] | **−0.067** [−0.120, −0.010] | +0.030 [−0.020, +0.086] | 0.952 | Ours does not recover these scenes |
| +2.0 | Selector | +0.039 [−0.009, +0.093] | **−0.064** [−0.117, −0.007] | +0.033 [−0.016, +0.089] | 0.949 | Ours does not recover these scenes |
| Noise 30% | Fit | **−0.102** [−0.156, −0.051] | **−0.063** [−0.111, −0.016] | +0.259 [+0.191, +0.322] | 0.637 | Ours does not recover these scenes (against the 5%-trained weights; the release's 30%-trained weights were not run) |
| Noise 30% | Selector | +0.002 [−0.027, +0.030] | +0.042 [+0.015, +0.067] | +0.363 [+0.323, +0.403] | 0.532 | Ours does not recover these scenes (against the 5%-trained weights; the release's 30%-trained weights were not run) |

- No comparator failed numerically on any row, so that rule was not used.
- The noise group's readings are against the 5%-trained weights; the release's 30%-trained weights were not run.
- Eight shifted readings were possible and none is an advantage. No correction for their number was needed.

**The selector's +0.5 line, in full.** It is ahead of every comparator with an interval clear of zero, and its mean is 0.508. The rule's floor is 0.5, written before the run, so the reading is "does not recover". The truth cut off at 1.6 scores 0.246 there; the selector is 0.262 above that line, and the April network 0.374 above it.

**The selector adds to its own fit in every group**: the fit's error minus the selector's is +0.157 [+0.099, +0.218] in the control, +0.135 at +0.5, +0.042 at +1.0, +0.003 at +2.0 and +0.105 at 30% noise.

## Keeps its image error?

Change from the control, paired by geometry. "Keeps" needs an upper end of at most 0.10; "loses" a lower end above 0.10. The change of the absolute error norm stands beside it.

| Method | +0.5 | +1.0 | +2.0 | Noise 30% (5%-trained weights; 30%-trained not run) |
|---|---|---|---|---|
| **Boundary fit** | +0.161 [+0.075, +0.251] unresolved; norm +8.27 | +0.379 [+0.272, +0.484] **loses**; +21.02 | +0.470 [+0.372, +0.566] **loses**; +42.17 | +0.154 [+0.106, +0.201] **loses**; +0.92 |
| **Selector** | +0.183 [+0.121, +0.245] **loses**; +6.91 | +0.494 [+0.412, +0.577] **loses**; +20.97 | +0.624 [+0.559, +0.688] **loses**; +43.02 | +0.207 [+0.168, +0.245] **loses**; +1.25 |
| April network | +0.262 [+0.224, +0.300] loses; +8.21 | +0.519 [+0.486, +0.551] loses; +21.15 | +0.630 [+0.600, +0.659] loses; +43.42 | +0.176 [+0.152, +0.201] loses; +1.13 |
| October network | +0.275 [+0.228, +0.321] loses; +9.49 | +0.393 [+0.357, +0.431] loses; +19.72 | +0.426 [+0.389, +0.464] loses; +37.95 | +0.115 [+0.095, +0.136] unresolved; +0.73 |
| BIM, 10 updates | +0.077 [+0.049, +0.108] unresolved; +8.86 | +0.184 [+0.153, +0.216] loses; +20.22 | +0.230 [+0.211, +0.249] loses; +40.97 | +0.144 [+0.126, +0.163] loses; +0.87 |

- **Nothing "keeps".** BIM changes least, because it starts near an empty map.
- **The absolute norms say the same thing more plainly.** At +2.0 every method's absolute error is within 3% of the truth's own contrast norm, except the October network's (40.6 against 46.0). Nobody draws these scenes.

## Where the fit stands, by the number of discs

A description, as the plan allows; no interval was planned for it. Mean image error over the 24 geometries of each count.

| Group | Discs | Fit | Selector | April | October | BIM, 10 updates |
|---|---|---|---|---|---|---|
| Control | 1 | 0.152 | 0.152 | 0.242 | 0.355 | 0.769 |
| Control | 2 | 0.515 | 0.329 | 0.352 | 0.445 | 0.747 |
| Control | 3 | 0.782 | 0.495 | 0.481 | 0.576 | 0.740 |
| +0.5 | 1 | 0.232 | 0.193 | 0.465 | 0.553 | 0.781 |
| +0.5 | 2 | 0.749 | 0.581 | 0.672 | 0.765 | 0.838 |
| +0.5 | 3 | 0.951 | 0.751 | 0.723 | 0.883 | 0.869 |
| +1.0 | 1 | 0.591 | 0.566 | 0.790 | 0.793 | 0.858 |
| +1.0 | 2 | 0.961 | 0.895 | 0.890 | 0.839 | 0.954 |
| +1.0 | 3 | 1.032 | 0.999 | 0.952 | 0.925 | 0.995 |
| +2.0 | 1 | 0.852 | 0.851 | 0.979 | 0.877 | 0.979 |
| +2.0 | 2 | 0.995 | 0.989 | 0.990 | 0.876 | 0.979 |
| +2.0 | 3 | 1.010 | 1.008 | 0.995 | 0.901 | 0.988 |
| Noise 30% | 1 | 0.417 | 0.417 | 0.443 | 0.484 | 0.894 |
| Noise 30% | 2 | 0.651 | 0.525 | 0.519 | 0.567 | 0.891 |
| Noise 30% | 3 | 0.842 | 0.654 | 0.641 | 0.671 | 0.901 |

- **One disc: the fit is ahead in the control and at +0.5**: its error is about two thirds of the April network's in the control and half of it at +0.5. This repeats activity 34's one-cylinder finding on independent data (there 0.132 against 0.296 at 5% noise).
- **Two and three discs: the fit is behind the April network already in the control.** Activity 34's lead on release scenes of "several cylinders, none touching" (0.344 against 0.410 on 14 rows) is **not repeated** on these 48 geometries.

## What the fit drew

From its own records. Diagnostics.

| Group | Rows with no body kept | One body | Two | Three | Maps worse than an empty map |
|---|---|---|---|---|---|
| Control | 15 of 72 | 34 | 17 | 6 | 3 |
| +0.5 | 24 | 34 | 12 | 2 | 6 |
| +1.0 | 38 | 23 | 9 | 2 | 10 |
| +2.0 | 51 | 17 | 4 | 0 | 11 |
| Noise 30% | 14 | 40 | 16 | 2 | 4 |

- **The fit's failure is mostly "nothing returned".** A row with no body scores exactly 1.000. Their share grows from 15 to 51 of 72 with the permittivity.
- **Why, in the records:** 56 to 68 of the 72 runs of a group end because the next body did not lower the held-out receivers' error enough.
- **The fit's own starting limit** (review note 8). A new body starts at 2.5 or less in air, before the bound, so at +2.0 every body starts below the truth. Where the fit did keep a body at +2.0, its largest material averaged 3.69, so the refit can climb. The gain thresholds and work limits were set on scenes at 1 to 1.5.
- **The bound was not what held it.** Six fit maps reach the bound's top, 5.0: at +1.0 `g039` and `g070`; at +2.0 `g000`, `g018`, `g045` and `g062`. There the fit went past the truth (3.5 at most) to the bound. The selector kept all six.
- **The selector chose** the fit's map on 49, 42, 35, 53 and 49 of the 72 rows of the five groups. At +2.0 both maps are near empty, and the choice hardly matters.

## Report items from the review

- **Clamp line.** The April network cannot exceed 1.6. A perfect shape under that ceiling would score 0.246, 0.531 and 0.737 in the three permittivity groups. At +1.0 and +2.0 nobody leads that network, so no lead needs this caveat. At +0.5 its error of 0.620 is 0.374 above the line: most of its loss there is shape, not the clamp.
- **Pairs closer than 0.08 m**, which the fit cannot draw apart: 4 of the 48 geometries of several discs. In the control, on those four and on the other 44: fit 0.550 and 0.657; selector 0.500 and 0.404; April network 0.438 and 0.415; October network 0.526 and 0.509; BIM, 10 updates, 0.754 and 0.742. Four scenes settle nothing either way.
- **Near-invisible discs.** 13 control geometries hold a disc below 1.05. The fit scores 0.425 on them and 0.495 on the others; the April network 0.355 and 0.359. No sign here that they tilt the control.
- **Area error with every disc counted.** Control: selector 0.260, April network 0.324, fit 0.401, October network 0.772. The October network draws weak discs poorly; the truth-level reading (0.334) hides that.
- **No inverse crime.** Fields from the exact series; the fit solves with boundary elements; BIM and the replay with the pixel solver. Two leanings remain: the scenes are true circles, the fit's own shape class; and the pixel methods meet exact fields, which the twin rows show costs the networks 0.004 on average and 0.007 at the upper end.

## Control diagnostics: the locked activity 12 package

Outside every rule. It knows the range 1 to 1.5.

| Method | Wide bound | Locked range | Wide minus locked |
|---|---|---|---|
| Boundary fit | 0.483 | 0.463 | +0.020 [−0.002, +0.060] |
| Selector | 0.325 | 0.318 | +0.007 [+0.001, +0.018] |
| BIM, 10 updates | 0.752 | 0.752 | 0.000 |

**Knowing the range is worth little here.** So the fit's distance from the April network in the control is not a cost of the wide bound.

## Checks and failures

- **2,160 maps, every one written**: 432 each for the fit, the selector, BIM and the two networks (the five groups and the control variants). No row was run twice.
- **No numerical failure**: BIM's largest forward solve took 74 steps, the replay's 30, the field check's 75. The limit is 4,000.
- **Fits.** 432, all with a record. Median 5.8 s, longest 27.2 s, 0.5 GiB each; about 9 minutes with six workers. With the 18 throwaway fits this activity used **450 fits, the whole budget**. The investigation stands at 5,603.
- **Tests.** 27 pass, among them: the noise equals the activity 06 rule exactly; every entry but the field is byte-identical to an activity 06 export; the four runners reproduce saved activity 12 maps.
- **A fault in the figure, left as it is.** In the +1.0 panel one fit dot (1.65) sits under the printed mean. The figure script is hashed in the freeze.

## Limits

- **Separated discs only.** Half of the release's scenes have touching cylinders, where the fit loses. Nothing here speaks to them.
- **Simulated fields, one transmitter, one frequency, true circles.**
- **Two shift directions.** Count, size, shape and layout were not shifted; their training ranges are not in the checkout.
- **The noise group ran the 5%-trained weights.** The October release's 30%-trained weights were not run.
- **The wide bound is one value, 1.0 to 5.0.** The locked-range diagnostic suggests it mattered little in the control.
- **The control's size and position ranges were measured on 64 open test scenes.** The network check supports them; it cannot resolve a difference under about 0.12.
- **Whether the release draws its truth maps by "grid node inside the disc"** is not known here.
- **The fit's settings were made for permittivity 1 to 1.5.** A "does not recover" at +1.0 and +2.0 is a statement about the fit as committed, not about boundary fits in general.
- The by-discs split and "what the fit drew" are descriptions outside the planned comparisons.

## What this adds up to

1. **"Robustness off the training distribution" is tested and not supported.** The summary's "Possible, not tested" line can be closed with that. By the planned readings: neither of ours keeps its image error in any shifted group, and neither recovers there (means 0.508 to 0.952). The noise group is read against the 5%-trained weights; the release's 30%-trained weights were not run; it is not a test off the October release's training distribution.
2. **The selector's activity 12 lead repeats on independent data**, inside the training ranges and for separated discs: 0.325 against 0.358 for the April network. Every interval is clear of zero, but that one thinly: +0.033 with a lower end of +0.003. This is a second cohort, 72 scenes, with fields from another solver.
3. **The fit alone does not lead on separated discs in general.** It is ahead on one disc (a description, with no interval). With two or three it is behind the April network, mostly by returning too few bodies or none.
4. **At +1.0 and +2.0 the fit's first body is not kept on 38 and 51 of 72 rows.** The records show why the runs stop: too little gain on the held-out receivers. They do not isolate a cause. Where a body was kept at +2.0 it did climb, to 3.69 on average and to 5.0 on four rows, so the starting value alone is not shown to be it. The cause is left open here; activity 39 looks for it.

Not started, for the coordinator to decide: a start for dense bodies (the legacy work used a damped start for them); the same test with the 30%-trained weights, which needs the user; closing the summary's line.

## Evidence

- Plan, review: [plan.md](plan.md), [review_reviewer_claude.md](review_reviewer_claude.md)
- Run folder: `results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/`
  - `freeze.json`, `control_ranges.json`, `acquisition.json`, `format_check.json`, `outputs_manifest.json`
  - `scores/per_row.csv` (every row and method), `scores/reading.json` (the rules' readings and the report items), `scores/reading.txt`
  - `inputs.tar.gz`, `maps.tar.gz`, `records.tar.gz`; `fit_state.jsonl` and the logs
  - `truth_scoring_only/scenes.json` (the discs); `worst_cases/`; `throwaway/`
- Code: `experiments/test_off_distribution_cylinders/`
- Figures: [image error by group](figures/image_error_by_group.png), maps of [g000](figures/maps_g000.png), [g024](figures/maps_g024.png), [g048](figures/maps_g048.png)
