# 32 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_separate_dev/state.json)

Wall 64.89 s including setup 1.10 s. Peak worker 904 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory, no multiplicity correction. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.06774 | 0.0268 / 0.2047 | 2 / 0 | 0.0084 | 5.76 | 5.00 / 25.00 / 5.00 | 0.4423 | 0.4060 / 0.6012 | 0.4423 / 0.0000 | 133.2 / 2473.4 | 2 / 0 |
| stop_five | 0.06740 | 0.0268 / 0.2047 | 2 / 0 | 0.0082 | 5.76 | 5.00 / 25.00 / 5.00 | 0.3355 | 0.3247 / 0.4696 | 0.3355 / 0.0000 | 115.9 / 2137.1 | 0 / 0 |
| directstop_five | 0.05790 | 0.0253 / 0.1556 | 2 / 0 | 0.0063 | 4.21 | 5.00 / 25.00 / 5.00 | 0.3206 | 0.2945 / 0.4392 | 0.3206 / 0.0000 | 111.0 / 2039.3 | 0 / 0 |
| independent_110 | 0.05934 | 0.0240 / 0.1384 | 4 / 0 | 0.0091 | 3.91 | 5.00 / 25.00 / 9.00 | 0.3386 | 0.3230 / 0.4853 | 0.3076 / 0.0309 | 126.5 / 2147.4 | 0 / 0 |
| stop_000 | 0.07025 | 0.0269 / 0.2079 | 5 / 0 | 0.0078 | 5.74 | 5.00 / 25.00 / 9.00 | 0.3277 | 0.3224 / 0.4605 | 0.3277 / 0.0000 | 116.1 / 2060.2 | 0 / 0 |
| stop_001 | 0.07174 | 0.0253 / 0.1818 | 5 / 0 | 0.0105 | 4.81 | 5.00 / 25.00 / 9.00 | 0.3368 | 0.3240 / 0.4475 | 0.3267 / 0.0101 | 124.6 / 2194.2 | 0 / 0 |
| stop_010 | 0.05354 | 0.0251 / 0.1419 | 2 / 0 | 0.0065 | 3.81 | 5.00 / 25.00 / 9.00 | 0.3201 | 0.3099 / 0.4307 | 0.3066 / 0.0135 | 111.6 / 1970.2 | 0 / 0 |
| stop_011 | 0.05351 | 0.0246 / 0.1258 | 2 / 0 | 0.0062 | 3.75 | 5.00 / 25.00 / 9.00 | 0.3376 | 0.3203 / 0.4603 | 0.3136 / 0.0240 | 122.8 / 2158.6 | 0 / 0 |
| stop_100 | 0.06471 | 0.0273 / 0.1735 | 3 / 0 | 0.0057 | 5.34 | 5.00 / 25.00 / 9.00 | 0.3520 | 0.3410 / 0.4996 | 0.3341 / 0.0179 | 134.3 / 2304.3 | 0 / 0 |
| stop_101 | 0.06744 | 0.0258 / 0.1883 | 3 / 0 | 0.0087 | 4.73 | 5.00 / 25.00 / 9.00 | 0.3562 | 0.3485 / 0.5047 | 0.3281 / 0.0281 | 142.0 / 2422.4 | 0 / 0 |
| stop_110 | 0.05233 | 0.0239 / 0.1382 | 1 / 0 | 0.0059 | 3.85 | 5.00 / 25.00 / 9.00 | 0.3390 | 0.3179 / 0.4434 | 0.3081 / 0.0309 | 127.8 / 2173.3 | 0 / 0 |
| stop_111 | 0.05079 | 0.0260 / 0.1255 | 1 / 0 | 0.0063 | 3.39 | 5.00 / 25.00 / 9.00 | 0.3533 | 0.3283 / 0.4747 | 0.3121 / 0.0412 | 137.8 / 2337.3 | 0 / 0 |
| stop_frozen | 0.05631 | 0.0250 / 0.1333 | 2 / 0 | 0.0065 | 4.03 | 5.00 / 25.00 / 9.00 | 0.3500 | 0.3236 / 0.4923 | 0.3086 / 0.0415 | 137.2 / 2326.1 | 0 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | stop_five | 0.00035 [0.00000, 0.00103] | 0.5% | 0.00000 [0.00000, 0.00000] | 0.10686 [0.09379, 0.12162] | 24.2% |
| five | directstop_five | 0.00985 [-0.00147, 0.02357] | 14.5% | 0.00000 [0.00000, 0.00000] | 0.12172 [0.10772, 0.13731] | 27.5% |
| five | independent_110 | 0.00840 [-0.00505, 0.02415] | 12.4% | 0.03125 [0.00000, 0.07812] | 0.10373 [0.07895, 0.12692] | 23.5% |
| five | stop_000 | -0.00251 [-0.01289, 0.00568] | -3.7% | 0.04688 [0.00000, 0.12500] | 0.11466 [0.08747, 0.14211] | 25.9% |
| five | stop_001 | -0.00400 [-0.01682, 0.00668] | -5.9% | 0.04688 [0.00000, 0.10938] | 0.10554 [0.07807, 0.13216] | 23.9% |
| five | stop_010 | 0.01420 [0.00327, 0.02734] | 21.0% | 0.00000 [-0.04688, 0.04688] | 0.12227 [0.09419, 0.15109] | 27.6% |
| five | stop_011 | 0.01423 [0.00391, 0.02661] | 21.0% | 0.00000 [-0.04688, 0.04688] | 0.10472 [0.07975, 0.13051] | 23.7% |
| five | stop_100 | 0.00303 [-0.00303, 0.00933] | 4.5% | 0.01562 [-0.04688, 0.09375] | 0.09038 [0.06446, 0.11433] | 20.4% |
| five | stop_101 | 0.00030 [-0.01353, 0.01248] | 0.4% | 0.01562 [-0.03125, 0.06250] | 0.08613 [0.06020, 0.11348] | 19.5% |
| five | stop_110 | 0.01542 [0.00347, 0.03045] | 22.8% | -0.01562 [-0.04688, 0.00000] | 0.10333 [0.07695, 0.12811] | 23.4% |
| five | stop_111 | 0.01695 [0.00547, 0.03094] | 25.0% | -0.01562 [-0.04688, 0.00000] | 0.08903 [0.06537, 0.11224] | 20.1% |
| five | stop_frozen | 0.01143 [0.00142, 0.02319] | 16.9% | 0.00000 [-0.04688, 0.04688] | 0.09230 [0.06764, 0.11849] | 20.9% |
| stop_five | stop_111 | 0.01661 [0.00532, 0.02992] | 24.6% | -0.01562 [-0.04688, 0.00000] | -0.01783 [-0.03547, -0.00266] | -5.3% |
| directstop_five | stop_111 | 0.00711 [0.00017, 0.01579] | 12.3% | -0.01562 [-0.04688, 0.00000] | -0.03270 [-0.04958, -0.01949] | -10.2% |
| independent_110 | stop_111 | 0.00855 [0.00025, 0.01844] | 14.4% | -0.04688 [-0.09375, 0.00000] | -0.01471 [-0.02317, -0.00624] | -4.3% |
| stop_000 | stop_111 | 0.01946 [0.00466, 0.04055] | 27.7% | -0.06250 [-0.14062, 0.00000] | -0.02563 [-0.03676, -0.01498] | -7.8% |
| stop_001 | stop_111 | 0.02095 [0.00636, 0.03932] | 29.2% | -0.06250 [-0.12500, -0.01562] | -0.01651 [-0.02616, -0.00656] | -4.9% |
| stop_010 | stop_111 | 0.00275 [-0.00633, 0.01444] | 5.1% | -0.01562 [-0.04688, 0.00000] | -0.03324 [-0.04234, -0.02437] | -10.4% |
| stop_011 | stop_111 | 0.00272 [-0.00477, 0.01322] | 5.1% | -0.01562 [-0.04688, 0.00000] | -0.01570 [-0.02242, -0.00869] | -4.6% |
| stop_100 | stop_111 | 0.01392 [0.00468, 0.02632] | 21.5% | -0.03125 [-0.09375, 0.00000] | -0.00135 [-0.01194, 0.00947] | -0.4% |
| stop_101 | stop_111 | 0.01665 [0.00416, 0.03336] | 24.7% | -0.03125 [-0.07812, 0.00000] | 0.00289 [-0.00830, 0.01429] | 0.8% |
| stop_110 | stop_111 | 0.00154 [-0.00278, 0.00588] | 2.9% | 0.00000 [0.00000, 0.00000] | -0.01430 [-0.02199, -0.00652] | -4.2% |
| stop_frozen | stop_111 | 0.00552 [-0.00142, 0.01642] | 9.8% | -0.01562 [-0.04688, 0.00000] | -0.00327 [-0.01298, 0.00658] | -0.9% |

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 191.6 | 1026 / 1464 | 65 | 318 / 0 | 19.7 | 64.03 | +0.00022 / 61 | — | 0.716 |
| stop_five | 97.6 | 1016 / 1452 | 41 | 320 / 320 | 0.0 | 67.8 | +0.00022 / 63 | — | 0.717 |
| directstop_five | 96.6 | 961 / 1363 | 44 | 320 / 320 | 0.0 | 66.15 | +0.00029 / 62 | — | 0.681 |
| independent_110 | 96.0 | 959 / 1340 | 34 | 320 / 320 | 0.0 | 65.92 | +0.00029 / 63 | 119.6 | 0.671 |
| stop_000 | 96.4 | 995 / 1422 | 29 | 320 / 320 | 0.0 | 65.97 | +0.00044 / 63 | — | 0.716 |
| stop_001 | 96.7 | 980 / 1391 | 30 | 320 / 320 | 0.0 | 65.7 | -0.00006 / 63 | 156.4 | 0.724 |
| stop_010 | 95.8 | 948 / 1337 | 34 | 320 / 320 | 0.0 | 65.59 | +0.00060 / 63 | 119.0 | 0.677 |
| stop_011 | 96.6 | 957 / 1342 | 34 | 320 / 320 | 0.0 | 68.14 | +0.00025 / 63 | 120.3 | 0.712 |
| stop_100 | 96.4 | 1008 / 1439 | 30 | 320 / 320 | 0.0 | 66.25 | +0.00097 / 64 | 164.2 | 0.697 |
| stop_101 | 95.3 | 989 / 1398 | 32 | 320 / 320 | 0.0 | 66.58 | +0.00066 / 64 | 155.2 | 0.722 |
| stop_110 | 95.2 | 959 / 1333 | 32 | 320 / 320 | 0.0 | 65.78 | +0.00010 / 64 | 118.6 | 0.67 |
| stop_111 | 95.9 | 961 / 1319 | 35 | 320 / 320 | 0.0 | 67.31 | -0.00020 / 64 | 119.5 | 0.736 |
| stop_frozen | 96.4 | 966 / 1338 | 32 | 320 / 320 | 0.0 | 66.2 | +0.00113 / 64 | 119.7 | 0.721 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 170 / 177 | 19 | 0 | 21.67 | 8 | 0 |
| five | 2 | 152 / 213 | 0 | 0 | 32.26 | 0 | 0 |
| five | 3 | 177 / 255 | 0 | 0 | 43.94 | 0 | 0 |
| five | 4 | 162 / 256 | 1 | 0 | 50.94 | 0 | 2 |
| five | 5 | 365 / 563 | 45 | 1 | 94.82 | 19 | 7 |
| stop_111 | 1 | 141 / 150 | 8 | 0 | 17.73 | 4 | 0 |
| stop_111 | 2 | 159 / 221 | 0 | 0 | 26.48 | 0 | 0 |
| stop_111 | 3 | 168 / 235 | 0 | 0 | 34.16 | 0 | 0 |
| stop_111 | 4 | 157 / 222 | 0 | 0 | 39.83 | 0 | 0 |
| stop_111 | 5 | 336 / 491 | 27 | 0 | 88.79 | 27 | 0 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 61 | 33.8 | 120.0 |
| stop_five | 0 | 0 | 0 | 63 | 33.8 | 120.0 |
| directstop_five | 0 | 0 | 64 | 62 | 33.8 | 120.0 |
| independent_110 | 58 | 0 | 61 | 63 | 34.14 | 100.88 |
| stop_000 | 0 | 0 | 0 | 63 | 33.8 | 120.0 |
| stop_001 | 0 | 39 | 0 | 63 | 33.79 | 120.0 |
| stop_010 | 0 | 0 | 62 | 63 | 33.8 | 120.0 |
| stop_011 | 0 | 39 | 62 | 63 | 33.79 | 120.0 |
| stop_100 | 55 | 0 | 0 | 64 | 34.24 | 101.06 |
| stop_101 | 50 | 39 | 0 | 64 | 34.15 | 101.06 |
| stop_110 | 58 | 0 | 62 | 64 | 34.14 | 100.88 |
| stop_111 | 50 | 39 | 62 | 64 | 34.1 | 100.88 |
| stop_frozen | 49 | 52 | 62 | 64 | 34.25 | 120.0 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/156a53f00c8a4c6b/block.json) | five | typical | 0.041 → 0.012 → 0.033 → 0.033 → 0.016 | 0.61 | 0.0036 | 10 / 13 | 0.2645 | — |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/156a53f00c8a4c6b/block.json) | stop_111 | typical | 0.042 → 0.031 → 0.051 → 0.027 → 0.014 | 0.69 | 0.0045 | 11 / 12 | 0.2059 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.3889 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | stop_five | failed  | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.2999 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | directstop_five | failed  | 0.280 → 0.279 → 0.320 → 0.348 → 1.000 | 81.81 | 0.0219 | 16 / 34 | 0.2982 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | independent_110 | failed  | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.3441 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | stop_000 | failed  | 0.280 → 0.279 → 0.321 → 0.303 → 1.000 | 181.22 | 0.0535 | 15 / 32 | 0.2953 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | stop_001 | failed  | 0.280 → 0.279 → 0.321 → 0.303 → 1.000 | 181.22 | 0.0535 | 15 / 32 | 0.3142 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | stop_100 | failed  | 0.280 → 0.279 → 0.317 → 0.352 → 0.341 | 58.36 | 0.001 | 20 / 32 | 0.3646 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | stop_101 | failed  | 0.280 → 0.279 → 0.317 → 0.352 → 0.341 | 58.36 | 0.001 | 20 / 32 | 0.3602 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | stop_frozen | failed  | 0.280 → 0.279 → 0.300 → 0.322 → 0.278 | 29.20 | 0.0006 | 17 / 26 | 0.3168 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.3521 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | stop_five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.2734 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | directstop_five | failed  | 0.280 → 0.280 → 0.361 → 0.351 → 0.366 | 88.57 | 0.0034 | 19 / 35 | 0.2773 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | independent_110 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.328 | 151.23 | 0.0559 | 17 / 36 | 0.2815 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | stop_000 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 335.65 | 0.0243 | 17 / 37 | 0.2624 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | stop_001 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 335.65 | 0.0243 | 17 / 37 | 0.269 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | stop_010 | failed  | 0.280 → 0.280 → 0.366 → 0.296 → 0.278 | 108.14 | 0.0271 | 20 / 37 | 0.2752 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | stop_011 | failed  | 0.280 → 0.280 → 0.366 → 0.296 → 0.278 | 108.14 | 0.0271 | 20 / 37 | 0.2855 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | stop_110 | failed  | 0.280 → 0.280 → 0.341 → 0.355 → 0.347 | 121.46 | 0.0502 | 21 / 35 | 0.3036 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | stop_111 | failed  | 0.280 → 0.280 → 0.341 → 0.355 → 0.347 | 121.46 | 0.0502 | 21 / 35 | 0.3092 | — |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/0cdf55c5dd6fd27b/block.json) | independent_110 | failed  | 0.262 → 0.265 → 0.300 → 0.307 → 0.290 | 143.08 | 0.0343 | 18 / 35 | 0.3001 | — |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/0cdf55c5dd6fd27b/block.json) | stop_001 | failed  | 0.265 → 0.264 → 0.268 → 0.352 → 0.436 | 90.02 | 0.1155 | 16 / 27 | 0.301 | — |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/0cdf55c5dd6fd27b/block.json) | stop_101 | failed  | 0.265 → 0.264 → 0.268 → 0.352 → 0.436 | 90.02 | 0.1155 | 16 / 27 | 0.2973 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/ea6481726fac9c6c/block.json) | independent_110 | failed  | 0.278 → 0.282 → 0.311 → 0.392 → 0.402 | 115.97 | 0.1558 | 21 / 37 | 0.3849 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/ea6481726fac9c6c/block.json) | stop_001 | failed  | 0.278 → 0.282 → 0.291 → 0.386 → 0.446 | 124.61 | 0.075 | 20 / 31 | 0.4461 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/ea6481726fac9c6c/block.json) | stop_101 | failed  | 0.278 → 0.282 → 0.291 → 0.386 → 0.446 | 124.61 | 0.075 | 20 / 31 | 0.4523 | — |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/ea6481726fac9c6c/block.json) | five | worst | 0.278 → 0.274 → 0.306 → 0.205 → 0.207 | 28.11 | 0.0373 | 23 / 38 | 0.4563 | — |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/ea6481726fac9c6c/block.json) | stop_111 | worst | 0.278 → 0.272 → 0.266 → 0.242 → 0.237 | 28.69 | 0.0126 | 22 / 36 | 0.3781 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/548dbb56a5cc2192/block.json) | stop_000 | failed  | 0.244 → 0.241 → 0.215 → 0.233 → 0.255 | 66.64 | 0.0375 | 25 / 42 | 0.3532 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/548dbb56a5cc2192/block.json) | stop_100 | failed  | 0.244 → 0.241 → 0.248 → 0.295 → 0.277 | 44.68 | 0.028 | 24 / 41 | 0.3744 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/548dbb56a5cc2192/block.json) | stop_100 | failed  | 0.248 → 0.248 → 0.235 → 0.269 → 0.261 | 25.84 | 0.0159 | 25 / 40 | 0.3424 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/70e199efecef5ca0/block.json) | five | win | 0.253 → 0.221 → 0.208 → 0.235 | 53.14 | 0.0237 | 24 / 40 | 0.8774 | stage_5 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/70e199efecef5ca0/block.json) | stop_000 | failed win | 0.331 → 0.228 → 0.247 → 0.265 → 0.292 | 43.66 | 0.0361 | 30 / 43 | 0.5339 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/70e199efecef5ca0/block.json) | stop_001 | failed win | 0.331 → 0.228 → 0.247 → 0.265 → 0.292 | 43.66 | 0.0361 | 30 / 43 | 0.5184 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/70e199efecef5ca0/block.json) | stop_111 | win | 0.331 → 0.300 → 0.152 → 0.057 → 0.022 | 0.65 | 0.0115 | 30 / 44 | 0.6258 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/70e199efecef5ca0/block.json) | stop_000 | failed  | 0.356 → 0.248 → 0.286 → 0.279 → 0.301 | 35.44 | 0.0435 | 30 / 45 | 0.4686 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/70e199efecef5ca0/block.json) | stop_010 | failed  | 0.356 → 0.341 → 0.237 → 0.323 → 0.327 | 24.21 | 0.0234 | 29 / 48 | 0.5754 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/70e199efecef5ca0/block.json) | stop_011 | failed  | 0.356 → 0.341 → 0.237 → 0.323 → 0.310 | 42.61 | 0.021 | 30 / 48 | 0.6374 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/70e199efecef5ca0/block.json) | stop_frozen | failed  | 0.356 → 0.341 → 0.280 → 0.337 → 0.328 | 24.80 | 0.0364 | 30 / 47 | 0.5649 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | five | 0.16746 | 2 | 0.4123 | 0.7059 |
| concave_star | stop_111 | 0.1074 | 1 | 0.3547 | 0.5536 |
| fine_lobes | five | 0.06975 | 0 | 0.4499 | 0.5967 |
| fine_lobes | stop_111 | 0.06438 | 0 | 0.3552 | 0.4543 |
| narrow_notch | five | 0.01528 | 0 | 0.5313 | 0.6187 |
| narrow_notch | stop_111 | 0.01496 | 0 | 0.4213 | 0.5176 |
| smooth | five | 0.01848 | 0 | 0.3308 | 0.3603 |
| smooth | stop_111 | 0.01642 | 0 | 0.2521 | 0.3022 |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 1 | 0 |
| stop_five | 0 | 0 | 0 | 1 | 0 |
| directstop_five | 0 | 0 | 0 | 2 | 0 |
| independent_110 | 256 | 256 | 0 | 1 | 192 |
| stop_000 | 0 | 0 | 0 | 1 | 0 |
| stop_001 | 64 | 64 | 0 | 1 | 0 |
| stop_010 | 192 | 192 | 0 | 1 | 192 |
| stop_011 | 256 | 256 | 0 | 1 | 192 |
| stop_100 | 64 | 64 | 0 | 0 | 0 |
| stop_101 | 128 | 128 | 0 | 0 | 0 |
| stop_110 | 256 | 256 | 0 | 0 | 192 |
| stop_111 | 320 | 320 | 0 | 0 | 192 |
| stop_frozen | 320 | 320 | 0 | 0 | 192 |

## Matched variants

Warm state drift is the maximum absolute difference in each coordinate group over all cases. Gains are paired means. Positive is better. New failures count previously passing cases.

| Reference | Method | Loss gain [95%] | New fails | Saved s [95%] | Warm centre or radius mm | Warm log material | Changed links / ladder |
|---|---:|---:|---:|---:|---:|---:|---:|

| Method | Plateau stops | Final trials | Final ms | Tiny accepts | Time saved s [95%] vs matched no stop |
|---|---:|---:|---:|---:|---:|

## Did the switches affect one another?

Compare the paired cases with the same frequency switch. Release is compared at stage three, the first fit using the extra pair. A changed decision does not establish an accuracy gain.

| Frequency switch | Position × order gain [95%] | Earlier order changed last pair | Earlier order changed ladder | Position changed stage three release | Position changed stage four release |
|---|---:|---:|---:|---:|---:|
| 0 | -0.00432 [-0.01260, 0.00199] | 17 | 0 | 2 | 13 |
| 1 | -0.00158 [-0.01005, 0.00571] | 12 | 2 | 2 | 11 |

## Paired comparisons with the full joint fit

Loss intervals here use 97.5% for two primary rivals. Other contrasts are descriptive. Planning N uses the observed paired SD and 5% of the reference mean, rounded up to four shapes. New failures count independent shapes with any newly failed draw. The one-sided 95% exact upper bound for this event conservatively bounds excess failure rate.

| Reference | Gain [97.5%] | SD | Planning N | Newly failing shapes | Upper bound | Fixed old failures / new failures in draws |
|---|---:|---:|---:|---:|---:|---:|
| five | 0.01695 [0.00407, 0.03353] | 0.03783 | 1200 | 0 | 8.94% | 1 / 0 |
| stop_five | 0.01661 [0.00405, 0.03246] | 0.03665 | 1140 | 0 | 8.94% | 1 / 0 |
| directstop_five | 0.00711 [-0.00061, 0.01738] | 0.02377 | 652 | 0 | 8.94% | 1 / 0 |
| independent_110 | 0.00855 [-0.00067, 0.02024] | 0.02720 | 808 | 0 | 8.94% | 3 / 0 |
| stop_000 | 0.01946 [0.00348, 0.04429] | 0.05331 | 2216 | 0 | 8.94% | 4 / 0 |
| stop_001 | 0.02095 [0.00485, 0.04282] | 0.04798 | 1720 | 0 | 8.94% | 4 / 0 |
| stop_010 | 0.00275 [-0.00745, 0.01658] | 0.03087 | 1280 | 0 | 8.94% | 1 / 0 |
| stop_011 | 0.00272 [-0.00560, 0.01537] | 0.02728 | 1000 | 0 | 8.94% | 1 / 0 |
| stop_100 | 0.01392 [0.00388, 0.02810] | 0.03174 | 928 | 1 | 13.98% | 3 / 1 |
| stop_101 | 0.01665 [0.00313, 0.03627] | 0.04287 | 1556 | 1 | 13.98% | 3 / 1 |
| stop_110 | 0.00154 [-0.00362, 0.00673] | 0.01263 | 224 | 0 | 8.94% | 0 / 0 |
| stop_frozen | 0.00552 [-0.00194, 0.01877] | 0.02784 | 940 | 1 | 13.98% | 2 / 1 |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | stop_five | directstop_five | independent_110 | stop_000 | stop_001 | stop_010 | stop_011 | stop_100 | stop_101 | stop_110 | stop_111 | stop_frozen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/ce618e949f24e47d/block.json) | 0.0125 | 0.0125 | 0.0125 | 0.0178 | 0.0126 | 0.0106 | 0.0126 | 0.0106 | 0.0178 | 0.0235 | 0.0178 | 0.0203 | 0.0203 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/ce618e949f24e47d/block.json) | 0.0252 | 0.0252 | 0.0252 | 0.0219 | 0.0253 | 0.0168 | 0.0253 | 0.0168 | 0.0219 | 0.0098 | 0.0219 | 0.0098 | 0.0132 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/309919798312512c/block.json) | 0.0201 | 0.0201 | 0.0203 | 0.0294 | 0.0216 | 0.0216 | 0.0205 | 0.0205 | 0.0179 | 0.0179 | 0.0294 | 0.0294 | 0.0248 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/309919798312512c/block.json) | 0.0260 | 0.0260 | 0.0260 | 0.0154 | 0.0263 | 0.0263 | 0.0260 | 0.0260 | 0.0256 | 0.0256 | 0.0154 | 0.0154 | 0.0223 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/a6c2de075fecae86/block.json) | 0.0133 | 0.0133 | 0.0122 | 0.0108 | 0.0109 | 0.0109 | 0.0106 | 0.0106 | 0.0113 | 0.0113 | 0.0106 | 0.0106 | 0.0083 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/a6c2de075fecae86/block.json) | 0.0083 | 0.0083 | 0.0082 | 0.0088 | 0.0083 | 0.0083 | 0.0082 | 0.0082 | 0.0088 | 0.0088 | 0.0088 | 0.0088 | 0.0129 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/1d086a5a259adfba/block.json) | 0.0421 | 0.0421 | 0.0542 | 0.0522 | 0.0451 | 0.0451 | 0.0520 | 0.0520 | 0.0451 | 0.0451 | 0.0520 | 0.0520 | 0.0439 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/1d086a5a259adfba/block.json) | 0.0445 | 0.0445 | 0.0459 | 0.0441 | 0.0440 | 0.0440 | 0.0449 | 0.0449 | 0.0440 | 0.0440 | 0.0449 | 0.0449 | 0.0563 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/156a53f00c8a4c6b/block.json) | 0.0209 | 0.0209 | 0.0210 | 0.0256 | 0.0208 | 0.0149 | 0.0209 | 0.0148 | 0.0222 | 0.0136 | 0.0251 | 0.0138 | 0.0130 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/156a53f00c8a4c6b/block.json) | 0.0155 | 0.0153 | 0.0153 | 0.0137 | 0.0153 | 0.0182 | 0.0154 | 0.0182 | 0.0183 | 0.0139 | 0.0137 | 0.0139 | 0.0139 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/aae79ffd16448543/block.json) | 0.3037 ∗ | 0.3037 ∗ | 0.3483 ∗ | 0.3519 ∗ | 0.3032 ∗ | 0.3032 ∗ | 0.1504 | 0.1504 | 0.3409 ∗ | 0.3409 ∗ | 0.1506 | 0.1506 | 0.2778 ∗ |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/aae79ffd16448543/block.json) | 0.3264 ∗ | 0.3264 ∗ | 0.3657 ∗ | 0.3275 ∗ | 0.3809 ∗ | 0.3809 ∗ | 0.2781 ∗ | 0.2781 ∗ | 0.2138 | 0.2138 | 0.3473 ∗ | 0.3473 ∗ | 0.1821 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/1f925e739b6ff795/block.json) | 0.0249 | 0.0249 | 0.0253 | 0.0247 | 0.0249 | 0.0249 | 0.0249 | 0.0249 | 0.0240 | 0.0240 | 0.0246 | 0.0246 | 0.0294 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/1f925e739b6ff795/block.json) | 0.0192 | 0.0192 | 0.0192 | 0.0166 | 0.0186 | 0.0186 | 0.0189 | 0.0189 | 0.0167 | 0.0167 | 0.0166 | 0.0166 | 0.0205 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/966dd57bb3152c47/block.json) | 0.0301 | 0.0301 | 0.0262 | 0.0222 | 0.0312 | 0.0418 | 0.0261 | 0.0408 | 0.0364 | 0.0324 | 0.0222 | 0.0372 | 0.0372 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/966dd57bb3152c47/block.json) | 0.0237 | 0.0237 | 0.0231 | 0.0297 | 0.0238 | 0.0249 | 0.0231 | 0.0243 | 0.0399 | 0.0265 | 0.0297 | 0.0294 | 0.0227 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/7386e73bf0d26639/block.json) | 0.0154 | 0.0153 | 0.0154 | 0.0145 | 0.0154 | 0.0208 | 0.0154 | 0.0210 | 0.0143 | 0.0189 | 0.0145 | 0.0191 | 0.0119 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/7386e73bf0d26639/block.json) | 0.0319 | 0.0319 | 0.0322 | 0.0185 | 0.0320 | 0.0299 | 0.0316 | 0.0300 | 0.0186 | 0.0282 | 0.0185 | 0.0290 | 0.0251 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 0.2324 | 0.2326 | 0.1885 | 0.2895 ∗ | 0.1468 | 0.2353 | 0.1370 | 0.1344 | 0.1468 | 0.2353 | 0.1370 | 0.1344 | 0.1389 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 0.2059 | 0.2059 | 0.1510 | 0.1379 | 0.1429 | 0.4357 ∗ | 0.1428 | 0.1278 | 0.1850 | 0.4357 ∗ | 0.2127 | 0.1278 | 0.1451 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/9a3f50952c19e892/block.json) | 0.0192 | 0.0192 | 0.0198 | 0.0232 | 0.0194 | 0.0215 | 0.0195 | 0.0215 | 0.0194 | 0.0189 | 0.0232 | 0.0140 | 0.0155 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/9a3f50952c19e892/block.json) | 0.0142 | 0.0142 | 0.0145 | 0.0169 | 0.0142 | 0.0176 | 0.0150 | 0.0178 | 0.0142 | 0.0182 | 0.0169 | 0.0144 | 0.0201 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/c33633e731af7875/block.json) | 0.0947 | 0.0947 | 0.0957 | 0.0948 | 0.0945 | 0.0981 | 0.0953 | 0.0981 | 0.0948 | 0.0954 | 0.0948 | 0.0954 | 0.0923 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/c33633e731af7875/block.json) | 0.0958 | 0.0958 | 0.0952 | 0.1009 | 0.0960 | 0.0960 | 0.0956 | 0.0956 | 0.0951 | 0.0951 | 0.1009 | 0.1009 | 0.1115 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/51b1127eddaae43f/block.json) | 0.0145 | 0.0145 | 0.0145 | 0.0149 | 0.0145 | 0.0095 | 0.0145 | 0.0095 | 0.0148 | 0.0095 | 0.0149 | 0.0095 | 0.0124 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/51b1127eddaae43f/block.json) | 0.0151 | 0.0151 | 0.0151 | 0.0217 | 0.0149 | 0.0156 | 0.0152 | 0.0148 | 0.0213 | 0.0156 | 0.0217 | 0.0148 | 0.0144 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/cf207047e575b673/block.json) | 0.0304 | 0.0304 | 0.1001 | 0.0259 | 0.0282 | 0.0282 | 0.0758 | 0.0758 | 0.0258 | 0.0258 | 0.0259 | 0.0259 | 0.0886 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/cf207047e575b673/block.json) | 0.0321 | 0.0321 | 0.0320 | 0.0288 | 0.0321 | 0.0321 | 0.0321 | 0.0321 | 0.0427 | 0.0427 | 0.0288 | 0.0288 | 0.0379 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/43d6a5df184bb195/block.json) | 0.0130 | 0.0130 | 0.0132 | 0.0224 | 0.0130 | 0.0149 | 0.0131 | 0.0152 | 0.0130 | 0.0149 | 0.0219 | 0.0152 | 0.0152 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/43d6a5df184bb195/block.json) | 0.0136 | 0.0135 | 0.0164 | 0.0182 | 0.0132 | 0.0108 | 0.0167 | 0.0125 | 0.0132 | 0.0108 | 0.0182 | 0.0125 | 0.0110 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/5a15edffc631f193/block.json) | 0.1000 | 0.1000 | 0.0999 | 0.0991 | 0.1002 | 0.1046 | 0.1000 | 0.1005 | 0.1062 | 0.1050 | 0.0991 | 0.1043 | 0.0980 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/5a15edffc631f193/block.json) | 0.1079 | 0.1079 | 0.1067 | 0.1104 | 0.1079 | 0.1036 | 0.1067 | 0.1062 | 0.1129 | 0.0978 | 0.1104 | 0.0972 | 0.1011 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/63b8e8847f72450b/block.json) | 0.0221 | 0.0221 | 0.0221 | 0.0226 | 0.0220 | 0.0220 | 0.0218 | 0.0218 | 0.0272 | 0.0272 | 0.0226 | 0.0226 | 0.0218 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/63b8e8847f72450b/block.json) | 0.0277 | 0.0276 | 0.0276 | 0.0275 | 0.0274 | 0.0259 | 0.0275 | 0.0261 | 0.0274 | 0.0259 | 0.0275 | 0.0261 | 0.0261 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/a48265a1076ed5be/block.json) | 0.1517 | 0.1517 | 0.0354 | 0.0397 | 0.1257 | 0.0965 | 0.0351 | 0.0944 | 0.1196 | 0.0965 | 0.0397 | 0.0944 | 0.0920 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/a48265a1076ed5be/block.json) | 0.1794 | 0.1794 | 0.0161 | 0.0194 | 0.1468 | 0.1023 | 0.0158 | 0.0561 | 0.1351 | 0.1023 | 0.0194 | 0.0561 | 0.0454 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/46f248ae41ee3f64/block.json) | 0.0129 | 0.0129 | 0.0101 | 0.0104 | 0.0127 | 0.0127 | 0.0109 | 0.0109 | 0.0115 | 0.0115 | 0.0104 | 0.0104 | 0.0142 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/46f248ae41ee3f64/block.json) | 0.0151 | 0.0151 | 0.0137 | 0.0155 | 0.0172 | 0.0172 | 0.0147 | 0.0147 | 0.0126 | 0.0126 | 0.0155 | 0.0155 | 0.0123 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/0be02748b0f17cc5/block.json) | 0.0625 | 0.0625 | 0.0625 | 0.0601 | 0.0625 | 0.0629 | 0.0625 | 0.0629 | 0.0601 | 0.0633 | 0.0601 | 0.0633 | 0.0633 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/0be02748b0f17cc5/block.json) | 0.0637 | 0.0637 | 0.0641 | 0.0629 | 0.0637 | 0.0632 | 0.0640 | 0.0632 | 0.0629 | 0.0620 | 0.0629 | 0.0619 | 0.0612 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/6861c5161e76faab/block.json) | 0.0120 | 0.0120 | 0.0120 | 0.0154 | 0.0120 | 0.0141 | 0.0120 | 0.0141 | 0.0154 | 0.0187 | 0.0154 | 0.0187 | 0.0134 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/6861c5161e76faab/block.json) | 0.0086 | 0.0086 | 0.0086 | 0.0077 | 0.0085 | 0.0085 | 0.0086 | 0.0086 | 0.0076 | 0.0076 | 0.0076 | 0.0076 | 0.0208 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/ea6481726fac9c6c/block.json) | 0.1677 | 0.1677 | 0.2306 | 0.4019 ∗ | 0.2262 | 0.4459 ∗ | 0.1461 | 0.1651 | 0.2262 | 0.4459 ∗ | 0.1461 | 0.1651 | 0.1651 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/ea6481726fac9c6c/block.json) | 0.2069 | 0.2069 | 0.1698 | 0.1699 | 0.1802 | 0.1802 | 0.1424 | 0.1424 | 0.1871 | 0.1871 | 0.2372 | 0.2372 | 0.1920 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/935b6ae172a43b9b/block.json) | 0.0175 | 0.0175 | 0.0172 | 0.0193 | 0.0174 | 0.0174 | 0.0173 | 0.0173 | 0.0188 | 0.0188 | 0.0193 | 0.0193 | 0.0213 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/935b6ae172a43b9b/block.json) | 0.0174 | 0.0174 | 0.0208 | 0.0273 | 0.0178 | 0.0178 | 0.0207 | 0.0207 | 0.0275 | 0.0275 | 0.0273 | 0.0273 | 0.0188 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/e271b667cac835a4/block.json) | 0.0732 | 0.0732 | 0.0733 | 0.0747 | 0.0731 | 0.0693 | 0.0731 | 0.0642 | 0.0747 | 0.0663 | 0.0747 | 0.0592 | 0.0642 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/e271b667cac835a4/block.json) | 0.0759 | 0.0759 | 0.0744 | 0.0801 | 0.0758 | 0.0654 | 0.0748 | 0.0645 | 0.0808 | 0.0723 | 0.0801 | 0.0625 | 0.0645 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/fd949c640739fcc6/block.json) | 0.0134 | 0.0134 | 0.0135 | 0.0183 | 0.0134 | 0.0110 | 0.0135 | 0.0115 | 0.0182 | 0.0139 | 0.0183 | 0.0141 | 0.0141 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/fd949c640739fcc6/block.json) | 0.0312 | 0.0311 | 0.0310 | 0.0323 | 0.0311 | 0.0211 | 0.0310 | 0.0211 | 0.0288 | 0.0170 | 0.0323 | 0.0169 | 0.0169 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/548dbb56a5cc2192/block.json) | 0.2019 | 0.2019 | 0.1583 | 0.1420 | 0.2551 ∗ | 0.1768 | 0.1445 | 0.1211 | 0.2774 ∗ | 0.1888 | 0.1420 | 0.1201 | 0.1201 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/548dbb56a5cc2192/block.json) | 0.2458 | 0.2458 | 0.1576 | 0.1386 | 0.2198 | 0.1824 | 0.1407 | 0.1173 | 0.2608 ∗ | 0.2133 | 0.1386 | 0.1347 | 0.1121 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/3a0bd2107892b715/block.json) | 0.0149 | 0.0149 | 0.0145 | 0.0138 | 0.0144 | 0.0144 | 0.0143 | 0.0143 | 0.0136 | 0.0136 | 0.0138 | 0.0138 | 0.0149 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/3a0bd2107892b715/block.json) | 0.0158 | 0.0158 | 0.0151 | 0.0111 | 0.0158 | 0.0158 | 0.0151 | 0.0151 | 0.0116 | 0.0116 | 0.0111 | 0.0111 | 0.0135 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/d4cb9f3ebe66345b/block.json) | 0.0545 | 0.0545 | 0.0274 | 0.0266 | 0.0565 | 0.0593 | 0.0272 | 0.0279 | 0.0363 | 0.0414 | 0.0266 | 0.0278 | 0.0368 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/d4cb9f3ebe66345b/block.json) | 0.0713 | 0.0713 | 0.0370 | 0.0335 | 0.0813 | 0.0680 | 0.0373 | 0.0326 | 0.0571 | 0.0645 | 0.0347 | 0.0302 | 0.0410 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/f715f8f8b490240f/block.json) | 0.0185 | 0.0184 | 0.0185 | 0.0172 | 0.0184 | 0.0194 | 0.0189 | 0.0194 | 0.0173 | 0.0147 | 0.0174 | 0.0149 | 0.0194 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/f715f8f8b490240f/block.json) | 0.0111 | 0.0111 | 0.0109 | 0.0165 | 0.0107 | 0.0119 | 0.0108 | 0.0117 | 0.0157 | 0.0119 | 0.0165 | 0.0117 | 0.0288 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/70e199efecef5ca0/block.json) | 0.2345 | 0.2354 | 0.0830 | 0.0219 | 0.2921 ∗ | 0.2921 ∗ | 0.0163 | 0.0163 | 0.1385 | 0.1385 | 0.0219 | 0.0219 | 0.0211 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/70e199efecef5ca0/block.json) | 0.1145 | 0.0920 | 0.0186 | 0.0174 | 0.3012 ∗ | 0.0257 | 0.3275 ∗ | 0.3103 ∗ | 0.1270 | 0.0257 | 0.0174 | 0.0292 | 0.3277 ∗ |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/06f77cd97d83a678/block.json) | 0.0122 | 0.0122 | 0.0107 | 0.0119 | 0.0118 | 0.0118 | 0.0115 | 0.0115 | 0.0085 | 0.0085 | 0.0119 | 0.0119 | 0.0115 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/06f77cd97d83a678/block.json) | 0.0133 | 0.0133 | 0.0177 | 0.0134 | 0.0137 | 0.0137 | 0.0155 | 0.0155 | 0.0125 | 0.0125 | 0.0134 | 0.0134 | 0.0152 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_0/52f2e6dede71928c/block.json) | 0.0868 | 0.0868 | 0.0876 | 0.0883 | 0.0860 | 0.0792 | 0.0890 | 0.0759 | 0.0913 | 0.0762 | 0.0883 | 0.0770 | 0.0892 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_separate_dev/draw_1/52f2e6dede71928c/block.json) | 0.0892 | 0.0892 | 0.0867 | 0.0904 | 0.0877 | 0.0823 | 0.0821 | 0.0832 | 0.0895 | 0.0831 | 0.0888 | 0.0868 | 0.0878 |
