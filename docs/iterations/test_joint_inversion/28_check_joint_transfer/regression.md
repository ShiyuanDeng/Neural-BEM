# 32 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_locked_regression/state.json)

Wall 53.97 s including setup 1.09 s. Peak worker 918 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory 95% intervals are unadjusted. Primary comparisons below use 97.5% when specified. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.05574 | 0.0295 / 0.1102 | 2 / 0 | 0.0072 | 4.19 | 5.00 / 25.00 / 5.00 | 0.5024 | 0.4652 / 0.7184 | 0.5024 / 0.0000 | 138.8 / 2549.5 | 1 / 0 |
| directstop_five | 0.05141 | 0.0289 / 0.1055 | 0 / 0 | 0.0061 | 3.62 | 5.00 / 25.00 / 5.00 | 0.3476 | 0.3199 / 0.4930 | 0.3476 / 0.0000 | 113.5 / 2053.9 | 0 / 0 |
| independent_110 | 0.10660 | 0.0331 / 0.2332 | 7 / 0 | 0.1867 | 9.00 | 5.00 / 25.00 / 9.00 | 0.3883 | 0.3507 / 0.5625 | 0.3562 / 0.0322 | 133.8 / 2230.9 | 1 / 0 |
| stop_010 | 0.11398 | 0.0315 / 0.2232 | 6 / 0 | 0.2062 | 8.72 | 5.00 / 25.00 / 9.00 | 0.3724 | 0.3394 / 0.5435 | 0.3584 / 0.0140 | 119.6 / 2066.2 | 1 / 0 |
| stop_110 | 0.10751 | 0.0334 / 0.2332 | 7 / 0 | 0.1887 | 8.98 | 5.00 / 25.00 / 9.00 | 0.3895 | 0.3462 / 0.5806 | 0.3569 / 0.0326 | 133.0 / 2215.3 | 1 / 0 |
| stop_frozen | 0.10675 | 0.0318 / 0.1861 | 5 / 0 | 0.2036 | 7.98 | 5.00 / 25.00 / 9.00 | 0.3986 | 0.3560 / 0.5639 | 0.3544 / 0.0442 | 141.6 / 2350.2 | 2 / 0 |
| stop_111 | 0.10818 | 0.0294 / 0.2011 | 6 / 0 | 0.1989 | 8.18 | 5.00 / 25.00 / 9.00 | 0.3972 | 0.3594 / 0.5886 | 0.3538 / 0.0435 | 140.2 / 2323.7 | 2 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | directstop_five | 0.00433 [0.00033, 0.01042] | 7.8% | -0.03125 [-0.09375, 0.00000] | 0.15473 [0.13638, 0.17402] | 30.8% |
| five | independent_110 | -0.05086 [-0.11875, 0.00132] | -91.3% | 0.07812 [-0.03125, 0.21875] | 0.11405 [0.09211, 0.13563] | 22.7% |
| five | stop_010 | -0.05824 [-0.13719, 0.00282] | -104.5% | 0.06250 [-0.06250, 0.18750] | 0.12994 [0.10490, 0.15438] | 25.9% |
| five | stop_110 | -0.05178 [-0.12123, 0.00169] | -92.9% | 0.07812 [-0.03125, 0.21875] | 0.11287 [0.09009, 0.13488] | 22.5% |
| five | stop_frozen | -0.05101 [-0.12500, 0.00506] | -91.5% | 0.04688 [-0.06250, 0.15625] | 0.10375 [0.08088, 0.12677] | 20.7% |
| five | stop_111 | -0.05245 [-0.12563, 0.00360] | -94.1% | 0.06250 [-0.06250, 0.18750] | 0.10513 [0.08390, 0.12597] | 20.9% |
| directstop_five | stop_111 | -0.05678 [-0.12960, -0.00079] | -110.4% | 0.09375 [0.00000, 0.21875] | -0.04959 [-0.06924, -0.03275] | -14.3% |
| independent_110 | stop_111 | -0.00159 [-0.01028, 0.00606] | -1.5% | -0.01562 [-0.04688, 0.00000] | -0.00892 [-0.01522, -0.00314] | -2.3% |
| stop_010 | stop_111 | 0.00579 [-0.00110, 0.01444] | 5.1% | 0.00000 [0.00000, 0.00000] | -0.02480 [-0.03457, -0.01570] | -6.7% |
| stop_110 | stop_111 | -0.00067 [-0.00879, 0.00655] | -0.6% | -0.01562 [-0.04688, 0.00000] | -0.00774 [-0.01635, -0.00032] | -2.0% |
| stop_frozen | stop_111 | -0.00143 [-0.01443, 0.00958] | -1.3% | 0.01562 [0.00000, 0.04688] | 0.00138 [-0.00558, 0.00824] | 0.3% |

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 229.7 | 1061 / 1451 | 66 | 320 / 0 | 20.9 | 71.01 | +0.00039 / 64 | — | 0.708 |
| directstop_five | 114.5 | 960 / 1299 | 42 | 320 / 320 | 0.0 | 69.91 | +0.00022 / 64 | — | 0.706 |
| independent_110 | 124.1 | 1047 / 1538 | 43 | 320 / 320 | 0.0 | 69.94 | +0.00204 / 62 | 151.3 | 0.815 |
| stop_010 | 123.2 | 1041 / 1526 | 44 | 320 / 320 | 0.0 | 70.88 | +0.00030 / 63 | 150.1 | 0.714 |
| stop_110 | 124.3 | 1040 / 1530 | 43 | 320 / 320 | 0.0 | 70.93 | +0.00166 / 62 | 152.3 | 0.817 |
| stop_frozen | 123.5 | 1025 / 1487 | 43 | 318 / 318 | 0.0 | 70.03 | +0.00121 / 62 | 151.2 | 0.772 |
| stop_111 | 124.0 | 1016 / 1478 | 43 | 319 / 319 | 0.0 | 70.01 | +0.00013 / 62 | 151.6 | 0.75 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 187 / 203 | 19 | 0 | 23.76 | 9 | 0 |
| five | 2 | 159 / 216 | 0 | 0 | 33.82 | 0 | 0 |
| five | 3 | 166 / 227 | 0 | 0 | 45.13 | 0 | 0 |
| five | 4 | 172 / 254 | 1 | 0 | 58.34 | 0 | 0 |
| five | 5 | 377 / 551 | 46 | 0 | 102.42 | 18 | 1 |
| stop_111 | 1 | 188 / 216 | 13 | 0 | 21.53 | 5 | 0 |
| stop_111 | 2 | 184 / 278 | 0 | 0 | 29.55 | 0 | 2 |
| stop_111 | 3 | 164 / 256 | 2 | 0 | 36.5 | 2 | 3 |
| stop_111 | 4 | 157 / 243 | 2 | 0 | 43.94 | 1 | 3 |
| stop_111 | 5 | 323 / 485 | 26 | 0 | 90.12 | 26 | 2 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 63 | 33.91 | 120.0 |
| directstop_five | 0 | 0 | 64 | 64 | 33.91 | 120.0 |
| independent_110 | 54 | 0 | 63 | 62 | 34.16 | 100.39 |
| stop_010 | 0 | 0 | 64 | 62 | 33.91 | 120.0 |
| stop_110 | 54 | 0 | 64 | 62 | 34.16 | 100.39 |
| stop_frozen | 53 | 41 | 64 | 62 | 34.39 | 100.85 |
| stop_111 | 51 | 34 | 64 | 62 | 34.24 | 102.24 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/57f299f5fac8695f/block.json) | independent_110 | failed  | 0.528 → 0.558 → 0.519 → 0.482 → 0.492 | 348.35 | 0.5043 | 29 / 50 | 0.5015 | — |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/57f299f5fac8695f/block.json) | stop_010 | failed  | 0.528 → 0.558 → 0.562 → 0.612 → 0.602 | 561.44 | 0.7425 | 26 / 50 | 0.4978 | — |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/57f299f5fac8695f/block.json) | stop_110 | failed  | 0.528 → 0.558 → 0.519 → 0.482 → 0.492 | 348.35 | 0.5043 | 29 / 50 | 0.5161 | — |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/57f299f5fac8695f/block.json) | stop_111 | failed  | 0.528 → 0.558 → 0.562 → 0.574 → 0.591 | 346.24 | 0.5659 | 28 / 48 | 0.5239 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57f299f5fac8695f/block.json) | independent_110 | failed  | 0.565 → 0.587 → 0.552 → 0.508 → 0.485 | 366.84 | 0.5338 | 30 / 53 | 0.5476 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57f299f5fac8695f/block.json) | stop_010 | failed  | 0.565 → 0.587 → 0.567 → 0.623 → 0.621 | 589.98 | 0.8363 | 28 / 49 | 0.5059 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57f299f5fac8695f/block.json) | stop_110 | failed  | 0.565 → 0.587 → 0.552 → 0.508 → 0.485 | 366.84 | 0.5338 | 30 / 53 | 0.5467 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57f299f5fac8695f/block.json) | stop_frozen | failed  | 0.565 → 0.587 → 0.548 → 0.602 → 0.633 | 408.76 | 0.5878 | 30 / 53 | 0.5407 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57f299f5fac8695f/block.json) | stop_111 | failed  | 0.565 → 0.587 → 0.586 → 0.569 → 0.568 | 169.10 | 0.7606 | 29 / 51 | 0.5116 | — |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ac921fd15ec66920/block.json) | independent_110 | failed  | 0.483 → 0.487 → 0.480 → 0.439 → 0.380 | 248.70 | 0.3388 | 25 / 49 | 0.8784 | stage_5 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ac921fd15ec66920/block.json) | stop_010 | failed  | 0.483 → 0.487 → 0.490 → 0.452 → 0.391 | 386.85 | 0.395 | 28 / 51 | 0.8812 | stage_5 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ac921fd15ec66920/block.json) | stop_110 | failed  | 0.483 → 0.487 → 0.480 → 0.439 → 0.380 | 248.70 | 0.3388 | 25 / 49 | 0.8825 | stage_5 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ac921fd15ec66920/block.json) | stop_frozen | failed  | 0.483 → 0.487 → 0.495 → 0.461 | 286.72 | 0.4537 | 24 / 42 | 0.8831 | stage_5 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ac921fd15ec66920/block.json) | stop_111 | failed  | 0.483 → 0.487 → 0.541 → 0.325 | 204.34 | 0.2415 | 24 / 41 | 0.878 | stage_4 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ac921fd15ec66920/block.json) | independent_110 | failed  | 0.959 → 0.964 → 0.963 → 1.000 → 1.000 | 2568.26 | 7.9911 | 22 / 49 | 0.8333 | — |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ac921fd15ec66920/block.json) | stop_010 | failed  | 0.959 → 0.964 → 1.000 → 0.962 → 0.962 | 1541.51 | 8.1327 | 27 / 49 | 0.8395 | — |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ac921fd15ec66920/block.json) | stop_110 | failed  | 0.959 → 0.964 → 0.963 → 1.000 → 1.000 | 2568.26 | 7.9911 | 22 / 49 | 0.8392 | — |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ac921fd15ec66920/block.json) | stop_frozen | failed  | 0.959 → 0.964 → 0.964 → 0.965 | 681.84 | 9.0845 | 23 / 38 | 0.8794 | stage_4 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ac921fd15ec66920/block.json) | stop_111 | failed  | 0.959 → 0.964 → 0.966 → 0.967 → 0.967 | 1364.75 | 8.8481 | 24 / 48 | 0.8807 | stage_5 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | five | worst | 0.515 → 0.050 → 0.038 → 0.012 → 0.013 | 0.65 | 0.0061 | 22 / 33 | 0.5939 | — |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | independent_110 | failed worst | 0.850 → 0.906 → 0.907 → 0.907 → 0.907 | 2223.23 | 1.6443 | 18 / 56 | 0.5169 | — |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | stop_010 | failed worst | 0.850 → 0.906 → 0.907 → 1.000 → 1.000 | 2122.15 | 1.6422 | 19 / 57 | 0.5383 | — |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | stop_110 | failed worst | 0.850 → 0.906 → 0.907 → 0.907 → 0.907 | 2223.23 | 1.6443 | 18 / 56 | 0.5181 | — |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | stop_frozen | failed worst | 0.850 → 0.906 → 0.910 → 0.910 → 0.910 | 2377.65 | 1.6297 | 20 / 57 | 0.546 | — |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | stop_111 | failed worst | 0.850 → 0.906 → 0.907 → 0.907 → 0.907 | 2223.23 | 1.6443 | 18 / 56 | 0.526 | — |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3d8e5c3b0bec0647/block.json) | independent_110 | failed  | 0.601 → 0.609 → 0.516 → 0.465 → 0.391 | 85.25 | 0.3443 | 30 / 52 | 0.6323 | — |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3d8e5c3b0bec0647/block.json) | stop_010 | failed  | 0.601 → 0.609 → 0.677 → 0.685 → 0.676 | 526.62 | 0.897 | 30 / 54 | 0.596 | — |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3d8e5c3b0bec0647/block.json) | stop_110 | failed  | 0.601 → 0.609 → 0.592 → 0.540 → 0.461 | 89.60 | 0.4738 | 30 / 53 | 0.6451 | — |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3d8e5c3b0bec0647/block.json) | stop_frozen | failed  | 0.601 → 0.609 → 0.629 → 0.658 → 0.668 | 367.77 | 0.9259 | 27 / 56 | 0.6231 | — |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3d8e5c3b0bec0647/block.json) | stop_111 | failed  | 0.601 → 0.609 → 0.558 → 0.490 → 0.493 | 233.09 | 0.3941 | 30 / 54 | 0.6288 | — |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/c29cc13c265955a4/block.json) | independent_110 | failed  | 0.466 → 0.465 → 0.478 → 0.423 → 0.250 | 169.52 | 0.2158 | 30 / 47 | 0.4788 | — |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/c29cc13c265955a4/block.json) | stop_110 | failed  | 0.466 → 0.465 → 0.478 → 0.423 → 0.250 | 169.52 | 0.2158 | 30 / 47 | 0.5045 | — |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57495b537ae12b66/block.json) | five | typical | 0.105 → 0.056 → 0.045 → 0.020 → 0.012 | 0.46 | 0.0026 | 18 / 25 | 0.3306 | — |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57495b537ae12b66/block.json) | stop_111 | typical | 0.087 → 0.064 → 0.037 → 0.028 → 0.012 | 0.50 | 0.0026 | 17 / 22 | 0.262 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/80f14f551bac78c5/block.json) | five | failed  | 0.291 → 0.284 → 0.256 → 0.261 → 0.259 | 74.86 | 0.0154 | 25 / 42 | 0.8197 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/80f14f551bac78c5/block.json) | five | failed win | 0.292 → 0.285 → 0.309 → 0.272 → 0.268 | 265.23 | 0.1573 | 23 / 43 | 0.7769 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/80f14f551bac78c5/block.json) | stop_111 | win | 0.297 → 0.297 → 0.169 → 0.192 → 0.179 | 14.94 | 0.0074 | 24 / 38 | 0.6504 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | five | 0.09432 | 2 | 0.4643 | 0.7983 |
| concave_star | stop_111 | 0.14466 | 2 | 0.3605 | 0.6251 |
| fine_lobes | five | 0.09174 | 0 | 0.603 | 0.7936 |
| fine_lobes | stop_111 | 0.16307 | 2 | 0.4347 | 0.7143 |
| narrow_notch | five | 0.02023 | 0 | 0.595 | 0.6979 |
| narrow_notch | stop_111 | 0.11015 | 2 | 0.4977 | 0.5956 |
| smooth | five | 0.01665 | 0 | 0.3271 | 0.3817 |
| smooth | stop_111 | 0.01486 | 0 | 0.2389 | 0.3118 |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 0 | 0 |
| directstop_five | 0 | 0 | 0 | 0 | 0 |
| independent_110 | 256 | 256 | 0 | 1 | 192 |
| stop_010 | 192 | 192 | 0 | 1 | 192 |
| stop_110 | 256 | 256 | 0 | 1 | 192 |
| stop_frozen | 320 | 320 | 0 | 0 | 192 |
| stop_111 | 320 | 320 | 0 | 0 | 192 |

## Matched variants

Warm state drift is the maximum absolute difference in each coordinate group over all cases. Gains are paired means. Positive is better. New failures count previously passing cases.

| Reference | Method | Loss gain [95%] | New fails | Saved s [95%] | Warm centre or radius mm | Warm log material | Changed links / ladder |
|---|---:|---:|---:|---:|---:|---:|---:|

| Method | Plateau stops | Final trials | Final ms | Tiny accepts | Time saved s [95%] vs matched no stop |
|---|---:|---:|---:|---:|---:|

## Paired comparisons with the full joint fit

Loss intervals here use 97.5% for two primary rivals. Other contrasts are descriptive. Planning N uses the observed paired SD and 5% of the reference mean, rounded up to four shapes. New failures count independent shapes with any newly failed draw. The one-sided 95% exact upper bound for this event conservatively bounds excess failure rate.

| Reference | Gain [97.5%] | SD | Planning N | Newly failing shapes | Upper bound | Fixed old failures / new failures in draws |
|---|---:|---:|---:|---:|---:|---:|
| five | -0.05245 [-0.13314, 0.00610] | 0.18237 | 41156 | 3 | 22.48% | 2 / 6 |
| directstop_five | -0.05678 [-0.13546, 0.00045] | 0.17954 | 46892 | 3 | 22.48% | 0 / 6 |
| independent_110 | -0.00159 [-0.01140, 0.00718] | 0.02367 | 192 | 0 | 8.94% | 1 / 0 |
| stop_010 | 0.00579 [-0.00188, 0.01590] | 0.02299 | 160 | 0 | 8.94% | 0 / 0 |
| stop_110 | -0.00067 [-0.01012, 0.00757] | 0.02226 | 168 | 0 | 8.94% | 1 / 0 |
| stop_frozen | -0.00143 [-0.01660, 0.01123] | 0.03566 | 432 | 1 | 13.98% | 0 / 1 |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | directstop_five | independent_110 | stop_010 | stop_110 | stop_frozen | stop_111 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3ba603f89c91b566/block.json) | 0.0153 | 0.0152 | 0.0122 | 0.0151 | 0.0122 | 0.0181 | 0.0181 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3ba603f89c91b566/block.json) | 0.0127 | 0.0126 | 0.0156 | 0.0127 | 0.0156 | 0.0100 | 0.0100 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/57f299f5fac8695f/block.json) | 0.0142 | 0.0139 | 0.4922 ∗ | 0.6023 ∗ | 0.4922 ∗ | 0.2075 | 0.5908 ∗ |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57f299f5fac8695f/block.json) | 0.0216 | 0.0215 | 0.4848 ∗ | 0.6212 ∗ | 0.4848 ∗ | 0.6325 ∗ | 0.5682 ∗ |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/47d2ab5c25bc6e5b/block.json) | 0.0296 | 0.0324 | 0.0302 | 0.0300 | 0.0299 | 0.0295 | 0.0299 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/47d2ab5c25bc6e5b/block.json) | 0.0329 | 0.0295 | 0.0324 | 0.0330 | 0.0330 | 0.0435 | 0.0330 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ac921fd15ec66920/block.json) | 0.0743 | 0.0889 | 0.3796 ∗ | 0.3907 ∗ | 0.3796 ∗ | 0.4608 ∗ | 0.3254 ∗ |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ac921fd15ec66920/block.json) | 0.0756 | 0.0799 | 0.9627 ∗ | 0.9618 ∗ | 0.9627 ∗ | 0.9649 ∗ | 0.9675 ∗ |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/966b10cb24a6d7ea/block.json) | 0.0101 | 0.0101 | 0.0120 | 0.0101 | 0.0118 | 0.0108 | 0.0089 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/966b10cb24a6d7ea/block.json) | 0.0180 | 0.0180 | 0.0158 | 0.0185 | 0.0159 | 0.0138 | 0.0150 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/646782d28cec505d/block.json) | 0.0367 | 0.0364 | 0.0378 | 0.0366 | 0.0378 | 0.0437 | 0.0378 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/646782d28cec505d/block.json) | 0.0315 | 0.0306 | 0.0257 | 0.0315 | 0.0257 | 0.0343 | 0.0257 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/9b1dc34acc6acc9b/block.json) | 0.0409 | 0.0410 | 0.0420 | 0.0410 | 0.0420 | 0.0303 | 0.0420 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/9b1dc34acc6acc9b/block.json) | 0.0259 | 0.0261 | 0.0147 | 0.0260 | 0.0147 | 0.0161 | 0.0147 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/b2be69b296ed9f8e/block.json) | 0.0895 | 0.0747 | 0.0886 | 0.0749 | 0.0886 | 0.0880 | 0.0886 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/b2be69b296ed9f8e/block.json) | 0.0781 | 0.0779 | 0.0838 | 0.0804 | 0.0838 | 0.0805 | 0.0838 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/61a90418551fe2ce/block.json) | 0.0162 | 0.0163 | 0.0171 | 0.0163 | 0.0171 | 0.0106 | 0.0106 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/61a90418551fe2ce/block.json) | 0.0155 | 0.0148 | 0.0146 | 0.0146 | 0.0146 | 0.0200 | 0.0181 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ad64d7cba597a4df/block.json) | 0.0323 | 0.0323 | 0.0289 | 0.0326 | 0.0289 | 0.0282 | 0.0289 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ad64d7cba597a4df/block.json) | 0.0409 | 0.0406 | 0.0349 | 0.0406 | 0.0349 | 0.0332 | 0.0349 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/bc7fae9957a67685/block.json) | 0.0158 | 0.0165 | 0.0164 | 0.0164 | 0.0164 | 0.0223 | 0.0262 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/bc7fae9957a67685/block.json) | 0.0294 | 0.0307 | 0.0290 | 0.0290 | 0.0290 | 0.0228 | 0.0204 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/e821dbaebd94d785/block.json) | 0.0961 | 0.0958 | 0.1106 | 0.0958 | 0.1109 | 0.1109 | 0.1109 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/e821dbaebd94d785/block.json) | 0.0947 | 0.0951 | 0.1041 | 0.0951 | 0.1038 | 0.1038 | 0.1038 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/51f22dde69b63605/block.json) | 0.0115 | 0.0121 | 0.0109 | 0.0091 | 0.0109 | 0.0115 | 0.0120 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/51f22dde69b63605/block.json) | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0109 | 0.0114 | 0.0109 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/22d7088016890fc0/block.json) | 0.2315 | 0.1450 | 0.1664 | 0.1500 | 0.1500 | 0.1903 | 0.1903 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/22d7088016890fc0/block.json) | 0.1658 | 0.2364 | 0.1442 | 0.1442 | 0.1442 | 0.1385 | 0.1442 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/f26c4a75d4c6e1fa/block.json) | 0.0142 | 0.0154 | 0.0337 | 0.0159 | 0.0337 | 0.0192 | 0.0232 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/f26c4a75d4c6e1fa/block.json) | 0.0300 | 0.0284 | 0.0320 | 0.0290 | 0.0320 | 0.0347 | 0.0279 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/6568ea12e580a41e/block.json) | 0.0893 | 0.0870 | 0.0857 | 0.0859 | 0.0859 | 0.0838 | 0.0887 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/6568ea12e580a41e/block.json) | 0.0877 | 0.0864 | 0.0778 | 0.0864 | 0.0819 | 0.0860 | 0.0818 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/8733e52fd031ba3e/block.json) | 0.0253 | 0.0247 | 0.0207 | 0.0249 | 0.0207 | 0.0207 | 0.0207 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/8733e52fd031ba3e/block.json) | 0.0235 | 0.0231 | 0.0153 | 0.0230 | 0.0150 | 0.0212 | 0.0150 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/4a7714d36a85b522/block.json) | 0.0247 | 0.0238 | 0.0387 | 0.0233 | 0.0387 | 0.0193 | 0.0270 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/4a7714d36a85b522/block.json) | 0.0196 | 0.0198 | 0.0227 | 0.0196 | 0.0227 | 0.0187 | 0.0227 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3d8e5c3b0bec0647/block.json) | 0.0129 | 0.0131 | 0.9066 ∗ | 0.9070 ∗ | 0.9066 ∗ | 0.9096 ∗ | 0.9066 ∗ |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3d8e5c3b0bec0647/block.json) | 0.0181 | 0.0167 | 0.3914 ∗ | 0.6756 ∗ | 0.4609 ∗ | 0.6680 ∗ | 0.4931 ∗ |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/c29cc13c265955a4/block.json) | 0.1067 | 0.1007 | 0.0978 | 0.1131 | 0.0978 | 0.1042 | 0.0978 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/c29cc13c265955a4/block.json) | 0.1041 | 0.1037 | 0.2500 ∗ | 0.2314 | 0.2500 ∗ | 0.1258 | 0.1012 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/2eb225fdf1e0bebf/block.json) | 0.0109 | 0.0107 | 0.0091 | 0.0107 | 0.0091 | 0.0114 | 0.0114 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/2eb225fdf1e0bebf/block.json) | 0.0227 | 0.0227 | 0.0164 | 0.0228 | 0.0164 | 0.0142 | 0.0164 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/a46a4dd7805d5f47/block.json) | 0.1455 | 0.0986 | 0.1052 | 0.1193 | 0.1052 | 0.1032 | 0.1032 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/a46a4dd7805d5f47/block.json) | 0.1148 | 0.1080 | 0.0938 | 0.1181 | 0.0938 | 0.0960 | 0.1008 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/ddf06df79efd698d/block.json) | 0.0093 | 0.0139 | 0.0697 | 0.0112 | 0.0697 | 0.0073 | 0.0697 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/ddf06df79efd698d/block.json) | 0.0119 | 0.0167 | 0.0163 | 0.0214 | 0.0163 | 0.0193 | 0.0163 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/e5744964c9409f37/block.json) | 0.0869 | 0.0860 | 0.0754 | 0.0832 | 0.0768 | 0.0773 | 0.0768 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/e5744964c9409f37/block.json) | 0.0906 | 0.0895 | 0.0866 | 0.0897 | 0.0866 | 0.0869 | 0.0866 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/3c6dccc6b6ef00cc/block.json) | 0.0156 | 0.0155 | 0.0155 | 0.0155 | 0.0155 | 0.0069 | 0.0082 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/3c6dccc6b6ef00cc/block.json) | 0.0204 | 0.0203 | 0.0282 | 0.0203 | 0.0282 | 0.0179 | 0.0179 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/4a3cf08a87c465f5/block.json) | 0.0703 | 0.0298 | 0.0298 | 0.0298 | 0.0298 | 0.0287 | 0.0270 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/4a3cf08a87c465f5/block.json) | 0.0325 | 0.0312 | 0.0314 | 0.0314 | 0.0314 | 0.0386 | 0.0280 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/57495b537ae12b66/block.json) | 0.0155 | 0.0136 | 0.0175 | 0.0116 | 0.0175 | 0.0180 | 0.0175 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/57495b537ae12b66/block.json) | 0.0123 | 0.0125 | 0.0123 | 0.0123 | 0.0123 | 0.0119 | 0.0123 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/7e81cd420136c96f/block.json) | 0.1116 | 0.1091 | 0.1060 | 0.1081 | 0.1060 | 0.1084 | 0.1115 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/7e81cd420136c96f/block.json) | 0.1069 | 0.1063 | 0.1021 | 0.1038 | 0.1021 | 0.1035 | 0.1107 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/fe321e0d17254fdd/block.json) | 0.0164 | 0.0163 | 0.0214 | 0.0167 | 0.0214 | 0.0266 | 0.0225 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/fe321e0d17254fdd/block.json) | 0.0215 | 0.0212 | 0.0187 | 0.0210 | 0.0187 | 0.0146 | 0.0219 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/80f14f551bac78c5/block.json) | 0.2593 ∗ | 0.2016 | 0.1937 | 0.2042 | 0.1937 | 0.1715 | 0.2057 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/80f14f551bac78c5/block.json) | 0.2677 ∗ | 0.1705 | 0.1789 | 0.1728 | 0.1789 | 0.1765 | 0.1792 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/860ead1c0215db53/block.json) | 0.0133 | 0.0135 | 0.0132 | 0.0133 | 0.0133 | 0.0133 | 0.0133 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/860ead1c0215db53/block.json) | 0.0117 | 0.0083 | 0.0200 | 0.0095 | 0.0163 | 0.0163 | 0.0163 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_0/02cefd4d0adf9a7a/block.json) | 0.0885 | 0.0876 | 0.0810 | 0.0852 | 0.0846 | 0.0846 | 0.0846 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_locked_regression/draw_1/02cefd4d0adf9a7a/block.json) | 0.0874 | 0.0888 | 0.0893 | 0.0869 | 0.0893 | 0.0799 | 0.0893 |
