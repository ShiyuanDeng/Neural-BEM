# 32 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_before_dev/state.json)

Wall 60.87 s including setup 1.12 s. Peak worker 910 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory 95% intervals are unadjusted. Primary comparisons below use 97.5% when specified. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| directstop_five | 0.05443 | 0.0260 / 0.1359 | 2 / 0 | 0.0062 | 4.15 | 5.00 / 25.00 / 5.00 | 0.3406 | 0.3010 / 0.4603 | 0.3406 / 0.0000 | 114.7 / 2079.6 | 1 / 0 |
| stop_111 | 0.08539 | 0.0252 / 0.1912 | 5 / 0 | 0.0843 | 6.54 | 5.00 / 25.00 / 9.00 | 0.3674 | 0.3108 / 0.4893 | 0.3256 / 0.0418 | 136.4 / 2287.2 | 3 / 0 |
| before_000 | 0.05443 | 0.0260 / 0.1359 | 2 / 0 | 0.0062 | 4.15 | 5.00 / 25.00 / 10.00 | 0.3416 | 0.2915 / 0.4656 | 0.3416 / 0.0000 | 114.9 / 2082.7 | 1 / 0 |
| before_001 | 0.05162 | 0.0225 / 0.1254 | 1 / 0 | 0.0049 | 3.61 | 5.00 / 25.00 / 10.00 | 0.3542 | 0.2978 / 0.4948 | 0.3437 / 0.0105 | 122.6 / 2237.1 | 1 / 0 |
| before_010 | 0.06504 | 0.0263 / 0.1504 | 5 / 0 | 0.0103 | 5.26 | 5.00 / 25.00 / 10.00 | 0.3418 | 0.3111 / 0.4813 | 0.3281 / 0.0137 | 112.0 / 2025.2 | 0 / 0 |
| before_011 | 0.06234 | 0.0228 / 0.1384 | 3 / 0 | 0.0110 | 4.95 | 5.00 / 24.77 / 9.92 | 0.3498 | 0.3009 / 0.4814 | 0.3260 / 0.0238 | 117.6 / 2136.8 | 1 / 0 |
| before_100 | 0.05565 | 0.0234 / 0.1402 | 3 / 0 | 0.0076 | 4.27 | 5.00 / 25.00 / 10.00 | 0.3516 | 0.3036 / 0.5174 | 0.3419 / 0.0098 | 121.5 / 2165.6 | 0 / 0 |
| before_101 | 0.05410 | 0.0242 / 0.1361 | 3 / 0 | 0.0064 | 4.17 | 5.00 / 25.00 / 10.00 | 0.3598 | 0.3076 / 0.5265 | 0.3397 / 0.0201 | 128.8 / 2310.6 | 0 / 0 |
| before_110 | 0.06288 | 0.0232 / 0.1490 | 4 / 0 | 0.0121 | 4.42 | 5.00 / 25.00 / 10.00 | 0.3390 | 0.3103 / 0.4768 | 0.3165 / 0.0224 | 118.0 / 2096.0 | 0 / 0 |
| before_111 | 0.06286 | 0.0253 / 0.1361 | 4 / 0 | 0.0121 | 4.64 | 5.00 / 25.00 / 10.00 | 0.3687 | 0.3062 / 0.5201 | 0.3344 / 0.0342 | 127.1 / 2277.2 | 1 / 0 |
| before_frozen | 0.06365 | 0.0235 / 0.1361 | 4 / 0 | 0.0124 | 4.53 | 5.00 / 25.00 / 10.00 | 0.3605 | 0.3086 / 0.5200 | 0.3261 / 0.0343 | 127.3 / 2281.9 | 0 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| directstop_five | stop_111 | -0.03095 [-0.08016, -0.00076] | -56.9% | 0.04688 [-0.01562, 0.14062] | -0.02678 [-0.03995, -0.01305] | -7.9% |
| directstop_five | before_000 | 0.00001 [0.00000, 0.00002] | 0.0% | 0.00000 [0.00000, 0.00000] | -0.00095 [-0.00656, 0.00452] | -0.3% |
| directstop_five | before_001 | 0.00282 [-0.00142, 0.00952] | 5.2% | -0.01562 [-0.04688, 0.00000] | -0.01356 [-0.02496, -0.00317] | -4.0% |
| directstop_five | before_010 | -0.01060 [-0.02505, -0.00018] | -19.5% | 0.04688 [0.00000, 0.12500] | -0.00113 [-0.01595, 0.01187] | -0.3% |
| directstop_five | before_011 | -0.00791 [-0.02215, 0.00373] | -14.5% | 0.01562 [-0.03125, 0.06250] | -0.00915 [-0.02027, 0.00190] | -2.7% |
| directstop_five | before_100 | -0.00122 [-0.00622, 0.00314] | -2.2% | 0.01562 [-0.03125, 0.06250] | -0.01099 [-0.02318, 0.00473] | -3.2% |
| directstop_five | before_101 | 0.00034 [-0.00528, 0.00567] | 0.6% | 0.01562 [-0.03125, 0.06250] | -0.01918 [-0.03709, -0.00187] | -5.6% |
| directstop_five | before_110 | -0.00845 [-0.02376, 0.00239] | -15.5% | 0.03125 [-0.03125, 0.10938] | 0.00168 [-0.01193, 0.01995] | 0.5% |
| directstop_five | before_111 | -0.00842 [-0.02552, 0.00367] | -15.5% | 0.03125 [-0.03125, 0.10938] | -0.02803 [-0.05230, -0.00648] | -8.2% |
| directstop_five | before_frozen | -0.00921 [-0.02791, 0.00390] | -16.9% | 0.03125 [-0.03125, 0.10938] | -0.01984 [-0.03446, -0.00709] | -5.8% |
| stop_111 | before_111 | 0.02253 [-0.00547, 0.07175] | 26.4% | -0.01562 [-0.09375, 0.04688] | -0.00124 [-0.02916, 0.02337] | -0.3% |
| before_000 | before_111 | -0.00843 [-0.02552, 0.00366] | -15.5% | 0.03125 [-0.03125, 0.10938] | -0.02707 [-0.05167, -0.00625] | -7.9% |
| before_001 | before_111 | -0.01124 [-0.02779, 0.00120] | -21.8% | 0.04688 [0.00000, 0.12500] | -0.01447 [-0.03110, 0.00027] | -4.1% |
| before_010 | before_111 | 0.00218 [-0.00313, 0.00766] | 3.4% | -0.01562 [-0.04688, 0.00000] | -0.02689 [-0.05094, -0.00494] | -7.9% |
| before_011 | before_111 | -0.00051 [-0.00672, 0.00543] | -0.8% | 0.01562 [0.00000, 0.04688] | -0.01887 [-0.04128, -0.00076] | -5.4% |
| before_100 | before_111 | -0.00720 [-0.02014, 0.00200] | -12.9% | 0.01562 [0.00000, 0.04688] | -0.01704 [-0.03629, -0.00199] | -4.8% |
| before_101 | before_111 | -0.00876 [-0.02151, 0.00004] | -16.2% | 0.01562 [0.00000, 0.04688] | -0.00884 [-0.03293, 0.01094] | -2.5% |
| before_110 | before_111 | 0.00003 [-0.00348, 0.00308] | 0.0% | 0.00000 [0.00000, 0.00000] | -0.02970 [-0.05094, -0.01289] | -8.8% |
| before_frozen | before_111 | 0.00079 [-0.00096, 0.00280] | 1.2% | 0.00000 [0.00000, 0.00000] | -0.00819 [-0.02993, 0.00925] | -2.3% |

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| directstop_five | 114.7 | 989 / 1380 | 47 | 320 / 320 | 0.0 | 64.83 | -0.00001 / 62 | — | 0.644 |
| stop_111 | 108.9 | 958 / 1371 | 33 | 317 / 317 | 0.0 | 66.1 | +0.00029 / 62 | 134.4 | 0.672 |
| before_000 | 114.1 | 990 / 1381 | 47 | 320 / 320 | 0.0 | 65.36 | -0.00002 / 62 | — | 0.644 |
| before_001 | 115.3 | 975 / 1340 | 52 | 320 / 320 | 0.0 | 65.99 | +0.00025 / 64 | 180.2 | 0.68 |
| before_010 | 115.8 | 968 / 1358 | 50 | 320 / 320 | 0.0 | 66.79 | +0.00030 / 59 | 142.1 | 0.644 |
| before_011 | 121.7 | 932 / 1296 | 55 | 316 / 316 | 0.0 | 64.86 | +0.00064 / 61 | 133.6 | 0.69 |
| before_100 | 111.3 | 1000 / 1392 | 43 | 320 / 320 | 0.0 | 65.77 | -0.00012 / 63 | 10.3 | 0.63 |
| before_101 | 110.1 | 980 / 1342 | 51 | 320 / 320 | 0.0 | 67.09 | -0.00012 / 64 | 10.2 | 0.665 |
| before_110 | 109.0 | 977 / 1346 | 46 | 320 / 320 | 0.0 | 64.7 | +0.00059 / 62 | 10.0 | 0.631 |
| before_111 | 114.5 | 973 / 1318 | 52 | 320 / 320 | 0.0 | 68.99 | +0.00018 / 64 | 10.6 | 0.652 |
| before_frozen | 110.2 | 971 / 1328 | 52 | 320 / 320 | 0.0 | 67.71 | +0.00014 / 64 | 10.5 | 0.667 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| directstop_five | 1 | 181 / 188 | 23 | 0 | 20.18 | 10 | 0 |
| directstop_five | 2 | 162 / 226 | 3 | 0 | 30.54 | 1 | 0 |
| directstop_five | 3 | 155 / 227 | 0 | 0 | 37.17 | 0 | 0 |
| directstop_five | 4 | 144 / 209 | 0 | 0 | 43.8 | 0 | 4 |
| directstop_five | 5 | 347 / 530 | 21 | 0 | 85.65 | 21 | 7 |
| before_111 | 1 | 195 / 205 | 20 | 0 | 20.98 | 10 | 0 |
| before_111 | 2 | 155 / 217 | 3 | 0 | 26.67 | 0 | 0 |
| before_111 | 3 | 134 / 187 | 0 | 0 | 31.84 | 0 | 0 |
| before_111 | 4 | 157 / 218 | 0 | 0 | 42.19 | 0 | 1 |
| before_111 | 5 | 332 / 491 | 29 | 0 | 88.8 | 29 | 2 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| directstop_five | 0 | 0 | 64 | 61 | 34.02 | 120.0 |
| stop_111 | 57 | 46 | 64 | 61 | 34.29 | 101.2 |
| before_000 | 0 | 0 | 64 | 61 | 34.02 | 120.0 |
| before_001 | 0 | 43 | 64 | 63 | 34.01 | 120.0 |
| before_010 | 0 | 0 | 63 | 61 | 34.02 | 120.0 |
| before_011 | 0 | 47 | 62 | 61 | 34.04 | 120.0 |
| before_100 | 64 | 0 | 64 | 63 | 34.06 | 109.85 |
| before_101 | 64 | 40 | 64 | 64 | 33.95 | 109.85 |
| before_110 | 64 | 0 | 62 | 62 | 34.06 | 109.85 |
| before_111 | 64 | 41 | 64 | 63 | 33.94 | 109.85 |
| before_frozen | 64 | 45 | 64 | 64 | 33.99 | 109.85 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/1d086a5a259adfba/block.json) | stop_111 | failed  | 0.960 → 0.960 → 0.967 | 1989.42 | 3.8933 | 13 / 28 | 0.8819 | stage_3 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/1d086a5a259adfba/block.json) | stop_111 | failed  | 0.588 → 0.610 → 0.598 → 0.582 | 348.40 | 0.9446 | 23 / 42 | 0.8799 | stage_4 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/156a53f00c8a4c6b/block.json) | directstop_five | typical | 0.139 → 0.017 → 0.037 → 0.023 → 0.012 | 0.70 | 0.0042 | 9 / 11 | 0.1954 | — |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/156a53f00c8a4c6b/block.json) | before_111 | typical | 0.097 → 0.096 → 0.054 → 0.032 → 0.013 | 0.72 | 0.004 | 11 / 13 | 0.2229 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | directstop_five | failed  | 0.329 → 0.288 → 0.401 → 0.340 → 0.337 | 362.31 | 0.0007 | 28 / 50 | 0.4164 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | stop_111 | failed  | 0.367 → 0.355 → 0.384 → 0.352 → 0.362 | 153.93 | 0.0024 | 26 / 45 | 0.4759 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_000 | failed  | 0.329 → 0.288 → 0.401 → 0.340 → 0.337 | 362.31 | 0.0007 | 28 / 50 | 0.445 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_001 | failed  | 0.329 → 0.288 → 0.401 → 0.340 → 0.337 | 362.31 | 0.0007 | 28 / 50 | 0.42 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_010 | failed  | 0.329 → 0.301 → 0.370 → 0.452 → 0.452 | 457.87 | 0.0544 | 23 / 44 | 0.4089 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_011 | failed  | 0.329 → 0.301 → 0.370 → 0.452 → 1.000 | 412.04 | 0.0544 | 25 / 49 | 0.4761 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_100 | failed  | 0.403 → 0.282 → 0.311 → 0.234 → 0.257 | 81.93 | 0.0474 | 30 / 51 | 0.5324 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_101 | failed  | 0.403 → 0.282 → 0.311 → 0.234 → 0.257 | 81.93 | 0.0474 | 30 / 51 | 0.5427 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_110 | failed  | 0.403 → 0.399 → 0.407 → 1.000 → 1.000 | 108.63 | 0.1477 | 24 / 49 | 0.4241 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_111 | failed  | 0.403 → 0.399 → 0.407 → 0.446 → 0.439 | 339.21 | 0.0753 | 28 / 52 | 0.5067 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | before_frozen | failed  | 0.403 → 0.399 → 0.407 → 0.446 → 0.439 | 339.21 | 0.0753 | 28 / 52 | 0.4673 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | directstop_five | worst | 0.392 → 0.286 → 0.289 → 0.237 → 0.208 | 56.73 | 0.0106 | 30 / 48 | 0.461 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | stop_111 | failed worst | 0.394 → 0.386 → 0.401 → 0.413 → 0.442 | 174.48 | 0.0204 | 26 / 44 | 0.4214 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | before_010 | failed worst | 0.392 → 0.390 → 0.409 → 0.442 → 0.442 | 520.74 | 0.1413 | 24 / 46 | 0.3949 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | before_011 | failed worst | 0.392 → 0.390 → 0.409 → 0.440 → 0.423 | 256.44 | 0.0908 | 29 / 49 | 0.3978 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | before_100 | failed worst | 0.388 → 0.287 → 0.318 → 0.325 → 0.330 | 88.39 | 0.0258 | 29 / 47 | 0.4428 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | before_101 | failed worst | 0.388 → 0.287 → 0.318 → 0.325 → 0.330 | 88.39 | 0.0258 | 29 / 47 | 0.4585 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | before_110 | failed worst | 0.388 → 0.383 → 0.413 → 0.486 → 0.475 | 388.19 | 0.1475 | 27 / 50 | 0.4765 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | before_111 | failed worst | 0.388 → 0.383 → 0.413 → 0.448 → 0.435 | 278.90 | 0.1776 | 29 / 49 | 0.4052 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | before_frozen | failed worst | 0.388 → 0.383 → 0.413 → 0.486 → 0.485 | 586.67 | 0.1442 | 27 / 51 | 0.4459 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/ea6481726fac9c6c/block.json) | directstop_five | failed win | 0.279 → 0.280 → 0.273 → 0.279 → 1.000 | 40.55 | 0.0392 | 22 / 44 | 0.4125 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/ea6481726fac9c6c/block.json) | before_000 | failed win | 0.279 → 0.280 → 0.273 → 0.279 → 1.000 | 40.55 | 0.0392 | 22 / 44 | 0.4112 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/ea6481726fac9c6c/block.json) | before_010 | failed win | 0.279 → 0.280 → 0.273 → 0.279 → 1.000 | 40.55 | 0.0392 | 22 / 44 | 0.4014 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/ea6481726fac9c6c/block.json) | before_111 | win | 0.278 → 0.279 → 0.293 → 0.193 → 0.177 | 24.04 | 0.012 | 22 / 35 | 0.4653 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | before_010 | failed  | 0.483 → 0.482 → 0.380 → 0.367 → 0.271 | 130.13 | 0.0313 | 30 / 48 | 0.4668 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | before_100 | failed  | 0.474 → 0.250 → 0.335 → 0.319 → 0.318 | 216.00 | 0.0524 | 28 / 50 | 0.4258 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | before_101 | failed  | 0.474 → 0.250 → 0.335 → 0.319 → 0.318 | 216.00 | 0.0524 | 28 / 50 | 0.4429 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | before_110 | failed  | 0.474 → 0.467 → 0.423 → 0.330 → 0.270 | 112.92 | 0.0167 | 30 / 47 | 0.4881 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | before_111 | failed  | 0.474 → 0.467 → 0.423 → 0.429 → 0.349 | 152.41 | 0.1424 | 29 / 49 | 0.5065 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | before_frozen | failed  | 0.474 → 0.467 → 0.423 → 0.429 → 0.349 | 152.41 | 0.1424 | 29 / 49 | 0.5265 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | stop_111 | failed  | 0.433 → 0.417 → 0.363 → 0.330 → 0.332 | 235.52 | 0.1297 | 28 / 51 | 0.3743 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | before_010 | failed  | 0.447 → 0.442 → 0.371 → 0.331 → 1.000 | 157.47 | 0.1265 | 30 / 51 | 0.421 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | before_011 | failed  | 0.447 → 0.442 → 0.371 → 0.348 → 1.000 | 98.84 | 0.1807 | 28 / 51 | 0.4917 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | before_110 | failed  | 0.411 → 0.401 → 0.372 → 0.372 → 0.352 | 176.40 | 0.1168 | 29 / 49 | 0.4768 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | before_111 | failed  | 0.411 → 0.401 → 0.372 → 0.372 → 0.352 | 176.40 | 0.1168 | 29 / 49 | 0.4578 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | before_frozen | failed  | 0.411 → 0.401 → 0.372 → 0.372 → 0.371 | 298.21 | 0.1744 | 26 / 48 | 0.4839 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | directstop_five | 0.11521 | 2 | 0.3658 | 0.4724 |
| concave_star | before_111 | 0.15421 | 4 | 0.4051 | 0.5066 |
| fine_lobes | directstop_five | 0.07045 | 0 | 0.3136 | 0.7871 |
| fine_lobes | before_111 | 0.06659 | 0 | 0.3696 | 0.692 |
| narrow_notch | directstop_five | 0.01661 | 0 | 0.3189 | 0.4223 |
| narrow_notch | before_111 | 0.01746 | 0 | 0.3072 | 0.5166 |
| smooth | directstop_five | 0.01547 | 0 | 0.2254 | 0.3373 |
| smooth | before_111 | 0.01317 | 0 | 0.2313 | 0.3328 |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| directstop_five | 0 | 0 | 0 | 2 | 0 |
| stop_111 | 319 | 319 | 0 | 0 | 191 |
| before_000 | 0 | 0 | 0 | 2 | 0 |
| before_001 | 64 | 64 | 0 | 0 | 0 |
| before_010 | 192 | 192 | 0 | 3 | 192 |
| before_011 | 252 | 252 | 0 | 2 | 189 |
| before_100 | 64 | 64 | 0 | 1 | 0 |
| before_101 | 128 | 128 | 0 | 0 | 0 |
| before_110 | 256 | 256 | 0 | 2 | 192 |
| before_111 | 320 | 320 | 0 | 0 | 192 |
| before_frozen | 320 | 320 | 0 | 0 | 192 |

## Matched variants

Warm state drift is the maximum absolute difference in each coordinate group over all cases. Gains are paired means. Positive is better. New failures count previously passing cases.

| Reference | Method | Loss gain [95%] | New fails | Saved s [95%] | Warm centre or radius mm | Warm log material | Changed links / ladder |
|---|---:|---:|---:|---:|---:|---:|---:|

## Early acquisition checks

The fifth pair precedes the fit. Feedback from fitted order to position is structurally absent. Check that the scored location enters the warm-up and that every completed fifth stage uses all 25 readings.

| Method | Warm median loss | Stage one over .25 | Changed Tx/Rx | Distinct frequency lists | Stage five plateau stops | Mean final ms |
|---|---:|---:|---:|---:|---:|---:|
| directstop_five | 0.1707 | 15 | 0 | 1 | 15 | 85.65 |
| stop_111 | 0.1569 | 19 | 57 | 7 | 21 | 86.63 |
| before_000 | 0.1707 | 15 | 0 | 1 | 15 | 86.71 |
| before_001 | 0.1707 | 15 | 0 | 6 | 23 | 86.5 |
| before_010 | 0.1707 | 15 | 0 | 1 | 18 | 85.27 |
| before_011 | 0.1707 | 15 | 0 | 6 | 26 | 81.2 |
| before_100 | 0.1663 | 14 | 64 | 1 | 16 | 88.21 |
| before_101 | 0.1663 | 14 | 64 | 6 | 25 | 87.7 |
| before_110 | 0.1663 | 14 | 64 | 1 | 19 | 82.06 |
| before_111 | 0.1663 | 14 | 64 | 6 | 24 | 88.8 |
| before_frozen | 0.1663 | 14 | 64 | 7 | 26 | 87.48 |

All 63 uninterrupted all-off scores exactly matched direct fixed.

Position × order interaction for frequency switch 0 is 0.00338 [0.00016, 0.00741].

Position × order interaction for frequency switch 1 is 0.00197 [-0.00034, 0.00480].

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | directstop_five | stop_111 | before_000 | before_001 | before_010 | before_011 | before_100 | before_101 | before_110 | before_111 | before_frozen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/ce618e949f24e47d/block.json) | 0.0146 | 0.0143 | 0.0146 | 0.0167 | 0.0145 | 0.0166 | 0.0145 | 0.0119 | 0.0144 | 0.0118 | 0.0118 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/ce618e949f24e47d/block.json) | 0.0158 | 0.0151 | 0.0158 | 0.0226 | 0.0157 | 0.0224 | 0.0161 | 0.0187 | 0.0161 | 0.0187 | 0.0158 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/309919798312512c/block.json) | 0.0196 | 0.0175 | 0.0196 | 0.0271 | 0.0198 | 0.0263 | 0.0237 | 0.0225 | 0.0234 | 0.0245 | 0.0245 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/309919798312512c/block.json) | 0.0388 | 0.0522 | 0.0388 | 0.0556 | 0.0388 | 0.0400 | 0.0373 | 0.0537 | 0.0373 | 0.0354 | 0.0354 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/a6c2de075fecae86/block.json) | 0.0151 | 0.0182 | 0.0151 | 0.0151 | 0.0151 | 0.0151 | 0.0154 | 0.0154 | 0.0131 | 0.0131 | 0.0131 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/a6c2de075fecae86/block.json) | 0.0140 | 0.0152 | 0.0140 | 0.0140 | 0.0136 | 0.0136 | 0.0152 | 0.0152 | 0.0163 | 0.0163 | 0.0163 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/1d086a5a259adfba/block.json) | 0.0330 | 0.9672 ∗ | 0.0330 | 0.0330 | 0.0329 | 0.0329 | 0.0340 | 0.0340 | 0.0339 | 0.0339 | 0.0339 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/1d086a5a259adfba/block.json) | 0.0888 | 0.5820 ∗ | 0.0884 | 0.0884 | 0.1520 | 0.1469 | 0.0362 | 0.0362 | 0.0362 | 0.0362 | 0.0362 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/156a53f00c8a4c6b/block.json) | 0.0125 | 0.0098 | 0.0125 | 0.0128 | 0.0130 | 0.0162 | 0.0103 | 0.0119 | 0.0104 | 0.0130 | 0.0130 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/156a53f00c8a4c6b/block.json) | 0.0193 | 0.0112 | 0.0193 | 0.0091 | 0.0193 | 0.0090 | 0.0189 | 0.0080 | 0.0187 | 0.0079 | 0.0094 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/aae79ffd16448543/block.json) | 0.3372 ∗ | 0.3623 ∗ | 0.3372 ∗ | 0.3372 ∗ | 0.4521 ∗ | 0.4521 ∗ | 0.2567 ∗ | 0.2567 ∗ | 0.4073 ∗ | 0.4391 ∗ | 0.4391 ∗ |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/aae79ffd16448543/block.json) | 0.2081 | 0.4420 ∗ | 0.2081 | 0.2081 | 0.4424 ∗ | 0.4229 ∗ | 0.3302 ∗ | 0.3302 ∗ | 0.4749 ∗ | 0.4353 ∗ | 0.4846 ∗ |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/1f925e739b6ff795/block.json) | 0.0115 | 0.0220 | 0.0115 | 0.0204 | 0.0115 | 0.0204 | 0.0178 | 0.0163 | 0.0180 | 0.0162 | 0.0162 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/1f925e739b6ff795/block.json) | 0.0178 | 0.0182 | 0.0178 | 0.0176 | 0.0183 | 0.0179 | 0.0192 | 0.0185 | 0.0191 | 0.0191 | 0.0191 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/966dd57bb3152c47/block.json) | 0.0293 | 0.0280 | 0.0293 | 0.0295 | 0.0311 | 0.0284 | 0.0270 | 0.0274 | 0.0270 | 0.0301 | 0.0301 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/966dd57bb3152c47/block.json) | 0.0264 | 0.0200 | 0.0264 | 0.0219 | 0.0265 | 0.0219 | 0.0271 | 0.0259 | 0.0272 | 0.0260 | 0.0321 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/7386e73bf0d26639/block.json) | 0.0108 | 0.0145 | 0.0108 | 0.0108 | 0.0107 | 0.0107 | 0.0125 | 0.0125 | 0.0124 | 0.0124 | 0.0124 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/7386e73bf0d26639/block.json) | 0.0100 | 0.0085 | 0.0100 | 0.0090 | 0.0098 | 0.0089 | 0.0148 | 0.0108 | 0.0142 | 0.0108 | 0.0108 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 0.1289 | 0.1449 | 0.1289 | 0.1431 | 0.1289 | 0.1431 | 0.1831 | 0.1393 | 0.1831 | 0.1393 | 0.1393 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 0.1468 | 0.1384 | 0.1468 | 0.1247 | 0.1468 | 0.1247 | 0.1405 | 0.1286 | 0.1405 | 0.1286 | 0.1286 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/9a3f50952c19e892/block.json) | 0.0178 | 0.0191 | 0.0178 | 0.0209 | 0.0177 | 0.0208 | 0.0231 | 0.0155 | 0.0231 | 0.0173 | 0.0173 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/9a3f50952c19e892/block.json) | 0.0167 | 0.0230 | 0.0167 | 0.0223 | 0.0166 | 0.0232 | 0.0120 | 0.0279 | 0.0110 | 0.0281 | 0.0281 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/c33633e731af7875/block.json) | 0.1143 | 0.1117 | 0.1143 | 0.1143 | 0.1143 | 0.1143 | 0.1154 | 0.1154 | 0.1154 | 0.1154 | 0.1038 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/c33633e731af7875/block.json) | 0.1072 | 0.0887 | 0.1072 | 0.1032 | 0.1072 | 0.0921 | 0.1069 | 0.1069 | 0.1069 | 0.1069 | 0.0961 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/51b1127eddaae43f/block.json) | 0.0108 | 0.0130 | 0.0108 | 0.0093 | 0.0109 | 0.0094 | 0.0130 | 0.0115 | 0.0129 | 0.0119 | 0.0129 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/51b1127eddaae43f/block.json) | 0.0188 | 0.0150 | 0.0188 | 0.0150 | 0.0190 | 0.0150 | 0.0226 | 0.0145 | 0.0225 | 0.0145 | 0.0225 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/cf207047e575b673/block.json) | 0.0271 | 0.0393 | 0.0271 | 0.0531 | 0.0271 | 0.0531 | 0.0374 | 0.0348 | 0.0374 | 0.0348 | 0.0304 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/cf207047e575b673/block.json) | 0.0400 | 0.0290 | 0.0400 | 0.0316 | 0.0400 | 0.0316 | 0.0389 | 0.0365 | 0.0389 | 0.0365 | 0.0521 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/43d6a5df184bb195/block.json) | 0.0128 | 0.0134 | 0.0128 | 0.0128 | 0.0154 | 0.0154 | 0.0102 | 0.0102 | 0.0111 | 0.0111 | 0.0111 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/43d6a5df184bb195/block.json) | 0.0136 | 0.0145 | 0.0136 | 0.0136 | 0.0141 | 0.0141 | 0.0161 | 0.0161 | 0.0160 | 0.0160 | 0.0160 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/5a15edffc631f193/block.json) | 0.1013 | 0.1031 | 0.1013 | 0.1013 | 0.1013 | 0.1013 | 0.0973 | 0.0973 | 0.0979 | 0.0979 | 0.0979 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/5a15edffc631f193/block.json) | 0.1021 | 0.1019 | 0.1021 | 0.1021 | 0.1021 | 0.1021 | 0.0995 | 0.0995 | 0.0995 | 0.0995 | 0.0995 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/63b8e8847f72450b/block.json) | 0.0101 | 0.0146 | 0.0101 | 0.0148 | 0.0101 | 0.0144 | 0.0176 | 0.0176 | 0.0176 | 0.0176 | 0.0136 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/63b8e8847f72450b/block.json) | 0.0270 | 0.0176 | 0.0270 | 0.0174 | 0.0270 | 0.0174 | 0.0212 | 0.0115 | 0.0212 | 0.0115 | 0.0115 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/a48265a1076ed5be/block.json) | 0.0198 | 0.0447 | 0.0198 | 0.0198 | 0.0197 | 0.0197 | 0.0304 | 0.0304 | 0.0304 | 0.0304 | 0.0304 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/a48265a1076ed5be/block.json) | 0.0220 | 0.0346 | 0.0220 | 0.0220 | 0.0220 | 0.0220 | 0.0198 | 0.0198 | 0.0197 | 0.0197 | 0.0197 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/46f248ae41ee3f64/block.json) | 0.0151 | 0.0180 | 0.0151 | 0.0095 | 0.0151 | 0.0100 | 0.0149 | 0.0159 | 0.0147 | 0.0147 | 0.0159 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/46f248ae41ee3f64/block.json) | 0.0171 | 0.0223 | 0.0171 | 0.0140 | 0.0171 | 0.0163 | 0.0167 | 0.0175 | 0.0161 | 0.0174 | 0.0174 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/0be02748b0f17cc5/block.json) | 0.0707 | 0.0664 | 0.0707 | 0.0669 | 0.0707 | 0.0669 | 0.0648 | 0.0665 | 0.0648 | 0.0648 | 0.0643 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/0be02748b0f17cc5/block.json) | 0.0653 | 0.0674 | 0.0653 | 0.0661 | 0.0653 | 0.0663 | 0.0674 | 0.0674 | 0.0681 | 0.0681 | 0.0673 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/6861c5161e76faab/block.json) | 0.0113 | 0.0145 | 0.0113 | 0.0087 | 0.0118 | 0.0090 | 0.0182 | 0.0074 | 0.0181 | 0.0076 | 0.0076 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/6861c5161e76faab/block.json) | 0.0256 | 0.0121 | 0.0256 | 0.0161 | 0.0262 | 0.0161 | 0.0113 | 0.0168 | 0.0113 | 0.0168 | 0.0168 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/ea6481726fac9c6c/block.json) | 0.2792 ∗ | 0.1787 | 0.2792 ∗ | 0.1320 | 0.2792 ∗ | 0.1612 | 0.1526 | 0.1768 | 0.1526 | 0.1768 | 0.1768 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/ea6481726fac9c6c/block.json) | 0.1672 | 0.1497 | 0.1672 | 0.1257 | 0.1672 | 0.1257 | 0.2345 | 0.1598 | 0.2345 | 0.1919 | 0.1919 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/935b6ae172a43b9b/block.json) | 0.0167 | 0.0268 | 0.0167 | 0.0199 | 0.0162 | 0.0202 | 0.0176 | 0.0178 | 0.0179 | 0.0140 | 0.0213 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/935b6ae172a43b9b/block.json) | 0.0159 | 0.0326 | 0.0159 | 0.0286 | 0.0173 | 0.0283 | 0.0147 | 0.0431 | 0.0145 | 0.0431 | 0.0145 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/e271b667cac835a4/block.json) | 0.0647 | 0.0718 | 0.0647 | 0.0600 | 0.0644 | 0.0627 | 0.0610 | 0.0566 | 0.0593 | 0.0533 | 0.0746 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/e271b667cac835a4/block.json) | 0.0711 | 0.1966 | 0.0711 | 0.0738 | 0.0734 | 0.1275 | 0.0632 | 0.0650 | 0.0632 | 0.0767 | 0.0632 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/fd949c640739fcc6/block.json) | 0.0187 | 0.0117 | 0.0187 | 0.0152 | 0.0187 | 0.0152 | 0.0146 | 0.0141 | 0.0152 | 0.0141 | 0.0141 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/fd949c640739fcc6/block.json) | 0.0109 | 0.0092 | 0.0109 | 0.0065 | 0.0111 | 0.0064 | 0.0138 | 0.0110 | 0.0137 | 0.0109 | 0.0109 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/548dbb56a5cc2192/block.json) | 0.1388 | 0.2480 | 0.1388 | 0.1388 | 0.2707 ∗ | 0.2291 | 0.3179 ∗ | 0.3179 ∗ | 0.2703 ∗ | 0.3487 ∗ | 0.3487 ∗ |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/548dbb56a5cc2192/block.json) | 0.2049 | 0.3316 ∗ | 0.2049 | 0.2049 | 0.3315 ∗ | 0.3476 ∗ | 0.1397 | 0.1397 | 0.3521 ∗ | 0.3521 ∗ | 0.3714 ∗ |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/3a0bd2107892b715/block.json) | 0.0075 | 0.0081 | 0.0075 | 0.0075 | 0.0082 | 0.0082 | 0.0114 | 0.0114 | 0.0117 | 0.0117 | 0.0117 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/3a0bd2107892b715/block.json) | 0.0089 | 0.0062 | 0.0089 | 0.0089 | 0.0094 | 0.0094 | 0.0060 | 0.0060 | 0.0064 | 0.0064 | 0.0064 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/d4cb9f3ebe66345b/block.json) | 0.0409 | 0.0349 | 0.0409 | 0.0409 | 0.0381 | 0.0381 | 0.0381 | 0.0381 | 0.0381 | 0.0381 | 0.0381 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/d4cb9f3ebe66345b/block.json) | 0.0400 | 0.0380 | 0.0400 | 0.0400 | 0.0400 | 0.0400 | 0.0409 | 0.0409 | 0.0409 | 0.0409 | 0.0409 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/f715f8f8b490240f/block.json) | 0.0118 | 0.0142 | 0.0118 | 0.0097 | 0.0118 | 0.0097 | 0.0115 | 0.0147 | 0.0115 | 0.0147 | 0.0147 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/f715f8f8b490240f/block.json) | 0.0196 | 0.0168 | 0.0196 | 0.0178 | 0.0196 | 0.0178 | 0.0097 | 0.0163 | 0.0097 | 0.0163 | 0.0163 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/70e199efecef5ca0/block.json) | 0.0320 | 0.0393 | 0.0320 | 0.0393 | 0.0320 | 0.0393 | 0.0324 | 0.0379 | 0.0326 | 0.0381 | 0.0381 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/70e199efecef5ca0/block.json) | 0.0328 | 0.0488 | 0.0328 | 0.0457 | 0.0328 | 0.0457 | 0.0303 | 0.0362 | 0.0303 | 0.0362 | 0.0362 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/06f77cd97d83a678/block.json) | 0.0368 | 0.0203 | 0.0368 | 0.0151 | 0.0368 | 0.0151 | 0.0308 | 0.0186 | 0.0305 | 0.0180 | 0.0175 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/06f77cd97d83a678/block.json) | 0.0284 | 0.0236 | 0.0284 | 0.0291 | 0.0284 | 0.0291 | 0.0215 | 0.0173 | 0.0214 | 0.0168 | 0.0168 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_before_dev/draw_0/52f2e6dede71928c/block.json) | 0.0849 | 0.0850 | 0.0849 | 0.0849 | 0.0849 | 0.0849 | 0.0863 | 0.0863 | 0.0914 | 0.0914 | 0.0890 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_before_dev/draw_1/52f2e6dede71928c/block.json) | 0.0870 | 0.0875 | 0.0870 | 0.0878 | 0.0870 | 0.0879 | 0.0882 | 0.0862 | 0.0882 | 0.0862 | 0.0862 |
