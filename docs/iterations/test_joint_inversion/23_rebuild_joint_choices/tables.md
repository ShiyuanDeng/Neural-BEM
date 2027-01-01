# 32 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_choices2_dev/state.json)

Wall 63.34 s including setup 1.10 s. Peak worker 910 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory, no multiplicity correction. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Nodal factors only / all RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.06757 | 0.0268 / 0.2047 | 2 / 0 | 0.0083 | 5.75 | 5.00 / 25.00 / 5.00 | 0.4475 | 0.4085 / 0.5883 | 0.4475 / 0.0000 | 117.6 / 2462.7 | 2 / 0 |
| 000 | 0.07028 | 0.0270 / 0.2079 | 5 / 0 | 0.0078 | 5.74 | 5.00 / 25.00 / 9.00 | 0.4576 | 0.4077 / 0.6410 | 0.4576 / 0.0000 | 121.0 / 2437.5 | 0 / 0 |
| 001 | 0.07176 | 0.0253 / 0.1818 | 5 / 0 | 0.0105 | 4.81 | 5.00 / 25.00 / 9.00 | 0.4602 | 0.4211 / 0.6385 | 0.4499 / 0.0104 | 129.8 / 2576.2 | 0 / 0 |
| 010 | 0.06466 | 0.0252 / 0.1434 | 5 / 0 | 0.0103 | 4.37 | 5.00 / 25.00 / 9.00 | 0.4553 | 0.4152 / 0.6394 | 0.4420 / 0.0133 | 126.7 / 2542.2 | 1 / 0 |
| 011 | 0.06054 | 0.0247 / 0.1515 | 3 / 0 | 0.0076 | 4.10 | 5.00 / 25.00 / 9.00 | 0.4709 | 0.4295 / 0.6544 | 0.4472 / 0.0237 | 137.0 / 2712.2 | 0 / 0 |
| 100 | 0.06484 | 0.0273 / 0.1735 | 3 / 0 | 0.0058 | 5.36 | 5.00 / 25.00 / 9.00 | 0.4798 | 0.4427 / 0.6948 | 0.4617 / 0.0182 | 139.2 / 2680.9 | 1 / 0 |
| 101 | 0.06792 | 0.0262 / 0.1883 | 3 / 0 | 0.0089 | 4.76 | 5.00 / 25.00 / 9.00 | 0.4873 | 0.4400 / 0.6599 | 0.4591 / 0.0282 | 147.1 / 2803.4 | 0 / 0 |
| 110 | 0.05919 | 0.0227 / 0.1384 | 4 / 0 | 0.0090 | 3.96 | 5.00 / 25.00 / 9.00 | 0.4826 | 0.4497 / 0.6621 | 0.4514 / 0.0312 | 142.1 / 2730.1 | 1 / 0 |
| 111 | 0.05497 | 0.0262 / 0.1303 | 2 / 0 | 0.0071 | 3.63 | 5.00 / 25.00 / 9.00 | 0.4863 | 0.4469 / 0.6806 | 0.4451 / 0.0413 | 151.5 / 2883.1 | 0 / 0 |
| frozen | 0.05767 | 0.0253 / 0.1241 | 3 / 0 | 0.0071 | 4.24 | 5.00 / 25.00 / 9.00 | 0.4917 | 0.4636 / 0.6887 | 0.4491 / 0.0426 | 152.5 / 2902.5 | 1 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | 000 | -0.00271 [-0.01351, 0.00561] | -4.0% | 0.04688 [0.00000, 0.12500] | -0.01012 [-0.04434, 0.01705] | -2.3% |
| five | 001 | -0.00420 [-0.01700, 0.00643] | -6.2% | 0.04688 [0.00000, 0.10938] | -0.01272 [-0.04569, 0.01268] | -2.8% |
| five | 010 | 0.00291 [-0.00853, 0.01545] | 4.3% | 0.04688 [0.00000, 0.10938] | -0.00778 [-0.04273, 0.02016] | -1.7% |
| five | 011 | 0.00703 [-0.00189, 0.01752] | 10.4% | 0.01562 [0.00000, 0.04688] | -0.02342 [-0.05684, 0.00602] | -5.2% |
| five | 100 | 0.00273 [-0.00322, 0.00902] | 4.0% | 0.01562 [-0.04688, 0.09375] | -0.03233 [-0.06804, -0.00407] | -7.2% |
| five | 101 | -0.00036 [-0.01398, 0.01164] | -0.5% | 0.01562 [-0.03125, 0.06250] | -0.03975 [-0.07514, -0.01095] | -8.9% |
| five | 110 | 0.00837 [-0.00494, 0.02385] | 12.4% | 0.03125 [0.00000, 0.07812] | -0.03506 [-0.06588, -0.01032] | -7.8% |
| five | 111 | 0.01260 [0.00170, 0.02613] | 18.6% | 0.00000 [0.00000, 0.00000] | -0.03883 [-0.07233, -0.01119] | -8.7% |
| five | frozen | 0.00990 [0.00052, 0.02111] | 14.6% | 0.01562 [0.00000, 0.04688] | -0.04418 [-0.07435, -0.01877] | -9.9% |
| 000 | 111 | 0.01531 [0.00016, 0.03704] | 21.8% | -0.04688 [-0.12500, 0.00000] | -0.02871 [-0.04168, -0.01437] | -6.3% |
| 001 | 111 | 0.01680 [0.00429, 0.03217] | 23.4% | -0.04688 [-0.10938, 0.00000] | -0.02611 [-0.03972, -0.01373] | -5.7% |
| 010 | 111 | 0.00969 [0.00030, 0.02255] | 15.0% | -0.04688 [-0.10938, 0.00000] | -0.03105 [-0.04489, -0.01862] | -6.8% |
| 011 | 111 | 0.00557 [-0.00029, 0.01529] | 9.2% | -0.01562 [-0.04688, 0.00000] | -0.01541 [-0.02446, -0.00652] | -3.3% |
| 100 | 111 | 0.00987 [-0.00148, 0.02379] | 15.2% | -0.01562 [-0.09375, 0.04688] | -0.00651 [-0.01807, 0.00496] | -1.4% |
| 101 | 111 | 0.01296 [0.00099, 0.02714] | 19.1% | -0.01562 [-0.06250, 0.03125] | 0.00092 [-0.01105, 0.01191] | 0.2% |
| 110 | 111 | 0.00423 [-0.00092, 0.01205] | 7.1% | -0.03125 [-0.07812, 0.00000] | -0.00377 [-0.01464, 0.00659] | -0.8% |
| frozen | 111 | 0.00270 [-0.00647, 0.01482] | 4.7% | -0.01562 [-0.04688, 0.00000] | 0.00535 [-0.00602, 0.01622] | 1.1% |

Position × order gain at frequency switch 0 is 0.00003 [-0.00460, 0.00456].

Position × order gain at frequency switch 1 is 0.00173 [-0.00325, 0.00706].

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 193.6 | 1022 / 1454 | 65 | 317 / 0 | 19.73 | 65.19 | +0.00022 / 61 | — | 0.716 |
| 000 | 191.7 | 1030 / 1476 | 58 | 320 / 0 | 20.36 | 68.19 | +0.00043 / 63 | — | 0.715 |
| 001 | 191.8 | 1016 / 1448 | 56 | 320 / 0 | 19.95 | 67.03 | -0.00006 / 63 | 257.6 | 0.723 |
| 010 | 190.5 | 999 / 1423 | 71 | 320 / 0 | 19.74 | 66.1 | +0.00057 / 64 | 216.1 | 0.683 |
| 011 | 189.7 | 996 / 1419 | 71 | 320 / 0 | 20.29 | 67.52 | +0.00082 / 63 | 215.3 | 0.7 |
| 100 | 192.6 | 1041 / 1495 | 62 | 320 / 0 | 20.52 | 68.69 | +0.00155 / 64 | 267.5 | 0.73 |
| 101 | 193.4 | 1023 / 1457 | 54 | 320 / 0 | 20.24 | 68.47 | +0.00127 / 64 | 258.9 | 0.741 |
| 110 | 191.8 | 999 / 1414 | 73 | 320 / 0 | 20.45 | 69.35 | +0.00028 / 63 | 217.7 | 0.685 |
| 111 | 190.4 | 995 / 1399 | 68 | 320 / 0 | 19.98 | 68.04 | +0.00036 / 62 | 216.1 | 0.724 |
| frozen | 192.1 | 1000 / 1411 | 57 | 320 / 0 | 19.95 | 68.06 | +0.00023 / 64 | 218.4 | 0.715 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 170 / 177 | 19 | 0 | 22.29 | 8 | 0 |
| five | 2 | 152 / 213 | 0 | 0 | 32.55 | 0 | 0 |
| five | 3 | 177 / 255 | 0 | 0 | 44.56 | 0 | 0 |
| five | 4 | 158 / 249 | 1 | 0 | 52.25 | 0 | 3 |
| five | 5 | 365 / 560 | 45 | 0 | 97.37 | 19 | 4 |
| 111 | 1 | 141 / 150 | 8 | 0 | 19.92 | 4 | 0 |
| 111 | 2 | 159 / 221 | 0 | 0 | 32.18 | 0 | 0 |
| 111 | 3 | 173 / 249 | 0 | 0 | 43.64 | 0 | 0 |
| 111 | 4 | 144 / 213 | 0 | 0 | 49.33 | 0 | 1 |
| 111 | 5 | 378 / 566 | 60 | 0 | 100.39 | 22 | 7 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 61 | 33.8 | 120.0 |
| 000 | 0 | 0 | 0 | 63 | 33.8 | 120.0 |
| 001 | 0 | 39 | 0 | 63 | 33.79 | 120.0 |
| 010 | 0 | 0 | 60 | 63 | 33.8 | 120.0 |
| 011 | 0 | 39 | 59 | 63 | 33.79 | 120.0 |
| 100 | 55 | 0 | 0 | 63 | 34.21 | 101.06 |
| 101 | 50 | 39 | 0 | 64 | 34.15 | 101.06 |
| 110 | 58 | 0 | 62 | 62 | 34.14 | 100.88 |
| 111 | 50 | 39 | 59 | 62 | 34.09 | 100.88 |
| frozen | 49 | 52 | 58 | 63 | 34.24 | 120.0 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/156a53f00c8a4c6b/block.json) | five | typical | 0.041 → 0.012 → 0.033 → 0.033 → 0.016 | 0.61 | 0.0036 | 10 / 13 | 0.2653 | — |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/156a53f00c8a4c6b/block.json) | 111 | typical | 0.042 → 0.031 → 0.051 → 0.026 → 0.014 | 0.69 | 0.0045 | 13 / 15 | 0.293 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | five | failed worst | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.3807 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 000 | failed worst | 0.280 → 0.279 → 0.321 → 0.303 → 1.000 | 181.22 | 0.0535 | 16 / 35 | 0.4004 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 001 | failed worst | 0.280 → 0.279 → 0.321 → 0.303 → 1.000 | 181.22 | 0.0535 | 16 / 35 | 0.4185 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 010 | failed worst | 0.280 → 0.279 → 0.321 → 0.365 → 0.339 | 67.66 | 0.0537 | 20 / 31 | 0.4729 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 011 | failed worst | 0.280 → 0.279 → 0.321 → 0.365 → 0.339 | 67.66 | 0.0537 | 20 / 31 | 0.4728 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 100 | failed worst | 0.280 → 0.279 → 0.317 → 0.352 → 0.341 | 58.36 | 0.001 | 20 / 32 | 0.5165 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 101 | failed worst | 0.280 → 0.279 → 0.317 → 0.352 → 0.341 | 58.36 | 0.001 | 20 / 32 | 0.5243 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 110 | failed worst | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.4958 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 111 | failed worst | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.451 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | frozen | failed worst | 0.280 → 0.279 → 0.287 → 0.335 → 0.254 | 10.50 | 0.0108 | 18 / 28 | 0.4731 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.3503 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | 000 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 335.65 | 0.0243 | 17 / 37 | 0.3391 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | 001 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 335.65 | 0.0243 | 17 / 37 | 0.3472 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | 010 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 333.94 | 0.0243 | 17 / 37 | 0.3408 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | 011 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 333.94 | 0.0243 | 17 / 37 | 0.3495 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | 110 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.327 | 151.00 | 0.0559 | 18 / 37 | 0.4026 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | 111 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.327 | 151.00 | 0.0559 | 18 / 37 | 0.3815 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | frozen | failed  | 0.280 → 0.280 → 0.326 → 0.309 → 0.309 | 190.11 | 0.0405 | 19 / 37 | 0.3901 | — |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 010 | failed  | 0.262 → 0.265 → 0.300 → 0.307 → 0.290 | 143.08 | 0.0343 | 18 / 35 | 0.3742 | — |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 110 | failed  | 0.262 → 0.265 → 0.300 → 0.307 → 0.290 | 143.08 | 0.0343 | 18 / 35 | 0.4079 | — |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 001 | failed  | 0.265 → 0.264 → 0.268 → 0.352 → 0.436 | 90.02 | 0.1155 | 16 / 27 | 0.3816 | — |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 101 | failed  | 0.265 → 0.264 → 0.268 → 0.352 → 0.436 | 90.02 | 0.1155 | 16 / 27 | 0.3959 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/ea6481726fac9c6c/block.json) | 001 | failed  | 0.278 → 0.282 → 0.291 → 0.386 → 0.446 | 124.61 | 0.075 | 20 / 31 | 0.5576 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/ea6481726fac9c6c/block.json) | 010 | failed  | 0.278 → 0.282 → 0.311 → 0.392 → 0.402 | 115.97 | 0.1558 | 21 / 37 | 0.5403 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/ea6481726fac9c6c/block.json) | 101 | failed  | 0.278 → 0.282 → 0.291 → 0.386 → 0.446 | 124.61 | 0.075 | 20 / 31 | 0.5999 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/ea6481726fac9c6c/block.json) | 110 | failed  | 0.278 → 0.282 → 0.311 → 0.392 → 0.402 | 115.97 | 0.1558 | 21 / 37 | 0.5603 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/548dbb56a5cc2192/block.json) | 000 | failed  | 0.244 → 0.241 → 0.215 → 0.233 → 0.255 | 66.64 | 0.0375 | 25 / 42 | 0.4631 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/548dbb56a5cc2192/block.json) | 100 | failed  | 0.244 → 0.241 → 0.248 → 0.295 → 0.277 | 44.68 | 0.028 | 24 / 41 | 0.4554 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/548dbb56a5cc2192/block.json) | 100 | failed  | 0.248 → 0.248 → 0.235 → 0.269 → 0.261 | 25.84 | 0.0159 | 25 / 40 | 0.4584 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/70e199efecef5ca0/block.json) | five | win | 0.253 → 0.221 → 0.208 → 0.223 | 61.39 | 0.0177 | 20 / 30 | 0.8791 | stage_4 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/70e199efecef5ca0/block.json) | 000 | failed win | 0.331 → 0.228 → 0.247 → 0.265 → 0.292 | 43.66 | 0.0361 | 30 / 43 | 0.6646 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/70e199efecef5ca0/block.json) | 001 | failed win | 0.331 → 0.228 → 0.247 → 0.265 → 0.292 | 43.66 | 0.0361 | 30 / 43 | 0.7946 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/70e199efecef5ca0/block.json) | 111 | win | 0.331 → 0.300 → 0.152 → 0.057 → 0.022 | 0.65 | 0.0115 | 30 / 44 | 0.8077 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/70e199efecef5ca0/block.json) | 000 | failed  | 0.356 → 0.248 → 0.286 → 0.279 → 0.301 | 35.44 | 0.0435 | 30 / 45 | 0.8041 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/70e199efecef5ca0/block.json) | 010 | failed  | 0.356 → 0.341 → 0.237 → 0.323 → 0.327 | 24.21 | 0.0234 | 29 / 48 | 0.6403 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/70e199efecef5ca0/block.json) | 011 | failed  | 0.356 → 0.341 → 0.237 → 0.323 → 0.310 | 42.61 | 0.021 | 30 / 48 | 0.7034 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/70e199efecef5ca0/block.json) | frozen | failed  | 0.356 → 0.341 → 0.280 → 0.337 → 0.328 | 24.80 | 0.0364 | 30 / 47 | 0.8841 | stage_5 |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 | frozen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/ce618e949f24e47d/block.json) | 0.0125 | 0.0126 | 0.0108 | 0.0126 | 0.0108 | 0.0141 | 0.0235 | 0.0141 | 0.0214 | 0.0214 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/ce618e949f24e47d/block.json) | 0.0252 | 0.0252 | 0.0168 | 0.0252 | 0.0169 | 0.0179 | 0.0133 | 0.0179 | 0.0133 | 0.0119 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/309919798312512c/block.json) | 0.0201 | 0.0216 | 0.0216 | 0.0205 | 0.0205 | 0.0451 | 0.0451 | 0.0295 | 0.0295 | 0.0247 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/309919798312512c/block.json) | 0.0260 | 0.0263 | 0.0263 | 0.0260 | 0.0260 | 0.0256 | 0.0256 | 0.0155 | 0.0155 | 0.0223 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/a6c2de075fecae86/block.json) | 0.0133 | 0.0110 | 0.0110 | 0.0108 | 0.0108 | 0.0113 | 0.0113 | 0.0108 | 0.0108 | 0.0115 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/a6c2de075fecae86/block.json) | 0.0083 | 0.0083 | 0.0083 | 0.0082 | 0.0082 | 0.0088 | 0.0088 | 0.0088 | 0.0088 | 0.0081 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/1d086a5a259adfba/block.json) | 0.0421 | 0.0451 | 0.0451 | 0.0522 | 0.0522 | 0.0451 | 0.0451 | 0.0522 | 0.0522 | 0.0429 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/1d086a5a259adfba/block.json) | 0.0445 | 0.0440 | 0.0440 | 0.0441 | 0.0441 | 0.0440 | 0.0440 | 0.0441 | 0.0441 | 0.0553 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/156a53f00c8a4c6b/block.json) | 0.0209 | 0.0208 | 0.0149 | 0.0211 | 0.0149 | 0.0224 | 0.0137 | 0.0175 | 0.0133 | 0.0126 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/156a53f00c8a4c6b/block.json) | 0.0155 | 0.0155 | 0.0182 | 0.0155 | 0.0182 | 0.0183 | 0.0140 | 0.0138 | 0.0140 | 0.0140 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/aae79ffd16448543/block.json) | 0.3037 ∗ | 0.3032 ∗ | 0.3032 ∗ | 0.3388 ∗ | 0.3388 ∗ | 0.3409 ∗ | 0.3409 ∗ | 0.3519 ∗ | 0.3519 ∗ | 0.2544 ∗ |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/aae79ffd16448543/block.json) | 0.3264 ∗ | 0.3809 ∗ | 0.3809 ∗ | 0.3811 ∗ | 0.3811 ∗ | 0.2138 | 0.2138 | 0.3275 ∗ | 0.3275 ∗ | 0.3091 ∗ |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/1f925e739b6ff795/block.json) | 0.0249 | 0.0249 | 0.0249 | 0.0251 | 0.0251 | 0.0240 | 0.0240 | 0.0247 | 0.0247 | 0.0294 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/1f925e739b6ff795/block.json) | 0.0192 | 0.0186 | 0.0186 | 0.0186 | 0.0186 | 0.0167 | 0.0167 | 0.0166 | 0.0166 | 0.0209 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/966dd57bb3152c47/block.json) | 0.0301 | 0.0312 | 0.0418 | 0.0261 | 0.0408 | 0.0364 | 0.0324 | 0.0220 | 0.0372 | 0.0372 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/966dd57bb3152c47/block.json) | 0.0237 | 0.0238 | 0.0249 | 0.0231 | 0.0243 | 0.0329 | 0.0265 | 0.0322 | 0.0294 | 0.0227 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/7386e73bf0d26639/block.json) | 0.0154 | 0.0154 | 0.0211 | 0.0154 | 0.0214 | 0.0144 | 0.0192 | 0.0145 | 0.0194 | 0.0119 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/7386e73bf0d26639/block.json) | 0.0319 | 0.0322 | 0.0302 | 0.0323 | 0.0301 | 0.0187 | 0.0288 | 0.0187 | 0.0280 | 0.0297 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 0.2324 | 0.1468 | 0.2353 | 0.2895 ∗ | 0.1645 | 0.1468 | 0.2353 | 0.2895 ∗ | 0.1645 | 0.1668 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 0.2059 | 0.1429 | 0.4357 ∗ | 0.1299 | 0.2422 | 0.1850 | 0.4357 ∗ | 0.1379 | 0.2422 | 0.1258 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/9a3f50952c19e892/block.json) | 0.0192 | 0.0194 | 0.0215 | 0.0195 | 0.0215 | 0.0194 | 0.0189 | 0.0232 | 0.0264 | 0.0155 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/9a3f50952c19e892/block.json) | 0.0142 | 0.0142 | 0.0176 | 0.0150 | 0.0178 | 0.0142 | 0.0203 | 0.0129 | 0.0144 | 0.0201 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/c33633e731af7875/block.json) | 0.0947 | 0.0945 | 0.0981 | 0.0953 | 0.0981 | 0.0948 | 0.0956 | 0.0948 | 0.0956 | 0.0923 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/c33633e731af7875/block.json) | 0.0958 | 0.0960 | 0.0960 | 0.0956 | 0.0956 | 0.0957 | 0.0957 | 0.1170 | 0.1170 | 0.1115 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/51b1127eddaae43f/block.json) | 0.0145 | 0.0145 | 0.0096 | 0.0145 | 0.0097 | 0.0149 | 0.0096 | 0.0149 | 0.0097 | 0.0126 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/51b1127eddaae43f/block.json) | 0.0151 | 0.0150 | 0.0156 | 0.0152 | 0.0156 | 0.0215 | 0.0156 | 0.0217 | 0.0156 | 0.0140 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/cf207047e575b673/block.json) | 0.0304 | 0.0282 | 0.0282 | 0.0758 | 0.0758 | 0.0259 | 0.0259 | 0.0259 | 0.0259 | 0.0886 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/cf207047e575b673/block.json) | 0.0321 | 0.0321 | 0.0321 | 0.0321 | 0.0321 | 0.0427 | 0.0427 | 0.0288 | 0.0288 | 0.0312 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/43d6a5df184bb195/block.json) | 0.0130 | 0.0130 | 0.0149 | 0.0131 | 0.0178 | 0.0130 | 0.0149 | 0.0225 | 0.0178 | 0.0178 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/43d6a5df184bb195/block.json) | 0.0136 | 0.0132 | 0.0108 | 0.0162 | 0.0125 | 0.0132 | 0.0108 | 0.0182 | 0.0125 | 0.0110 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/5a15edffc631f193/block.json) | 0.1000 | 0.1002 | 0.1046 | 0.1000 | 0.1005 | 0.1178 | 0.1042 | 0.1078 | 0.1040 | 0.1003 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/5a15edffc631f193/block.json) | 0.1079 | 0.1079 | 0.1036 | 0.1067 | 0.1062 | 0.1117 | 0.0978 | 0.1132 | 0.0972 | 0.1011 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/63b8e8847f72450b/block.json) | 0.0221 | 0.0222 | 0.0222 | 0.0219 | 0.0219 | 0.0270 | 0.0270 | 0.0229 | 0.0229 | 0.0219 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/63b8e8847f72450b/block.json) | 0.0277 | 0.0277 | 0.0260 | 0.0277 | 0.0260 | 0.0277 | 0.0260 | 0.0277 | 0.0260 | 0.0260 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/a48265a1076ed5be/block.json) | 0.1517 | 0.1257 | 0.0965 | 0.0351 | 0.0497 | 0.1196 | 0.0965 | 0.0393 | 0.0497 | 0.0610 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/a48265a1076ed5be/block.json) | 0.1794 | 0.1468 | 0.1023 | 0.0159 | 0.0546 | 0.1351 | 0.1023 | 0.0195 | 0.0546 | 0.0461 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/46f248ae41ee3f64/block.json) | 0.0129 | 0.0127 | 0.0127 | 0.0109 | 0.0109 | 0.0115 | 0.0115 | 0.0104 | 0.0104 | 0.0142 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/46f248ae41ee3f64/block.json) | 0.0151 | 0.0172 | 0.0172 | 0.0147 | 0.0147 | 0.0087 | 0.0087 | 0.0130 | 0.0130 | 0.0148 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/0be02748b0f17cc5/block.json) | 0.0625 | 0.0625 | 0.0626 | 0.0625 | 0.0626 | 0.0627 | 0.0632 | 0.0628 | 0.0632 | 0.0632 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/0be02748b0f17cc5/block.json) | 0.0637 | 0.0637 | 0.0632 | 0.0641 | 0.0633 | 0.0629 | 0.0620 | 0.0629 | 0.0637 | 0.0613 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/6861c5161e76faab/block.json) | 0.0120 | 0.0120 | 0.0141 | 0.0120 | 0.0141 | 0.0155 | 0.0187 | 0.0155 | 0.0187 | 0.0132 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/6861c5161e76faab/block.json) | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0078 | 0.0078 | 0.0077 | 0.0077 | 0.0212 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/ea6481726fac9c6c/block.json) | 0.1677 | 0.2262 | 0.4459 ∗ | 0.4019 ∗ | 0.1846 | 0.2262 | 0.4459 ∗ | 0.4019 ∗ | 0.1846 | 0.1846 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/ea6481726fac9c6c/block.json) | 0.2069 | 0.1802 | 0.1802 | 0.1785 | 0.1785 | 0.1871 | 0.1871 | 0.1699 | 0.1699 | 0.1895 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/935b6ae172a43b9b/block.json) | 0.0175 | 0.0174 | 0.0174 | 0.0173 | 0.0173 | 0.0188 | 0.0188 | 0.0193 | 0.0193 | 0.0213 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/935b6ae172a43b9b/block.json) | 0.0174 | 0.0178 | 0.0178 | 0.0207 | 0.0207 | 0.0275 | 0.0275 | 0.0273 | 0.0273 | 0.0189 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/e271b667cac835a4/block.json) | 0.0732 | 0.0731 | 0.0693 | 0.0731 | 0.0642 | 0.0747 | 0.0663 | 0.0749 | 0.0592 | 0.0642 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/e271b667cac835a4/block.json) | 0.0759 | 0.0758 | 0.0654 | 0.0748 | 0.0645 | 0.0808 | 0.0723 | 0.0801 | 0.0625 | 0.0645 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/fd949c640739fcc6/block.json) | 0.0134 | 0.0134 | 0.0112 | 0.0135 | 0.0115 | 0.0150 | 0.0139 | 0.0157 | 0.0139 | 0.0139 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/fd949c640739fcc6/block.json) | 0.0312 | 0.0312 | 0.0213 | 0.0311 | 0.0213 | 0.0173 | 0.0172 | 0.0178 | 0.0172 | 0.0172 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/548dbb56a5cc2192/block.json) | 0.2019 | 0.2551 ∗ | 0.1768 | 0.1445 | 0.1211 | 0.2774 ∗ | 0.1888 | 0.1420 | 0.1201 | 0.1201 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/548dbb56a5cc2192/block.json) | 0.2458 | 0.2198 | 0.1824 | 0.1407 | 0.1173 | 0.2608 ∗ | 0.2133 | 0.1386 | 0.1347 | 0.1121 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/3a0bd2107892b715/block.json) | 0.0149 | 0.0144 | 0.0144 | 0.0143 | 0.0143 | 0.0136 | 0.0136 | 0.0138 | 0.0138 | 0.0149 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/3a0bd2107892b715/block.json) | 0.0158 | 0.0158 | 0.0158 | 0.0151 | 0.0151 | 0.0116 | 0.0116 | 0.0111 | 0.0111 | 0.0135 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/d4cb9f3ebe66345b/block.json) | 0.0545 | 0.0565 | 0.0593 | 0.0272 | 0.0279 | 0.0363 | 0.0414 | 0.0266 | 0.0278 | 0.0368 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/d4cb9f3ebe66345b/block.json) | 0.0713 | 0.0813 | 0.0680 | 0.0346 | 0.0340 | 0.0571 | 0.0645 | 0.0335 | 0.0340 | 0.0342 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/f715f8f8b490240f/block.json) | 0.0185 | 0.0185 | 0.0195 | 0.0185 | 0.0195 | 0.0173 | 0.0153 | 0.0173 | 0.0156 | 0.0195 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/f715f8f8b490240f/block.json) | 0.0111 | 0.0111 | 0.0121 | 0.0109 | 0.0121 | 0.0162 | 0.0121 | 0.0165 | 0.0121 | 0.0288 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/70e199efecef5ca0/block.json) | 0.2232 | 0.2921 ∗ | 0.2921 ∗ | 0.0163 | 0.0163 | 0.1385 | 0.1385 | 0.0219 | 0.0219 | 0.0211 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/70e199efecef5ca0/block.json) | 0.1145 | 0.3012 ∗ | 0.0257 | 0.3275 ∗ | 0.3103 ∗ | 0.1270 | 0.0257 | 0.0173 | 0.0292 | 0.3277 ∗ |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/06f77cd97d83a678/block.json) | 0.0122 | 0.0118 | 0.0118 | 0.0115 | 0.0115 | 0.0085 | 0.0085 | 0.0085 | 0.0085 | 0.0115 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/06f77cd97d83a678/block.json) | 0.0133 | 0.0137 | 0.0137 | 0.0155 | 0.0155 | 0.0125 | 0.0125 | 0.0134 | 0.0134 | 0.0141 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_0/52f2e6dede71928c/block.json) | 0.0868 | 0.0860 | 0.0792 | 0.0782 | 0.0759 | 0.0911 | 0.0762 | 0.0883 | 0.0770 | 0.0890 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_choices2_dev/draw_1/52f2e6dede71928c/block.json) | 0.0892 | 0.0877 | 0.0823 | 0.0837 | 0.0820 | 0.0892 | 0.0831 | 0.0904 | 0.0857 | 0.0823 |
