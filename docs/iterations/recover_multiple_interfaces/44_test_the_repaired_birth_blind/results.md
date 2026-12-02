# Results: the repaired birth's gain holds on fresh discs and carries over to separated ellipses; by the 0.5 line the repaired fit alone still does not recover the shifted groups

Run on 2 December 2026 by `investigator-claude`, under the [plan](plan.md) and after the [review](review_reviewer_claude.md).
Freeze `86a8df7de` at 17:33 UTC, scenes at 17:34, input commit with the truth hashes `b21a0ff04`, both checks passed at 17:35, runs from 17:36 to 18:02, outputs locked at `121ed0977`, scored once at 18:03.
**Every setting was fixed and pushed before any test scene existed.** Each arm ran once per row. No run failed and nothing was rerun. Nothing under `solvers/` changed.

## Answer

**Primary: "The repaired birth's gain holds on fresh discs."** All four points hold on the 360 fresh disc rows.

| Activity 42's four points, repaired fit against committed fit | Value | Limit | |
|---|---|---|---|
| 1. Gain at +1.0 and +2.0, 144 rows | **+0.219** [+0.132, +0.306] | lower end above zero | holds |
| 2. Gain on all 360 rows | **+0.133** [+0.085, +0.181] | lower end above zero | holds |
| 3. One-disc rows: all 120; worst group | −0.202; −0.000 (control) | at most +0.010; +0.020 | holds |
| 4. Control rows | −0.068 | at most +0.010 | holds |

- Mean image error falls from 0.676 to 0.542.
- **The circle match stands beside this gain:** the birth scans exact circles on scenes of exact circles, with its own code and the same physics. The repaired fit's birth uses the disc rows' own model; neither the committed fit nor any comparator does.
- **Both gains are a little smaller than in development** (+0.247 [+0.149, +0.345] and +0.148 [+0.099, +0.195]).
- **"Holds" is about our own fit only.** It is not an advantage over any comparator; that is the third part below.

**The shape reading: "The gain carries over to separated ellipses."** All four points hold on the 144 ellipse rows, whose fields come from the pixel solver on 256 × 256 cells.

| The same four points on the ellipse rows | Value | Limit | |
|---|---|---|---|
| 1. Gain at +1.0, 72 rows | **+0.235** [+0.148, +0.324] | lower end above zero | holds |
| 2. Gain on all 144 rows | **+0.130** [+0.081, +0.181] | lower end above zero | holds |
| 3. One-ellipse rows: all 48; worst group | −0.208; −0.002 (control) | at most +0.010; +0.020 | holds |
| 4. Control rows | −0.025 | at most +0.010 | holds |

- Mean image error falls from 0.704 to 0.574.
- **How much carries over, a description.** The two sets are not paired. In the same two groups the disc rows gained +0.068 in the control and +0.187 at +1.0; the ellipse rows gained +0.025 and +0.235. So at +1.0 the gain is no smaller on ellipses, and in the control it is smaller and not clear of zero on its own ([−0.035, +0.088]).
- **The one-ellipse guard holds in the control by two rows that cancel.** `g019` went from 0.302 to 1.228 and `g005` from 1.269 to 0.304. One such row is worth 0.04 on that group's mean, twice the limit.
- "Carries over" speaks for separated ellipses with a long axis 1.5 to 2 times the short one, in two groups.

**Activity 38's readings, the repaired fit and its selector side by side.** Mean image error over the 72 geometries of each group; an empty map scores 1.000.

| Group | Repaired fit | Selector on the repaired fit |
|---|---|---|
| **Discs, control** (1.001 to 1.5, 5% noise) | **Ours leads on separated discs under the wide bound.** 0.314 against 0.386, 0.509 and 0.752 | **Ours leads on separated discs under the wide bound.** 0.257 |
| **Discs, +0.5** (1.5 to 2.0) | **Ours does not recover these scenes.** 0.536, above the 0.5 line by 0.036 | **Ours leads there, but its own error rises.** 0.472 against 0.602, 0.689 and 0.832; under the 0.5 line by 0.028 |
| **Discs, +1.0** (2.0 to 2.5) | **Ours does not recover these scenes.** 0.626 | **Ours does not recover these scenes.** 0.617 |
| **Discs, +2.0** (3.0 to 3.5) | **Ours does not recover these scenes.** 0.703 | **Ours does not recover these scenes.** 0.699 |
| **Discs, noise 30%** | **Ours does not recover these scenes** (against the 5%-trained weights; the release's 30%-trained weights were not run). 0.533 | **At 30% noise, ours leads the 5%-trained weights, but its own error rises** (against the 5%-trained weights; the release's 30%-trained weights were not run). 0.467 against 0.535, 0.609 and 0.888; under the 0.5 line by 0.033 |
| **Ellipses, control** | **No advantage shown** (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders). 0.488, under the 0.5 line by 0.012; no clear difference from the April network (0.519) | **On separated ellipses under the wide bound, ours leads** (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders). 0.414 against 0.519, 0.564 and 0.756 |
| **Ellipses, +1.0** | **Ours does not recover these scenes** (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders). 0.659 | **Ours does not recover these scenes** (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders). 0.641 |

- **At +1.0 and +2.0 both of ours are ahead of all three comparators, by +0.21 to +0.30 with every interval clear of zero, on discs and on ellipses.** By the rule fixed beforehand that is not a recovery: the means are 0.62 to 0.70, above the 0.5 line.
- **Two of the five advantages turn on the 0.5 line.** The selector on the repaired fit is 0.028 under it at +0.5 and 0.033 under it at 30% noise. Above the line either would read "Ours does not recover these scenes". See "Limits".
- **"Keeps its image error": no, in any shifted group.** On discs both of ours lose in all four. On ellipses the repaired fit is unresolved and its selector loses.
- **Secondary: "The repaired birth also helps under the selector."** On the disc rows the selector on the committed fit minus the selector on the repaired fit is +0.092 [+0.048, +0.135]: 0.594 against 0.502.

![Each disc geometry under the committed fit and under the repaired fit](figures/fits_paired_discs.png)

![Each ellipse geometry under the committed fit and under the repaired fit](figures/fits_paired_ellipses.png)

![Image error of every geometry, by group and method, for both sets](figures/image_error_by_group.png)

## Settings as run

| Item | Value |
|---|---|
| Disc scenes | 72 geometries from **seed 2026120244**: 24 each with one, two and three separated discs. Radius 0.16 to 0.39 m, inside ±0.92 m, permittivity 1.001 to 1.5 as drawn, every pair at least two pixels apart. Five groups on the same geometries: control; every disc raised by 0.5, by 1.0, by 2.0; noise 30%. 5% noise elsewhere |
| Disc fields | The exact cylinder series, order 42 to 46. At most 16 draws for a separated scene |
| Ellipse scenes | 72 geometries from the same seed, stream 44: 24 each with one, two and three separated ellipses. The discs' areas, axis ratio 1.5 to 2.0, any angle, inside ±0.92 m. Two groups: control, and every body raised by 1.0; 5% noise. At most 19 draws |
| Ellipse fields | The pixel solver on 256 × 256 cells, a quarter of the release's step, with cell shares: the same solver as the selector's replay and as BIM's forward solve, which run at 64 × 64. 5 to 37 solver steps |
| Material bound | 1.0 to 5.0 for both fits, BIM, 10 updates, and both selectors |
| Committed fit | `bounded_raw`, `last_accepted`, through activity 38's runner, unchanged |
| Repaired fit | Birth `exact_or_born`, acceptance `look_ahead_no_top`, through activity 42's driver, unchanged |
| Selectors | The activity 12 rule with the April map, once on each fit's map |
| April and October networks; BIM, 10 updates | As in activity 38 |
| Pipeline | Activity 38's 94 files with their frozen hashes, driven by `experiments/test_repaired_birth_blind/pipeline.py`, one process per set |
| Resampling | 10,000 resamples of the 72 geometries, seed 20261202, in every rule |

## Before any score

- **Freeze before scenes.** `freeze.json` was pushed at `86a8df7de`; the first test scene was made after it. 108 files are hashed. Every setting block equals activity 38's freeze but for the seed.
- **The repaired change is what activity 43 judged.** 56 of 56 saved activity 43 maps were reproduced through the committed code before the freeze, all 7 first-Born first births and both rows of activity 40's weak disc among them.
- **Truth hashes before the runs.** The input commit `b21a0ff04` holds the hash of every truth file of both sets, 361 and 145 files. The scoring step checked them first.
- **The data-format check passed, before any fit.**

| Check on the disc control | Result | Limit |
|---|---|---|
| Field: series row against the pixel solver, control median | 0.017. With the row conjugated 1.31; with the receivers reversed 1.18 | 0.10 |
| April network, 24 one-disc control rows against 20 release rows | 0.324 against 0.296: +0.028 | 0.15 |
| October network, 24 one-disc control rows against 12 release rows | 0.492 against 0.425: +0.066 | 0.15 |

- **The refinement check on the ellipse rows passed, before any fit.** The rows as made at 256 × 256 against 512 × 512:

| Group | Median | Largest | Limits |
|---|---|---|---|
| Control | 0.00029 | 0.00061 | 0.00085 and 0.0034 |
| +1.0 | 0.00054 | 0.00135 | 0.00085 and 0.0034 |

- **What the limits mean.** On open circles the same solver was within 0.0018 of the exact series, and a doubling of the grid read as little as 1 part in 5.86 of the true error. The ellipse limits are the circle limits over 5.86. So the ellipse rows' error should be under 0.005 at the median and 0.02 at most, against 5% noise.
- **Twin rows, deciding nothing.** A network's error on the series row minus on the pixel solver's row: April +0.002 [−0.002, +0.005], October +0.001 [−0.001, +0.002].
- The disc field difference against the 64 × 64 pixel solver grows with the permittivity: median 0.020, 0.025 and 0.042 in the three shifted groups, largest 0.103. The pixel solver never failed.
- **The outputs were locked before the scores**: 2,664 disc maps and 1,008 ellipse maps, none missing. The tests ran again after the run: 32 pass, and nothing under the run folders of activities 38, 40, 42 and 43 was created or changed.

## The primary rule, on the disc rows

| | Committed fit | Repaired fit | Gain, with its interval |
|---|---|---|---|
| **All 360 rows** | 0.676 | 0.542 | **+0.133** [+0.085, +0.181] |
| **+1.0 and +2.0, 144 rows** | 0.884 | 0.664 | **+0.219** [+0.132, +0.306] |
| Control | 0.381 | 0.314 | +0.068 [+0.004, +0.136] |
| +0.5 | 0.610 | 0.536 | +0.074 [−0.014, +0.167] |
| +1.0 | 0.813 | 0.626 | +0.187 [+0.067, +0.301] |
| +2.0 | 0.954 | 0.703 | +0.251 [+0.145, +0.359] |
| Noise 30% | 0.620 | 0.533 | +0.087 [+0.035, +0.144] |
| One disc, 120 rows | 0.385 | 0.183 | +0.202 |
| Two discs, 120 rows | 0.760 | 0.580 | +0.181 |
| Three discs, 120 rows | 0.881 | 0.864 | +0.017 |

The lines by group and by discs are descriptions; only the first two lines and the guards are the rule.

**The guards.** The repaired fit's mean minus the committed fit's:

| | Control | +0.5 | +1.0 | +2.0 | Noise 30% | All |
|---|---|---|---|---|---|---|
| One-disc rows | −0.000 | −0.001 | −0.333 | −0.632 | −0.044 | **−0.202** |
| Control rows, every count | **−0.068** | | | | | |

- **The gain sits where the circle match is closest.** At +1.0 and +2.0 the repaired fit scores 0.161 with one disc, 0.796 with two and 1.036 with three, against the committed fit's 0.644, 0.981 and 1.026.
- **One-disc rows:** 31 of 120 got better by more than 0.02 and 4 got worse by more than 0.02. At all, 52 got better and 26 worse. The worst are at 30% noise: `g016`, 0.281 to 0.466, and `g020`, 0.287 to 0.405.
- **The hole of activity 42 did not open.** Four fresh one-disc geometries lie below 1.069, the scan's first material (1.015 to 1.046). On their eight rows in the control and at 30% noise the repaired fit's error equals the committed fit's.
- **Area error (secondary):** the gain is +0.272 [+0.191, +0.357] at +1.0 and +2.0 and +0.120 [+0.053, +0.181] on all rows. It enters no rule.
- **Rows:** 170 better, 104 worse, 86 the same.

## The shape reading, on the ellipse rows

| | Committed fit | Repaired fit | Gain, with its interval |
|---|---|---|---|
| **All 144 rows** | 0.704 | 0.574 | **+0.130** [+0.081, +0.181] |
| **+1.0, 72 rows** | 0.894 | 0.659 | **+0.235** [+0.148, +0.324] |
| Control | 0.513 | 0.488 | +0.025 [−0.035, +0.088] |
| One ellipse, 48 rows | 0.465 | 0.257 | +0.208 |
| Two ellipses, 48 rows | 0.738 | 0.600 | +0.138 |
| Three ellipses, 48 rows | 0.907 | 0.863 | +0.044 |

**The guards:** one-ellipse rows −0.002 in the control, −0.414 at +1.0, −0.208 over all 48; control rows −0.025.

- **The pattern is the discs'.** At +1.0 the repaired fit scores 0.247 with one ellipse, 0.724 with two and 1.005 with three, against the committed fit's 0.661, 0.984 and 1.037. So a body that is not a circle still gets a usable start from the scan of circles.
- **One-ellipse rows:** 15 of 48 got better by more than 0.02 and 1 got worse by more than 0.02, the control row `g019`. At all, 26 got better and 12 worse.
- **What happened on `g019`** (from its record, read after the scores): the first body was right. Then look-ahead kept a pair whose two materials ended at 4.99 and 4.96. The rule "no pair at the top of the bound" asks for 4.995 and missed it by 0.001. The selector also took that map.
- **By axis ratio**, in thirds of the geometries, a description: the gain is +0.108 at a mean ratio of 1.60, +0.098 at 1.72 and +0.184 at 1.84. It does not fall as the ellipses get longer.
- **Area error (secondary):** +0.300 [+0.194, +0.409] at +1.0 and +0.166 [+0.092, +0.239] on all rows.
- **Rows:** 76 better, 45 worse, 23 the same.
- **Under the selector, a description:** +0.085 [+0.043, +0.128] over the 144 rows; −0.023 [−0.064, +0.014] in the control and +0.194 [+0.109, +0.279] at +1.0.

## Each group

Mean image error, with the median in brackets. Lower is better. **Discs:**

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| **Repaired fit (ours)** | 0.314 (0.183) | 0.536 (0.254) | 0.626 (0.571) | 0.703 (0.949) | 0.533 (0.465) |
| **Selector on the repaired fit (ours, with the April network)** | 0.257 (0.183) | 0.472 (0.254) | 0.617 (0.571) | 0.699 (0.940) | 0.467 (0.456) |
| Committed fit | 0.381 (0.211) | 0.610 (0.440) | 0.813 (1.000) | 0.954 (1.000) | 0.620 (0.574) |
| Selector on the committed fit | 0.283 (0.211) | 0.469 (0.434) | 0.761 (0.920) | 0.948 (1.000) | 0.508 (0.491) |
| April network | 0.386 (0.347) | 0.602 (0.622) | 0.866 (0.914) | 0.981 (0.996) | 0.535 (0.497) |
| October network | 0.509 (0.456) | 0.689 (0.707) | 0.854 (0.843) | 0.912 (0.910) | 0.609 (0.575) |
| BIM, 10 updates | 0.752 (0.750) | 0.832 (0.802) | 0.920 (0.910) | 0.976 (0.984) | 0.888 (0.874) |
| *Truth cut off at 1.6 (the April network's ceiling)* | 0.000 | 0.216 | 0.516 | 0.732 | 0.000 |

**Ellipses:**

| Method | Control | +1.0 |
|---|---|---|
| **Repaired fit (ours)** | 0.488 (0.310) | 0.659 (0.635) |
| **Selector on the repaired fit (ours, with the April network)** | 0.414 (0.310) | 0.641 (0.633) |
| Committed fit | 0.513 (0.305) | 0.894 (1.000) |
| Selector on the committed fit | 0.391 (0.305) | 0.835 (0.864) |
| April network | 0.519 (0.506) | 0.870 (0.865) |
| October network | 0.564 (0.541) | 0.874 (0.875) |
| BIM, 10 updates | 0.756 (0.767) | 0.917 (0.904) |
| *Truth cut off at 1.6 (the April network's ceiling)* | 0.000 | 0.511 |

**Area error at the truth level** (secondary). Discs, then ellipses:

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| Repaired fit (ours) | 0.238 | 0.463 | 0.497 | 0.639 | 0.444 |
| Selector on the repaired fit (ours, with the April network) | 0.170 | 0.401 | 0.497 | 0.639 | 0.339 |
| Committed fit | 0.233 | 0.509 | 0.744 | 0.936 | 0.458 |
| Selector on the committed fit | 0.154 | 0.385 | 0.723 | 0.934 | 0.352 |
| April network | 0.240 | 0.543 | 0.941 | 1.000 | 0.402 |
| October network | 0.377 | 0.616 | 0.985 | 1.179 | 0.488 |
| BIM, 10 updates | 0.838 | 0.971 | 1.076 | 1.031 | 1.043 |

| Method | Control | +1.0 |
|---|---|---|
| Repaired fit (ours) | 0.417 | 0.540 |
| Selector on the repaired fit (ours, with the April network) | 0.266 | 0.536 |
| Committed fit | 0.448 | 0.840 |
| Selector on the committed fit | 0.234 | 0.823 |
| April network | 0.371 | 0.959 |
| October network | 0.445 | 1.007 |
| BIM, 10 updates | 0.842 | 1.052 |

**Absolute error norm** (diagnostic), with the norm of the truth minus the background, which the image error divides by. Discs, then ellipses:

| Method | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| *Truth's contrast norm* | 5.39 | 15.42 | 25.68 | 46.30 | 5.39 |
| Repaired fit (ours) | 1.92 | 9.28 | 17.82 | 35.85 | 3.12 |
| Selector on the repaired fit (ours, with the April network) | 1.50 | 8.26 | 17.55 | 35.66 | 2.64 |
| Committed fit | 2.37 | 10.50 | 22.68 | 45.73 | 3.73 |
| Selector on the committed fit | 1.64 | 8.11 | 21.29 | 45.48 | 2.87 |
| April network | 2.01 | 9.89 | 22.91 | 45.66 | 2.91 |
| October network | 2.51 | 11.16 | 22.07 | 41.87 | 3.13 |
| BIM, 10 updates | 4.02 | 13.07 | 24.06 | 45.33 | 4.77 |

| Method | Control | +1.0 |
|---|---|---|
| *Truth's contrast norm* | 5.14 | 25.53 |
| Repaired fit (ours) | 2.85 | 18.36 |
| Selector on the repaired fit (ours, with the April network) | 2.28 | 17.91 |
| Committed fit | 3.04 | 23.99 |
| Selector on the committed fit | 2.23 | 22.52 |
| April network | 2.72 | 22.66 |
| October network | 2.92 | 22.57 |
| BIM, 10 updates | 3.88 | 23.75 |

## The advantage rule, for the repaired fit and its selector

Comparator's image error minus ours, with the paired 95% interval over the 72 geometries. Positive favours ours. An advantage needs all three lower ends above zero and our mean below 0.5. **Discs:**

| Group | Ours | April network | October network | BIM, 10 updates | Our mean | Verdict of the rule |
|---|---|---|---|---|---|---|
| Control | Repaired fit | **+0.072 [+0.010, +0.133]** | **+0.195 [+0.126, +0.271]** | **+0.439 [+0.371, +0.502]** | 0.314 | **Advantage** |
| Control | Its selector | **+0.129 [+0.087, +0.172]** | **+0.252 [+0.197, +0.317]** | **+0.495 [+0.451, +0.538]** | 0.257 | **Advantage** |
| +0.5 | Repaired fit | +0.066 [-0.018, +0.144] | +0.152 [+0.072, +0.230] | +0.295 [+0.206, +0.382] | 0.536 | Does not recover |
| +0.5 | Its selector | **+0.130 [+0.068, +0.191]** | **+0.217 [+0.152, +0.280]** | **+0.360 [+0.284, +0.432]** | 0.472 | **Advantage** |
| +1.0 | Repaired fit | +0.240 [+0.112, +0.354] | +0.229 [+0.096, +0.347] | +0.294 [+0.164, +0.408] | 0.626 | Does not recover |
| +1.0 | Its selector | +0.249 [+0.122, +0.361] | +0.238 [+0.106, +0.355] | +0.303 [+0.175, +0.417] | 0.617 | Does not recover |
| +2.0 | Repaired fit | +0.278 [+0.170, +0.385] | +0.209 [+0.094, +0.324] | +0.273 [+0.165, +0.381] | 0.703 | Does not recover |
| +2.0 | Its selector | +0.282 [+0.174, +0.388] | +0.213 [+0.098, +0.327] | +0.277 [+0.169, +0.384] | 0.699 | Does not recover |
| Noise 30% | Repaired fit | +0.002 [-0.055, +0.058] | +0.076 [+0.009, +0.149] | +0.355 [+0.294, +0.413] | 0.533 | Does not recover |
| Noise 30% | Its selector | **+0.068 [+0.034, +0.105]** | **+0.141 [+0.088, +0.205]** | **+0.421 [+0.382, +0.458]** | 0.467 | **Advantage** |

**Ellipses** (fields from the finer pixel solver; the networks were trained on cylinders):

| Group | Ours | April network | October network | BIM, 10 updates | Our mean | Verdict of the rule |
|---|---|---|---|---|---|---|
| Control | Repaired fit | +0.030 [-0.033, +0.091] | +0.075 [+0.011, +0.137] | +0.268 [+0.193, +0.341] | 0.488 | No advantage shown |
| Control | Its selector | **+0.105 [+0.059, +0.146]** | **+0.150 [+0.098, +0.196]** | **+0.343 [+0.285, +0.396]** | 0.414 | **Advantage** |
| +1.0 | Repaired fit | +0.211 [+0.125, +0.293] | +0.215 [+0.129, +0.298] | +0.259 [+0.173, +0.343] | 0.659 | Does not recover |
| +1.0 | Its selector | +0.229 [+0.148, +0.307] | +0.233 [+0.150, +0.314] | +0.277 [+0.194, +0.358] | 0.641 | Does not recover |

- No comparator failed numerically on any row, so that rule was not used.
- Fourteen lines were possible; five are an advantage. No correction for their number was planned.
- **The repaired fit's control lead over the April network is narrow**: +0.072 [+0.010, +0.133]. The plan expected "no advantage shown" there.
- **At +2.0 the repaired fit is level with the clamp line.** A perfect shape under the April network's ceiling would score 0.732 there; the repaired fit scores 0.703 (the line minus ours: +0.029 [−0.082, +0.138]). At +1.0 the line is 0.516 and the repaired fit 0.626.

**The selector adds to its own fit in every group.** The repaired fit's error minus its selector's, discs: +0.056 [+0.024, +0.094] Control; +0.064 [+0.026, +0.113] +0.5; +0.009 [+0.002, +0.019] +1.0; +0.004 [+0.001, +0.007] +2.0; +0.066 [+0.031, +0.107] Noise 30%. Ellipses: +0.075 [+0.041, +0.112] Control; +0.018 [+0.006, +0.033] +1.0.

**Why the selector adds little from +1.0 up** (counted after the scores, from `per_row.csv`; the [results review](review_results_reviewer_claude.md) found it and I recounted it). The selector's April map scores exactly as the April network's does. On the disc rows:

| Group | Rows where the April map beats the repaired fit's | Rows where the selector took the April map | Gain per row taken | Gain on the mean with a perfect choice | Gain on the mean as taken |
|---|---|---|---|---|---|
| Control | 19 | 11 | +0.370 | +0.072 | +0.056 |
| +0.5 | 28 | 12 | +0.386 | +0.115 | +0.064 |
| +1.0 | 23 | 11 | +0.060 | +0.095 | +0.009 |
| +2.0 | 33 | 12 | +0.023 | +0.054 | +0.004 |
| Noise 30% | 32 | 23 | +0.206 | +0.088 | +0.066 |

- **From +1.0 up the April map is the better one more often than in the control, not seldom.**
- **The selector takes it about as often as in the control, but mostly where it is only a little better.**
- **So it misses most of the gain there was**: +0.009 of +0.095 at +1.0 and +0.004 of +0.054 at +2.0. The three worst maps are among the misses.
- On the ellipse rows at +1.0 it is the same: the April map is better on 24 rows and taken on 11, for +0.018 of a possible +0.066.

## Keeps its image error?

Change from the control, paired by geometry. "Keeps" needs an upper end of at most 0.10; "loses" a lower end above 0.10. The change of the absolute error norm stands beside it. **Discs:**

| Method | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|
| **Repaired fit** | +0.223 [+0.144, +0.307] **loses**; norm +7.36 | +0.312 [+0.210, +0.428] **loses**; norm +15.90 | +0.389 [+0.291, +0.494] **loses**; norm +33.93 | +0.219 [+0.187, +0.252] **loses**; norm +1.20 |
| **Its selector** | +0.215 [+0.151, +0.282] **loses**; norm +6.76 | +0.360 [+0.259, +0.475] **loses**; norm +16.05 | +0.442 [+0.346, +0.543] **loses**; norm +34.16 | +0.210 [+0.179, +0.242] **loses**; norm +1.14 |
| April network | +0.216 [+0.164, +0.265] loses; norm +7.88 | +0.480 [+0.427, +0.527] loses; norm +20.90 | +0.595 [+0.550, +0.635] loses; norm +43.65 | +0.149 [+0.124, +0.175] loses; norm +0.90 |
| October network | +0.180 [+0.104, +0.247] loses; norm +8.66 | +0.346 [+0.277, +0.409] loses; norm +19.56 | +0.403 [+0.340, +0.462] loses; norm +39.36 | +0.100 [+0.077, +0.123] unresolved; norm +0.63 |
| BIM, 10 updates | +0.079 [+0.049, +0.112] unresolved; norm +9.05 | +0.167 [+0.139, +0.196] loses; norm +20.04 | +0.224 [+0.207, +0.239] loses; norm +41.31 | +0.135 [+0.117, +0.157] loses; norm +0.74 |

**Ellipses:**

| Method | +1.0 |
|---|---|
| **Repaired fit** | +0.171 [+0.085, +0.258] **unresolved**; norm +15.51 |
| **Its selector** | +0.227 [+0.145, +0.312] **loses**; norm +15.63 |
| April network | +0.351 [+0.321, +0.381] loses; norm +19.94 |
| October network | +0.310 [+0.276, +0.345] loses; norm +19.66 |
| BIM, 10 updates | +0.161 [+0.133, +0.190] loses; norm +19.87 |

**Nothing of ours keeps.** The repaired fit's rise is smaller than the committed fit's (for example +0.312 against +0.432 at +1.0 on discs), and it is still a rise.

## The repeat: the committed fit and its selector

Read by the same code. **It enters no headline, and none of the answer or the conclusions.** Mean image error; the reading; the difference from the April network. Discs:

| Group | Committed fit | Selector on the committed fit |
|---|---|---|
| Control | 0.381; no advantage shown; against the April network +0.005 [-0.070, +0.077] | 0.283; ours leads on separated discs under the wide bound; against the April network +0.103 [+0.056, +0.149] |
| +0.5 | 0.610; ours does not recover these scenes; against the April network -0.008 [-0.105, +0.084] | 0.469; ours leads there, but its own error rises; against the April network +0.132 [+0.065, +0.195] |
| +1.0 | 0.813; ours does not recover these scenes; against the April network +0.053 [-0.031, +0.138] | 0.761; ours does not recover these scenes; against the April network +0.105 [+0.026, +0.183] |
| +2.0 | 0.954; ours does not recover these scenes; against the April network +0.027 [-0.018, +0.081] | 0.948; ours does not recover these scenes; against the April network +0.033 [-0.012, +0.086] |
| Noise 30% | 0.620; ours does not recover these scenes (against the 5%-trained weights; the release's 30%-trained weights were not run); against the April network -0.085 [-0.150, -0.022] | 0.508; ours does not recover these scenes (against the 5%-trained weights; the release's 30%-trained weights were not run); against the April network +0.027 [-0.014, +0.069] |

Ellipses:

| Group | Committed fit | Selector on the committed fit |
|---|---|---|
| Control | 0.513; ours does not recover these scenes (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders); against the April network +0.005 [-0.074, +0.079] | 0.391; on separated ellipses under the wide bound, ours leads (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders); against the April network +0.128 [+0.085, +0.166] |
| +1.0 | 0.894; ours does not recover these scenes (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders); against the April network -0.024 [-0.091, +0.046] | 0.835; ours does not recover these scenes (on ellipses; fields from the finer pixel solver; the networks were trained on cylinders); against the April network +0.035 [-0.028, +0.100] |

## By the number of bodies

A description; no interval was planned for it. Mean image error over the 24 geometries of each count. Discs:

| Group | Bodies | Repaired fit | Its selector | Committed fit | Its selector | April | October | BIM, 10 updates |
|---|---|---|---|---|---|---|---|---|
| Control | 1 | 0.128 | 0.128 | 0.128 | 0.128 | 0.324 | 0.492 | 0.752 |
| Control | 2 | 0.213 | 0.188 | 0.366 | 0.279 | 0.357 | 0.444 | 0.762 |
| Control | 3 | 0.599 | 0.455 | 0.649 | 0.442 | 0.477 | 0.590 | 0.743 |
| +0.5 | 1 | 0.139 | 0.139 | 0.140 | 0.140 | 0.417 | 0.511 | 0.757 |
| +0.5 | 2 | 0.592 | 0.460 | 0.834 | 0.599 | 0.631 | 0.745 | 0.857 |
| +0.5 | 3 | 0.877 | 0.816 | 0.856 | 0.670 | 0.757 | 0.810 | 0.880 |
| +1.0 | 1 | 0.133 | 0.133 | 0.466 | 0.425 | 0.757 | 0.817 | 0.833 |
| +1.0 | 2 | 0.711 | 0.699 | 0.930 | 0.853 | 0.896 | 0.835 | 0.958 |
| +1.0 | 3 | 1.034 | 1.018 | 1.043 | 1.006 | 0.945 | 0.911 | 0.967 |
| +2.0 | 1 | 0.190 | 0.190 | 0.822 | 0.821 | 0.965 | 0.949 | 0.959 |
| +2.0 | 2 | 0.880 | 0.876 | 1.033 | 1.023 | 0.990 | 0.870 | 0.993 |
| +2.0 | 3 | 1.039 | 1.031 | 1.008 | 1.001 | 0.988 | 0.918 | 0.976 |
| Noise 30% | 1 | 0.327 | 0.325 | 0.371 | 0.348 | 0.459 | 0.590 | 0.870 |
| Noise 30% | 2 | 0.501 | 0.475 | 0.639 | 0.535 | 0.535 | 0.573 | 0.908 |
| Noise 30% | 3 | 0.771 | 0.601 | 0.850 | 0.640 | 0.610 | 0.663 | 0.886 |

Ellipses:

| Group | Bodies | Repaired fit | Its selector | Committed fit | Its selector | April | October | BIM, 10 updates |
|---|---|---|---|---|---|---|---|---|
| Control | 1 | 0.267 | 0.267 | 0.269 | 0.235 | 0.435 | 0.490 | 0.757 |
| Control | 2 | 0.476 | 0.423 | 0.492 | 0.391 | 0.499 | 0.546 | 0.754 |
| Control | 3 | 0.721 | 0.550 | 0.778 | 0.546 | 0.622 | 0.654 | 0.758 |
| +1.0 | 1 | 0.247 | 0.247 | 0.661 | 0.628 | 0.791 | 0.801 | 0.856 |
| +1.0 | 2 | 0.724 | 0.692 | 0.984 | 0.891 | 0.872 | 0.872 | 0.924 |
| +1.0 | 3 | 1.005 | 0.983 | 1.037 | 0.985 | 0.946 | 0.948 | 0.972 |

- **One body: the repaired fit is far ahead of every comparator in every group**, on discs (0.13 to 0.33) and on ellipses (0.27 and 0.25).
- **Two bodies:** it gains in every group, and stays above 0.5 outside the two controls.
- **Three bodies at +1.0 and +2.0 are unsolved.** Both fits are near or above an empty map; the October network is the lowest there on discs.

## What the fits drew

From their own records. Diagnostics.

| | Committed fit, discs | Repaired fit, discs | Committed fit, ellipses | Repaired fit, ellipses |
|---|---|---|---|---|
| Rows with no body kept | 126 of 360 | 42 | 46 of 144 | 14 |
| One, two, three bodies | 152, 57, 25 | 174, 105, 39 | 59, 29, 10 | 58, 48, 24 |
| First body inside a true body | 157 | 299 | 67 | 121 |
| Maps worse than an empty map | 44 | 35 | 21 | 17 |
| Work units | 110,049 | 151,210 | 47,603 | 66,133 |
| Seconds, summed over the rows | 3,015 | 6,499 | 1,369 | 2,834 |

- **The birth lands inside a true body on 299 of 360 disc rows and on 121 of 144 ellipse rows**, against 157 and 67 for the committed fit. On ellipses that share, 84%, is the discs' 83%.
- **Births of the repaired fit.** Discs: 658 by the exact scan and 349 by the first-Born disc; the first body is first-Born on 10 rows. Ellipses: 264 and 143; 5 rows.
- **Pairs.** Discs: 245 tried, 60 kept, 8 refused at the top of the bound. Ellipses: 89 tried, 28 kept, 2 refused.
- **The repaired fit costs about 1.4 times the committed fit's work**, and twice its time.

**The wrong maps that remain** (counted after the scores, from the records and `per_row.csv`):

- **Rows with a kept pair.** Discs: 60, of which 38 are better than the committed fit and 22 worse; 15 are worse than an empty map, 7 of them at +2.0. Ellipses: 28, of which 15 are better and 13 worse; 12 are worse than an empty map, 9 of them at +1.0.
- **The three worst disc maps** score 3.35, 2.28 and 2.19 (`g067` and `g047` at +1.0, `g051` at +2.0). Each holds a body whose material ended at 5.0, the top of the bound. Two of them kept no pair, so the rule against pairs at the top does not reach them.
- **The selector does not catch them**: on all three it took the repaired fit's map.
- **Fits with a material at 4.99 or more:** 11 of 360 on discs and 3 of 144 on ellipses, from the records. On the maps themselves it is 11 and 2: `g019`'s body at 4.994 covers no grid node, and its map's largest value is 4.964.

**The selectors chose** the committed fit's map on 55, 43, 36, 49 and 42 of the 72 rows of the five disc groups, and the repaired fit's map on 61, 60, 61, 60 and 49. On ellipses: 52 and 38; 55 and 61.

## Report items carried from activity 38

On the disc rows unless said otherwise.

- **Clamp line.** A perfect shape under the April network's ceiling of 1.6 would score 0.216, 0.516 and 0.732 in the three permittivity groups, and 0.511 on ellipses at +1.0.
- **Pairs closer than 0.08 m**, which the fit cannot draw apart: 4 of the 48 geometries of several discs. In the control, on those four and on the other 44: repaired fit 0.657 and 0.383; its selector 0.574 and 0.299; April network 0.457 and 0.413; October network 0.586 and 0.511; BIM, 10 updates, 0.710 and 0.756. Four scenes settle nothing. On ellipses: 2 of 48.
- **Near-invisible discs.** 16 control geometries hold a disc below 1.05. On them and on the other 56: repaired fit 0.370 and 0.297; its selector 0.314 and 0.241; April network 0.472 and 0.361; October network 0.678 and 0.460; BIM, 10 updates, 0.754 and 0.752. A description, with no interval.
- **Area error with every disc counted**, control: selector on the repaired fit 0.201, repaired fit 0.283, April network 0.355, October network 0.638, BIM, 10 updates, 1.632.
- **The fit's own starting limit** no longer binds the repaired fit in air: the exact scan starts a body at any of 24 materials up to 5.0.
- **The bound's top.** The committed fit's maps reach 5.0 in three of the five disc groups, the repaired fit's in two (+1.0 and +2.0).
- **No "no inverse crime" line for the disc rows.** Fields come from the exact series and the fits solve with boundary elements, but the repaired fit's birth scans that same series for one disc. The ellipse rows are the only measure of how much that helps: there the gain is as large at +1.0.

## Checks and failures

- **3,672 maps, every one written**: 2,664 for the discs and 1,008 for the ellipses. No row was run twice; each fit's state file holds one start and one end.
- **No numerical failure.** BIM's largest forward solve took 79 steps on discs and 70 on ellipses; the replay's 120 and 34; the field check's 126. The limit is 4,000.
- **Fits.** 1,008 in the main run, all with a record. With the 56 test fits and the 42 throwaway fits this activity used **1,106, as planned**, of the coordinator's 1,150. The investigation stands at 11,377.
- **Time.** With ten workers the committed fit took 5.3 minutes on the discs and 2.6 on the ellipses; the repaired fit 11.0 and 4.9.
- **Ten workers, not six.** The plan's command lines say six; the commands in `freeze.json` say `--workers N`. The launcher [`main_run.sh`](../../../../results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind/main_run.sh), written before any score, used ten for each fit arm.
- **What settles that the count cannot change a map:** each fit runs on one thread, and no fit path sets a wall-time limit. **The reproduction did not test it.** Its first 24 rows ran with six workers and its other 32 with eight; the 24 were kept, not run again.
- **Tests.** 32 pass, before the freeze and again after the run.
- **The figure script was written after the freeze**, as the plan allows. One figure's footnote was cut off and was fixed.
- **Made after the scores, and marked so above:** what happened on ellipse row `g019`; the counts under "The wrong maps that remain"; the table under "Why the selector adds little from +1.0 up"; and the resampled means under "Limits".
- **Changed after the [results review](review_results_reviewer_claude.md)** (`reviewer-claude`, verdict: fix): wording and numbers only. No run, no score, no figure and no frozen file changed. Each change is listed under that review.
- **Changed once more after the review of the final summary** ([review](../30_summarise_innovation_and_advantages/review_reviewer_claude.md), finding 2): conclusion item 3 now carries the circle match and the ellipse control's reading. Wording only.

## Against what the plan expected

| Expectation | Outcome |
|---|---|
| The gains clear zero and are smaller than in development | Yes: +0.219 and +0.133 against +0.247 and +0.148 |
| The one-disc guard is the point that can fail | It held on discs with room: no group above −0.000. On ellipses it held in the control by two rows that cancel |
| The repaired fit alone reads "does not recover" in every shifted group | Yes, in all four disc groups and at +1.0 on ellipses |
| "No advantage shown" for the repaired fit in the control | No: on discs it leads, narrowly. On ellipses no advantage is shown |
| Its selector leads in the control, and sits near the 0.5 line at +0.5 | Yes: 0.257, and 0.472 at +0.5 |
| Its selector does not recover at 30% noise | No: 0.467, and it leads the 5%-trained weights |
| The gain stays under the selector | Yes: +0.092 [+0.048, +0.135] |
| The ellipses: no expectation | The gain carries over |

## Limits

- **The change was chosen on open rows.** Development picked it on activity 38's rows, and activity 40's rows showed the fault it repairs. The fresh disc rows differ from both by the draw only.
- **The circle match, on the five disc groups.** The repaired birth uses those rows' own model. The ellipse rows speak to it for ellipses of ratio 1.5 to 2, in two groups. Other shapes, touching bodies and +2.0 on ellipses stay untested.
- **The ellipse fields are not exact.** Their error is held under limits fixed beforehand, on circles and by a doubling of the grid.
- **The ellipse fields come from the same solver as the selector's replay and as BIM's forward solve**: the same class and kernel, at a quarter of their step, with cell shares in place of one value per node. The networks were trained on data of that solver. So any leaning is towards the pixel methods.
- **That shared solver reaches one of ours.** The selector chooses its map on the ellipse rows by a replay through that solver, at 64 × 64, and the selector on the repaired fit gives the only advantage on ellipses. Both maps it compares go through the same replay, so I claim no lean in its favour; the reader should know the link.
- **No release reference exists for ellipses.** The network part of the data-format check cannot be made for them, and the networks were trained on cylinders. The ellipse control is not inside their training distribution.
- **A gain over our own fit is not an advantage.** Only activity 38's rule speaks about the networks and BIM.
- **A small true gain can be missed, on the ellipse rows above all.** With two rows per geometry a true gain of 0.05 would show about one time in six. That bears on three lines of the ellipse control: the gain of +0.025 [−0.035, +0.088], the selector line's −0.023 [−0.064, +0.014], and "no advantage shown" for the repaired fit. None of them reads "no gain".
- **The 0.5 line decides the dense readings, and two of the five advantages.** At +1.0 and +2.0 ours leads every comparator and reads "does not recover". Three disc lines sit near the line:
  - the repaired fit at +0.5, 0.536: 0.036 above it, so "does not recover";
  - the selector on the repaired fit at +0.5, 0.472: 0.028 under it, an advantage;
  - the selector on the repaired fit at 30% noise, 0.467: 0.033 under it, an advantage.
- **Above the line either advantage would read "Ours does not recover these scenes".** The plan said beforehand that the +0.5 line could fall on either side.
- **For scale, the resampled means of those three**, 10,000 resamples of the geometries. **Made after the scores; a description:** 0.536 [0.438, 0.637], 0.472 [0.389, 0.556] and 0.467 [0.432, 0.505]. All three intervals hold the line, the third only just.
- **A fourth line is near it and is no advantage either way:** the repaired fit on the ellipse control, 0.488, 0.012 under the line ([0.416, 0.563], also made after the scores). Above it the reading would be "does not recover" in place of "no advantage shown".
- **The guards are exacting, and one held by luck.** One row of 24 moves a group's one-body mean by 0.04. On ellipses a wrong pair on one control row was offset by another row.
- **Wrong maps remain.** 35 of the 360 disc maps and 17 of the 144 ellipse maps of the repaired fit are worse than an empty map, and the selector does not catch the worst.
- **Three dense bodies are unsolved.**
- **A driver change.** The fit of one body, its work allowance and the gain thresholds live in `solvers/`, unchanged.
- **Separated bodies, simulated, one transmitter, one frequency.**
- **The noise group ran the 5%-trained weights.** The October release's 30%-trained weights were not run.
- **The wide bound is one value, 1.0 to 5.0.**
- The splits by group, by bodies, by axis ratio and by kept pairs are descriptions outside the planned comparisons.
- Every limit of the [activity 38 results](../38_test_the_fit_off_the_training_distribution/results.md) holds here too.

## What this adds up to

1. **The repaired birth's gain holds on fresh discs**: +0.133 [+0.085, +0.181] on all rows and +0.219 [+0.132, +0.306] at +1.0 and +2.0, with both guards. The circle match stands beside it: the birth scans exact circles on scenes of exact circles.
2. **The gain carries over to separated ellipses, so it is not only the circle match**: +0.130 [+0.081, +0.181] on all rows and +0.235 [+0.148, +0.324] at +1.0, with both guards. That speaks for ellipses of the discs' areas with a long axis 1.5 to 2 times the short one, in two groups. The control part alone is not shown: +0.025 [−0.035, +0.088]. A scan of circles gives a body that is not a circle a start the fit can use: the first body lands inside a true ellipse on 84% of the rows.
3. **Inside the training range the repaired fit now leads on separated discs by itself**: 0.314 against the April network's 0.386, narrowly. With the selector it is 0.257. The circle match stands beside it: the birth scans exact circles on scenes of exact circles. On the ellipse control, the only measure of how much that helps, the fit alone shows no advantage: 0.488 against 0.519, +0.030 [−0.033, +0.091].
4. **Above the training range it leads every comparator and still does not recover the scenes by the 0.5 line.** At +1.0 and +2.0 it scores 0.63 and 0.70 against 0.85 to 0.98. What holds the mean up is two and three bodies: one disc scores 0.13 to 0.19 there.
5. **The gain stays under the selector**: +0.092 [+0.048, +0.135] on discs, where the circle match stands beside it. At 30% noise the selector on the repaired fit leads the 5%-trained weights at 0.467, which is 0.033 under the 0.5 line.
6. **What is still wrong.** Three dense bodies; maps with a body at the top of the bound, which neither the pair rule nor the selector catches; one-body guards that a single wrong pair can break; and a selector that from +1.0 up takes little of what the April map could give.

Not started, for the coordinator to decide:

- **Whether the repaired birth now goes towards `solvers/`.** It is general in form: an exact scan beside the first-Born disc, with no constant fitted to these scenes. Its gain held on fresh discs and carried over to separated ellipses. It is a driver change today.
- **A rule for a body that ends at the top of the bound**, beyond pairs. That would be a new method: development on open rows first, then another fresh seed.
- **A stopping rule made for several bodies**, which activity 39 already named. Two and three dense bodies are where the mean stays above 0.5.
- Whether the summary should now carry the repaired fit's lines.

## Evidence

- Plan, plan review, results review: [plan.md](plan.md), [review_reviewer_claude.md](review_reviewer_claude.md), [review_results_reviewer_claude.md](review_results_reviewer_claude.md)
- Run folder: `results/multiple_interfaces/2026-12-02_test_the_repaired_birth_blind/`, with the ellipse set in the same layout under `ellipses/`
  - `freeze.json`, `inputs/manifest.json`, `inputs/truth_manifest.json`, `format_check.json`, `ellipses/refinement_check.json`, `outputs_manifest.json`
  - `scores/per_row.csv` (every row and method), `scores/primary.json` (the four points, the secondary line, what the fits drew, the report items), `scores/reading.json` (activity 38's readings for the repaired pair), `scores/reading_committed.json` (the repeat), `scores/reading.txt`
  - `inputs.tar.gz`, `maps.tar.gz`, `records.tar.gz`; `fit_state.jsonl`, `repaired_state.jsonl`, `main_run.sh`, `main_run.log` and the logs
  - `truth_scoring_only/scenes.json` (the drawn bodies); `tests/` (the reproduction, the finer solver's validation, the development replay); `throwaway/`
- Code: `experiments/test_repaired_birth_blind/`
- Figures: [discs, the two fits paired](figures/fits_paired_discs.png), [ellipses, the two fits paired](figures/fits_paired_ellipses.png), [image error by group](figures/image_error_by_group.png)
