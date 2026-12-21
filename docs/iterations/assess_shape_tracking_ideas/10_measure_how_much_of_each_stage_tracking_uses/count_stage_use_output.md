# Activity 10: stage use of the tracking fits, counted from saved records

Written by `count_stage_use.py`. Definitions: [plan.md](plan.md). Area errors and their changes are in percent; "noisy" is 1% noise, draw 0.

## Records read

- Contrast 4 tracking fits that ran: 70 (28 from 07, 42 from 09; 19 of them 09 forecasts).
- Unavailable (no fit ran, missing predecessor): 07 d0 hook 4 previous, 07 d0 hook 5 previous, 09 d0 asymmetric 4 previous, 09 d0 asymmetric 5 forecast, 09 d0 asymmetric 5 previous.
- Kept records used. Sequence slots with a first try kept beside them (8; the first try is not counted): 07 clean c_shape frame 5 previous, 07 clean hook frame 3 previous, 07 clean hook frame 4 previous, 07 clean hook frame 5 previous, 07 d0 asymmetric frame 5 previous, 07 d0 hook frame 3 previous, 07 d0 hook frame 4 previous, 07 d0 hook frame 5 previous. Four more first tries in 07 are of `plot/` records, which are not tracking fits and are not read.
- Limits read from the records against the code (entry `full` at `full_1_M11`, M as named, K_geometry 192, quota 1500 for bands 11/15/19 and 304 after, cap 13412, wall 120 s, trace rows = entry + accepted steps, last trace row = record area error): 0 mismatches.
- GPU alone: 41 of 52 tracked fits; seconds only from these.

Fits by group:

| | clean 5° | clean 15° | clean 45° | noisy 5° | noisy 15° | noisy 45° |
|---|---|---|---|---|---|---|
| tracked | 15 | 16 | 0 | 12 | 9 | 0 |
| missed | 0 | 2 | 7 | 0 | 0 | 3 |
| no usable state | 0 | 0 | 2 | 0 | 3 | 1 |

## What ended each tracking fit

| group | data | outcome | fits |
|---|---|---|---|
| missed | clean | COMPLETED_SCHEDULE | 1 |
| missed | clean | NUMERICAL_FAILURE | 5 |
| missed | clean | TRIAL_WALL_LIMIT | 3 |
| missed | d0 | NUMERICAL_FAILURE | 2 |
| missed | d0 | TRIAL_WALL_LIMIT | 1 |
| no usable state | clean | COMPLETED_SCHEDULE | 2 |
| no usable state | d0 | COMPLETED_SCHEDULE | 3 |
| no usable state | d0 | TRIAL_WALL_LIMIT | 1 |
| tracked | clean | COMPLETED_SCHEDULE | 27 |
| tracked | clean | TRIAL_WALL_LIMIT | 4 |
| tracked | d0 | COMPLETED_SCHEDULE | 1 |
| tracked | d0 | NOISE_DISCREPANCY_REACHED | 20 |

## What a stage costs, from the ledger

- One forward batch (all frequencies) is {19: 485} units.
- A stage with 0 accepted steps cost 57 (285) units, median (max), over 89 stages. (units, candidates tried): {(19, 0): 1, (57, 0): 78, (58, 0): 3, (76, 1): 4, (172, 6): 1, (285, 12): 2}.
- Stages that returned normally with every candidate accepted cost 57 + 57 × steps units: 248 of 248 such stages fit that rule.
- "No decreasing step" ended 298 stages. In 287 of them no candidate was evaluated after the last accepted step: every proposed step was under the relative step tolerance (1e-7), so the stage had in effect converged. The other 11 rejected 21 (31) candidates, median (max).
- "Unit quota" ended 131 stages, all with quota [304]; their accepted steps: {0: 2, 1: 2, 2: 40, 3: 38, 4: 49}.

## Q2. Use per stage, tracked fits

#### Clean, all step sizes

31 fits.

| stage | quota | entered | skipped: fit ended | skipped: not released | 0 steps | steps, median (max) | limit | units, median (max) | seconds, median (max), GPU alone | rejected trials, median (max) | stops |
|---|---|---|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 1500 | 31 | 0 | 0 | 0 | 5 (16) | 22 | 342 (1178) | 4.1 (20.9) | 0 (23) | no decreasing step 31 |
| full_2_M15 | 1500 | 31 | 0 | 0 | 0 | 3 (6) | 22 | 228 (741) | 2.2 (20.9) | 0 (27) | no decreasing step 30, gradient tolerance 1 |
| full_3_M19 | 1500 | 31 | 0 | 0 | 0 | 3 (22) | 22 | 228 (1311) | 1.7 (67.3) | 0 (22) | no decreasing step 30, step limit 1 |
| full_4_M25 | 304 | 31 | 0 | 0 | 0 | 3 (4) | 22 | 228 (285) | 1.9 (172.0) | 0 (1) | no decreasing step 25, unit quota 4, gradient tolerance 1, 120 s wall 1 |
| full_5_M31 | 304 | 30 | 1 | 0 | 1 | 3 (4) | 22 | 266 (285) | 2.1 (6.9) | 0 (4) | unit quota 15, no decreasing step 12, gradient tolerance 2, 120 s wall 1 |
| full_6_M37 | 304 | 29 | 2 | 0 | 0 | 3 (4) | 22 | 285 (285) | 2.5 (12.5) | 3 (9) | unit quota 22, no decreasing step 6, loss below 1e-14 1 |
| full_7_M43 | 304 | 29 | 2 | 0 | 1 | 2 (4) | 22 | 285 (285) | 2.7 (13.6) | 5 (6) | unit quota 24, loss below 1e-14 5 |
| full_8_M49 | 304 | 18 | 2 | 11 | 0 | 2 (4) | 22 | 285 (285) | 2.9 (17.6) | 6 (9) | unit quota 16, loss below 1e-14 2 |
| full_9_M55 | 304 | 8 | 2 | 21 | 1 | 2 (4) | 22 | 285 (285) | 3.8 (19.2) | 6 (12) | unit quota 7, loss below 1e-14 1 |
| full_10_M61 | 304 | 6 | 2 | 23 | 1 | 2 (3) | 22 | 285 (285) | 4.0 (20.8) | 6 (12) | unit quota 6 |
| full_11_M67 | 304 | 3 | 2 | 26 | 1 | 3 (4) | 22 | 266 (285) | 9.8 (13.3) | 4 (6) | unit quota 2, 120 s wall 1 |
| full_12_M73 | 304 | 2 | 3 | 26 | 0 | 3 (3) | 22 | 285 (285) | 6.8 (6.8) | 4 (5) | unit quota 2 |
| full_13_M79 | 304 | 1 | 3 | 27 | 0 | 3 (3) | 22 | 285 (285) | 6.4 (6.4) | 5 (5) | unit quota 1 |
| full_14_M85 | 304 | 1 | 3 | 27 | 0 | 3 (3) | 22 | 285 (285) | 6.5 (6.5) | 5 (5) | unit quota 1 |
| full_15_M91 | 304 | 1 | 3 | 27 | 0 | 2 (2) | 22 | 229 (229) | 5.0 (5.0) | 3 (3) | 120 s wall 1 |

#### Noisy, all step sizes

21 fits.

| stage | quota | entered | skipped: fit ended | skipped: not released | 0 steps | steps, median (max) | limit | units, median (max) | seconds, median (max), GPU alone | rejected trials, median (max) | stops |
|---|---|---|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 1500 | 21 | 0 | 0 | 0 | 5 (14) | 22 | 342 (855) | 3.5 (12.5) | 0 (15) | no decreasing step 21 |
| full_2_M15 | 1500 | 21 | 0 | 0 | 0 | 3 (5) | 22 | 228 (342) | 2.4 (3.6) | 0 (0) | no decreasing step 21 |
| full_3_M19 | 1500 | 21 | 0 | 0 | 0 | 3 (5) | 22 | 228 (494) | 1.8 (7.7) | 0 (8) | no decreasing step 18, loss at noise level 3 |
| full_4_M25 | 304 | 18 | 3 | 0 | 0 | 1 (4) | 22 | 114 (285) | 1.3 (4.2) | 0 (2) | loss at noise level 11, no decreasing step 5, unit quota 2 |
| full_5_M31 | 304 | 7 | 14 | 0 | 0 | 1 (3) | 22 | 114 (285) | 1.2 (6.0) | 0 (6) | loss at noise level 5, unit quota 2 |
| full_6_M37 | 304 | 2 | 19 | 0 | 0 | 2.5 (3) | 22 | 256.5 (266) | 4.1 (4.9) | 4 (4) | unit quota 1, loss at noise level 1 |
| full_7_M43 | 304 | 1 | 20 | 0 | 0 | 3 (3) | 22 | 285 (285) | 4.7 (4.7) | 3 (3) | unit quota 1 |
| full_8_M49 | 304 | 1 | 20 | 0 | 0 | 2 (2) | 22 | 285 (285) | 6.5 (6.5) | 6 (6) | unit quota 1 |
| full_9_M55 | 304 | 1 | 20 | 0 | 0 | 2 (2) | 22 | 266 (266) | 5.6 (5.6) | 7 (7) | unit quota 1 |
| full_10_M61 | 304 | 1 | 20 | 0 | 0 | 2 (2) | 22 | 285 (285) | 6.2 (6.2) | 6 (6) | unit quota 1 |
| full_11_M67 | 304 | 1 | 20 | 0 | 0 | 2 (2) | 22 | 285 (285) | 6.0 (6.0) | 6 (6) | unit quota 1 |
| full_12_M73 | 304 | 1 | 20 | 0 | 0 | 2 (2) | 22 | 285 (285) | 6.3 (6.3) | 6 (6) | unit quota 1 |
| full_13_M79 | 304 | 1 | 20 | 0 | 0 | 3 (3) | 22 | 285 (285) | 6.0 (6.0) | 5 (5) | unit quota 1 |
| full_14_M85 | 304 | 1 | 20 | 0 | 0 | 2 (2) | 22 | 285 (285) | 6.9 (6.9) | 6 (6) | unit quota 1 |
| full_15_M91 | 304 | 1 | 20 | 0 | 0 | 3 (3) | 22 | 285 (285) | 6.9 (6.9) | 5 (5) | unit quota 1 |

#### Accepted steps per stage, by data and step size

| stage | clean 5° (n=15) | clean 15° (n=16) | noisy 5° (n=12) | noisy 15° (n=9) |
|---|---|---|---|---|
| full_1_M11 | 4 (6) [15] | 7.5 (16) [16] | 4 (6) [12] | 7 (14) [9] |
| full_2_M15 | 3 (4) [15] | 4 (6) [16] | 3 (4) [12] | 4 (5) [9] |
| full_3_M19 | 2 (3) [15] | 3 (22) [16] | 2 (3) [12] | 3 (5) [9] |
| full_4_M25 | 2 (3) [15] | 3 (4) [16] | 1 (3) [9] | 3 (4) [9] |
| full_5_M31 | 4 (4) [15] | 3 (4) [15] | 1 (1) [1] | 1 (3) [6] |
| full_6_M37 | 3 (4) [15] | 3 (4) [14] | – | 2.5 (3) [2] |
| full_7_M43 | 2 (3) [15] | 2.5 (4) [14] | – | 3 (3) [1] |
| full_8_M49 | 2 (4) [7] | 2 (4) [11] | – | 2 (2) [1] |
| full_9_M55 | – | 2 (4) [8] | – | 2 (2) [1] |
| full_10_M61 | – | 2 (3) [6] | – | 2 (2) [1] |
| full_11_M67 | – | 3 (4) [3] | – | 2 (2) [1] |
| full_12_M73 | – | 3 (3) [2] | – | 2 (2) [1] |
| full_13_M79 | – | 3 (3) [1] | – | 3 (3) [1] |
| full_14_M85 | – | 3 (3) [1] | – | 2 (2) [1] |
| full_15_M91 | – | 2 (2) [1] | – | 3 (3) [1] |

Cell: median (max) over the fits that entered the stage [their number].

#### Accepted steps per stage, by data and case

| stage | clean asymmetric (n=9) | clean hook (n=11) | clean c_shape (n=11) | noisy asymmetric (n=8) | noisy hook (n=9) | noisy c_shape (n=4) |
|---|---|---|---|---|---|---|
| full_1_M11 | 6 (16) [9] | 5 (7) [11] | 6 (9) [11] | 6 (14) [8] | 4 (7) [9] | 5.5 (8) [4] |
| full_2_M15 | 3 (5) [9] | 3 (4) [11] | 3 (6) [11] | 3.5 (5) [8] | 3 (4) [9] | 3 (4) [4] |
| full_3_M19 | 3 (22) [9] | 2 (3) [11] | 3 (4) [11] | 3 (4) [8] | 2 (3) [9] | 1.5 (5) [4] |
| full_4_M25 | 3 (4) [9] | 3 (4) [11] | 3 (3) [11] | 1 (4) [8] | 2 (3) [8] | 3 (4) [2] |
| full_5_M31 | 4 (4) [8] | 3 (4) [11] | 3 (4) [11] | 3 (3) [1] | 1 (1) [4] | 1.5 (2) [2] |
| full_6_M37 | 3 (4) [7] | 3 (3) [11] | 4 (4) [11] | 2 (2) [1] | – | 3 (3) [1] |
| full_7_M43 | 3 (3) [7] | 2 (2) [11] | 3 (4) [11] | – | – | 3 (3) [1] |
| full_8_M49 | 3 (4) [5] | 2 (3) [8] | 2 (4) [5] | – | – | 2 (2) [1] |
| full_9_M55 | 3 (3) [1] | 2 (2) [4] | 2 (4) [3] | – | – | 2 (2) [1] |
| full_10_M61 | 3 (3) [1] | 2 (2) [4] | 3 (3) [1] | – | – | 2 (2) [1] |
| full_11_M67 | – | 1.5 (3) [2] | 4 (4) [1] | – | – | 2 (2) [1] |
| full_12_M73 | – | 3 (3) [1] | 3 (3) [1] | – | – | 2 (2) [1] |
| full_13_M79 | – | 3 (3) [1] | – | – | – | 3 (3) [1] |
| full_14_M85 | – | 3 (3) [1] | – | – | – | 2 (2) [1] |
| full_15_M91 | – | 2 (2) [1] | – | – | – | 3 (3) [1] |

Cell: median (max) over the fits that entered the stage [their number].

#### Accepted steps per stage, by activity and arm

| stage | 07 previous (n=22) | 09 previous (n=17) | 09 forecast (n=13) |
|---|---|---|---|
| full_1_M11 | 5 (10) [22] | 6 (16) [17] | 5 (14) [13] |
| full_2_M15 | 3 (5) [22] | 3 (6) [17] | 4 (6) [13] |
| full_3_M19 | 3 (5) [22] | 3 (22) [17] | 3 (4) [13] |
| full_4_M25 | 2.5 (4) [20] | 3 (4) [16] | 3 (4) [13] |
| full_5_M31 | 3 (4) [15] | 2 (4) [12] | 2.5 (4) [10] |
| full_6_M37 | 3 (4) [13] | 3 (4) [10] | 3 (4) [8] |
| full_7_M43 | 2 (4) [13] | 2 (4) [10] | 2 (4) [7] |
| full_8_M49 | 2 (4) [9] | 2 (3) [6] | 2 (4) [4] |
| full_9_M55 | 2 (3) [5] | 3 (4) [2] | 2 (2) [2] |
| full_10_M61 | 2 (3) [5] | 2 (2) [1] | 2 (2) [1] |
| full_11_M67 | 2.5 (4) [4] | – | – |
| full_12_M73 | 3 (3) [3] | – | – |
| full_13_M79 | 3 (3) [2] | – | – |
| full_14_M85 | 2.5 (3) [2] | – | – |
| full_15_M91 | 2.5 (3) [2] | – | – |

Cell: median (max) over the fits that entered the stage [their number].

#### Work units per stage, by data and step size

| stage | clean 5° (n=15) | clean 15° (n=16) | noisy 5° (n=12) | noisy 15° (n=9) |
|---|---|---|---|---|
| full_1_M11 | 285 (399) [15] | 484.5 (1178) [16] | 285 (399) [12] | 513 (855) [9] |
| full_2_M15 | 228 (285) [15] | 285 (741) [16] | 228 (285) [12] | 285 (342) [9] |
| full_3_M19 | 171 (228) [15] | 228 (1311) [16] | 171 (228) [12] | 228 (494) [9] |
| full_4_M25 | 171 (228) [15] | 228 (285) [16] | 114 (228) [9] | 228 (285) [9] |
| full_5_M31 | 285 (285) [15] | 228 (285) [15] | 114 (114) [1] | 114 (285) [6] |
| full_6_M37 | 285 (285) [15] | 285 (285) [14] | – | 256.5 (266) [2] |
| full_7_M43 | 285 (285) [15] | 285 (285) [14] | – | 285 (285) [1] |
| full_8_M49 | 266 (285) [7] | 285 (285) [11] | – | 285 (285) [1] |
| full_9_M55 | – | 285 (285) [8] | – | 266 (266) [1] |
| full_10_M61 | – | 285 (285) [6] | – | 285 (285) [1] |
| full_11_M67 | – | 266 (285) [3] | – | 285 (285) [1] |
| full_12_M73 | – | 285 (285) [2] | – | 285 (285) [1] |
| full_13_M79 | – | 285 (285) [1] | – | 285 (285) [1] |
| full_14_M85 | – | 285 (285) [1] | – | 285 (285) [1] |
| full_15_M91 | – | 229 (229) [1] | – | 285 (285) [1] |

Cell: median (max) over the fits that entered the stage [their number].

## Q3a. With the truth

#### Clean: area error at stage ends

| stage | fits entered | end area error %, median (max) | within 5% at stage end | first within 5% in this stage | settled by stage end |
|---|---|---|---|---|---|
| full_1_M11 | 31 | 1.51 (11.81) | 30 | 30 | 0 |
| full_2_M15 | 31 | 0.57 (9.13) | 30 | 0 | 7 |
| full_3_M19 | 31 | 0.30 (5.49) | 30 | 0 | 11 |
| full_4_M25 | 31 | 0.23 (4.14) | 31 | 1 | 21 |
| full_5_M31 | 30 | 0.18 (5.12) | 29 | 0 | 22 |
| full_6_M37 | 29 | 0.17 (5.02) | 28 | 0 | 25 |
| full_7_M43 | 29 | 0.18 (4.59) | 29 | 0 | 25 |
| full_8_M49 | 18 | 0.20 (3.30) | 18 | 0 | 14 |
| full_9_M55 | 8 | 0.60 (3.24) | 8 | 0 | 5 |
| full_10_M61 | 6 | 0.62 (3.01) | 6 | 0 | 4 |
| full_11_M67 | 3 | 2.02 (2.40) | 3 | 0 | 1 |
| full_12_M73 | 2 | 1.02 (1.87) | 2 | 0 | 1 |
| full_13_M79 | 1 | 1.60 (1.60) | 1 | 0 | 0 |
| full_14_M85 | 1 | 1.49 (1.49) | 1 | 0 | 1 |
| full_15_M91 | 1 | 1.45 (1.45) | 1 | 0 | 1 |

"First within 5% in this stage" counts fits whose first row within 5% lies in the stage; a held fit counts in `full_1_M11` (its step 0). "Settled by stage end": the settled row lies in or before the stage.

#### Noisy: area error at stage ends

| stage | fits entered | end area error %, median (max) | within 5% at stage end | first within 5% in this stage | settled by stage end |
|---|---|---|---|---|---|
| full_1_M11 | 21 | 0.84 (6.09) | 20 | 20 | 2 |
| full_2_M15 | 21 | 0.72 (5.77) | 20 | 0 | 7 |
| full_3_M19 | 21 | 0.56 (5.75) | 20 | 0 | 11 |
| full_4_M25 | 18 | 0.58 (6.02) | 17 | 0 | 16 |
| full_5_M31 | 7 | 0.95 (5.62) | 6 | 0 | 6 |
| full_6_M37 | 2 | 2.64 (3.80) | 2 | 1 | 1 |
| full_7_M43 | 1 | 3.15 (3.15) | 1 | 0 | 0 |
| full_8_M49 | 1 | 3.06 (3.06) | 1 | 0 | 1 |
| full_9_M55 | 1 | 2.93 (2.93) | 1 | 0 | 1 |
| full_10_M61 | 1 | 3.06 (3.06) | 1 | 0 | 1 |
| full_11_M67 | 1 | 3.26 (3.26) | 1 | 0 | 1 |
| full_12_M73 | 1 | 3.42 (3.42) | 1 | 0 | 1 |
| full_13_M79 | 1 | 3.19 (3.19) | 1 | 0 | 1 |
| full_14_M85 | 1 | 2.94 (2.94) | 1 | 0 | 1 |
| full_15_M91 | 1 | 3.00 (3.00) | 1 | 0 | 1 |

"First within 5% in this stage" counts fits whose first row within 5% lies in the stage; a held fit counts in `full_1_M11` (its step 0). "Settled by stage end": the settled row lies in or before the stage.

#### Steps that mattered (at or before the settled row), by data and step size

| stage | clean 5° (n=15) | clean 15° (n=16) | noisy 5° (n=12) | noisy 15° (n=9) |
|---|---|---|---|---|
| full_1_M11 | 4 (6) [15] | 7.5 (16) [16] | 4 (6) [12] | 7 (14) [9] |
| full_2_M15 | 3 (4) [15] | 4 (6) [16] | 2 (4) [12] | 4 (5) [9] |
| full_3_M19 | 1 (3) [15] | 3 (22) [16] | 0.5 (3) [12] | 3 (5) [9] |
| full_4_M25 | 0 (3) [15] | 2.5 (4) [16] | 0 (1) [9] | 1 (4) [9] |
| full_5_M31 | 0 (4) [15] | 1 (4) [15] | 0 (0) [1] | 0 (2) [6] |
| full_6_M37 | 0 (1) [15] | 0 (3) [14] | – | 1.5 (3) [2] |
| full_7_M43 | 0 (0) [15] | 0 (3) [14] | – | 3 (3) [1] |
| full_8_M49 | 0 (0) [7] | 0 (3) [11] | – | 0 (0) [1] |
| full_9_M55 | – | 0.5 (3) [8] | – | 0 (0) [1] |
| full_10_M61 | – | 0.5 (3) [6] | – | 0 (0) [1] |
| full_11_M67 | – | 3 (4) [3] | – | 0 (0) [1] |
| full_12_M73 | – | 2 (3) [2] | – | 0 (0) [1] |
| full_13_M79 | – | 3 (3) [1] | – | 0 (0) [1] |
| full_14_M85 | – | 1 (1) [1] | – | 0 (0) [1] |
| full_15_M91 | – | 0 (0) [1] | – | 0 (0) [1] |

Cell: median (max) over the fits that entered the stage [their number].

#### Every tracked fit: where it is first within 5%, stays within 5%, settles, and its last useful step

| fit | step | GPU alone | outcome | start → end % | first within 5% (units, s) | stays within 5% (units, s) | settled (units, s) | last useful step (units, s) | total units, s |
|---|---|---|---|---|---|---|---|---|---|
| 07 clean asymmetric 1 previous | 5° | yes | COMPLETED_SCHEDULE | 8.22 → 0.02 | full_1_M11:1 (76, 0.7) | full_1_M11:1 (76, 0.7) | full_6_M37:1 (1387, 10.7) | full_8_M49:4 (2149, 17.0) | 2149, 17.0 |
| 07 clean asymmetric 2 previous | 5° | yes | COMPLETED_SCHEDULE | 8.22 → 0.02 | full_1_M11:1 (76, 0.6) | full_1_M11:1 (76, 0.6) | full_6_M37:1 (1444, 11.1) | full_8_M49:4 (2206, 17.6) | 2206, 17.6 |
| 07 clean asymmetric 3 previous | 15° | yes | COMPLETED_SCHEDULE | 23.29 → 0.11 | full_1_M11:2 (133, 1.1) | full_1_M11:2 (133, 1.1) | full_6_M37:1 (1767, 13.8) | full_8_M49:2 (2472, 20.3) | 2529, 20.9 |
| 07 clean asymmetric 4 previous | 15° | yes | COMPLETED_SCHEDULE | 23.29 → 0.19 | full_1_M11:2 (133, 1.1) | full_1_M11:2 (133, 1.1) | full_10_M61:1 (2852, 25.1) | full_10_M61:3 (3004, 26.5) | 3061, 27.0 |
| 07 clean c_shape 1 previous | 5° | no | COMPLETED_SCHEDULE | 8.55 → 0.00 | full_1_M11:1 (76) | full_1_M11:1 (76) | full_3_M19:1 (589) | full_7_M43:2 (1560) | 1598 |
| 07 clean c_shape 2 previous | 5° | no | COMPLETED_SCHEDULE | 8.55 → 0.00 | full_1_M11:1 (76) | full_1_M11:1 (76) | full_3_M19:1 (589) | full_7_M43:2 (1617) | 1655 |
| 07 clean c_shape 3 previous | 15° | no | COMPLETED_SCHEDULE | 25.29 → 0.07 | full_1_M11:4 (247) | full_1_M11:4 (247) | full_4_M25:1 (988) | full_7_M43:4 (1921) | 1921 |
| 07 clean c_shape 4 previous | 15° | no | COMPLETED_SCHEDULE | 25.29 → 0.17 | full_1_M11:4 (247) | full_1_M11:4 (247) | full_12_M73:1 (3327) | full_12_M73:3 (3460) | 3536 |
| 07 clean hook 1 previous | 5° | yes | COMPLETED_SCHEDULE | 7.64 → 0.30 | full_1_M11:1 (76, 0.8) | full_1_M11:1 (76, 0.8) | full_2_M15:1 (361, 3.6) | full_7_M43:2 (1636, 16.9) | 1712, 17.8 |
| 07 clean hook 2 previous | 5° | no | COMPLETED_SCHEDULE | 7.64 → 0.45 | full_1_M11:1 (76) | full_1_M11:1 (76) | full_2_M15:1 (361) | full_8_M49:2 (1959) | 1997 |
| 07 clean hook 3 previous | 15° | yes | TRIAL_WALL_LIMIT | 22.57 → 1.45 | full_1_M11:4 (247, 3.8) | full_7_M43:1 (2358, 57.6) | full_14_M85:1 (4315, 110.7) | full_15_M91:2 (4695, 119.2) | 4734, 120.1 |
| 07 clean hook 4 previous | 15° | yes | TRIAL_WALL_LIMIT | 22.60 → 2.02 | full_1_M11:3 (190, 2.9) | full_1_M11:3 (190, 2.9) | full_5_M31:2 (1330, 20.0) | full_7_M43:1 (1845, 41.0) | 3062, 121.1 |
| 07 d0 asymmetric 1 previous | 5° | no | NOISE_DISCREPANCY_REACHED | 8.21 → 0.25 | full_1_M11:1 (76) | full_1_M11:1 (76) | full_3_M19:1 (589) | full_4_M25:1 (760) | 798 |
| 07 d0 asymmetric 2 previous | 5° | no | NOISE_DISCREPANCY_REACHED | 8.23 → 0.27 | full_1_M11:1 (76) | full_1_M11:1 (76) | full_4_M25:1 (931) | full_4_M25:1 (931) | 969 |
| 07 d0 asymmetric 3 previous | 15° | no | NOISE_DISCREPANCY_REACHED | 23.28 → 0.47 | full_1_M11:2 (133) | full_1_M11:2 (133) | full_4_M25:1 (1330) | full_4_M25:1 (1330) | 1368 |
| 07 d0 asymmetric 4 previous | 15° | no | NOISE_DISCREPANCY_REACHED | 23.28 → 0.72 | full_1_M11:2 (133) | full_1_M11:2 (133) | full_4_M25:1 (1159) | full_4_M25:1 (1159) | 1197 |
| 07 d0 c_shape 1 previous | 5° | yes | NOISE_DISCREPANCY_REACHED | 8.55 → 0.08 | full_1_M11:1 (76, 0.7) | full_1_M11:1 (76, 0.7) | full_3_M19:1 (589, 5.3) | full_3_M19:1 (589, 5.3) | 627, 5.7 |
| 07 d0 c_shape 2 previous | 5° | yes | NOISE_DISCREPANCY_REACHED | 8.56 → 0.12 | full_1_M11:1 (76, 0.7) | full_1_M11:1 (76, 0.7) | full_2_M15:1 (361, 3.4) | full_3_M19:1 (589, 5.4) | 627, 5.7 |
| 07 d0 c_shape 3 previous | 15° | yes | NOISE_DISCREPANCY_REACHED | 25.26 → 0.75 | full_1_M11:4 (247, 2.3) | full_1_M11:4 (247, 2.3) | full_2_M15:1 (589, 5.4) | full_5_M31:1 (1159, 10.3) | 1197, 10.6 |
| 07 d0 c_shape 4 previous | 15° | yes | COMPLETED_SCHEDULE | 25.29 → 3.00 | full_6_M37:3 (2356, 38.7) | full_6_M37:3 (2356, 38.7) | full_8_M49:0 (2662, 44.4) | full_15_M91:3 (4904, 94.7) | 4904, 94.7 |
| 07 d0 hook 1 previous | 5° | no | NOISE_DISCREPANCY_REACHED | 7.68 → 0.71 | full_1_M11:1 (76) | full_1_M11:1 (76) | full_1_M11:2 (133) | full_4_M25:1 (760) | 798 |
| 07 d0 hook 2 previous | 5° | no | NOISE_DISCREPANCY_REACHED | 7.71 → 1.89 | full_1_M11:1 (76) | full_1_M11:1 (76) | full_1_M11:1 (76) | full_5_M31:1 (988) | 1026 |
| 09 clean asymmetric 1 previous | 5° | yes | COMPLETED_SCHEDULE | 8.22 → 0.06 | full_1_M11:1 (76, 0.7) | full_1_M11:1 (76, 0.7) | full_4_M25:1 (874, 7.1) | full_7_M43:3 (1807, 15.3) | 1807, 15.4 |
| 09 clean asymmetric 2 forecast | 5° | yes | COMPLETED_SCHEDULE | 0.92 → 0.19 | full_1_M11:0 (19, 0.2) | full_1_M11:0 (19, 0.2) | full_3_M19:1 (589, 4.9) | full_7_M43:1 (1674, 13.7) | 1826, 15.2 |
| 09 clean asymmetric 2 previous | 5° | yes | COMPLETED_SCHEDULE | 8.22 → 0.11 | full_1_M11:1 (76, 0.6) | full_1_M11:1 (76, 0.6) | full_4_M25:1 (931, 7.3) | full_8_M49:3 (2206, 18.5) | 2206, 18.5 |
| 09 clean asymmetric 3 forecast | 15° | yes | TRIAL_WALL_LIMIT | 15.46 → 2.12 | full_1_M11:6 (361, 6.1) | full_1_M11:6 (361, 6.1) | full_4_M25:1 (2527, 119.5) | full_4_M25:3 (2641, 205.1) | 2680, 234.4 |
| 09 clean asymmetric 3 previous | 15° | yes | TRIAL_WALL_LIMIT | 23.29 → 4.14 | full_4_M25:1 (2584, 105.0) | full_4_M25:1 (2584, 105.0) | full_4_M25:2 (2641, 108.5) | full_4_M25:3 (2698, 112.1) | 2851, 123.7 |
| 09 clean c_shape 1 previous | 5° | yes | COMPLETED_SCHEDULE | 8.55 → 0.00 | full_1_M11:1 (76, 0.7) | full_1_M11:1 (76, 0.7) | full_3_M19:1 (589, 5.1) | full_6_M37:4 (1387, 11.6) | 1484, 12.4 |
| 09 clean c_shape 2 forecast | 5° | yes | COMPLETED_SCHEDULE | 0.48 → 0.00 | full_1_M11:0 (19, 0.2) | full_1_M11:0 (19, 0.2) | full_2_M15:1 (247, 2.5) | full_7_M43:1 (1332, 11.4) | 1370, 11.7 |
| 09 clean c_shape 2 previous | 5° | yes | COMPLETED_SCHEDULE | 8.55 → 0.00 | full_1_M11:1 (76, 0.7) | full_1_M11:1 (76, 0.7) | full_2_M15:1 (361, 3.4) | full_7_M43:1 (1446, 12.5) | 1484, 12.8 |
| 09 clean c_shape 3 forecast | 15° | yes | COMPLETED_SCHEDULE | 16.75 → 0.01 | full_1_M11:2 (133, 1.3) | full_1_M11:2 (133, 1.3) | full_4_M25:1 (1045, 9.4) | full_8_M49:1 (1959, 17.3) | 1997, 17.6 |
| 09 clean c_shape 3 previous | 15° | yes | COMPLETED_SCHEDULE | 25.29 → 0.01 | full_1_M11:4 (247, 2.3) | full_1_M11:4 (247, 2.3) | full_4_M25:1 (1159, 10.1) | full_8_M49:2 (2187, 18.9) | 2225, 19.2 |
| 09 clean c_shape 4 forecast | 15° | yes | COMPLETED_SCHEDULE | 4.15 → 0.01 | full_1_M11:0 (19, 0.2) | full_1_M11:0 (19, 0.2) | full_6_M37:1 (1615, 15.1) | full_9_M55:2 (2396, 22.7) | 2434, 23.0 |
| 09 clean c_shape 4 previous | 15° | yes | COMPLETED_SCHEDULE | 25.29 → 0.05 | full_1_M11:4 (247, 2.4) | full_1_M11:4 (247, 2.4) | full_5_M31:1 (1501, 13.9) | full_9_M55:4 (2605, 24.9) | 2605, 24.9 |
| 09 clean hook 1 previous | 5° | yes | COMPLETED_SCHEDULE | 7.64 → 0.21 | full_1_M11:1 (76, 0.8) | full_1_M11:1 (76, 0.8) | full_2_M15:1 (304, 3.1) | full_8_M49:2 (1826, 18.9) | 1921, 20.1 |
| 09 clean hook 2 forecast | 5° | yes | COMPLETED_SCHEDULE | 0.55 → 0.20 | full_1_M11:0 (19, 0.2) | full_1_M11:0 (19, 0.2) | full_2_M15:1 (304, 3.2) | full_8_M49:2 (1921, 21.9) | 1921, 21.9 |
| 09 clean hook 2 previous | 5° | yes | COMPLETED_SCHEDULE | 7.65 → 0.20 | full_1_M11:1 (76, 0.8) | full_1_M11:1 (76, 0.8) | full_2_M15:1 (361, 3.6) | full_8_M49:2 (1978, 23.1) | 1978, 23.1 |
| 09 clean hook 3 forecast | 15° | yes | COMPLETED_SCHEDULE | 15.04 → 0.31 | full_1_M11:1 (76, 0.9) | full_1_M11:1 (76, 0.9) | full_4_M25:1 (931, 9.4) | full_7_M43:1 (1655, 17.3) | 1807, 19.1 |
| 09 clean hook 3 previous | 15° | yes | COMPLETED_SCHEDULE | 22.57 → 0.34 | full_1_M11:2 (133, 1.7) | full_1_M11:2 (133, 1.7) | full_4_M25:1 (931, 9.8) | full_7_M43:2 (1750, 19.0) | 1807, 19.8 |
| 09 clean hook 4 forecast | 15° | yes | COMPLETED_SCHEDULE | 3.02 → 0.56 | full_1_M11:0 (19, 0.2) | full_1_M11:0 (19, 0.2) | full_4_M25:2 (988, 10.5) | full_10_M61:2 (2700, 32.3) | 2738, 32.8 |
| 09 clean hook 4 previous | 15° | yes | COMPLETED_SCHEDULE | 22.57 → 0.52 | full_1_M11:2 (133, 1.6) | full_1_M11:2 (133, 1.6) | full_9_M55:1 (2263, 26.2) | full_10_M61:2 (2662, 31.6) | 2719, 32.4 |
| 09 d0 asymmetric 1 previous | 5° | yes | NOISE_DISCREPANCY_REACHED | 8.22 → 0.18 | full_1_M11:1 (76, 0.6) | full_1_M11:1 (76, 0.6) | full_4_M25:1 (931, 7.5) | full_4_M25:1 (931, 7.5) | 969, 7.8 |
| 09 d0 asymmetric 2 forecast | 5° | yes | NOISE_DISCREPANCY_REACHED | 0.97 → 0.25 | full_1_M11:0 (19, 0.2) | full_1_M11:0 (19, 0.2) | full_4_M25:1 (817, 6.5) | full_4_M25:1 (817, 6.5) | 855, 6.8 |
| 09 d0 asymmetric 2 previous | 5° | yes | NOISE_DISCREPANCY_REACHED | 8.23 → 0.24 | full_1_M11:1 (76, 0.7) | full_1_M11:1 (76, 0.7) | full_4_M25:1 (931, 7.5) | full_4_M25:1 (931, 7.5) | 969, 7.8 |
| 09 d0 asymmetric 3 forecast | 15° | yes | NOISE_DISCREPANCY_REACHED | 15.36 → 1.48 | full_1_M11:8 (475, 4.9) | full_1_M11:8 (475, 4.9) | full_4_M25:1 (1558, 16.0) | full_6_M37:2 (2242, 24.5) | 2280, 25.0 |
| 09 d0 hook 1 previous | 5° | yes | NOISE_DISCREPANCY_REACHED | 7.64 → 0.51 | full_1_M11:1 (76, 0.8) | full_1_M11:1 (76, 0.8) | full_2_M15:1 (304, 3.2) | full_3_M19:1 (532, 5.2) | 570, 5.5 |
| 09 d0 hook 2 forecast | 5° | yes | NOISE_DISCREPANCY_REACHED | 0.76 → 0.51 | full_1_M11:0 (19, 0.2) | full_1_M11:0 (19, 0.2) | full_2_M15:1 (304, 3.7) | full_4_M25:1 (703, 8.0) | 741, 8.4 |
| 09 d0 hook 2 previous | 5° | yes | NOISE_DISCREPANCY_REACHED | 7.65 → 0.51 | full_1_M11:1 (76, 0.9) | full_1_M11:1 (76, 0.9) | full_2_M15:1 (361, 4.2) | full_4_M25:1 (760, 8.5) | 798, 9.0 |
| 09 d0 hook 3 forecast | 15° | yes | NOISE_DISCREPANCY_REACHED | 14.95 → 0.74 | full_1_M11:1 (76, 1.0) | full_1_M11:1 (76, 1.0) | full_3_M19:1 (703, 8.0) | full_5_M31:1 (1159, 12.3) | 1197, 12.8 |
| 09 d0 hook 3 previous | 15° | yes | NOISE_DISCREPANCY_REACHED | 22.52 → 0.74 | full_1_M11:2 (133, 1.6) | full_1_M11:2 (133, 1.6) | full_3_M19:1 (703, 7.7) | full_5_M31:1 (1159, 12.4) | 1197, 12.9 |
| 09 d0 hook 4 forecast | 15° | yes | NOISE_DISCREPANCY_REACHED | 3.24 → 0.95 | full_1_M11:0 (19, 0.3) | full_1_M11:0 (19, 0.3) | full_5_M31:1 (1159, 14.0) | full_5_M31:1 (1159, 14.0) | 1197, 14.5 |
| 09 d0 hook 4 previous | 15° | yes | NOISE_DISCREPANCY_REACHED | 22.59 → 1.12 | full_1_M11:2 (133, 1.7) | full_1_M11:2 (133, 1.7) | full_4_M25:1 (1045, 12.6) | full_4_M25:1 (1045, 12.6) | 1083, 13.0 |

## Q3b. Without the truth: steps that cut the loss by more than 1%

#### Useful steps per stage, by data and step size

| stage | clean 5° (n=15) | clean 15° (n=16) | noisy 5° (n=12) | noisy 15° (n=9) |
|---|---|---|---|---|
| full_1_M11 | 3 (4) [15] | 4 (15) [16] | 2.5 (4) [12] | 4 (10) [9] |
| full_2_M15 | 1 (2) [15] | 2 (3) [16] | 1 (1) [12] | 2 (2) [9] |
| full_3_M19 | 1 (1) [15] | 1 (17) [16] | 1 (1) [12] | 1 (2) [9] |
| full_4_M25 | 1 (2) [15] | 2 (3) [16] | 1 (1) [9] | 1 (3) [9] |
| full_5_M31 | 2 (4) [15] | 2 (4) [15] | 1 (1) [1] | 1 (3) [6] |
| full_6_M37 | 3 (4) [15] | 3 (4) [14] | – | 2 (2) [2] |
| full_7_M43 | 2 (3) [15] | 2.5 (4) [14] | – | 3 (3) [1] |
| full_8_M49 | 2 (4) [7] | 2 (4) [11] | – | 2 (2) [1] |
| full_9_M55 | – | 2 (3) [8] | – | 2 (2) [1] |
| full_10_M61 | – | 2 (3) [6] | – | 2 (2) [1] |
| full_11_M67 | – | 3 (4) [3] | – | 2 (2) [1] |
| full_12_M73 | – | 3 (3) [2] | – | 2 (2) [1] |
| full_13_M79 | – | 3 (3) [1] | – | 3 (3) [1] |
| full_14_M85 | – | 3 (3) [1] | – | 2 (2) [1] |
| full_15_M91 | – | 2 (2) [1] | – | 3 (3) [1] |

Cell: median (max) over the fits that entered the stage [their number].

#### Last useful step of each stage (0 if none), by data and step size

| stage | clean 5° (n=15) | clean 15° (n=16) | noisy 5° (n=12) | noisy 15° (n=9) |
|---|---|---|---|---|
| full_1_M11 | 3 (4) [15] | 4 (15) [16] | 2.5 (4) [12] | 4 (10) [9] |
| full_2_M15 | 1 (2) [15] | 2 (3) [16] | 1 (1) [12] | 2 (2) [9] |
| full_3_M19 | 1 (1) [15] | 1 (20) [16] | 1 (1) [12] | 1 (2) [9] |
| full_4_M25 | 1 (2) [15] | 2 (3) [16] | 1 (1) [9] | 1 (3) [9] |
| full_5_M31 | 2 (4) [15] | 2 (4) [15] | 1 (1) [1] | 1 (3) [6] |
| full_6_M37 | 3 (4) [15] | 3 (4) [14] | – | 2.5 (3) [2] |
| full_7_M43 | 2 (3) [15] | 2.5 (4) [14] | – | 3 (3) [1] |
| full_8_M49 | 2 (4) [7] | 2 (4) [11] | – | 2 (2) [1] |
| full_9_M55 | – | 2 (4) [8] | – | 2 (2) [1] |
| full_10_M61 | – | 2 (3) [6] | – | 2 (2) [1] |
| full_11_M67 | – | 3 (4) [3] | – | 2 (2) [1] |
| full_12_M73 | – | 3 (3) [2] | – | 2 (2) [1] |
| full_13_M79 | – | 3 (3) [1] | – | 3 (3) [1] |
| full_14_M85 | – | 3 (3) [1] | – | 2 (2) [1] |
| full_15_M91 | – | 2 (2) [1] | – | 3 (3) [1] |

Cell: median (max) over the fits that entered the stage [their number].

Where the last useful step falls against the settled row (truth): last useful step after settled 43, last useful step at settled 9.

## Q5. Work after each point

#### Tracked fits, by data and step size

| group | fits | after first within 5%: units, median (max) | share of units | seconds (GPU alone) | after settled: units | share | seconds | after last useful step: units | share | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| clean 5° | 15 | 1807 (2130) | 0.96 (0.99) | 16.7 (22.3) | 1123 (1636) | 0.68 (0.84) | 9.8 (19.5) | 38 (152) | 0.02 (0.08) | 0.2 (1.5) |
| clean 15° | 16 | 2377 (4487) | 0.94 (0.99) | 22.7 (228.3) | 847.5 (1750) | 0.38 (0.64) | 9.5 (114.9) | 48 (1217) | 0.02 (0.40) | 0.6 (80.0) |
| noisy 5° | 12 | 722 (950) | 0.91 (0.98) | 6.9 (8.2) | 237.5 (950) | 0.34 (0.93) | 1.3 (4.7) | 38 (38) | 0.05 (0.07) | 0.3 (0.4) |
| noisy 15° | 9 | 1121 (2548) | 0.89 (0.98) | 11.8 (55.9) | 494 (2242) | 0.32 (0.51) | 5.1 (50.3) | 38 (38) | 0.03 (0.04) | 0.4 (0.5) |
| all | 52 | 1655 (4487) | 0.94 (0.99) | 17.0 (228.3) | 762 (2242) | 0.46 (0.93) | 8.2 (114.9) | 38 (1217) | 0.03 (0.40) | 0.4 (80.0) |

Seconds are the fit clock, for fits with the GPU alone only; setup before the clock is not included.

#### Tracked fits, by data and case

| group | fits | after first within 5%: units, median (max) | share of units | seconds (GPU alone) | after settled: units | share | seconds | after last useful step: units | share | seconds |
|---|---|---|---|---|---|---|---|---|---|---|
| clean asymmetric | 9 | 2130 (2928) | 0.96 (0.99) | 17.9 (228.3) | 762 (1275) | 0.35 (0.68) | 8.3 (114.9) | 39 (153) | 0.01 (0.08) | 0.5 (29.3) |
| clean c_shape | 11 | 1674 (3289) | 0.95 (0.99) | 16.3 (22.8) | 1009 (1123) | 0.49 (0.82) | 9.2 (11.0) | 38 (97) | 0.02 (0.07) | 0.3 (0.9) |
| clean hook | 11 | 1902 (4487) | 0.96 (0.99) | 22.0 (118.1) | 1617 (1750) | 0.64 (0.84) | 15.6 (101.1) | 57 (1217) | 0.02 (0.40) | 0.8 (80.0) |
| noisy asymmetric | 8 | 893 (1805) | 0.91 (0.98) | 7.1 (20.2) | 38 (722) | 0.04 (0.32) | 0.3 (9.1) | 38 (38) | 0.04 (0.05) | 0.3 (0.5) |
| noisy c_shape | 4 | 750.5 (2548) | 0.84 (0.88) | 6.6 (55.9) | 437 (2242) | 0.44 (0.51) | 3.7 (50.3) | 38 (38) | 0.05 (0.06) | 0.3 (0.3) |
| noisy hook | 9 | 950 (1178) | 0.90 (0.98) | 11.2 (14.2) | 437 (950) | 0.47 (0.93) | 4.7 (5.1) | 38 (38) | 0.04 (0.07) | 0.4 (0.4) |
| all | 52 | 1655 (4487) | 0.94 (0.99) | 17.0 (228.3) | 762 (2242) | 0.46 (0.93) | 8.2 (114.9) | 38 (1217) | 0.03 (0.40) | 0.4 (80.0) |

Seconds are the fit clock, for fits with the GPU alone only; setup before the clock is not included.

#### Per stage: allowed against used (tracked fits)

| stage | step limit | quota | steps taken | mattered (truth) | useful (loss cut > 1%) |
|---|---|---|---|---|---|
| full_1_M11 | 22 | 1500 | 5 (16) | 5 (16) | 3 (15) |
| full_2_M15 | 22 | 1500 | 3 (6) | 3 (6) | 1 (3) |
| full_3_M19 | 22 | 1500 | 3 (22) | 3 (22) | 1 (17) |
| full_4_M25 | 22 | 304 | 3 (4) | 1 (4) | 1 (3) |
| full_5_M31 | 22 | 304 | 3 (4) | 0 (4) | 2 (4) |
| full_6_M37 | 22 | 304 | 3 (4) | 0 (3) | 3 (4) |
| full_7_M43 | 22 | 304 | 2 (4) | 0 (3) | 2 (4) |
| full_8_M49 | 22 | 304 | 2 (4) | 0 (3) | 2 (4) |
| full_9_M55 | 22 | 304 | 2 (4) | 0 (3) | 2 (3) |
| full_10_M61 | 22 | 304 | 2 (3) | 0 (3) | 2 (3) |
| full_11_M67 | 22 | 304 | 2.5 (4) | 1.5 (4) | 2.5 (4) |
| full_12_M73 | 22 | 304 | 3 (3) | 1 (3) | 3 (3) |
| full_13_M79 | 22 | 304 | 3 (3) | 1.5 (3) | 3 (3) |
| full_14_M85 | 22 | 304 | 2.5 (3) | 0.5 (1) | 2.5 (3) |
| full_15_M91 | 22 | 304 | 2.5 (3) | 0 (0) | 2.5 (3) |

Median (max) over the tracked fits that entered the stage, clean and noisy together.

## Missed and no-usable-state fits (apart)

| fit | step | outcome | reading | start → end % | steps per stage | units | lowest error on the way % |
|---|---|---|---|---|---|---|---|
| 07 clean asymmetric 5 previous | 45° | COMPLETED_SCHEDULE | no usable state | 46.75 → – | 14 5 0 4 4 4 0 4 4 0 0 0 0 0 0 | 3061 | 45.97 |
| 07 clean c_shape 5 previous | 45° | TRIAL_WALL_LIMIT | miss | 68.85 → 19.97 | 22 22 4 4 4 1 | 3592 | 19.97 |
| 07 clean hook 5 previous | 45° | NUMERICAL_FAILURE | miss | 61.47 → 43.65 | 6 4 0 4 4 4 4 0 | 1959 | 43.65 |
| 07 d0 asymmetric 5 previous | 45° | TRIAL_WALL_LIMIT | miss | 46.73 → 47.72 | 16 3 4 3 | 1711 | 45.84 |
| 07 d0 c_shape 5 previous | 45° | TRIAL_WALL_LIMIT | no usable state | 68.90 → – | 22 11 4 4 0 0 0 0 0 0 0 0 | 2985 | 29.85 |
| 07 d0 hook 3 previous | 15° | COMPLETED_SCHEDULE | no usable state | 22.67 → – | 8 5 9 3 4 0 0 0 0 0 0 0 0 0 0 | 3213 | 5.11 |
| 09 clean asymmetric 4 forecast | 15° | TRIAL_WALL_LIMIT | miss | 23.37 → 23.37 | 0 | 58 | 23.37 |
| 09 clean asymmetric 4 previous | 15° | COMPLETED_SCHEDULE | miss | 23.34 → 23.38 | 3 0 0 4 0 0 4 0 0 0 0 0 4 0 0 | 1712 | 23.20 |
| 09 clean asymmetric 5 forecast | 45° | TRIAL_WALL_LIMIT | miss | 65.74 → 65.74 | 0 | 58 | 65.74 |
| 09 clean asymmetric 5 previous | 45° | COMPLETED_SCHEDULE | no usable state | 65.41 → – | 4 0 0 0 0 0 0 0 0 0 0 0 0 0 0 | 1085 | 65.33 |
| 09 clean c_shape 5 forecast | 45° | NUMERICAL_FAILURE | miss | 44.51 → 32.98 | 2 | 190 | 32.98 |
| 09 clean c_shape 5 previous | 45° | NUMERICAL_FAILURE | miss | 68.86 → 63.74 | 3 | 247 | 63.74 |
| 09 clean hook 5 forecast | 45° | NUMERICAL_FAILURE | miss | 40.33 → 9.99 | 22 7 0 | 2432 | 9.99 |
| 09 clean hook 5 previous | 45° | NUMERICAL_FAILURE | miss | 61.44 → 10.39 | 22 12 0 | 2128 | 10.20 |
| 09 d0 asymmetric 3 previous | 15° | COMPLETED_SCHEDULE | no usable state | 23.29 → – | 13 0 0 0 0 0 0 0 0 0 0 0 0 0 | 1541 | 12.32 |
| 09 d0 asymmetric 4 forecast | 15° | COMPLETED_SCHEDULE | no usable state | 23.32 → – | 5 0 0 0 0 0 0 0 0 0 0 0 0 0 | 1085 | 20.24 |
| 09 d0 hook 5 forecast | 45° | NUMERICAL_FAILURE | miss | 40.08 → 6.73 | 22 8 8 4 0 | 3078 | 6.73 |
| 09 d0 hook 5 previous | 45° | NUMERICAL_FAILURE | miss | 61.40 → 33.25 | 5 | 361 | 33.25 |

#### Missed and no-usable-state fits, per stage

18 fits.

| stage | quota | entered | skipped: fit ended | skipped: not released | 0 steps | steps, median (max) | limit | units, median (max) | seconds, median (max), GPU alone | rejected trials, median (max) | stops |
|---|---|---|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 1500 | 18 | 0 | 0 | 2 | 7 (22) | 22 | 598.5 (1311) | 19.4 (189.6) | 0 (21) | no decreasing step 8, step limit 5, numerical failure 3, 120 s wall 2 |
| full_2_M15 | 1500 | 13 | 5 | 0 | 4 | 5 (22) | 22 | 342 (1311) | 14.4 (54.1) | 0 (31) | no decreasing step 12, step limit 1 |
| full_3_M19 | 1500 | 13 | 5 | 0 | 8 | 0 (9) | 22 | 76 (570) | 1.8 (31.0) | 0 (1) | no decreasing step 11, numerical failure 2 |
| full_4_M25 | 304 | 11 | 7 | 0 | 3 | 4 (4) | 22 | 266 (285) | 8.8 (37.6) | 0 (4) | unit quota 6, no decreasing step 4, 120 s wall 1 |
| full_5_M31 | 304 | 10 | 8 | 0 | 6 | 0 (4) | 22 | 66.5 (285) | 2.6 (34.6) | 0 (2) | no decreasing step 5, unit quota 4, numerical failure 1 |
| full_6_M37 | 304 | 9 | 9 | 0 | 6 | 0 (4) | 22 | 57 (285) | 0.6 (31.6) | 0 (0) | no decreasing step 6, unit quota 2, 120 s wall 1 |
| full_7_M43 | 304 | 8 | 10 | 0 | 6 | 0 (4) | 22 | 57 (285) | 0.6 (23.6) | 0 (0) | no decreasing step 6, unit quota 2 |
| full_8_M49 | 304 | 8 | 10 | 0 | 7 | 0 (4) | 22 | 57 (285) | 0.6 (12.5) | 0 (1) | no decreasing step 6, unit quota 1, numerical failure 1 |
| full_9_M55 | 304 | 7 | 11 | 0 | 6 | 0 (4) | 22 | 57 (285) | 0.6 (13.7) | 0 (0) | no decreasing step 6, unit quota 1 |
| full_10_M61 | 304 | 7 | 11 | 0 | 7 | 0 (0) | 22 | 57 (57) | 0.6 (0.6) | 0 (0) | no decreasing step 7 |
| full_11_M67 | 304 | 7 | 11 | 0 | 7 | 0 (0) | 22 | 57 (57) | 0.6 (0.6) | 0 (0) | no decreasing step 7 |
| full_12_M73 | 304 | 7 | 11 | 0 | 7 | 0 (0) | 22 | 57 (57) | 0.6 (0.7) | 0 (0) | no decreasing step 6, 120 s wall 1 |
| full_13_M79 | 304 | 6 | 12 | 0 | 5 | 0 (4) | 22 | 57 (285) | 0.6 (22.8) | 0 (0) | no decreasing step 5, unit quota 1 |
| full_14_M85 | 304 | 6 | 12 | 0 | 6 | 0 (0) | 22 | 57 (57) | 0.6 (0.8) | 0 (0) | no decreasing step 6 |
| full_15_M91 | 304 | 4 | 12 | 2 | 4 | 0 (0) | 22 | 57 (57) | 0.6 (0.6) | 0 (0) | no decreasing step 4 |

## Q6. Replay of truth-free stop rules on the saved traces

Rules as fixed in [plan.md](plan.md#replay-of-simple-stop-rules-added-at-the-coordinators-request-21-december): S(k, ε) hands over once each of the last k steps of a stage cut the loss by less than ε; G(ε) after the first stage whose loss falls by less than ε from entry to end; F(n) at the end of stage n. Each frame is replayed from its saved start, so drift along a sequence is not captured.

**Setup, apart from the fit clock** (elapsed minus fit seconds, GPU-alone fits): median 2.88 s, range 0.76–3.36 s over 59 fits. 09's forecast itself took 0.33 (0.34) s, median (max), on the CPU before setup.

**Check against a real truncated run.** 09 `capped` frame 1 starts from the same frame-0 outline as carry frame 1 and was stopped by the unit cap at 247 units:

| case, data | start % (capped / carry) | capped end: units, loss, area % | carry trace at the same units: row, loss, area % |
|---|---|---|---|
| asymmetric, clean | 8.2231 / 8.2231 | 247, 4.701840e-04, 0.6647 | full_1_M11:4 at 247, 4.701840e-04, 0.6647 |
| c_shape, clean | 8.5490 / 8.5490 | 247, 5.134753e-05, 0.2141 | full_1_M11:4 at 247, 5.134753e-05, 0.2141 |
| hook, clean | 7.6397 / 7.6397 | 247, 2.035309e-04, 0.5518 | full_2_M15:0 at 247, 2.035309e-04, 0.5518 |
| asymmetric, d0 | 8.2237 / 8.2237 | 247, 4.972458e-04, 0.6944 | full_1_M11:4 at 247, 4.972458e-04, 0.6944 |
| hook, d0 | 7.6358 / 7.6358 | 247, 2.831364e-04, 0.7606 | full_2_M15:0 at 247, 2.831364e-04, 0.7606 |

#### Tracked fits, by data and step size

| rule | group | fits | fired | hand-over units, median (max) | share of full units, median (max) | seconds, median (max), GPU alone | area error at hand-over %, median (max) | full schedule % | worse than full, points, median (max) | within 5%: hand-over / full |
|---|---|---|---|---|---|---|---|---|---|---|
| full schedule | clean 5° | 15 | – | 1826 (2206) | 1.00 (1.00) | 17.3 (23.1) | 0.06 (0.45) | 0.06 (0.45) | 0.00 (0.00) | 15 / 15 |
| full schedule | clean 15° | 16 | – | 2642.5 (4734) | 1.00 (1.00) | 26.0 (234.4) | 0.25 (4.14) | 0.25 (4.14) | 0.00 (0.00) | 16 / 16 |
| full schedule | noisy 5° | 12 | – | 798 (1026) | 1.00 (1.00) | 7.3 (9.0) | 0.26 (1.89) | 0.26 (1.89) | 0.00 (0.00) | 12 / 12 |
| full schedule | noisy 15° | 9 | – | 1197 (4904) | 1.00 (1.00) | 13.0 (94.7) | 0.75 (3.00) | 0.75 (3.00) | 0.00 (0.00) | 9 / 9 |
| S(1, 1%) | clean 5° | 15 | 15 | 247 (304) | 0.12 (0.17) | 2.0 (2.7) | 0.57 (0.81) | 0.06 (0.45) | 0.36 (0.79) | 15 / 15 |
| S(1, 1%) | clean 15° | 16 | 16 | 304 (931) | 0.13 (0.33) | 3.3 (20.1) | 2.32 (11.81) | 0.25 (4.14) | 2.00 (7.67) | 15 / 16 |
| S(1, 1%) | noisy 5° | 12 | 12 | 218.5 (304) | 0.28 (0.39) | 2.3 (2.7) | 0.76 (1.09) | 0.26 (1.89) | 0.28 (0.57) | 12 / 12 |
| S(1, 1%) | noisy 15° | 9 | 9 | 304 (646) | 0.22 (0.30) | 3.3 (6.6) | 2.26 (6.09) | 0.75 (3.00) | 1.54 (3.09) | 8 / 9 |
| S(2, 1%) | clean 5° | 15 | 15 | 361 (475) | 0.22 (0.32) | 3.2 (4.6) | 0.53 (0.81) | 0.06 (0.45) | 0.18 (0.79) | 15 / 15 |
| S(2, 1%) | clean 15° | 16 | 16 | 361 (2014) | 0.15 (0.71) | 4.0 (74.8) | 2.32 (5.64) | 0.25 (4.14) | 1.92 (3.01) | 15 / 16 |
| S(2, 1%) | noisy 5° | 12 | 12 | 361 (475) | 0.37 (0.76) | 3.1 (4.4) | 0.72 (1.07) | 0.26 (1.89) | 0.25 (0.57) | 12 / 12 |
| S(2, 1%) | noisy 15° | 9 | 9 | 361 (703) | 0.26 (0.35) | 3.9 (7.2) | 2.26 (6.09) | 0.75 (3.00) | 1.54 (3.09) | 8 / 9 |
| S(1, 10%) | clean 5° | 15 | 15 | 190 (247) | 0.11 (0.14) | 1.9 (2.2) | 0.57 (0.81) | 0.06 (0.45) | 0.36 (0.79) | 15 / 15 |
| S(1, 10%) | clean 15° | 16 | 16 | 304 (475) | 0.11 (0.19) | 3.1 (10.2) | 2.32 (13.92) | 0.25 (4.14) | 2.00 (9.78) | 15 / 16 |
| S(1, 10%) | noisy 5° | 12 | 12 | 190 (247) | 0.24 (0.33) | 2.0 (2.3) | 0.76 (1.09) | 0.26 (1.89) | 0.28 (0.57) | 12 / 12 |
| S(1, 10%) | noisy 15° | 9 | 9 | 247 (361) | 0.21 (0.30) | 3.0 (6.1) | 2.26 (8.13) | 0.75 (3.00) | 1.71 (6.65) | 7 / 9 |
| S(2, 10%) | clean 5° | 15 | 15 | 247 (475) | 0.15 (0.26) | 2.5 (4.0) | 0.53 (0.81) | 0.06 (0.45) | 0.36 (0.79) | 15 / 15 |
| S(2, 10%) | clean 15° | 16 | 16 | 361 (532) | 0.14 (0.22) | 3.8 (11.5) | 2.32 (13.01) | 0.25 (4.14) | 2.00 (8.88) | 15 / 16 |
| S(2, 10%) | noisy 5° | 12 | 12 | 247 (418) | 0.31 (0.73) | 2.5 (4.2) | 0.74 (1.09) | 0.26 (1.89) | 0.28 (0.57) | 12 / 12 |
| S(2, 10%) | noisy 15° | 9 | 9 | 304 (418) | 0.25 (0.35) | 3.7 (7.1) | 2.26 (7.53) | 0.75 (3.00) | 1.70 (6.05) | 7 / 9 |
| G(10%) | clean 5° | 15 | 5 | 1769 (2206) | 1.00 (1.00) | 16.3 (23.1) | 0.06 (0.45) | 0.06 (0.45) | 0.00 (0.03) | 15 / 15 |
| G(10%) | clean 15° | 16 | 6 | 2329.5 (4734) | 1.00 (1.00) | 21.6 (234.4) | 0.25 (4.14) | 0.25 (4.14) | 0.00 (0.16) | 16 / 16 |
| G(10%) | noisy 5° | 12 | 2 | 769.5 (969) | 1.00 (1.00) | 7.3 (9.0) | 0.26 (1.07) | 0.26 (1.89) | 0.00 (0.01) | 12 / 12 |
| G(10%) | noisy 15° | 9 | 2 | 1197 (2242) | 1.00 (1.00) | 13.0 (33.0) | 0.75 (5.62) | 0.75 (3.00) | 0.00 (2.63) | 8 / 9 |
| G(50%) | clean 5° | 15 | 8 | 1482 (2206) | 0.97 (1.00) | 12.4 (17.6) | 0.06 (0.57) | 0.06 (0.45) | 0.00 (0.37) | 15 / 15 |
| G(50%) | clean 15° | 16 | 11 | 1719.5 (2641) | 0.84 (1.00) | 17.9 (205.1) | 0.39 (9.13) | 0.25 (4.14) | 0.01 (4.99) | 15 / 16 |
| G(50%) | noisy 5° | 12 | 12 | 617.5 (931) | 0.89 (0.96) | 5.5 (7.5) | 0.35 (1.07) | 0.26 (1.89) | 0.00 (0.25) | 12 / 12 |
| G(50%) | noisy 15° | 9 | 7 | 1159 (1976) | 0.97 (1.00) | 13.0 (21.0) | 0.78 (5.77) | 0.75 (3.00) | 0.00 (2.77) | 8 / 9 |
| G(90%) | clean 5° | 15 | 15 | 532 (1102) | 0.30 (0.56) | 4.5 (10.6) | 0.27 (0.67) | 0.06 (0.45) | 0.18 (0.50) | 15 / 15 |
| G(90%) | clean 15° | 16 | 16 | 788.5 (1368) | 0.33 (0.51) | 7.7 (25.4) | 1.40 (11.81) | 0.25 (4.14) | 1.08 (7.67) | 15 / 16 |
| G(90%) | noisy 5° | 12 | 12 | 475 (589) | 0.60 (0.76) | 4.4 (5.4) | 0.54 (1.07) | 0.26 (1.89) | 0.14 (0.48) | 12 / 12 |
| G(90%) | noisy 15° | 9 | 9 | 703 (1159) | 0.51 (0.68) | 6.9 (15.5) | 1.58 (5.77) | 0.75 (3.00) | 0.46 (2.77) | 8 / 9 |
| F(1) | clean 5° | 15 | 15 | 247 (361) | 0.14 (0.20) | 2.4 (3.2) | 0.57 (0.81) | 0.06 (0.45) | 0.36 (0.79) | 15 / 15 |
| F(1) | clean 15° | 16 | 16 | 446.5 (931) | 0.17 (0.33) | 4.5 (20.1) | 2.32 (11.81) | 0.25 (4.14) | 2.00 (7.67) | 15 / 16 |
| F(1) | noisy 5° | 12 | 12 | 247 (361) | 0.31 (0.39) | 2.4 (3.1) | 0.76 (1.09) | 0.26 (1.89) | 0.28 (0.57) | 12 / 12 |
| F(1) | noisy 15° | 9 | 9 | 418 (817) | 0.36 (0.44) | 4.4 (8.3) | 2.26 (6.09) | 0.75 (3.00) | 1.54 (3.09) | 8 / 9 |
| F(3) | clean 5° | 15 | 15 | 646 (817) | 0.38 (0.44) | 5.9 (6.4) | 0.24 (0.53) | 0.06 (0.45) | 0.06 (0.29) | 15 / 15 |
| F(3) | clean 15° | 16 | 16 | 969 (2470) | 0.44 (0.87) | 9.2 (98.2) | 0.76 (5.49) | 0.25 (4.14) | 0.51 (2.27) | 15 / 16 |
| F(3) | noisy 5° | 12 | 12 | 646 (817) | 0.83 (0.94) | 6.1 (7.3) | 0.39 (1.07) | 0.26 (1.89) | 0.05 (0.14) | 12 / 12 |
| F(3) | noisy 15° | 9 | 9 | 931 (1463) | 0.68 (0.89) | 10.5 (22.8) | 1.03 (5.75) | 0.75 (3.00) | 0.19 (2.75) | 8 / 9 |

"Fired": the rule handed over before the fit's own end. Where it never fires, the hand-over is the fit's end, as run. Seconds are the fit clock (GPU alone only); setup is apart, below.

#### Tracked fits, by data, activity and arm

| rule | group | fits | fired | hand-over units, median (max) | share of full units, median (max) | seconds, median (max), GPU alone | area error at hand-over %, median (max) | full schedule % | worse than full, points, median (max) | within 5%: hand-over / full |
|---|---|---|---|---|---|---|---|---|---|---|
| full schedule | clean 07 previous | 12 | – | 2177.5 (4734) | 1.00 (1.00) | 20.9 (121.1) | 0.14 (2.02) | 0.14 (2.02) | 0.00 (0.00) | 12 / 12 |
| full schedule | clean 09 forecast | 8 | – | 1959 (2738) | 1.00 (1.00) | 20.5 (234.4) | 0.20 (2.12) | 0.20 (2.12) | 0.00 (0.00) | 8 / 8 |
| full schedule | clean 09 previous | 11 | – | 1978 (2851) | 1.00 (1.00) | 19.8 (123.7) | 0.11 (4.14) | 0.11 (4.14) | 0.00 (0.00) | 11 / 11 |
| full schedule | noisy 07 previous | 10 | – | 997.5 (4904) | 1.00 (1.00) | 8.1 (94.7) | 0.59 (3.00) | 0.59 (3.00) | 0.00 (0.00) | 10 / 10 |
| full schedule | noisy 09 forecast | 5 | – | 1197 (2280) | 1.00 (1.00) | 12.8 (25.0) | 0.74 (1.48) | 0.74 (1.48) | 0.00 (0.00) | 5 / 5 |
| full schedule | noisy 09 previous | 6 | – | 969 (1197) | 1.00 (1.00) | 8.4 (13.0) | 0.51 (1.12) | 0.51 (1.12) | 0.00 (0.00) | 6 / 6 |
| S(1, 1%) | clean 07 previous | 12 | 12 | 275.5 (361) | 0.11 (0.19) | 2.5 (4.7) | 1.16 (4.46) | 0.14 (2.02) | 0.95 (3.01) | 12 / 12 |
| S(1, 1%) | clean 09 forecast | 8 | 8 | 190 (532) | 0.09 (0.20) | 2.2 (9.0) | 1.87 (4.29) | 0.20 (2.12) | 1.68 (2.45) | 8 / 8 |
| S(1, 1%) | clean 09 previous | 11 | 11 | 304 (931) | 0.14 (0.33) | 2.7 (20.1) | 0.66 (11.81) | 0.11 (4.14) | 0.60 (7.67) | 10 / 11 |
| S(1, 1%) | noisy 07 previous | 10 | 10 | 247 (361) | 0.25 (0.39) | 2.9 (6.1) | 0.96 (6.09) | 0.59 (3.00) | 0.56 (3.09) | 9 / 10 |
| S(1, 1%) | noisy 09 forecast | 5 | 5 | 190 (646) | 0.18 (0.28) | 2.6 (6.6) | 1.91 (2.77) | 0.74 (1.48) | 1.17 (1.70) | 5 / 5 |
| S(1, 1%) | noisy 09 previous | 6 | 6 | 275.5 (304) | 0.30 (0.33) | 2.6 (3.9) | 0.76 (2.88) | 0.51 (1.12) | 0.49 (1.76) | 6 / 6 |
| S(2, 1%) | clean 07 previous | 12 | 12 | 389.5 (475) | 0.13 (0.30) | 3.0 (5.6) | 1.16 (4.46) | 0.14 (2.02) | 0.95 (3.01) | 12 / 12 |
| S(2, 1%) | clean 09 forecast | 8 | 8 | 275.5 (589) | 0.14 (0.26) | 3.3 (10.0) | 1.87 (4.30) | 0.20 (2.12) | 1.68 (2.45) | 8 / 8 |
| S(2, 1%) | clean 09 previous | 11 | 11 | 418 (2014) | 0.20 (0.71) | 4.0 (74.8) | 0.66 (5.64) | 0.11 (4.14) | 0.60 (2.71) | 10 / 11 |
| S(2, 1%) | noisy 07 previous | 10 | 10 | 418 (475) | 0.33 (0.76) | 4.4 (7.1) | 0.96 (6.09) | 0.59 (3.00) | 0.56 (3.09) | 9 / 10 |
| S(2, 1%) | noisy 09 forecast | 5 | 5 | 247 (703) | 0.25 (0.31) | 3.4 (7.2) | 1.91 (2.77) | 0.74 (1.48) | 1.17 (1.70) | 5 / 5 |
| S(2, 1%) | noisy 09 previous | 6 | 6 | 361 (418) | 0.35 (0.73) | 3.4 (4.6) | 0.73 (2.88) | 0.51 (1.12) | 0.49 (1.76) | 6 / 6 |
| S(1, 10%) | clean 07 previous | 12 | 12 | 247 (361) | 0.11 (0.19) | 2.1 (4.7) | 1.16 (4.46) | 0.14 (2.02) | 0.95 (3.01) | 12 / 12 |
| S(1, 10%) | clean 09 forecast | 8 | 8 | 161.5 (475) | 0.09 (0.18) | 1.8 (8.1) | 1.87 (4.27) | 0.20 (2.12) | 1.67 (2.45) | 8 / 8 |
| S(1, 10%) | clean 09 previous | 11 | 11 | 247 (475) | 0.13 (0.17) | 2.2 (10.2) | 0.66 (13.92) | 0.11 (4.14) | 0.60 (9.78) | 10 / 11 |
| S(1, 10%) | noisy 07 previous | 10 | 10 | 190 (361) | 0.23 (0.30) | 2.6 (6.1) | 0.96 (6.09) | 0.59 (3.00) | 0.56 (3.09) | 9 / 10 |
| S(1, 10%) | noisy 09 forecast | 5 | 5 | 133 (247) | 0.16 (0.18) | 1.8 (2.5) | 1.91 (8.13) | 0.74 (1.48) | 1.17 (6.65) | 4 / 5 |
| S(1, 10%) | noisy 09 previous | 6 | 6 | 247 (247) | 0.25 (0.33) | 2.2 (3.2) | 0.76 (2.88) | 0.51 (1.12) | 0.49 (1.76) | 6 / 6 |
| S(2, 10%) | clean 07 previous | 12 | 12 | 332.5 (475) | 0.13 (0.24) | 2.6 (5.6) | 1.16 (4.46) | 0.14 (2.02) | 0.95 (3.01) | 12 / 12 |
| S(2, 10%) | clean 09 forecast | 8 | 8 | 247 (532) | 0.12 (0.26) | 2.8 (9.0) | 1.87 (4.29) | 0.20 (2.12) | 1.68 (2.45) | 8 / 8 |
| S(2, 10%) | clean 09 previous | 11 | 11 | 304 (532) | 0.17 (0.22) | 3.7 (11.5) | 0.66 (13.01) | 0.11 (4.14) | 0.60 (8.88) | 10 / 11 |
| S(2, 10%) | noisy 07 previous | 10 | 10 | 247 (418) | 0.29 (0.39) | 3.2 (7.1) | 0.96 (6.09) | 0.59 (3.00) | 0.56 (3.09) | 9 / 10 |
| S(2, 10%) | noisy 09 forecast | 5 | 5 | 190 (304) | 0.21 (0.26) | 2.6 (3.2) | 1.91 (7.53) | 0.74 (1.48) | 1.17 (6.05) | 4 / 5 |
| S(2, 10%) | noisy 09 previous | 6 | 6 | 304 (418) | 0.31 (0.73) | 3.3 (4.2) | 0.73 (2.88) | 0.51 (1.12) | 0.49 (1.76) | 6 / 6 |
| G(10%) | clean 07 previous | 12 | 1 | 2073 (4734) | 1.00 (1.00) | 20.9 (120.1) | 0.14 (2.07) | 0.14 (2.02) | 0.00 (0.06) | 12 / 12 |
| G(10%) | clean 09 forecast | 8 | 4 | 1845 (2680) | 1.00 (1.00) | 16.9 (234.4) | 0.20 (2.12) | 0.20 (2.12) | 0.00 (0.07) | 8 / 8 |
| G(10%) | clean 09 previous | 11 | 6 | 1807 (2812) | 1.00 (1.00) | 18.5 (119.9) | 0.11 (4.14) | 0.11 (4.14) | 0.00 (0.16) | 11 / 11 |
| G(10%) | noisy 07 previous | 10 | 3 | 883.5 (2052) | 1.00 (1.00) | 8.1 (33.0) | 0.60 (5.62) | 0.59 (3.00) | 0.00 (2.63) | 9 / 10 |
| G(10%) | noisy 09 forecast | 5 | 1 | 1197 (2242) | 1.00 (1.00) | 12.8 (24.5) | 0.74 (1.48) | 0.74 (1.48) | 0.00 (0.00) | 5 / 5 |
| G(10%) | noisy 09 previous | 6 | 0 | 969 (1197) | 1.00 (1.00) | 8.4 (13.0) | 0.51 (1.12) | 0.51 (1.12) | 0.00 (0.00) | 6 / 6 |
| G(50%) | clean 07 previous | 12 | 7 | 1626.5 (2244) | 0.75 (1.00) | 17.0 (19.2) | 0.22 (3.72) | 0.14 (2.02) | 0.01 (2.27) | 12 / 12 |
| G(50%) | clean 09 forecast | 8 | 5 | 1520 (2641) | 0.91 (1.00) | 15.9 (205.1) | 0.24 (2.12) | 0.20 (2.12) | 0.00 (0.37) | 8 / 8 |
| G(50%) | clean 09 previous | 11 | 7 | 1520 (2605) | 0.84 (1.00) | 15.4 (30.8) | 0.16 (9.13) | 0.11 (4.14) | 0.00 (4.99) | 10 / 11 |
| G(50%) | noisy 07 previous | 10 | 9 | 845.5 (1368) | 0.95 (1.00) | 7.8 (15.5) | 0.59 (5.77) | 0.59 (3.00) | 0.00 (2.77) | 9 / 10 |
| G(50%) | noisy 09 forecast | 5 | 5 | 817 (1976) | 0.82 (0.97) | 9.0 (21.0) | 0.76 (1.52) | 0.74 (1.48) | 0.04 (0.25) | 5 / 5 |
| G(50%) | noisy 09 previous | 6 | 5 | 817 (1083) | 0.89 (1.00) | 7.4 (13.0) | 0.54 (1.12) | 0.51 (1.12) | 0.02 (0.14) | 6 / 6 |
| G(90%) | clean 07 previous | 12 | 12 | 646 (874) | 0.28 (0.38) | 6.6 (11.3) | 0.55 (3.73) | 0.14 (2.02) | 0.49 (2.28) | 12 / 12 |
| G(90%) | clean 09 forecast | 8 | 8 | 332.5 (1368) | 0.14 (0.51) | 3.8 (25.4) | 0.71 (2.63) | 0.20 (2.12) | 0.49 (2.45) | 8 / 8 |
| G(90%) | clean 09 previous | 11 | 11 | 817 (1102) | 0.34 (0.56) | 7.3 (20.1) | 0.35 (11.81) | 0.11 (4.14) | 0.15 (7.67) | 10 / 11 |
| G(90%) | noisy 07 previous | 10 | 10 | 532 (988) | 0.60 (0.76) | 5.4 (15.5) | 0.72 (5.77) | 0.59 (3.00) | 0.19 (2.77) | 9 / 10 |
| G(90%) | noisy 09 forecast | 5 | 5 | 304 (1159) | 0.29 (0.51) | 4.2 (11.8) | 0.89 (2.65) | 0.74 (1.48) | 0.37 (1.70) | 5 / 5 |
| G(90%) | noisy 09 previous | 6 | 6 | 589 (703) | 0.61 (0.73) | 5.2 (8.9) | 0.55 (1.58) | 0.51 (1.12) | 0.16 (0.46) | 6 / 6 |
| F(1) | clean 07 previous | 12 | 12 | 361 (532) | 0.15 (0.25) | 4.3 (6.5) | 1.16 (4.46) | 0.14 (2.02) | 0.95 (3.01) | 12 / 12 |
| F(1) | clean 09 forecast | 8 | 8 | 304 (760) | 0.14 (0.28) | 3.7 (12.9) | 1.87 (4.30) | 0.20 (2.12) | 1.68 (2.45) | 8 / 8 |
| F(1) | clean 09 previous | 11 | 11 | 361 (931) | 0.17 (0.33) | 3.2 (20.1) | 0.66 (11.81) | 0.11 (4.14) | 0.60 (7.67) | 10 / 11 |
| F(1) | noisy 07 previous | 10 | 10 | 275.5 (589) | 0.35 (0.44) | 3.4 (7.1) | 0.96 (6.09) | 0.59 (3.00) | 0.56 (3.09) | 9 / 10 |
| F(1) | noisy 09 forecast | 5 | 5 | 304 (817) | 0.26 (0.36) | 3.9 (8.3) | 1.91 (2.77) | 0.74 (1.48) | 1.17 (1.70) | 5 / 5 |
| F(1) | noisy 09 previous | 6 | 6 | 332.5 (418) | 0.35 (0.39) | 3.1 (5.3) | 0.76 (2.88) | 0.51 (1.12) | 0.49 (1.76) | 6 / 6 |
| F(3) | clean 07 previous | 12 | 12 | 845.5 (1102) | 0.36 (0.45) | 8.3 (19.2) | 0.42 (3.72) | 0.14 (2.02) | 0.28 (2.27) | 12 / 12 |
| F(3) | clean 09 forecast | 8 | 8 | 817 (2166) | 0.41 (0.81) | 8.3 (50.9) | 0.35 (2.44) | 0.20 (2.12) | 0.18 (0.72) | 8 / 8 |
| F(3) | clean 09 previous | 11 | 11 | 817 (2470) | 0.44 (0.87) | 6.4 (98.2) | 0.24 (5.49) | 0.11 (4.14) | 0.14 (1.35) | 10 / 11 |
| F(3) | noisy 07 previous | 10 | 10 | 731.5 (1463) | 0.83 (0.94) | 6.6 (22.8) | 0.60 (5.75) | 0.59 (3.00) | 0.04 (2.75) | 9 / 10 |
| F(3) | noisy 09 forecast | 5 | 5 | 817 (1444) | 0.68 (0.82) | 9.0 (14.7) | 0.75 (1.64) | 0.74 (1.48) | 0.13 (0.39) | 5 / 5 |
| F(3) | noisy 09 previous | 6 | 6 | 817 (931) | 0.84 (0.93) | 6.9 (11.4) | 0.54 (1.32) | 0.51 (1.12) | 0.08 (0.20) | 6 / 6 |

"Fired": the rule handed over before the fit's own end. Where it never fires, the hand-over is the fit's end, as run. Seconds are the fit clock (GPU alone only); setup is apart, below.

#### Missed and no-usable-state fits (apart)

| rule | group | fits | fired | hand-over units, median (max) | share of full units, median (max) | seconds, median (max), GPU alone | area error at hand-over %, median (max) | full schedule % | worse than full, points, median (max) | within 5%: hand-over / full |
|---|---|---|---|---|---|---|---|---|---|---|
| full schedule | no usable state | 6 | – | 2263 (3213) | 1.00 (1.00) | 71.3 (120.1) | – | – | – | 0 / 0 |
| full schedule | missed | 12 | – | 1711.5 (3592) | 1.00 (1.00) | 91.6 (189.6) | 28.18 (65.74) | 28.18 (65.74) | 0.00 (0.00) | 0 / 0 |
| S(1, 1%) | no usable state | 6 | 6 | 361 (760) | 0.18 (0.49) | 9.5 (9.9) | 32.84 (65.40) | – | – | 0 / 0 |
| S(1, 1%) | missed | 12 | 7 | 304 (988) | 0.38 (1.00) | 9.7 (189.6) | 33.11 (65.74) | 28.18 (65.74) | 0.00 (26.61) | 0 / 0 |
| S(2, 1%) | no usable state | 6 | 5 | 418 (1541) | 0.19 (1.00) | 10.9 (20.0) | 44.42 (65.40) | – | – | 0 / 0 |
| S(2, 1%) | missed | 12 | 7 | 332.5 (1045) | 0.41 (1.00) | 12.9 (189.6) | 33.11 (65.74) | 28.18 (65.74) | 0.00 (25.54) | 0 / 0 |
| S(1, 10%) | no usable state | 6 | 6 | 133 (475) | 0.08 (0.31) | 4.5 (9.6) | 33.78 (65.40) | – | – | 0 / 0 |
| S(1, 10%) | missed | 12 | 8 | 161.5 (304) | 0.12 (1.00) | 5.2 (189.6) | 33.66 (65.74) | 28.18 (65.74) | 0.55 (35.71) | 0 / 0 |
| S(2, 10%) | no usable state | 6 | 6 | 190 (532) | 0.12 (0.35) | 5.4 (16.7) | 33.80 (65.40) | – | – | 0 / 0 |
| S(2, 10%) | missed | 12 | 8 | 190 (361) | 0.15 (1.00) | 6.9 (189.6) | 33.11 (65.74) | 28.18 (65.74) | 0.00 (32.46) | 0 / 0 |
| G(10%) | no usable state | 6 | 6 | 988 (2660) | 0.45 (0.83) | 28.5 (81.3) | 25.65 (65.40) | – | – | 0 / 0 |
| G(10%) | missed | 12 | 9 | 503.5 (3021) | 0.89 (1.00) | 47.2 (92.0) | 28.56 (65.74) | 28.18 (65.74) | 0.00 (4.16) | 0 / 0 |
| G(50%) | no usable state | 6 | 6 | 817 (1273) | 0.33 (0.53) | 14.3 (37.5) | 27.76 (65.40) | – | – | 0 / 0 |
| G(50%) | missed | 12 | 11 | 361 (3021) | 0.62 (1.00) | 27.5 (92.0) | 33.11 (65.74) | 28.18 (65.74) | 0.00 (17.87) | 0 / 0 |
| G(90%) | no usable state | 6 | 6 | 788.5 (1273) | 0.33 (0.49) | 14.3 (37.5) | 27.76 (65.40) | – | – | 0 / 0 |
| G(90%) | missed | 12 | 12 | 332.5 (1273) | 0.47 (0.84) | 24.6 (62.1) | 33.11 (65.74) | 28.18 (65.74) | 0.00 (17.87) | 0 / 0 |
| F(1) | no usable state | 6 | 6 | 627 (1273) | 0.27 (0.49) | 13.9 (31.1) | 27.76 (65.40) | – | – | 0 / 0 |
| F(1) | missed | 12 | 12 | 332.5 (1273) | 0.47 (0.84) | 24.6 (62.1) | 33.11 (65.74) | 28.18 (65.74) | 0.00 (17.87) | 0 / 0 |
| F(3) | no usable state | 6 | 6 | 1045 (2242) | 0.48 (0.75) | 32.1 (81.3) | 25.65 (65.40) | – | – | 0 / 0 |
| F(3) | missed | 12 | 7 | 532 (2869) | 0.97 (1.00) | 49.7 (189.6) | 28.56 (65.74) | 28.18 (65.74) | 0.00 (4.16) | 0 / 0 |

"Fired": the rule handed over before the fit's own end. Where it never fires, the hand-over is the fit's end, as run. Seconds are the fit clock (GPU alone only); setup is apart, below.

A hand-over state of a no-usable-state fit is a saved accepted state, but its outline was not checked for self-crossing here: the traces keep the area error only, not the outline.

#### Noisy fits: the noise stop against the rules

20 of 28 noisy carried and forecast fits ended at the noise level. The others: 07 d0 asymmetric 5 previous (TRIAL_WALL_LIMIT, miss, 1711 units), 07 d0 c_shape 4 previous (COMPLETED_SCHEDULE, corrected, 4904 units), 07 d0 c_shape 5 previous (TRIAL_WALL_LIMIT, no usable state, 2985 units), 07 d0 hook 3 previous (COMPLETED_SCHEDULE, no usable state, 3213 units), 09 d0 asymmetric 3 previous (COMPLETED_SCHEDULE, no usable state, 1541 units), 09 d0 asymmetric 4 forecast (COMPLETED_SCHEDULE, no usable state, 1085 units), 09 d0 hook 5 forecast (NUMERICAL_FAILURE, miss, 3078 units), 09 d0 hook 5 previous (NUMERICAL_FAILURE, miss, 361 units).

| rule | noise-stopped fits where the rule hands over earlier | hand-over units / noise-stop units, median (max) | area error change, points, median (max) |
|---|---|---|---|
| S(1, 1%) | 20 of 20 | 0.25 (0.39) | 0.53 (1.77) |
| S(2, 1%) | 20 of 20 | 0.31 (0.76) | 0.53 (1.77) |
| S(1, 10%) | 20 of 20 | 0.23 (0.33) | 0.53 (6.65) |
| S(2, 10%) | 20 of 20 | 0.27 (0.73) | 0.53 (6.05) |
| G(10%) | 3 of 20 | 1.00 (1.00) | 0.00 (0.01) |
| G(50%) | 18 of 20 | 0.94 (1.00) | 0.00 (0.25) |
| G(90%) | 20 of 20 | 0.60 (0.76) | 0.17 (1.70) |
| F(1) | 20 of 20 | 0.32 (0.44) | 0.53 (1.77) |
| F(3) | 20 of 20 | 0.82 (0.94) | 0.06 (0.56) |

#### Every carried and forecast fit

Each cell: hand-over units · area error %. "=" means the rule never fired, so the fit ran as it ran.

| fit | step | reading | full: units · % | S(1, 1%) | S(2, 1%) | S(1, 10%) | S(2, 10%) | G(10%) | G(50%) | G(90%) | F(1) | F(3) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 07 clean asymmetric 1 previous | 5° | corrected | 2149 · 0.02 | 190 · 0.80 | 247 · 0.80 | 190 · 0.80 | 247 · 0.80 | = | = | 532 · 0.48 | 247 · 0.80 | 760 · 0.30 |
| 07 clean asymmetric 2 previous | 5° | corrected | 2206 · 0.02 | 190 · 0.81 | 247 · 0.81 | 190 · 0.81 | 247 · 0.81 | = | = | 589 · 0.51 | 304 · 0.81 | 817 · 0.30 |
| 07 clean asymmetric 3 previous | 15° | corrected | 2529 · 0.11 | 304 · 2.18 | 361 · 2.18 | 304 · 2.18 | 361 · 2.18 | = | 2244 · 0.13 | 874 · 1.40 | 532 · 2.18 | 1102 · 0.70 |
| 07 clean asymmetric 4 previous | 15° | corrected | 3061 · 0.19 | 304 · 2.11 | 361 · 2.11 | 247 · 2.12 | 304 · 2.11 | = | 1862 · 0.45 | 817 · 1.39 | 532 · 2.11 | 1045 · 0.79 |
| 07 clean asymmetric 5 previous | 45° | no usable state | 3061 · – | 646 · 46.84 | 703 · 46.76 | 133 · 46.73 | 190 · 47.25 | 1159 · 46.67 | 817 · 46.68 | 817 · 46.68 | 817 · 46.68 | 1216 · 46.67 |
| 07 clean c_shape 1 previous | 5° | corrected | 1598 · 0.00 | 247 · 0.37 | 475 · 0.19 | 190 · 0.37 | 247 · 0.37 | = | = | 475 · 0.19 | 247 · 0.37 | 703 · 0.07 |
| 07 clean c_shape 2 previous | 5° | corrected | 1655 · 0.00 | 247 · 0.38 | 475 · 0.19 | 190 · 0.38 | 247 · 0.38 | = | = | 475 · 0.19 | 247 · 0.38 | 703 · 0.07 |
| 07 clean c_shape 3 previous | 15° | corrected | 1921 · 0.07 | 361 · 1.51 | 418 · 1.51 | 361 · 1.51 | 418 · 1.51 | = | = | 703 · 0.57 | 475 · 1.51 | 874 · 0.27 |
| 07 clean c_shape 4 previous | 15° | corrected | 3536 · 0.17 | 361 · 2.09 | 418 · 2.09 | 361 · 2.09 | 418 · 2.09 | = | 1539 · 1.13 | 760 · 1.37 | 532 · 2.09 | 988 · 1.25 |
| 07 clean c_shape 5 previous | 45° | miss | 3592 · 19.97 | 361 · 46.58 | 418 · 45.51 | 133 · 55.69 | 190 · 52.44 | 2869 · 24.14 | 1273 · 37.84 | 1273 · 37.84 | 1273 · 37.84 | 2869 · 24.14 |
| 07 clean hook 1 previous | 5° | corrected | 1712 · 0.30 | 247 · 0.41 | 475 · 0.30 | 190 · 0.41 | 247 · 0.41 | = | 646 · 0.31 | 646 · 0.31 | 247 · 0.41 | 646 · 0.31 |
| 07 clean hook 2 previous | 5° | corrected | 1997 · 0.45 | 247 · 0.58 | 475 · 0.53 | 247 · 0.58 | 475 · 0.53 | = | 646 · 0.53 | 646 · 0.53 | 247 · 0.58 | 646 · 0.53 |
| 07 clean hook 3 previous | 15° | corrected | 4734 · 1.45 | 304 · 4.46 | 361 · 4.46 | 304 · 4.46 | 361 · 4.46 | = | 950 · 3.72 | 646 · 3.73 | 418 · 4.46 | 950 · 3.72 |
| 07 clean hook 4 previous | 15° | corrected | 3062 · 2.02 | 304 · 3.12 | 361 · 3.12 | 304 · 3.12 | 361 · 3.12 | 1425 · 2.07 | 874 · 2.97 | 646 · 2.97 | 418 · 3.12 | 874 · 2.97 |
| 07 clean hook 5 previous | 45° | miss | 1959 · 43.65 | 247 · 46.60 | 304 · 46.56 | 133 · 47.54 | 190 · 46.76 | 646 · 46.49 | 361 · 46.54 | 361 · 46.54 | 361 · 46.54 | 703 · 46.49 |
| 09 clean asymmetric 2 forecast | 5° | held | 1826 · 0.19 | 133 · 0.67 | 190 · 0.67 | 133 · 0.67 | 190 · 0.67 | 1769 · 0.19 | 1482 · 0.17 | 247 · 0.67 | 247 · 0.67 | 703 · 0.26 |
| 09 clean asymmetric 3 forecast | 15° | corrected | 2680 · 2.12 | 532 · 4.29 | 589 · 4.30 | 475 · 4.27 | 532 · 4.29 | = | 2641 · 2.12 | 1368 · 2.63 | 760 · 4.30 | 2166 · 2.44 |
| 09 clean asymmetric 4 forecast | 15° | miss | 58 · 23.37 | = | = | = | = | 19 · 23.37 | 19 · 23.37 | 19 · 23.37 | 19 · 23.37 | = |
| 09 clean asymmetric 5 forecast | 45° | miss | 58 · 65.74 | = | = | = | = | 19 · 65.74 | 19 · 65.74 | 19 · 65.74 | 19 · 65.74 | = |
| 09 clean c_shape 2 forecast | 5° | held | 1370 · 0.00 | 133 · 0.27 | 361 · 0.10 | 133 · 0.27 | 361 · 0.10 | = | = | 133 · 0.27 | 133 · 0.27 | 532 · 0.06 |
| 09 clean c_shape 3 forecast | 15° | corrected | 1997 · 0.01 | 304 · 1.90 | 361 · 1.90 | 304 · 1.90 | 361 · 1.90 | = | = | 703 · 0.75 | 418 · 1.90 | 931 · 0.23 |
| 09 clean c_shape 4 forecast | 15° | held | 2434 · 0.01 | 190 · 2.46 | 247 · 2.46 | 190 · 2.46 | 247 · 2.46 | = | = | 361 · 2.46 | 361 · 2.46 | 1045 · 0.73 |
| 09 clean c_shape 5 forecast | 45° | miss | 190 · 32.98 | = | = | = | = | = | 133 · 32.98 | 133 · 32.98 | 133 · 32.98 | = |
| 09 clean hook 2 forecast | 5° | held | 1921 · 0.20 | 133 · 0.57 | 190 · 0.57 | 133 · 0.57 | 190 · 0.57 | 1921 · 0.20 | 190 · 0.57 | 190 · 0.57 | 190 · 0.57 | 589 · 0.24 |
| 09 clean hook 3 forecast | 15° | corrected | 1807 · 0.31 | 247 · 1.84 | 304 · 1.84 | 190 · 1.83 | 247 · 1.84 | 1520 · 0.32 | 1520 · 0.32 | 817 · 0.44 | 304 · 1.84 | 817 · 0.44 |
| 09 clean hook 4 forecast | 15° | held | 2738 · 0.56 | 190 · 2.39 | 247 · 2.39 | 133 · 2.39 | 190 · 2.39 | 1520 · 0.63 | 1520 · 0.63 | 304 · 2.39 | 304 · 2.39 | 817 · 0.95 |
| 09 clean hook 5 forecast | 45° | miss | 2432 · 9.99 | 931 · 16.61 | 988 · 16.56 | 247 · 25.55 | 304 · 24.27 | 2375 · 9.99 | 2375 · 9.99 | 1273 · 16.47 | 1273 · 16.47 | 2375 · 9.99 |
| 09 clean asymmetric 1 previous | 5° | corrected | 1807 · 0.06 | 304 · 0.66 | 361 · 0.66 | 247 · 0.66 | 304 · 0.66 | = | = | 760 · 0.21 | 361 · 0.66 | 760 · 0.21 |
| 09 clean asymmetric 2 previous | 5° | corrected | 2206 · 0.11 | 304 · 0.65 | 361 · 0.65 | 247 · 0.65 | 304 · 0.65 | = | 1615 · 0.16 | 589 · 0.35 | 361 · 0.65 | 817 · 0.25 |
| 09 clean asymmetric 3 previous | 15° | corrected | 2851 · 4.14 | 931 · 11.81 | 2014 · 5.64 | 475 · 13.92 | 532 · 13.01 | 2812 · 4.14 | 1159 · 9.13 | 931 · 11.81 | 931 · 11.81 | 2470 · 5.49 |
| 09 clean asymmetric 4 previous | 15° | miss | 1712 · 23.38 | 76 · 23.34 | 133 · 23.34 | 76 · 23.34 | 133 · 23.34 | 190 · 23.34 | 190 · 23.34 | 190 · 23.34 | 190 · 23.34 | 304 · 23.34 |
| 09 clean asymmetric 5 previous | 45° | no usable state | 1085 · – | 76 · 65.40 | 133 · 65.40 | 76 · 65.40 | 133 · 65.40 | 247 · 65.40 | 247 · 65.40 | 247 · 65.40 | 247 · 65.40 | 361 · 65.40 |
| 09 clean c_shape 1 previous | 5° | corrected | 1484 · 0.00 | 247 · 0.21 | 475 · 0.11 | 190 · 0.21 | 247 · 0.21 | 1446 · 0.00 | 1446 · 0.00 | 475 · 0.11 | 247 · 0.21 | 646 · 0.06 |
| 09 clean c_shape 2 previous | 5° | corrected | 1484 · 0.00 | 247 · 0.28 | 475 · 0.10 | 190 · 0.28 | 247 · 0.28 | = | = | 475 · 0.10 | 247 · 0.28 | 646 · 0.06 |
| 09 clean c_shape 3 previous | 15° | corrected | 2225 · 0.01 | 418 · 2.25 | 475 · 2.25 | 361 · 2.25 | 418 · 2.25 | = | = | 817 · 0.77 | 532 · 2.25 | 1045 · 0.23 |
| 09 clean c_shape 4 previous | 15° | corrected | 2605 · 0.05 | 361 · 2.76 | 418 · 2.76 | 361 · 2.76 | 418 · 2.76 | = | = | 874 · 1.65 | 475 · 2.76 | 1159 · 0.67 |
| 09 clean c_shape 5 previous | 45° | miss | 247 · 63.74 | = | = | = | = | = | 190 · 63.74 | 190 · 63.74 | 190 · 63.74 | = |
| 09 clean hook 1 previous | 5° | corrected | 1921 · 0.21 | 190 · 0.55 | 418 · 0.24 | 190 · 0.55 | 418 · 0.24 | 1560 · 0.24 | 1292 · 0.20 | 1064 · 0.20 | 190 · 0.55 | 589 · 0.20 |
| 09 clean hook 2 previous | 5° | corrected | 1978 · 0.20 | 190 · 0.57 | 247 · 0.57 | 190 · 0.57 | 247 · 0.57 | 1978 · 0.20 | 1387 · 0.22 | 1102 · 0.23 | 247 · 0.57 | 646 · 0.24 |
| 09 clean hook 3 previous | 15° | corrected | 1807 · 0.34 | 247 · 1.81 | 304 · 1.81 | 247 · 1.81 | 304 · 1.81 | 1750 · 0.34 | 1520 · 0.34 | 817 · 0.45 | 304 · 1.81 | 817 · 0.45 |
| 09 clean hook 4 previous | 15° | corrected | 2719 · 0.52 | 304 · 2.66 | 361 · 2.66 | 247 · 2.65 | 304 · 2.66 | 1577 · 0.67 | 1577 · 0.67 | 646 · 1.20 | 361 · 2.66 | 874 · 0.95 |
| 09 clean hook 5 previous | 45° | miss | 2128 · 10.39 | 475 · 31.36 | 532 · 30.93 | 304 · 32.70 | 361 · 32.22 | 2071 · 10.39 | 2071 · 10.39 | 1273 · 18.98 | 1273 · 18.98 | 2071 · 10.39 |
| 07 d0 asymmetric 1 previous | 5° | corrected | 798 · 0.25 | 190 · 0.80 | 247 · 0.80 | 190 · 0.80 | 247 · 0.80 | = | 760 · 0.25 | 475 · 0.51 | 247 · 0.80 | 646 · 0.33 |
| 07 d0 asymmetric 2 previous | 5° | corrected | 969 · 0.27 | 190 · 0.84 | 247 · 0.84 | 190 · 0.84 | 247 · 0.84 | = | 931 · 0.27 | 589 · 0.56 | 304 · 0.84 | 817 · 0.41 |
| 07 d0 asymmetric 3 previous | 15° | corrected | 1368 · 0.47 | 304 · 2.24 | 361 · 2.24 | 304 · 2.24 | 361 · 2.24 | = | = | 931 · 1.61 | 589 · 2.24 | 1216 · 1.03 |
| 07 d0 asymmetric 4 previous | 15° | corrected | 1197 · 0.72 | 304 · 2.26 | 361 · 2.26 | 247 · 2.26 | 304 · 2.26 | = | 1159 · 0.72 | 817 · 1.58 | 532 · 2.26 | 1045 · 0.91 |
| 07 d0 asymmetric 5 previous | 45° | miss | 1711 · 47.72 | 646 · 47.68 | 703 · 47.64 | 133 · 46.56 | 190 · 47.00 | 1159 · 47.84 | 931 · 47.62 | 931 · 47.62 | 931 · 47.62 | 1444 · 47.82 |
| 07 d0 c_shape 1 previous | 5° | corrected | 627 · 0.08 | 247 · 0.37 | 475 · 0.19 | 190 · 0.37 | 247 · 0.37 | = | 589 · 0.08 | 475 · 0.19 | 247 · 0.37 | 589 · 0.08 |
| 07 d0 c_shape 2 previous | 5° | corrected | 627 · 0.12 | 247 · 0.39 | 475 · 0.21 | 190 · 0.40 | 247 · 0.39 | = | 589 · 0.12 | 475 · 0.21 | 247 · 0.39 | 589 · 0.12 |
| 07 d0 c_shape 3 previous | 15° | corrected | 1197 · 0.75 | 361 · 1.61 | 418 · 1.61 | 361 · 1.61 | 418 · 1.61 | = | 1159 · 0.75 | 703 · 0.72 | 475 · 1.61 | 874 · 0.48 |
| 07 d0 c_shape 4 previous | 15° | corrected | 4904 · 3.00 | 361 · 6.09 | 418 · 6.09 | 361 · 6.09 | 418 · 6.09 | 2052 · 5.62 | 988 · 5.77 | 988 · 5.77 | 418 · 6.09 | 1463 · 5.75 |
| 07 d0 c_shape 5 previous | 45° | no usable state | 2985 · – | 418 · 45.39 | 475 · 44.42 | 133 · 55.77 | 190 · 52.47 | 2242 · 31.06 | 1273 · 35.25 | 1273 · 35.25 | 1273 · 35.25 | 2242 · 31.06 |
| 07 d0 hook 1 previous | 5° | corrected | 798 · 0.71 | 247 · 0.77 | 475 · 0.72 | 190 · 0.77 | 247 · 0.77 | 646 · 0.72 | 475 · 0.72 | 475 · 0.72 | 247 · 0.77 | 646 · 0.72 |
| 07 d0 hook 2 previous | 5° | corrected | 1026 · 1.89 | 247 · 1.09 | 475 · 1.07 | 190 · 1.09 | 247 · 1.09 | 646 · 1.07 | 475 · 1.07 | 475 · 1.07 | 247 · 1.09 | 646 · 1.07 |
| 07 d0 hook 3 previous | 15° | no usable state | 3213 · – | 304 · 8.19 | 361 · 8.19 | 304 · 8.19 | 361 · 8.19 | 2660 · 5.11 | 1216 · 7.65 | 1216 · 7.65 | 494 · 8.19 | 2052 · 7.69 |
| 09 d0 asymmetric 2 forecast | 5° | held | 855 · 0.25 | 133 · 0.73 | 190 · 0.73 | 133 · 0.73 | 190 · 0.73 | = | 703 · 0.38 | 247 · 0.73 | 247 · 0.73 | 703 · 0.38 |
| 09 d0 asymmetric 3 forecast | 15° | corrected | 2280 · 1.48 | 646 · 2.77 | 703 · 2.77 | 247 · 8.13 | 304 · 7.53 | 2242 · 1.48 | 1976 · 1.52 | 1159 · 1.85 | 817 · 2.77 | 1444 · 1.64 |
| 09 d0 asymmetric 4 forecast | 15° | no usable state | 1085 · – | 247 · 20.29 | 304 · 20.26 | 133 · 20.82 | 190 · 20.35 | 361 · 20.24 | 304 · 20.26 | 304 · 20.26 | 304 · 20.26 | 418 · 20.24 |
| 09 d0 hook 2 forecast | 5° | held | 741 · 0.51 | 133 · 0.76 | 190 · 0.76 | 133 · 0.76 | 190 · 0.76 | = | 190 · 0.76 | 190 · 0.76 | 190 · 0.76 | 589 · 0.56 |
| 09 d0 hook 3 forecast | 15° | corrected | 1197 · 0.74 | 247 · 1.91 | 304 · 1.91 | 190 · 1.91 | 247 · 1.91 | = | 817 · 0.75 | 589 · 0.89 | 304 · 1.91 | 817 · 0.75 |
| 09 d0 hook 4 forecast | 15° | held | 1197 · 0.95 | 190 · 2.65 | 247 · 2.65 | 133 · 2.65 | 190 · 2.65 | = | 1159 · 0.95 | 304 · 2.65 | 304 · 2.65 | 817 · 1.34 |
| 09 d0 hook 5 forecast | 45° | miss | 3078 · 6.73 | 988 · 17.23 | 1045 · 17.22 | 190 · 27.93 | 247 · 27.52 | 3021 · 6.73 | 3021 · 6.73 | 1273 · 17.20 | 1273 · 17.20 | 2698 · 8.07 |
| 09 d0 asymmetric 1 previous | 5° | corrected | 969 · 0.18 | 304 · 0.69 | 361 · 0.69 | 247 · 0.69 | 304 · 0.69 | = | 817 · 0.31 | 589 · 0.34 | 361 · 0.69 | 817 · 0.31 |
| 09 d0 asymmetric 2 previous | 5° | corrected | 969 · 0.24 | 304 · 0.70 | 361 · 0.70 | 247 · 0.70 | 304 · 0.70 | = | 931 · 0.24 | 589 · 0.43 | 361 · 0.70 | 817 · 0.35 |
| 09 d0 asymmetric 3 previous | 15° | no usable state | 1541 · – | 760 · 12.36 | = | 475 · 14.40 | 532 · 13.50 | 817 · 12.32 | 817 · 12.32 | 760 · 12.36 | 760 · 12.36 | 874 · 12.32 |
| 09 d0 hook 1 previous | 5° | corrected | 570 · 0.51 | 190 · 0.76 | 418 · 0.53 | 190 · 0.76 | 418 · 0.53 | = | 532 · 0.51 | 418 · 0.53 | 190 · 0.76 | 532 · 0.51 |
| 09 d0 hook 2 previous | 5° | corrected | 798 · 0.51 | 190 · 0.76 | 247 · 0.76 | 190 · 0.76 | 247 · 0.76 | = | 646 · 0.56 | 475 · 0.58 | 247 · 0.76 | 646 · 0.56 |
| 09 d0 hook 3 previous | 15° | corrected | 1197 · 0.74 | 247 · 1.89 | 304 · 1.89 | 247 · 1.89 | 304 · 1.89 | = | 817 · 0.78 | 589 · 0.90 | 304 · 1.89 | 817 · 0.78 |
| 09 d0 hook 4 previous | 15° | corrected | 1083 · 1.12 | 304 · 2.88 | 361 · 2.88 | 247 · 2.88 | 304 · 2.88 | = | = | 703 · 1.58 | 418 · 2.88 | 931 · 1.32 |
| 09 d0 hook 5 previous | 45° | miss | 361 · 33.25 | = | = | 247 · 34.34 | 304 · 33.25 | = | = | 304 · 33.25 | 304 · 33.25 | = |

## 09 capped arms (one line)

40 capped fits ran (frames 1–5, `capped` and `forecast_capped`, shared frame-1 records included). Their stages, as (arm, stage, steps, units, stop): ('capped', 'full_1_M11', 3, 228, 'no decreasing step') ×2; ('capped', 'full_1_M11', 3, 247, 'numerical failure') ×1; ('capped', 'full_1_M11', 4, 247, 'unit cap') ×22; ('capped', 'full_2_M15', 0, 19, 'unit cap') ×2; ('forecast_capped', 'full_1_M11', 0, 57, 'no decreasing step') ×1; ('forecast_capped', 'full_1_M11', 3, 228, 'no decreasing step') ×3; ('forecast_capped', 'full_1_M11', 3, 247, 'numerical failure') ×1; ('forecast_capped', 'full_1_M11', 4, 247, 'unit cap') ×10; ('forecast_capped', 'full_2_M15', 0, 19, 'unit cap') ×3; ('forecast_capped', 'full_2_M15', 0, 57, 'no decreasing step') ×1; ('forecast_capped', 'full_3_M19', 0, 57, 'no decreasing step') ×1; ('forecast_capped', 'full_4_M25', 1, 76, 'unit cap') ×1.

## Cold fits (reference only)

#### Cold fits of 07 and 09 (frames 1–5, each stages file once), every reading

45 fits.

| stage | quota | entered | skipped: fit ended | skipped: not released | 0 steps | steps, median (max) | limit | units, median (max) | seconds, median (max), GPU alone | rejected trials, median (max) | stops |
|---|---|---|---|---|---|---|---|---|---|---|---|
| warmup_real | 600 | 45 | 0 | 0 | 0 | 8 (15) | 22 | 28 (75) | 0.3 (0.7) | 0 (29) | no decreasing step 35, gradient tolerance 10 |
| ladder_1_real | 1000 | 45 | 0 | 0 | 0 | 22 (22) | 22 | 74 (189) | 0.7 (2.6) | 6 (120) | step limit 31, no decreasing step 14 |
| ladder_2_real | 1250 | 45 | 0 | 0 | 0 | 18 (22) | 22 | 122 (154) | 0.9 (1.6) | 0 (15) | no decreasing step 27, step limit 18 |
| ladder_3_real | 1750 | 45 | 0 | 0 | 0 | 22 (22) | 22 | 207 (228) | 1.3 (3.2) | 0 (7) | step limit 25, no decreasing step 20 |
| ladder_4_real | 4000 | 45 | 0 | 0 | 0 | 8 (22) | 22 | 108 (316) | 0.9 (5.3) | 0 (10) | no decreasing step 30, step limit 15 |
| full_1_M11 | 1500 | 45 | 0 | 0 | 2 | 6 (22) | 22 | 399 (1311) | 3.4 (17.7) | 0 (0) | no decreasing step 32, step limit 11, numerical failure 2 |
| full_2_M15 | 1500 | 43 | 2 | 0 | 0 | 4 (22) | 22 | 285 (1311) | 2.5 (12.9) | 0 (0) | no decreasing step 33, step limit 8, 120 s wall 2 |
| full_3_M19 | 1500 | 41 | 4 | 0 | 0 | 3 (22) | 22 | 228 (1311) | 1.9 (13.5) | 0 (0) | no decreasing step 31, step limit 6, 120 s wall 2, loss at noise level 2 |
| full_4_M25 | 304 | 37 | 8 | 0 | 0 | 3 (4) | 22 | 228 (285) | 1.9 (4.3) | 0 (1) | no decreasing step 23, loss at noise level 8, unit quota 6 |
| full_5_M31 | 304 | 29 | 16 | 0 | 1 | 3 (4) | 22 | 285 (285) | 2.1 (11.1) | 0 (3) | unit quota 10, no decreasing step 10, gradient tolerance 5, numerical failure 3, 120 s wall 1 |
| full_6_M37 | 304 | 25 | 20 | 0 | 2 | 4 (4) | 22 | 285 (285) | 2.4 (5.3) | 0 (2) | unit quota 20, numerical failure 2, no decreasing step 2, loss below 1e-14 1 |
| full_7_M43 | 304 | 23 | 22 | 0 | 1 | 4 (4) | 22 | 285 (285) | 2.4 (3.6) | 0 (5) | unit quota 18, loss below 1e-14 5 |
| full_8_M49 | 304 | 13 | 22 | 10 | 1 | 3 (4) | 22 | 285 (285) | 2.5 (4.5) | 3 (4) | unit quota 10, loss below 1e-14 3 |
| full_9_M55 | 304 | 3 | 22 | 20 | 0 | 4 (4) | 22 | 285 (285) | 2.9 (5.0) | 2 (5) | unit quota 3 |
| full_10_M61 | 304 | 2 | 22 | 21 | 0 | 2 (2) | 22 | 285 (285) | 4.1 (4.9) | 6 (6) | unit quota 2 |
| full_11_M67 | 304 | 1 | 22 | 22 | 0 | 3 (3) | 22 | 285 (285) | 4.2 (4.2) | 3 (3) | unit quota 1 |
| full_12_M73 | 304 | 1 | 22 | 22 | 0 | 2 (2) | 22 | 285 (285) | 5.0 (5.0) | 6 (6) | unit quota 1 |
| full_13_M79 | 304 | 1 | 22 | 22 | 0 | 3 (3) | 22 | 285 (285) | 5.1 (5.1) | 5 (5) | unit quota 1 |

## Contrast 13.3 (03 and 06), reported apart

Fits by set and group: 03 moves missed 7, 03 moves tracked 56, 03 sequence known_turn tracked 10, 03 sequence previous missed 1, 03 sequence previous no usable state 1, 03 sequence previous tracked 8, 06 d0 previous tracked 8, 06 d1 previous tracked 8.

#### 03 carry (sequence `previous`), tracked fits, clean

8 fits.

| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |
|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 8 | 0 | 9 (17) | 22 | 1.262 (2.538) | 8 | 0 | – |
| full_2_M15 | 8 | 0 | 5 (11) | 22 | 0.522 (1.615) | 0 | 0 | 8 |
| full_3_M19 | 8 | 0 | 4 (10) | 22 | 0.351 (1.002) | 0 | 0 | 8 |
| full_4_M25 | 8 | 0 | 4 (4) | 22 | 0.190 (0.634) | 0 | 2 | 8 |
| full_5_M31 | 8 | 0 | 4 (4) | 22 | 0.112 (0.476) | 0 | 4 | 8 |
| full_6_M37 | 8 | 0 | 3.5 (4) | 22 | 0.080 (0.433) | 0 | 1 | 8 |
| full_7_M43 | 8 | 0 | 3 (4) | 22 | 0.067 (0.434) | 0 | 0 | 8 |
| full_8_M49 | 8 | 2 | 3 (4) | 22 | 0.045 (0.462) | 0 | 0 | 6 |
| full_9_M55 | 8 | 1 | 4 (4) | 22 | 0.034 (0.469) | 0 | 0 | 7 |
| full_10_M61 | 7 | 0 | 3 (4) | 22 | 0.019 (0.338) | 0 | 0 | 7 |
| full_11_M67 | 5 | 2 | 3 (4) | 22 | 0.008 (0.169) | 0 | 0 | 3 |
| full_12_M73 | 1 | 0 | 3 (3) | 22 | 0.104 (0.104) | 0 | 1 | 1 |
| full_13_M79 | 1 | 0 | 3 (3) | 22 | 0.076 (0.076) | 0 | 0 | 1 |
| full_14_M85 | 1 | 0 | 2 (2) | 22 | 0.068 (0.068) | 0 | 0 | 1 |
| full_15_M91 | 1 | 0 | 1 (1) | 22 | 0.068 (0.068) | 0 | 0 | 0 |

Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage has no entry loss in these records, so its loss cut is not known.

#### 03 known turn (starts at the true outline), every fit

10 fits.

| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |
|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 10 | 10 | – |
| full_2_M15 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_3_M19 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_4_M25 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_5_M31 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_6_M37 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_7_M43 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_8_M49 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_9_M55 | 10 | 10 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_10_M61 | 7 | 7 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |
| full_11_M67 | 5 | 5 | 0 (0) | 22 | 0.000 (0.000) | 0 | 0 | 0 |

Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage has no entry loss in these records, so its loss cut is not known.

Note: cog turned by 45° is its own shape (start and end 0%, 0 steps in every stage); it counts among the tracked 45° turns below.

#### 03 single turns of 5° from the true outline, tracked fits

9 fits.

| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |
|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 9 | 0 | 8 (16) | 22 | 1.257 (7.037) | 8 | 1 | – |
| full_2_M15 | 9 | 0 | 6 (8) | 22 | 0.709 (4.412) | 1 | 1 | 8 |
| full_3_M19 | 9 | 0 | 5 (10) | 22 | 0.741 (2.422) | 0 | 1 | 8 |
| full_4_M25 | 9 | 0 | 4 (4) | 22 | 0.175 (1.218) | 0 | 1 | 9 |
| full_5_M31 | 9 | 0 | 4 (4) | 22 | 0.138 (0.871) | 0 | 1 | 8 |
| full_6_M37 | 9 | 0 | 4 (4) | 22 | 0.081 (0.847) | 0 | 2 | 9 |
| full_7_M43 | 8 | 1 | 4 (4) | 22 | 0.048 (1.478) | 0 | 0 | 7 |
| full_8_M49 | 8 | 2 | 3.5 (4) | 22 | 0.026 (1.825) | 0 | 1 | 6 |
| full_9_M55 | 7 | 2 | 3 (4) | 22 | 0.028 (1.950) | 0 | 0 | 5 |
| full_10_M61 | 6 | 1 | 2.5 (4) | 22 | 0.022 (2.083) | 0 | 0 | 5 |
| full_11_M67 | 5 | 2 | 2 (4) | 22 | 0.026 (2.086) | 0 | 1 | 2 |
| full_12_M73 | 3 | 0 | 2 (3) | 22 | 0.153 (2.119) | 0 | 0 | 2 |
| full_13_M79 | 2 | 0 | 2.5 (4) | 22 | 1.069 (2.128) | 0 | 0 | 1 |
| full_14_M85 | 1 | 0 | 2 (2) | 22 | 0.006 (0.006) | 0 | 0 | 1 |

Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage has no entry loss in these records, so its loss cut is not known.

#### 03 single turns of 15° from the true outline, tracked fits

7 fits.

| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |
|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 7 | 0 | 15 (22) | 22 | 1.507 (14.808) | 6 | 1 | – |
| full_2_M15 | 7 | 0 | 11 (22) | 22 | 0.956 (3.275) | 1 | 0 | 7 |
| full_3_M19 | 7 | 0 | 7 (16) | 22 | 0.781 (3.264) | 0 | 1 | 6 |
| full_4_M25 | 7 | 0 | 4 (4) | 22 | 0.379 (0.813) | 0 | 0 | 7 |
| full_5_M31 | 7 | 0 | 4 (4) | 22 | 0.179 (0.728) | 0 | 2 | 7 |
| full_6_M37 | 7 | 0 | 4 (4) | 22 | 0.101 (0.991) | 0 | 1 | 7 |
| full_7_M43 | 7 | 1 | 4 (4) | 22 | 0.081 (1.543) | 0 | 1 | 6 |
| full_8_M49 | 7 | 1 | 3 (4) | 22 | 0.079 (1.792) | 0 | 0 | 6 |
| full_9_M55 | 6 | 0 | 3.5 (4) | 22 | 0.073 (1.883) | 0 | 0 | 5 |
| full_10_M61 | 5 | 1 | 2 (4) | 22 | 0.070 (2.088) | 0 | 1 | 4 |
| full_11_M67 | 5 | 1 | 2 (3) | 22 | 0.059 (2.103) | 0 | 0 | 3 |
| full_12_M73 | 2 | 0 | 1.5 (2) | 22 | 1.095 (2.110) | 0 | 0 | 1 |
| full_13_M79 | 2 | 0 | 1.5 (2) | 22 | 1.087 (2.108) | 0 | 0 | 1 |
| full_14_M85 | 2 | 0 | 2 (2) | 22 | 1.085 (2.122) | 0 | 0 | 1 |
| full_15_M91 | 1 | 0 | 2 (2) | 22 | 2.144 (2.144) | 0 | 0 | 0 |

Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage has no entry loss in these records, so its loss cut is not known.

#### 03 single turns of 45° from the true outline, tracked fits

4 fits.

| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |
|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 4 | 1 | 22 (22) | 22 | 4.689 (35.477) | 2 | 2 | – |
| full_2_M15 | 4 | 1 | 18 (22) | 22 | 2.791 (3.277) | 2 | 0 | 3 |
| full_3_M19 | 4 | 1 | 10 (22) | 22 | 2.357 (3.073) | 0 | 0 | 2 |
| full_4_M25 | 4 | 1 | 4 (4) | 22 | 1.102 (2.683) | 0 | 0 | 3 |
| full_5_M31 | 4 | 1 | 4 (4) | 22 | 0.868 (2.955) | 0 | 0 | 3 |
| full_6_M37 | 4 | 1 | 2.5 (4) | 22 | 0.837 (3.014) | 0 | 0 | 3 |
| full_7_M43 | 4 | 1 | 2.5 (4) | 22 | 0.750 (3.319) | 0 | 0 | 3 |
| full_8_M49 | 4 | 1 | 2.5 (4) | 22 | 0.723 (3.292) | 0 | 0 | 2 |
| full_9_M55 | 4 | 1 | 2 (4) | 22 | 0.632 (3.327) | 0 | 2 | 3 |
| full_10_M61 | 4 | 1 | 2.5 (3) | 22 | 0.589 (3.420) | 0 | 0 | 2 |
| full_11_M67 | 4 | 1 | 2 (2) | 22 | 0.579 (3.462) | 0 | 0 | 3 |
| full_12_M73 | 3 | 1 | 2 (3) | 22 | 0.167 (3.809) | 0 | 0 | 1 |
| full_13_M79 | 2 | 0 | 3 (3) | 22 | 2.003 (3.846) | 0 | 0 | 2 |
| full_14_M85 | 2 | 0 | 3 (3) | 22 | 1.971 (3.839) | 0 | 0 | 1 |

Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage has no entry loss in these records, so its loss cut is not known.

#### 03 single shifts of 1, 2, 4 and 8 mm from the true outline, tracked fits

36 fits.

| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |
|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 36 | 0 | 5 (22) | 22 | 1.171 (25.540) | 31 | 3 | – |
| full_2_M15 | 36 | 0 | 5 (22) | 22 | 0.474 (10.059) | 3 | 2 | 36 |
| full_3_M19 | 36 | 0 | 5 (14) | 22 | 0.234 (6.421) | 1 | 6 | 36 |
| full_4_M25 | 36 | 0 | 4 (4) | 22 | 0.108 (3.608) | 1 | 10 | 36 |
| full_5_M31 | 36 | 0 | 4 (4) | 22 | 0.085 (1.991) | 0 | 2 | 36 |
| full_6_M37 | 36 | 0 | 3 (4) | 22 | 0.063 (1.312) | 0 | 1 | 36 |
| full_7_M43 | 32 | 2 | 3 (4) | 22 | 0.034 (1.194) | 0 | 3 | 30 |
| full_8_M49 | 32 | 7 | 3 (4) | 22 | 0.029 (1.112) | 0 | 2 | 25 |
| full_9_M55 | 28 | 5 | 3 (4) | 22 | 0.027 (1.080) | 0 | 2 | 23 |
| full_10_M61 | 24 | 8 | 2 (4) | 22 | 0.020 (1.079) | 0 | 3 | 15 |
| full_11_M67 | 21 | 8 | 2 (4) | 22 | 0.019 (1.079) | 0 | 1 | 13 |
| full_12_M73 | 12 | 1 | 3 (4) | 22 | 0.070 (1.079) | 0 | 0 | 11 |
| full_13_M79 | 8 | 1 | 3 (4) | 22 | 0.069 (1.079) | 0 | 1 | 7 |
| full_14_M85 | 6 | 2 | 1.5 (4) | 22 | 0.061 (1.079) | 0 | 0 | 4 |
| full_15_M91 | 2 | 1 | 1.5 (3) | 22 | 0.587 (1.079) | 0 | 0 | 1 |

Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage has no entry loss in these records, so its loss cut is not known.

#### 06 carry under 1% noise, draws 0 and 1

16 fits.

| stage | entered | 0 steps | steps, median (max) | limit | end area error %, median (max) | first stage end within 5% | first stage end settled | loss cut > 1% from previous stage end |
|---|---|---|---|---|---|---|---|---|
| full_1_M11 | 16 | 0 | 8.5 (17) | 22 | 1.251 (2.543) | 16 | 0 | – |
| full_2_M15 | 16 | 0 | 5 (12) | 22 | 0.624 (1.640) | 0 | 2 | 16 |
| full_3_M19 | 16 | 0 | 4 (8) | 22 | 0.466 (0.956) | 0 | 0 | 16 |
| full_4_M25 | 14 | 0 | 4 (4) | 22 | 0.430 (0.793) | 0 | 6 | 14 |
| full_5_M31 | 12 | 0 | 4 (4) | 22 | 0.252 (0.657) | 0 | 3 | 12 |
| full_6_M37 | 8 | 0 | 1 (2) | 22 | 0.345 (0.529) | 0 | 5 | 8 |

Only stage ends are kept at contrast 13.3: no units, seconds or stop reasons per stage. The first stage has no entry loss in these records, so its loss cut is not known.

Contrast 13.3 fits not tracked: 03 sequence previous asymmetric frame 5 (no usable state, COMPLETED_SCHEDULE), 03 sequence previous hook frame 5 (miss, TRIAL_WALL_LIMIT), 03 moves aphex_twin 15° (miss, TRIAL_WALL_LIMIT), 03 moves aphex_twin 45° (miss, TRIAL_WALL_LIMIT), 03 moves c_shape 45° (miss, TRIAL_WALL_LIMIT), 03 moves cross 45° (miss, COMPLETED_SCHEDULE), 03 moves hook 45° (miss, TRIAL_WALL_LIMIT), 03 moves kite 15° (miss, TRIAL_WALL_LIMIT), 03 moves kite 45° (miss, TRIAL_WALL_LIMIT).

