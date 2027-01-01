# 160 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_locked_new/state.json)

Wall 251.63 s including setup 1.10 s. Peak worker 946 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory 95% intervals are unadjusted. Primary comparisons below use 97.5% when specified. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.05949 | 0.0260 / 0.1400 | 9 / 1 | 0.0090 | 4.90 | 5.00 / 25.00 / 5.00 | 0.5388 | 0.5025 / 0.8105 | 0.5388 / 0.0000 | 139.0 / 2560.2 | 17 / 0 |
| directstop_five | 0.04795 | 0.0249 / 0.1104 | 2 / 0 | 0.0075 | 3.59 | 5.00 / 25.00 / 5.00 | 0.3842 | 0.3586 / 0.5666 | 0.3842 / 0.0000 | 116.6 / 2119.8 | 1 / 0 |
| independent_110 | 0.07827 | 0.0280 / 0.1719 | 20 / 0 | 0.0631 | 6.55 | 5.00 / 25.00 / 9.00 | 0.4162 | 0.3827 / 0.6235 | 0.3808 / 0.0354 | 134.3 / 2248.7 | 4 / 0 |
| stop_010 | 0.07805 | 0.0278 / 0.1615 | 21 / 0 | 0.0602 | 6.52 | 5.00 / 25.00 / 9.00 | 0.3946 | 0.3634 / 0.6041 | 0.3794 / 0.0152 | 119.3 / 2069.0 | 1 / 0 |
| stop_110 | 0.07842 | 0.0281 / 0.1596 | 21 / 0 | 0.0619 | 6.63 | 5.00 / 25.00 / 9.00 | 0.4180 | 0.3854 / 0.6283 | 0.3824 / 0.0356 | 134.6 / 2253.4 | 2 / 0 |
| stop_frozen | 0.07753 | 0.0271 / 0.1485 | 21 / 0 | 0.0603 | 6.40 | 5.00 / 25.00 / 9.00 | 0.4314 | 0.3943 / 0.6603 | 0.3837 / 0.0477 | 144.2 / 2410.1 | 4 / 0 |
| stop_111 | 0.07615 | 0.0279 / 0.1584 | 19 / 0 | 0.0553 | 6.33 | 5.00 / 25.00 / 9.00 | 0.4276 | 0.3951 / 0.6483 | 0.3805 / 0.0471 | 143.9 / 2403.9 | 4 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | directstop_five | 0.01154 [0.00545, 0.01964] | 19.4% | -0.02187 [-0.04688, -0.00313] | 0.15454 [0.14503, 0.16440] | 28.7% |
| five | independent_110 | -0.01878 [-0.03910, -0.00179] | -31.6% | 0.03438 [-0.00313, 0.07187] | 0.12257 [0.10848, 0.13640] | 22.8% |
| five | stop_010 | -0.01856 [-0.03924, -0.00079] | -31.2% | 0.03750 [0.00313, 0.07500] | 0.14413 [0.13027, 0.15817] | 26.8% |
| five | stop_110 | -0.01894 [-0.03916, -0.00167] | -31.8% | 0.03750 [0.00000, 0.07812] | 0.12074 [0.10603, 0.13509] | 22.4% |
| five | stop_frozen | -0.01804 [-0.03837, -0.00108] | -30.3% | 0.03750 [0.00313, 0.07500] | 0.10735 [0.09300, 0.12127] | 19.9% |
| five | stop_111 | -0.01666 [-0.03538, -0.00041] | -28.0% | 0.03125 [-0.00313, 0.06563] | 0.11115 [0.09682, 0.12537] | 20.6% |
| directstop_five | stop_111 | -0.02821 [-0.04666, -0.01245] | -58.8% | 0.05312 [0.02500, 0.08750] | -0.04338 [-0.05550, -0.03193] | -11.3% |
| independent_110 | stop_111 | 0.00211 [-0.00373, 0.00897] | 2.7% | -0.00313 [-0.01875, 0.01250] | -0.01141 [-0.01591, -0.00694] | -2.7% |
| stop_010 | stop_111 | 0.00190 [-0.00378, 0.00825] | 2.4% | -0.00625 [-0.01875, 0.00625] | -0.03297 [-0.03806, -0.02812] | -8.4% |
| stop_110 | stop_111 | 0.00227 [-0.00304, 0.00897] | 2.9% | -0.00625 [-0.02187, 0.00937] | -0.00959 [-0.01410, -0.00509] | -2.3% |
| stop_frozen | stop_111 | 0.00138 [-0.00491, 0.00862] | 1.8% | -0.00625 [-0.02187, 0.00937] | 0.00381 [-0.00048, 0.00831] | 0.9% |

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 241.4 | 5511 / 7669 | 427 | 1581 / 0 | 22.19 | 75.21 | +0.00123 / 308 | — | 0.705 |
| directstop_five | 118.1 | 5182 / 7080 | 329 | 1600 / 1600 | 0.0 | 78.47 | +0.00024 / 315 | — | 0.651 |
| independent_110 | 126.1 | 5256 / 7520 | 227 | 1599 / 1599 | 0.0 | 78.01 | +0.00010 / 312 | 155.1 | 0.664 |
| stop_010 | 126.4 | 5249 / 7496 | 222 | 1600 / 1600 | 0.0 | 77.24 | +0.00030 / 313 | 155.1 | 0.685 |
| stop_110 | 126.0 | 5245 / 7489 | 224 | 1599 / 1599 | 0.0 | 78.57 | +0.00007 / 313 | 154.9 | 0.661 |
| stop_frozen | 127.0 | 5254 / 7463 | 223 | 1599 / 1599 | 0.0 | 78.18 | +0.00058 / 316 | 155.9 | 0.7 |
| stop_111 | 125.8 | 5255 / 7445 | 224 | 1599 / 1599 | 0.0 | 77.43 | +0.00064 / 315 | 154.5 | 0.698 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 1043 / 1105 | 150 | 0 | 26.04 | 66 | 0 |
| five | 2 | 879 / 1234 | 40 | 0 | 39.73 | 9 | 0 |
| five | 3 | 901 / 1308 | 6 | 0 | 52.19 | 6 | 1 |
| five | 4 | 848 / 1295 | 4 | 0 | 63.06 | 2 | 2 |
| five | 5 | 1840 / 2727 | 227 | 0 | 111.41 | 90 | 11 |
| stop_111 | 1 | 915 / 1017 | 78 | 0 | 22.16 | 33 | 0 |
| stop_111 | 2 | 908 / 1331 | 9 | 0 | 32.35 | 4 | 0 |
| stop_111 | 3 | 912 / 1346 | 4 | 0 | 43.03 | 2 | 4 |
| stop_111 | 4 | 835 / 1223 | 5 | 0 | 49.0 | 2 | 4 |
| stop_111 | 5 | 1685 / 2528 | 128 | 0 | 98.34 | 128 | 21 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 300 | 33.93 | 120.0 |
| directstop_five | 0 | 0 | 320 | 314 | 33.93 | 120.0 |
| independent_110 | 286 | 0 | 317 | 313 | 34.3 | 100.0 |
| stop_010 | 0 | 0 | 317 | 316 | 33.93 | 120.0 |
| stop_110 | 286 | 0 | 318 | 316 | 34.3 | 100.0 |
| stop_frozen | 258 | 217 | 319 | 315 | 34.32 | 101.83 |
| stop_111 | 266 | 178 | 319 | 313 | 34.32 | 100.0 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6a1e837cc3018616/block.json) | independent_110 | failed  | 0.518 → 0.501 → 0.245 → 0.245 → 0.241 | 196.15 | 0.2314 | 26 / 56 | 0.7332 | — |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6a1e837cc3018616/block.json) | stop_110 | failed  | 0.518 → 0.501 → 0.245 → 0.245 → 0.241 | 196.15 | 0.2314 | 26 / 56 | 0.7198 | — |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6a1e837cc3018616/block.json) | stop_frozen | failed  | 0.518 → 0.501 → 0.372 → 0.358 → 0.305 | 86.96 | 0.1722 | 29 / 52 | 0.804 | — |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6a1e837cc3018616/block.json) | independent_110 | failed  | 0.614 → 0.624 → 0.553 → 0.543 → 0.519 | 456.26 | 0.6234 | 26 / 53 | 0.7293 | — |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6a1e837cc3018616/block.json) | stop_010 | failed  | 0.614 → 0.624 → 0.560 → 0.584 → 0.533 | 173.41 | 0.6884 | 30 / 52 | 0.7416 | — |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6a1e837cc3018616/block.json) | stop_110 | failed  | 0.614 → 0.624 → 0.553 → 0.543 → 0.519 | 456.26 | 0.6234 | 26 / 53 | 0.8109 | — |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6a1e837cc3018616/block.json) | stop_111 | failed  | 0.614 → 0.624 → 0.553 → 0.543 → 0.519 | 456.26 | 0.6234 | 26 / 53 | 0.7776 | — |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4fa121d53d170c6f/block.json) | independent_110 | failed  | 0.553 → 0.566 → 0.581 → 0.581 → 0.607 | 605.88 | 0.7324 | 27 / 47 | 0.4799 | — |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4fa121d53d170c6f/block.json) | stop_010 | failed  | 0.553 → 0.566 → 0.581 → 0.581 → 0.607 | 605.88 | 0.7324 | 27 / 47 | 0.4467 | — |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4fa121d53d170c6f/block.json) | stop_110 | failed  | 0.553 → 0.566 → 0.581 → 0.581 → 0.607 | 605.88 | 0.7324 | 27 / 47 | 0.4621 | — |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4fa121d53d170c6f/block.json) | stop_frozen | failed  | 0.553 → 0.566 → 0.623 → 0.620 → 0.592 | 302.87 | 0.7309 | 30 / 49 | 0.5235 | — |
| [concave_star 37/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/84319cbaa7f6d7ca/block.json) | five | failed  | 0.266 → 0.254 → 0.226 → 0.254 → 0.255 | 57.67 | 0.0685 | 24 / 41 | 0.5876 | — |
| [concave_star 37/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/84319cbaa7f6d7ca/block.json) | five | failed  | 0.257 → 0.252 → 0.241 → 0.266 → 0.261 | 90.66 | 0.0729 | 26 / 44 | 0.6198 | — |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | five | worst | 0.571 → 0.064 → 0.024 → 0.008 → 0.013 | 0.65 | 0.003 | 23 / 31 | 0.7317 | — |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | independent_110 | failed worst | 0.934 → 0.948 → 0.933 → 0.939 → 0.938 | 1174.18 | 4.7739 | 28 / 55 | 0.5598 | — |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | stop_010 | failed worst | 0.934 → 0.948 → 0.933 → 0.933 → 0.933 | 1491.96 | 3.5757 | 27 / 55 | 0.5296 | — |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | stop_110 | failed worst | 0.934 → 0.948 → 0.933 → 0.939 → 0.938 | 1174.18 | 4.7739 | 28 / 55 | 0.5493 | — |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | stop_frozen | failed worst | 0.934 → 0.948 → 0.940 → 0.943 → 0.943 | 1301.22 | 4.4598 | 26 / 52 | 0.5463 | — |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | stop_111 | failed worst | 0.934 → 0.948 → 0.935 → 0.936 → 0.936 | 1531.48 | 4.0349 | 25 / 55 | 0.541 | — |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f61c7003be0dbf5/block.json) | independent_110 | failed  | 0.897 → 0.908 → 0.892 → 0.893 → 0.893 | 1646.12 | 2.9001 | 22 / 52 | 0.4953 | — |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f61c7003be0dbf5/block.json) | stop_010 | failed  | 0.897 → 0.908 → 0.892 → 0.893 → 0.893 | 1646.12 | 2.9001 | 22 / 52 | 0.4842 | — |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f61c7003be0dbf5/block.json) | stop_110 | failed  | 0.897 → 0.908 → 0.892 → 0.893 → 0.893 | 1646.12 | 2.9001 | 22 / 52 | 0.5014 | — |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f61c7003be0dbf5/block.json) | stop_frozen | failed  | 0.897 → 0.908 → 0.908 → 0.909 → 0.909 | 1631.12 | 3.1123 | 22 / 51 | 0.5043 | — |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f61c7003be0dbf5/block.json) | stop_111 | failed  | 0.897 → 0.908 → 0.892 → 0.893 → 0.893 | 1646.12 | 2.9001 | 22 / 52 | 0.4981 | — |
| [smooth 40/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7e0eb140fb61603c/block.json) | five | typical | 0.051 → 0.016 → 0.016 → 0.009 → 0.012 | 0.53 | 0.0059 | 12 / 15 | 0.3374 | — |
| [smooth 40/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7e0eb140fb61603c/block.json) | stop_111 | typical | 0.070 → 0.031 → 0.015 → 0.015 → 0.012 | 0.50 | 0.0069 | 11 / 13 | 0.2627 | — |
| [concave_star 49/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ca33b531aec50924/block.json) | five | failed  | 0.288 → 0.283 → 0.244 → 0.248 → 0.262 | 36.57 | 0.0237 | 25 / 41 | 0.8502 | — |
| [concave_star 73/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c37e5e093bcba33e/block.json) | stop_frozen | failed  | 0.271 → 0.277 → 0.321 → 0.277 → 0.277 | 168.77 | 0.0398 | 19 / 38 | 0.3218 | — |
| [concave_star 73/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c37e5e093bcba33e/block.json) | five | failed  | 0.270 → 0.272 → 0.345 → 0.325 → 1.000 | 226.40 | 0.0298 | 22 / 43 | 0.4962 | — |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | five | failed win |  | — | -1 | 0 / 0 | 0.8867 | — |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | independent_110 | failed win | 0.502 → 0.499 → 0.471 → 0.378 | 175.46 | 0.2891 | 23 / 39 | 0.881 | stage_4 |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | stop_010 | failed win | 0.502 → 0.499 → 0.413 → 0.252 → 0.248 | 57.34 | 0.2154 | 25 / 43 | 0.88 | stage_5 |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | stop_110 | failed win | 0.502 → 0.499 → 0.471 → 0.378 | 175.46 | 0.2891 | 23 / 39 | 0.9196 | stage_4 |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | stop_frozen | failed win | 0.502 → 0.499 → 0.503 → 0.482 | 229.37 | 0.5124 | 24 / 38 | 0.909 | stage_4 |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | stop_111 | failed win | 0.502 → 0.499 → 0.454 → 0.406 | 165.69 | 0.3989 | 24 / 40 | 0.8997 | stage_4 |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/457844e8c879083e/block.json) | five | failed  | 0.334 → 0.294 → 0.287 → 0.275 → 0.276 | 114.56 | 0.0297 | 30 / 50 | 0.4727 | — |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/457844e8c879083e/block.json) | stop_010 | failed  | 0.395 → 0.420 → 0.375 → 0.291 → 0.268 | 73.85 | 0.0311 | 30 / 48 | 0.473 | — |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/457844e8c879083e/block.json) | stop_frozen | failed  | 0.395 → 0.420 → 0.421 → 0.442 → 0.428 | 332.33 | 0.162 | 29 / 53 | 0.5078 | — |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/457844e8c879083e/block.json) | stop_111 | failed  | 0.395 → 0.420 → 0.449 → 0.459 → 0.459 | 251.69 | 0.0639 | 27 / 47 | 0.5085 | — |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | five | failed  | 0.365 → 0.294 → 0.294 → 0.297 → 0.313 | 253.84 | 0.0459 | 28 / 48 | 0.488 | — |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | independent_110 | failed  | 0.451 → 0.476 → 0.438 → 0.451 → 0.463 | 217.14 | 0.0963 | 25 / 43 | 0.5069 | — |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | stop_010 | failed  | 0.451 → 0.476 → 0.372 → 0.289 → 0.289 | 149.25 | 0.0155 | 23 / 44 | 0.4712 | — |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | stop_110 | failed  | 0.451 → 0.476 → 0.438 → 0.451 → 0.463 | 217.14 | 0.0963 | 25 / 43 | 0.516 | — |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | stop_frozen | failed  | 0.451 → 0.476 → 0.436 → 0.473 → 0.464 | 190.18 | 0.1531 | 24 / 44 | 0.5035 | — |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | stop_111 | failed  | 0.451 → 0.476 → 0.435 → 0.486 → 0.457 | 200.10 | 0.1185 | 24 / 44 | 0.4957 | — |
| [concave_star 93/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c95c0cc829b43a7a/block.json) | stop_110 | failed  | 0.306 → 0.277 → 0.353 → 0.286 → 0.261 | 87.11 | 0.0117 | 29 / 48 | 0.5264 | — |
| [concave_star 93/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c95c0cc829b43a7a/block.json) | stop_111 | failed  | 0.306 → 0.277 → 0.353 → 0.286 → 0.261 | 87.11 | 0.0117 | 29 / 48 | 0.5265 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c95c0cc829b43a7a/block.json) | independent_110 | failed  | 0.380 → 0.382 → 0.378 → 0.389 → 0.323 | 165.63 | 0.0662 | 26 / 43 | 0.4896 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c95c0cc829b43a7a/block.json) | stop_010 | failed  | 0.380 → 0.382 → 0.370 → 0.469 → 0.534 | 211.43 | 0.3389 | 26 / 46 | 0.4692 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c95c0cc829b43a7a/block.json) | stop_110 | failed  | 0.380 → 0.382 → 0.378 → 0.389 → 0.323 | 165.63 | 0.0662 | 26 / 43 | 0.4693 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c95c0cc829b43a7a/block.json) | stop_frozen | failed  | 0.380 → 0.382 → 0.422 → 0.456 → 0.465 | 115.36 | 0.217 | 25 / 45 | 0.4967 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c95c0cc829b43a7a/block.json) | stop_111 | failed  | 0.380 → 0.382 → 0.457 → 0.463 → 0.499 | 73.01 | 0.2045 | 26 / 43 | 0.5204 | — |
| [concave_star 97/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/b14f2277a7085ae3/block.json) | five | failed  | 0.276 → 0.280 → 0.251 → 0.250 → 1.000 | 120.44 | 0.1181 | 24 / 44 | 0.4983 | — |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f2f2f7a8eb667c6/block.json) | independent_110 | failed  | 0.619 → 0.621 → 0.650 → 0.630 → 0.606 | 377.28 | 1.068 | 30 / 55 | 0.7954 | — |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f2f2f7a8eb667c6/block.json) | stop_010 | failed  | 0.619 → 0.621 → 0.620 → 0.609 → 0.537 | 472.74 | 0.7523 | 30 / 54 | 0.7362 | — |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f2f2f7a8eb667c6/block.json) | stop_110 | failed  | 0.619 → 0.621 → 0.650 → 0.630 → 0.606 | 377.28 | 1.068 | 30 / 55 | 0.7837 | — |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f2f2f7a8eb667c6/block.json) | stop_frozen | failed  | 0.619 → 0.621 → 0.657 → 0.635 → 0.614 | 303.12 | 1.0067 | 30 / 54 | 0.7643 | — |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f2f2f7a8eb667c6/block.json) | stop_111 | failed  | 0.619 → 0.621 → 0.588 → 0.466 → 0.422 | 136.10 | 0.3683 | 30 / 53 | 0.821 | — |
| [fine_lobes 115/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f2f2f7a8eb667c6/block.json) | independent_110 | failed  | 0.617 → 0.620 → 0.627 → 0.624 → 0.619 | 468.83 | 1.1433 | 29 / 55 | 0.7459 | — |
| [fine_lobes 115/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f2f2f7a8eb667c6/block.json) | stop_010 | failed  | 0.617 → 0.620 → 0.627 → 0.624 → 0.619 | 468.83 | 1.1433 | 29 / 55 | 0.6901 | — |
| [fine_lobes 115/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f2f2f7a8eb667c6/block.json) | stop_110 | failed  | 0.617 → 0.620 → 0.627 → 0.624 → 0.619 | 468.83 | 1.1433 | 29 / 55 | 0.6947 | — |
| [fine_lobes 115/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f2f2f7a8eb667c6/block.json) | stop_frozen | failed  | 0.617 → 0.620 → 0.648 → 0.641 → 0.638 | 259.73 | 0.9874 | 30 / 53 | 0.7081 | — |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc63280fb3bae150/block.json) | independent_110 | failed  | 0.502 → 0.506 → 0.509 → 0.467 → 0.440 | 154.75 | 0.3955 | 30 / 49 | 0.6291 | — |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc63280fb3bae150/block.json) | stop_010 | failed  | 0.502 → 0.506 → 0.500 → 0.396 → 0.354 | 160.69 | 0.2213 | 30 / 48 | 0.6436 | — |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc63280fb3bae150/block.json) | stop_110 | failed  | 0.502 → 0.506 → 0.509 → 0.467 → 0.440 | 154.75 | 0.3955 | 30 / 49 | 0.6374 | — |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc63280fb3bae150/block.json) | stop_frozen | failed  | 0.502 → 0.506 → 0.510 → 0.454 → 0.421 | 114.96 | 0.3551 | 30 / 50 | 0.6262 | — |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc63280fb3bae150/block.json) | stop_111 | failed  | 0.502 → 0.506 → 0.510 → 0.458 → 0.386 | 137.53 | 0.2815 | 30 / 48 | 0.6393 | — |
| [smooth 120/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/dc63280fb3bae150/block.json) | stop_010 | failed  | 0.501 → 0.504 → 0.506 → 0.430 → 0.267 | 104.84 | 0.1512 | 30 / 49 | 0.5442 | — |
| [smooth 120/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/dc63280fb3bae150/block.json) | stop_frozen | failed  | 0.501 → 0.504 → 0.516 → 0.337 → 0.348 | 221.38 | 0.2443 | 29 / 49 | 0.61 | — |
| [smooth 120/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/dc63280fb3bae150/block.json) | stop_111 | failed  | 0.501 → 0.504 → 0.510 → 0.425 → 0.357 | 136.17 | 0.3058 | 30 / 48 | 0.6012 | — |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f3d8e63a7b555e/block.json) | independent_110 | failed  | 0.738 → 0.745 → 0.741 → 0.728 → 0.715 | 658.80 | 1.8002 | 30 / 56 | 0.6787 | — |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f3d8e63a7b555e/block.json) | stop_010 | failed  | 0.738 → 0.745 → 0.724 → 0.716 → 0.713 | 487.47 | 1.4255 | 29 / 55 | 0.6083 | — |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f3d8e63a7b555e/block.json) | stop_110 | failed  | 0.738 → 0.745 → 0.741 → 0.731 → 0.692 | 506.15 | 1.4439 | 30 / 54 | 0.641 | — |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f3d8e63a7b555e/block.json) | stop_frozen | failed  | 0.738 → 0.745 → 0.740 → 0.739 → 0.709 | 524.42 | 1.6562 | 30 / 55 | 0.6718 | — |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f3d8e63a7b555e/block.json) | stop_111 | failed  | 0.738 → 0.745 → 0.736 → 0.729 → 0.721 | 483.16 | 1.757 | 30 / 56 | 0.6991 | — |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a26c45365b6144be/block.json) | independent_110 | failed  | 0.548 → 0.570 → 0.560 → 0.535 → 0.530 | 367.22 | 0.6155 | 28 / 53 | 0.621 | — |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a26c45365b6144be/block.json) | stop_010 | failed  | 0.548 → 0.570 → 0.603 → 0.677 → 0.661 | 413.43 | 0.9092 | 30 / 52 | 0.6402 | — |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a26c45365b6144be/block.json) | stop_110 | failed  | 0.548 → 0.570 → 0.516 → 0.537 → 0.540 | 513.23 | 0.4932 | 30 / 55 | 0.5646 | — |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a26c45365b6144be/block.json) | stop_frozen | failed  | 0.548 → 0.570 → 0.492 → 0.441 → 0.439 | 543.13 | 0.3159 | 27 / 54 | 0.6663 | — |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a26c45365b6144be/block.json) | stop_111 | failed  | 0.548 → 0.570 → 0.619 → 0.611 → 0.610 | 548.23 | 0.9139 | 26 / 52 | 0.597 | — |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a26c45365b6144be/block.json) | independent_110 | failed  | 0.542 → 0.563 → 0.569 → 0.453 → 0.450 | 267.31 | 0.4392 | 28 / 50 | 0.5179 | — |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a26c45365b6144be/block.json) | stop_010 | failed  | 0.542 → 0.563 → 0.589 → 0.621 → 0.620 | 494.88 | 0.7744 | 30 / 50 | 0.6287 | — |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a26c45365b6144be/block.json) | stop_110 | failed  | 0.542 → 0.563 → 0.531 → 0.531 → 0.526 | 218.51 | 0.5627 | 29 / 49 | 0.5939 | — |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a26c45365b6144be/block.json) | stop_frozen | failed  | 0.542 → 0.563 → 0.571 → 0.589 → 0.551 | 166.76 | 0.6092 | 28 / 49 | 0.6127 | — |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a26c45365b6144be/block.json) | stop_111 | failed  | 0.542 → 0.563 → 0.637 → 0.629 → 0.614 | 519.66 | 0.9662 | 28 / 50 | 0.5469 | — |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | directstop_five | failed  | 0.548 → 0.286 → 0.271 → 0.270 → 0.270 | 397.03 | 0.2181 | 23 / 48 | 0.5661 | — |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | independent_110 | failed  | 0.518 → 0.536 → 0.566 → 0.580 → 0.580 | 642.99 | 0.7781 | 25 / 43 | 0.7598 | — |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | stop_010 | failed  | 0.518 → 0.536 → 0.596 → 0.597 → 0.597 | 872.68 | 0.8553 | 23 / 48 | 0.6966 | — |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | stop_110 | failed  | 0.518 → 0.536 → 0.566 → 0.580 → 0.580 | 642.99 | 0.7781 | 25 / 43 | 0.8063 | — |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | stop_frozen | failed  | 0.518 → 0.536 → 0.557 → 0.568 → 0.566 | 468.68 | 0.7383 | 30 / 51 | 0.8403 | — |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | stop_111 | failed  | 0.518 → 0.536 → 0.562 → 0.571 → 0.558 | 437.87 | 0.7174 | 30 / 51 | 0.8801 | stage_5 |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91ef9f324cc0e98/block.json) | independent_110 | failed  | 0.546 → 0.563 → 0.569 → 0.581 → 0.575 | 467.98 | 0.7391 | 30 / 51 | 0.846 | — |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91ef9f324cc0e98/block.json) | stop_010 | failed  | 0.546 → 0.563 → 0.586 → 0.629 → 0.637 | 478.62 | 0.9998 | 30 / 51 | 0.7825 | — |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91ef9f324cc0e98/block.json) | stop_110 | failed  | 0.546 → 0.563 → 0.569 → 0.581 → 0.575 | 467.98 | 0.7391 | 30 / 51 | 0.8319 | — |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91ef9f324cc0e98/block.json) | stop_frozen | failed  | 0.546 → 0.563 → 0.584 → 0.588 → 0.578 | 471.38 | 0.7913 | 30 / 51 | 0.8816 | stage_5 |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91ef9f324cc0e98/block.json) | stop_111 | failed  | 0.546 → 0.563 → 0.545 → 0.523 → 0.479 | 315.64 | 0.5264 | 30 / 50 | 0.8876 | stage_5 |
| [concave_star 141/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/df867bde4d341653/block.json) | independent_110 | failed  | 0.237 → 0.242 → 0.318 → 0.330 → 0.316 | 262.59 | 0.0324 | 29 / 50 | 0.6061 | — |
| [concave_star 141/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/df867bde4d341653/block.json) | stop_010 | failed  | 0.237 → 0.242 → 0.263 → 0.261 → 1.000 | 207.69 | 0.0537 | 23 / 47 | 0.539 | — |
| [concave_star 141/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/df867bde4d341653/block.json) | stop_110 | failed  | 0.237 → 0.242 → 0.318 → 0.330 → 0.316 | 262.59 | 0.0324 | 29 / 50 | 0.5872 | — |
| [concave_star 141/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/df867bde4d341653/block.json) | stop_111 | failed  | 0.237 → 0.242 → 0.318 → 0.330 → 0.316 | 262.59 | 0.0324 | 29 / 50 | 0.5853 | — |
| [concave_star 141/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/df867bde4d341653/block.json) | five | failed  | 0.253 → 0.243 → 0.337 → 0.339 → 0.339 | 510.25 | 0.1464 | 27 / 52 | 0.6781 | — |
| [concave_star 141/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/df867bde4d341653/block.json) | directstop_five | failed  | 0.253 → 0.243 → 0.386 → 0.428 → 0.424 | 356.39 | 0.1106 | 28 / 53 | 0.474 | — |
| [concave_star 141/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/df867bde4d341653/block.json) | stop_010 | failed  | 0.236 → 0.242 → 0.298 → 0.361 → 0.332 | 160.27 | 0.073 | 28 / 47 | 0.4836 | — |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ce9641e191208ab9/block.json) | independent_110 | failed  | 0.519 → 0.520 → 0.453 → 0.441 → 0.441 | 1579.27 | 0.308 | 23 / 55 | 0.523 | — |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ce9641e191208ab9/block.json) | stop_010 | failed  | 0.519 → 0.520 → 0.551 → 0.585 → 0.586 | 510.52 | 0.8227 | 27 / 51 | 0.5142 | — |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ce9641e191208ab9/block.json) | stop_110 | failed  | 0.519 → 0.520 → 0.453 → 0.441 → 0.441 | 1579.27 | 0.308 | 23 / 55 | 0.5114 | — |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ce9641e191208ab9/block.json) | stop_frozen | failed  | 0.519 → 0.520 → 0.515 → 0.355 → 0.355 | 359.69 | 0.2644 | 28 / 53 | 0.5484 | — |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ce9641e191208ab9/block.json) | stop_111 | failed  | 0.519 → 0.520 → 0.592 → 0.656 → 0.657 | 461.52 | 1.0043 | 29 / 53 | 0.5253 | — |
| [fine_lobes 155/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f199c57acb473de/block.json) | independent_110 | failed  | 0.557 → 0.564 → 0.504 → 0.499 → 0.499 | 481.68 | 0.5495 | 24 / 52 | 0.5881 | — |
| [fine_lobes 155/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f199c57acb473de/block.json) | stop_010 | failed  | 0.557 → 0.564 → 0.565 → 0.465 → 0.438 | 253.39 | 0.4352 | 30 / 53 | 0.6514 | — |
| [fine_lobes 155/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f199c57acb473de/block.json) | stop_110 | failed  | 0.557 → 0.564 → 0.504 → 0.499 → 0.499 | 481.68 | 0.5495 | 24 / 52 | 0.5724 | — |
| [fine_lobes 155/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f199c57acb473de/block.json) | stop_frozen | failed  | 0.557 → 0.564 → 0.535 → 0.552 → 0.487 | 144.66 | 0.4686 | 30 / 52 | 0.7076 | — |
| [fine_lobes 155/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f199c57acb473de/block.json) | independent_110 | failed  | 0.529 → 0.533 → 0.480 → 0.451 → 0.448 | 337.44 | 0.3953 | 26 / 54 | 0.6916 | — |
| [fine_lobes 155/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f199c57acb473de/block.json) | stop_110 | failed  | 0.529 → 0.533 → 0.480 → 0.451 → 0.448 | 337.44 | 0.3953 | 26 / 54 | 0.6907 | — |
| [fine_lobes 155/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f199c57acb473de/block.json) | stop_frozen | failed  | 0.529 → 0.533 → 0.480 → 0.492 → 0.449 | 195.04 | 0.4208 | 27 / 55 | 0.728 | — |
| [fine_lobes 155/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f199c57acb473de/block.json) | stop_111 | failed  | 0.529 → 0.533 → 0.476 → 0.494 → 0.494 | 510.71 | 0.4208 | 29 / 55 | 0.6667 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | five | 0.11169 | 8 | 0.6162 | 0.8802 |
| concave_star | stop_111 | 0.11819 | 9 | 0.5098 | 0.6803 |
| fine_lobes | five | 0.08076 | 0 | 0.461 | 0.7095 |
| fine_lobes | stop_111 | 0.08574 | 2 | 0.3683 | 0.6542 |
| narrow_notch | five | 0.0172 | 0 | 0.5759 | 0.756 |
| narrow_notch | stop_111 | 0.05969 | 4 | 0.4421 | 0.6276 |
| smooth | five | 0.0283 | 1 | 0.3651 | 0.6773 |
| smooth | stop_111 | 0.04099 | 4 | 0.2785 | 0.5836 |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 2 | 0 |
| directstop_five | 0 | 0 | 0 | 5 | 0 |
| independent_110 | 1280 | 1280 | 0 | 3 | 960 |
| stop_010 | 960 | 960 | 0 | 3 | 960 |
| stop_110 | 1280 | 1280 | 0 | 2 | 960 |
| stop_frozen | 1600 | 1600 | 0 | 1 | 960 |
| stop_111 | 1600 | 1600 | 0 | 3 | 960 |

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
| five | -0.01666 [-0.03840, 0.00164] | 0.11435 | 14204 | 11 | 11.12% | 6 / 16 |
| directstop_five | -0.02821 [-0.05018, -0.01100] | 0.11246 | 21148 | 13 | 12.61% | 1 / 18 |
| independent_110 | 0.00211 [-0.00447, 0.00987] | 0.04095 | 1056 | 3 | 4.77% | 4 / 3 |
| stop_010 | 0.00190 [-0.00445, 0.00927] | 0.03904 | 964 | 2 | 3.88% | 4 / 2 |
| stop_110 | 0.00227 [-0.00380, 0.00985] | 0.03909 | 956 | 2 | 3.88% | 4 / 2 |
| stop_frozen | 0.00138 [-0.00576, 0.00982] | 0.04391 | 1236 | 3 | 4.77% | 5 / 3 |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | directstop_five | independent_110 | stop_010 | stop_110 | stop_frozen | stop_111 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a1bd1d4de2f8d019/block.json) | 0.0113 | 0.0113 | 0.0102 | 0.0114 | 0.0102 | 0.0093 | 0.0097 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a1bd1d4de2f8d019/block.json) | 0.0102 | 0.0103 | 0.0108 | 0.0101 | 0.0106 | 0.0106 | 0.0106 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4c3387c53c84c975/block.json) | 0.0469 | 0.0271 | 0.0284 | 0.0270 | 0.0284 | 0.0258 | 0.0284 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/4c3387c53c84c975/block.json) | 0.0342 | 0.0206 | 0.0247 | 0.0202 | 0.0247 | 0.0220 | 0.0247 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6a1e837cc3018616/block.json) | 0.0140 | 0.0149 | 0.2405 ∗ | 0.1824 | 0.2405 ∗ | 0.3047 ∗ | 0.2412 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6a1e837cc3018616/block.json) | 0.0096 | 0.0100 | 0.5192 ∗ | 0.5335 ∗ | 0.5192 ∗ | 0.0727 | 0.5192 ∗ |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/e10601d88a922afa/block.json) | 0.2150 | 0.1148 | 0.0972 | 0.1088 | 0.0972 | 0.1107 | 0.0972 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/e10601d88a922afa/block.json) | 0.1190 | 0.1234 | 0.1088 | 0.1203 | 0.1123 | 0.1150 | 0.1123 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a65c7766a96ae3ce/block.json) | 0.0211 | 0.0208 | 0.0198 | 0.0206 | 0.0198 | 0.0151 | 0.0146 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a65c7766a96ae3ce/block.json) | 0.0248 | 0.0248 | 0.0191 | 0.0248 | 0.0191 | 0.0176 | 0.0220 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9fd6235a5af5dc8e/block.json) | 0.0172 | 0.0176 | 0.0144 | 0.0144 | 0.0144 | 0.0190 | 0.0201 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9fd6235a5af5dc8e/block.json) | 0.0225 | 0.0224 | 0.0227 | 0.0225 | 0.0227 | 0.0348 | 0.0222 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/46eef68e2571a61d/block.json) | 0.0299 | 0.0284 | 0.0255 | 0.0288 | 0.0255 | 0.0288 | 0.0171 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46eef68e2571a61d/block.json) | 0.0219 | 0.0205 | 0.0199 | 0.0202 | 0.0199 | 0.0269 | 0.0262 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8da98599066c3d2e/block.json) | 0.0780 | 0.0544 | 0.0451 | 0.0574 | 0.0484 | 0.0484 | 0.0553 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8da98599066c3d2e/block.json) | 0.0755 | 0.0519 | 0.0525 | 0.0532 | 0.0504 | 0.0504 | 0.0491 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ae918a5cf54bf7db/block.json) | 0.0157 | 0.0157 | 0.0195 | 0.0157 | 0.0195 | 0.0160 | 0.0151 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/ae918a5cf54bf7db/block.json) | 0.0202 | 0.0203 | 0.0190 | 0.0203 | 0.0190 | 0.0202 | 0.0138 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/f42d0b945705d993/block.json) | 0.0558 | 0.0296 | 0.0277 | 0.0298 | 0.0280 | 0.0373 | 0.0426 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/f42d0b945705d993/block.json) | 0.0789 | 0.0355 | 0.0343 | 0.0355 | 0.0343 | 0.0318 | 0.0326 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/58ed07fd4787f14e/block.json) | 0.0188 | 0.0199 | 0.0191 | 0.0195 | 0.0195 | 0.0126 | 0.0126 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/58ed07fd4787f14e/block.json) | 0.0200 | 0.0172 | 0.0193 | 0.0172 | 0.0172 | 0.0161 | 0.0161 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d73cf4697e9efc21/block.json) | 0.0710 | 0.0311 | 0.0286 | 0.0311 | 0.0283 | 0.0310 | 0.0283 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d73cf4697e9efc21/block.json) | 0.0798 | 0.0259 | 0.0258 | 0.0259 | 0.0259 | 0.0247 | 0.0259 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8f57686882975ad4/block.json) | 0.0136 | 0.0134 | 0.0148 | 0.0135 | 0.0148 | 0.0196 | 0.0148 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8f57686882975ad4/block.json) | 0.0123 | 0.0122 | 0.0172 | 0.0122 | 0.0172 | 0.0145 | 0.0172 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a81369207cbdc936/block.json) | 0.0762 | 0.0301 | 0.0297 | 0.0298 | 0.0297 | 0.0307 | 0.0297 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a81369207cbdc936/block.json) | 0.0275 | 0.0274 | 0.0284 | 0.0275 | 0.0284 | 0.0289 | 0.0284 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/86b7c43585873517/block.json) | 0.0157 | 0.0171 | 0.0103 | 0.0170 | 0.0131 | 0.0094 | 0.0131 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/86b7c43585873517/block.json) | 0.0140 | 0.0150 | 0.0150 | 0.0152 | 0.0150 | 0.0131 | 0.0150 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8024bcbd7ae56ba9/block.json) | 0.0397 | 0.0400 | 0.0322 | 0.0400 | 0.0322 | 0.0338 | 0.0281 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8024bcbd7ae56ba9/block.json) | 0.0454 | 0.0293 | 0.0281 | 0.0293 | 0.0281 | 0.0254 | 0.0301 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/31ef5707a9dc05c2/block.json) | 0.0094 | 0.0094 | 0.0919 | 0.0098 | 0.0919 | 0.0285 | 0.0213 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/31ef5707a9dc05c2/block.json) | 0.0119 | 0.0137 | 0.0100 | 0.0090 | 0.0100 | 0.0164 | 0.0136 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0c5ae6cf0fd81100/block.json) | 0.0231 | 0.0232 | 0.0253 | 0.0230 | 0.0253 | 0.0278 | 0.0252 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0c5ae6cf0fd81100/block.json) | 0.0202 | 0.0201 | 0.0196 | 0.0199 | 0.0196 | 0.0240 | 0.0236 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0ad6918bf5dd8ebf/block.json) | 0.0103 | 0.0109 | 0.0103 | 0.0110 | 0.0103 | 0.0103 | 0.0103 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0ad6918bf5dd8ebf/block.json) | 0.0106 | 0.0097 | 0.0114 | 0.0093 | 0.0116 | 0.0116 | 0.0116 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/b1cae24e1479ea49/block.json) | 0.0403 | 0.0411 | 0.0430 | 0.0444 | 0.0446 | 0.0446 | 0.0446 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/b1cae24e1479ea49/block.json) | 0.0436 | 0.0463 | 0.0433 | 0.0437 | 0.0401 | 0.0401 | 0.0401 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7530bd23a581136e/block.json) | 0.0102 | 0.0102 | 0.0095 | 0.0102 | 0.0095 | 0.0213 | 0.0213 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7530bd23a581136e/block.json) | 0.0185 | 0.0347 | 0.0377 | 0.0366 | 0.0377 | 0.0266 | 0.0266 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8c5f527eefbbd0a8/block.json) | 0.0251 | 0.0247 | 0.0177 | 0.0246 | 0.0177 | 0.0149 | 0.0177 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8c5f527eefbbd0a8/block.json) | 0.0194 | 0.0188 | 0.0222 | 0.0201 | 0.0222 | 0.0255 | 0.0222 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ab89a2270b6aa19a/block.json) | 0.0234 | 0.0280 | 0.0228 | 0.0348 | 0.0228 | 0.0326 | 0.0377 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/ab89a2270b6aa19a/block.json) | 0.0291 | 0.0307 | 0.0281 | 0.0305 | 0.0281 | 0.0190 | 0.0246 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/37c1a40906326c87/block.json) | 0.0884 | 0.0904 | 0.0859 | 0.0909 | 0.0859 | 0.0795 | 0.0835 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/37c1a40906326c87/block.json) | 0.0853 | 0.0900 | 0.0861 | 0.0905 | 0.0861 | 0.0829 | 0.0861 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f768f1c6341c67c/block.json) | 0.0141 | 0.0139 | 0.0139 | 0.0139 | 0.0139 | 0.0187 | 0.0132 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f768f1c6341c67c/block.json) | 0.0298 | 0.0297 | 0.0295 | 0.0298 | 0.0298 | 0.0298 | 0.0298 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9cd83cc0cd87d868/block.json) | 0.1903 | 0.2362 | 0.1910 | 0.2164 | 0.1910 | 0.1581 | 0.1910 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9cd83cc0cd87d868/block.json) | 0.1666 | 0.1926 | 0.1452 | 0.1452 | 0.1452 | 0.1713 | 0.1713 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4fa121d53d170c6f/block.json) | 0.0186 | 0.0188 | 0.6066 ∗ | 0.6066 ∗ | 0.6066 ∗ | 0.5918 ∗ | 0.1926 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/4fa121d53d170c6f/block.json) | 0.0109 | 0.0115 | 0.0134 | 0.0112 | 0.0134 | 0.0122 | 0.0134 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/522aa01b2464d4d4/block.json) | 0.0673 | 0.0663 | 0.0680 | 0.0669 | 0.0679 | 0.0783 | 0.0804 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/522aa01b2464d4d4/block.json) | 0.0724 | 0.0760 | 0.0724 | 0.0769 | 0.0732 | 0.0787 | 0.0732 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9bace1b0a775a01c/block.json) | 0.0095 | 0.0095 | 0.0153 | 0.0095 | 0.0153 | 0.0120 | 0.0120 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9bace1b0a775a01c/block.json) | 0.0212 | 0.0226 | 0.0143 | 0.0280 | 0.0143 | 0.0178 | 0.0143 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/96b225a7b2c27def/block.json) | 0.0268 | 0.0269 | 0.0267 | 0.0268 | 0.0267 | 0.0291 | 0.0267 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/96b225a7b2c27def/block.json) | 0.0283 | 0.0283 | 0.0310 | 0.0283 | 0.0310 | 0.0347 | 0.0310 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4b91f9be393bc0b8/block.json) | 0.0094 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 | 0.0066 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/4b91f9be393bc0b8/block.json) | 0.0100 | 0.0104 | 0.0138 | 0.0109 | 0.0138 | 0.0175 | 0.0138 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6094289558be93c7/block.json) | 0.0616 | 0.0839 | 0.1628 | 0.0917 | 0.1540 | 0.1724 | 0.1650 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6094289558be93c7/block.json) | 0.0523 | 0.0367 | 0.0378 | 0.0386 | 0.0504 | 0.0424 | 0.0349 |
| [smooth 32/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/b27486a23d09b9fa/block.json) | 0.0066 | 0.0066 | 0.0056 | 0.0066 | 0.0056 | 0.0056 | 0.0056 |
| [smooth 32/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/b27486a23d09b9fa/block.json) | 0.0085 | 0.0085 | 0.0095 | 0.0083 | 0.0095 | 0.0095 | 0.0095 |
| [concave_star 33/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7ffbe21e4e0534d8/block.json) | 0.1891 | 0.0972 | 0.1022 | 0.1015 | 0.1015 | 0.1024 | 0.1024 |
| [concave_star 33/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7ffbe21e4e0534d8/block.json) | 0.1267 | 0.0966 | 0.1371 | 0.0965 | 0.1371 | 0.1201 | 0.1201 |
| [narrow_notch 34/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/522cbe7ab0f2e6e3/block.json) | 0.0305 | 0.0315 | 0.0400 | 0.0311 | 0.0410 | 0.0222 | 0.0410 |
| [narrow_notch 34/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/522cbe7ab0f2e6e3/block.json) | 0.0215 | 0.0215 | 0.0269 | 0.0214 | 0.0269 | 0.0326 | 0.0269 |
| [fine_lobes 35/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6131b956a0d73b86/block.json) | 0.0808 | 0.0812 | 0.0828 | 0.0811 | 0.0828 | 0.0819 | 0.0819 |
| [fine_lobes 35/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6131b956a0d73b86/block.json) | 0.0834 | 0.0830 | 0.0832 | 0.0832 | 0.0832 | 0.0807 | 0.0822 |
| [smooth 36/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d1ba0ff9e381834a/block.json) | 0.0140 | 0.0141 | 0.0152 | 0.0165 | 0.0171 | 0.0171 | 0.0171 |
| [smooth 36/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d1ba0ff9e381834a/block.json) | 0.0101 | 0.0099 | 0.0183 | 0.0113 | 0.0171 | 0.0107 | 0.0107 |
| [concave_star 37/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/84319cbaa7f6d7ca/block.json) | 0.2548 ∗ | 0.1596 | 0.1724 | 0.1410 | 0.1724 | 0.1266 | 0.1266 |
| [concave_star 37/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/84319cbaa7f6d7ca/block.json) | 0.2610 ∗ | 0.1585 | 0.1590 | 0.1627 | 0.1590 | 0.1365 | 0.1525 |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1f61c7003be0dbf5/block.json) | 0.0132 | 0.0142 | 0.9376 ∗ | 0.9328 ∗ | 0.9376 ∗ | 0.9430 ∗ | 0.9358 ∗ |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1f61c7003be0dbf5/block.json) | 0.0091 | 0.0092 | 0.8927 ∗ | 0.8927 ∗ | 0.8927 ∗ | 0.9086 ∗ | 0.8927 ∗ |
| [fine_lobes 39/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/98acc3e594528deb/block.json) | 0.0889 | 0.0889 | 0.0878 | 0.0888 | 0.0878 | 0.0890 | 0.0878 |
| [fine_lobes 39/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/98acc3e594528deb/block.json) | 0.0894 | 0.0889 | 0.0853 | 0.0906 | 0.0859 | 0.0870 | 0.0859 |
| [smooth 40/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7e0eb140fb61603c/block.json) | 0.0067 | 0.0066 | 0.0053 | 0.0063 | 0.0053 | 0.0135 | 0.0053 |
| [smooth 40/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7e0eb140fb61603c/block.json) | 0.0125 | 0.0125 | 0.0118 | 0.0126 | 0.0119 | 0.0117 | 0.0119 |
| [concave_star 41/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/de6632aa2c169ffe/block.json) | 0.1648 | 0.0245 | 0.0435 | 0.0242 | 0.0435 | 0.0252 | 0.0368 |
| [concave_star 41/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/de6632aa2c169ffe/block.json) | 0.0313 | 0.0459 | 0.0513 | 0.0457 | 0.0513 | 0.0749 | 0.0518 |
| [narrow_notch 42/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/07b4047872922560/block.json) | 0.0213 | 0.0209 | 0.0153 | 0.0227 | 0.0153 | 0.0190 | 0.0153 |
| [narrow_notch 42/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/07b4047872922560/block.json) | 0.0219 | 0.0222 | 0.0225 | 0.0222 | 0.0217 | 0.0267 | 0.0217 |
| [fine_lobes 43/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4bba7e99c934bbc2/block.json) | 0.0905 | 0.0905 | 0.0879 | 0.0905 | 0.0879 | 0.0874 | 0.0874 |
| [fine_lobes 43/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/4bba7e99c934bbc2/block.json) | 0.0884 | 0.0883 | 0.0896 | 0.0882 | 0.0896 | 0.0880 | 0.0894 |
| [smooth 44/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/fd6c50998b094a38/block.json) | 0.0213 | 0.0206 | 0.0200 | 0.0209 | 0.0200 | 0.0164 | 0.0190 |
| [smooth 44/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/fd6c50998b094a38/block.json) | 0.0135 | 0.0133 | 0.0174 | 0.0133 | 0.0174 | 0.0097 | 0.0153 |
| [concave_star 45/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/27ce85e8338e0568/block.json) | 0.1056 | 0.0435 | 0.0353 | 0.0436 | 0.0353 | 0.0328 | 0.0365 |
| [concave_star 45/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/27ce85e8338e0568/block.json) | 0.1072 | 0.0289 | 0.0265 | 0.0290 | 0.0265 | 0.0350 | 0.0366 |
| [narrow_notch 46/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8848cb03920f55e4/block.json) | 0.0177 | 0.0180 | 0.0128 | 0.0185 | 0.0128 | 0.0148 | 0.0128 |
| [narrow_notch 46/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8848cb03920f55e4/block.json) | 0.0098 | 0.0096 | 0.0125 | 0.0092 | 0.0125 | 0.0111 | 0.0125 |
| [fine_lobes 47/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/de9216c3d9afb88d/block.json) | 0.0307 | 0.0323 | 0.0503 | 0.0402 | 0.0503 | 0.0402 | 0.0503 |
| [fine_lobes 47/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/de9216c3d9afb88d/block.json) | 0.0503 | 0.0580 | 0.0569 | 0.0495 | 0.0495 | 0.0495 | 0.0495 |
| [smooth 48/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8e15968a6ecfe785/block.json) | 0.0088 | 0.0088 | 0.0062 | 0.0088 | 0.0062 | 0.0085 | 0.0062 |
| [smooth 48/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8e15968a6ecfe785/block.json) | 0.0094 | 0.0095 | 0.0069 | 0.0097 | 0.0069 | 0.0074 | 0.0069 |
| [concave_star 49/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ca33b531aec50924/block.json) | 0.2619 ∗ | 0.1720 | 0.1719 | 0.1615 | 0.1719 | 0.1805 | 0.1837 |
| [concave_star 49/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/ca33b531aec50924/block.json) | 0.1951 | 0.1585 | 0.1468 | 0.1617 | 0.1468 | 0.1400 | 0.1400 |
| [narrow_notch 50/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/625f819abb770140/block.json) | 0.0183 | 0.0190 | 0.0234 | 0.0191 | 0.0234 | 0.0425 | 0.0234 |
| [narrow_notch 50/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/625f819abb770140/block.json) | 0.0307 | 0.0301 | 0.0236 | 0.0293 | 0.0236 | 0.0217 | 0.0166 |
| [fine_lobes 51/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/61c59a70791af100/block.json) | 0.1085 | 0.1108 | 0.1159 | 0.1107 | 0.1162 | 0.1162 | 0.1162 |
| [fine_lobes 51/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/61c59a70791af100/block.json) | 0.1085 | 0.1086 | 0.1076 | 0.1068 | 0.1068 | 0.1076 | 0.1068 |
| [smooth 52/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/73af621cc0effc50/block.json) | 0.0094 | 0.0092 | 0.0069 | 0.0092 | 0.0069 | 0.0086 | 0.0069 |
| [smooth 52/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/73af621cc0effc50/block.json) | 0.0057 | 0.0059 | 0.0078 | 0.0061 | 0.0076 | 0.0076 | 0.0076 |
| [concave_star 53/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/5cd89c1dcf55fa5b/block.json) | 0.1800 | 0.0904 | 0.0943 | 0.1079 | 0.1071 | 0.1071 | 0.1071 |
| [concave_star 53/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/5cd89c1dcf55fa5b/block.json) | 0.2055 | 0.1107 | 0.1121 | 0.1140 | 0.1059 | 0.1237 | 0.1059 |
| [narrow_notch 54/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/988c71452b798254/block.json) | 0.0166 | 0.0158 | 0.0154 | 0.0161 | 0.0154 | 0.0181 | 0.0194 |
| [narrow_notch 54/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/988c71452b798254/block.json) | 0.0235 | 0.0246 | 0.0283 | 0.0252 | 0.0283 | 0.0148 | 0.0237 |
| [fine_lobes 55/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/607502526ced4b2a/block.json) | 0.0752 | 0.0663 | 0.0700 | 0.0671 | 0.0630 | 0.0748 | 0.0704 |
| [fine_lobes 55/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/607502526ced4b2a/block.json) | 0.0751 | 0.0718 | 0.0687 | 0.0724 | 0.0671 | 0.0716 | 0.0649 |
| [smooth 56/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a67bf6e315d43ca4/block.json) | 0.0225 | 0.0237 | 0.0313 | 0.0240 | 0.0313 | 0.0183 | 0.0319 |
| [smooth 56/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a67bf6e315d43ca4/block.json) | 0.0251 | 0.0253 | 0.0189 | 0.0248 | 0.0189 | 0.0177 | 0.0221 |
| [concave_star 57/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/fb030599bd1a3f4d/block.json) | 0.0395 | 0.0323 | 0.0345 | 0.0323 | 0.0345 | 0.0288 | 0.0512 |
| [concave_star 57/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/fb030599bd1a3f4d/block.json) | 0.0443 | 0.0416 | 0.0257 | 0.0415 | 0.0257 | 0.0411 | 0.0366 |
| [narrow_notch 58/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/126f993f35ef0220/block.json) | 0.0159 | 0.0151 | 0.0124 | 0.0151 | 0.0124 | 0.0129 | 0.0164 |
| [narrow_notch 58/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/126f993f35ef0220/block.json) | 0.0204 | 0.0209 | 0.0197 | 0.0202 | 0.0202 | 0.0100 | 0.0200 |
| [fine_lobes 59/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/b701adc6b5e21699/block.json) | 0.0927 | 0.0909 | 0.0943 | 0.0908 | 0.0950 | 0.0925 | 0.0950 |
| [fine_lobes 59/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/b701adc6b5e21699/block.json) | 0.1000 | 0.0986 | 0.0991 | 0.1023 | 0.0994 | 0.0994 | 0.0994 |
| [smooth 60/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8582624c2e3ad90a/block.json) | 0.0164 | 0.0163 | 0.0115 | 0.0168 | 0.0115 | 0.0157 | 0.0149 |
| [smooth 60/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8582624c2e3ad90a/block.json) | 0.0244 | 0.0244 | 0.0176 | 0.0245 | 0.0176 | 0.0097 | 0.0133 |
| [concave_star 61/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/63042d4b10747515/block.json) | 0.0288 | 0.0287 | 0.0288 | 0.0288 | 0.0288 | 0.0202 | 0.0288 |
| [concave_star 61/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/63042d4b10747515/block.json) | 0.0267 | 0.0263 | 0.0191 | 0.0267 | 0.0191 | 0.0332 | 0.0191 |
| [narrow_notch 62/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/bf41102e3c237272/block.json) | 0.0217 | 0.0216 | 0.0201 | 0.0217 | 0.0201 | 0.0189 | 0.0206 |
| [narrow_notch 62/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/bf41102e3c237272/block.json) | 0.0064 | 0.0066 | 0.0107 | 0.0066 | 0.0107 | 0.0211 | 0.0117 |
| [fine_lobes 63/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dd2dac96007bc6b7/block.json) | 0.0503 | 0.0469 | 0.0389 | 0.0400 | 0.0403 | 0.0636 | 0.0403 |
| [fine_lobes 63/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/dd2dac96007bc6b7/block.json) | 0.0389 | 0.0390 | 0.0372 | 0.0394 | 0.0511 | 0.0511 | 0.0511 |
| [smooth 64/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/871f1b18182c148c/block.json) | 0.0223 | 0.0223 | 0.0258 | 0.0223 | 0.0257 | 0.0220 | 0.0257 |
| [smooth 64/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/871f1b18182c148c/block.json) | 0.0248 | 0.0248 | 0.0277 | 0.0248 | 0.0278 | 0.0303 | 0.0278 |
| [concave_star 65/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/5aeeb8496e4c2b0e/block.json) | 0.1719 | 0.1416 | 0.1889 | 0.1540 | 0.1889 | 0.1768 | 0.1768 |
| [concave_star 65/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/5aeeb8496e4c2b0e/block.json) | 0.2011 | 0.1704 | 0.1938 | 0.1472 | 0.1938 | 0.1618 | 0.1618 |
| [narrow_notch 66/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9d16c9809fa38814/block.json) | 0.0259 | 0.0261 | 0.0198 | 0.0280 | 0.0198 | 0.0399 | 0.0319 |
| [narrow_notch 66/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9d16c9809fa38814/block.json) | 0.0139 | 0.0143 | 0.0134 | 0.0143 | 0.0134 | 0.0224 | 0.0224 |
| [fine_lobes 67/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7ca72acfce0e853b/block.json) | 0.0334 | 0.0314 | 0.0870 | 0.0713 | 0.0870 | 0.0781 | 0.0870 |
| [fine_lobes 67/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7ca72acfce0e853b/block.json) | 0.0271 | 0.0264 | 0.0270 | 0.0295 | 0.0295 | 0.0242 | 0.0242 |
| [smooth 68/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/744084482441c708/block.json) | 0.0168 | 0.0165 | 0.0141 | 0.0163 | 0.0141 | 0.0086 | 0.0125 |
| [smooth 68/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/744084482441c708/block.json) | 0.0093 | 0.0094 | 0.0191 | 0.0093 | 0.0191 | 0.0101 | 0.0094 |
| [concave_star 69/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ecc09316cf7445b8/block.json) | 0.1039 | 0.0229 | 0.0185 | 0.0228 | 0.0185 | 0.0428 | 0.0362 |
| [concave_star 69/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/ecc09316cf7445b8/block.json) | 0.0273 | 0.0272 | 0.0283 | 0.0272 | 0.0283 | 0.0240 | 0.0304 |
| [narrow_notch 70/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/f61a37e470acaf4e/block.json) | 0.0093 | 0.0092 | 0.0094 | 0.0079 | 0.0094 | 0.0241 | 0.0094 |
| [narrow_notch 70/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/f61a37e470acaf4e/block.json) | 0.0110 | 0.0111 | 0.0122 | 0.0111 | 0.0122 | 0.0154 | 0.0174 |
| [fine_lobes 71/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9bbf037a942b3a38/block.json) | 0.0927 | 0.1016 | 0.0963 | 0.1014 | 0.1039 | 0.1039 | 0.1039 |
| [fine_lobes 71/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9bbf037a942b3a38/block.json) | 0.0913 | 0.0910 | 0.0912 | 0.0911 | 0.0911 | 0.0974 | 0.0911 |
| [smooth 72/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/5eb87d0bc587ed4e/block.json) | 0.0168 | 0.0168 | 0.0133 | 0.0176 | 0.0133 | 0.0208 | 0.0207 |
| [smooth 72/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/5eb87d0bc587ed4e/block.json) | 0.0113 | 0.0113 | 0.0100 | 0.0117 | 0.0106 | 0.0122 | 0.0139 |
| [concave_star 73/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c37e5e093bcba33e/block.json) | 0.1400 | 0.1854 | 0.1517 | 0.1383 | 0.1517 | 0.2768 ∗ | 0.1255 |
| [concave_star 73/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c37e5e093bcba33e/block.json) | 0.3253 ∗ | 0.1801 | 0.1544 | 0.1536 | 0.1544 | 0.1470 | 0.1470 |
| [narrow_notch 74/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0f9ac7d1ec4757fa/block.json) | 0.0154 | 0.0194 | 0.0207 | 0.0204 | 0.0207 | 0.0233 | 0.0275 |
| [narrow_notch 74/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0f9ac7d1ec4757fa/block.json) | 0.0199 | 0.0206 | 0.0167 | 0.0197 | 0.0167 | 0.0197 | 0.0230 |
| [fine_lobes 75/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f25fb787b3650c/block.json) | 0.0680 | 0.0222 | 0.0239 | 0.0222 | 0.0234 | 0.0271 | 0.0234 |
| [fine_lobes 75/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/13f25fb787b3650c/block.json) | 0.0861 | 0.0278 | 0.0230 | 0.0279 | 0.0231 | 0.0225 | 0.0231 |
| [smooth 76/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/acc1b4963d681323/block.json) | 0.0279 | 0.0278 | 0.0208 | 0.0278 | 0.0208 | 0.0116 | 0.0150 |
| [smooth 76/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/acc1b4963d681323/block.json) | 0.0166 | 0.0170 | 0.0169 | 0.0172 | 0.0169 | 0.0124 | 0.0181 |
| [concave_star 77/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/96f7d167baf39fe3/block.json) | 0.1020 | 0.0283 | 0.0300 | 0.0287 | 0.0300 | 0.0459 | 0.0300 |
| [concave_star 77/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/96f7d167baf39fe3/block.json) | 0.0900 | 0.0389 | 0.0388 | 0.0388 | 0.0388 | 0.0481 | 0.0388 |
| [narrow_notch 78/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/3e00962f55c55af7/block.json) | 0.0213 | 0.0217 | 0.0261 | 0.0217 | 0.0261 | 0.0281 | 0.0199 |
| [narrow_notch 78/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/3e00962f55c55af7/block.json) | 0.0274 | 0.0249 | 0.0307 | 0.0250 | 0.0307 | 0.0259 | 0.0305 |
| [fine_lobes 79/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/cb511b264c178ddb/block.json) | 0.1058 | 0.1157 | 0.1083 | 0.1169 | 0.1082 | 0.1081 | 0.1082 |
| [fine_lobes 79/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/cb511b264c178ddb/block.json) | 0.1080 | 0.1084 | 0.1080 | 0.1073 | 0.1073 | 0.1094 | 0.1073 |
| [smooth 80/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/46ef196773e4d762/block.json) | 0.0068 | 0.0122 | 0.2335 | 0.0397 | 0.2335 | 0.0695 | 0.2335 |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/46ef196773e4d762/block.json) | 1.0000 ∗ | 0.0148 | 0.3782 ∗ | 0.2476 ∗ | 0.3782 ∗ | 0.4822 ∗ | 0.4056 ∗ |
| [concave_star 81/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/b6f59ce1fbc47eba/block.json) | 0.2387 | 0.0154 | 0.0950 | 0.0887 | 0.0950 | 0.0902 | 0.0950 |
| [concave_star 81/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/b6f59ce1fbc47eba/block.json) | 0.1920 | 0.0215 | 0.1124 | 0.1047 | 0.1124 | 0.1193 | 0.1124 |
| [narrow_notch 82/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9ae0c8860250fb45/block.json) | 0.0141 | 0.0134 | 0.0165 | 0.0126 | 0.0165 | 0.0122 | 0.0123 |
| [narrow_notch 82/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9ae0c8860250fb45/block.json) | 0.0111 | 0.0078 | 0.0116 | 0.0080 | 0.0116 | 0.0123 | 0.0116 |
| [fine_lobes 83/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9c18232dba1d3ebb/block.json) | 0.0323 | 0.0323 | 0.0381 | 0.0333 | 0.0381 | 0.0329 | 0.0294 |
| [fine_lobes 83/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9c18232dba1d3ebb/block.json) | 0.0461 | 0.0307 | 0.0315 | 0.0310 | 0.0315 | 0.0270 | 0.0287 |
| [smooth 84/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/2976ec55d195d4a8/block.json) | 0.0188 | 0.0187 | 0.0164 | 0.0187 | 0.0164 | 0.0144 | 0.0209 |
| [smooth 84/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/2976ec55d195d4a8/block.json) | 0.0121 | 0.0122 | 0.0091 | 0.0125 | 0.0091 | 0.0184 | 0.0208 |
| [concave_star 85/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/be453e4df61cefc8/block.json) | 0.2339 | 0.1551 | 0.1719 | 0.1456 | 0.1258 | 0.1414 | 0.1414 |
| [concave_star 85/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/be453e4df61cefc8/block.json) | 0.1990 | 0.1929 | 0.1696 | 0.1704 | 0.1449 | 0.1430 | 0.1580 |
| [narrow_notch 86/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c33f2ad3ee538f16/block.json) | 0.0197 | 0.0196 | 0.0101 | 0.0195 | 0.0101 | 0.0151 | 0.0151 |
| [narrow_notch 86/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c33f2ad3ee538f16/block.json) | 0.0186 | 0.0194 | 0.0275 | 0.0193 | 0.0275 | 0.0231 | 0.0231 |
| [fine_lobes 87/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c82aeae2d0776c12/block.json) | 0.0810 | 0.0301 | 0.0295 | 0.0301 | 0.0298 | 0.0306 | 0.0298 |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c82aeae2d0776c12/block.json) | 0.0734 | 0.0304 | 0.0297 | 0.0302 | 0.0297 | 0.0349 | 0.0297 |
| [smooth 88/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/bee4a1627f66e6e0/block.json) | 0.0165 | 0.0167 | 0.0126 | 0.0167 | 0.0126 | 0.0211 | 0.0126 |
| [smooth 88/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/bee4a1627f66e6e0/block.json) | 0.0276 | 0.0273 | 0.0179 | 0.0276 | 0.0179 | 0.0183 | 0.0179 |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/457844e8c879083e/block.json) | 0.2764 ∗ | 0.2417 | 0.2065 | 0.2679 ∗ | 0.2065 | 0.4281 ∗ | 0.4586 ∗ |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/457844e8c879083e/block.json) | 0.3133 ∗ | 0.2026 | 0.4630 ∗ | 0.2891 ∗ | 0.4630 ∗ | 0.4644 ∗ | 0.4571 ∗ |
| [narrow_notch 90/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/fce980bb934bccca/block.json) | 0.0190 | 0.0166 | 0.0190 | 0.0198 | 0.0190 | 0.0192 | 0.0190 |
| [narrow_notch 90/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/fce980bb934bccca/block.json) | 0.0186 | 0.0175 | 0.0152 | 0.0167 | 0.0140 | 0.0149 | 0.0140 |
| [fine_lobes 91/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/39df7fd05f65ed91/block.json) | 0.0458 | 0.0783 | 0.0361 | 0.0486 | 0.0361 | 0.0338 | 0.0338 |
| [fine_lobes 91/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/39df7fd05f65ed91/block.json) | 0.1109 | 0.1196 | 0.0368 | 0.0930 | 0.0368 | 0.1258 | 0.0585 |
| [smooth 92/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/f5609c8505d7c30a/block.json) | 0.0298 | 0.0291 | 0.0267 | 0.0297 | 0.0269 | 0.0179 | 0.0179 |
| [smooth 92/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/f5609c8505d7c30a/block.json) | 0.0090 | 0.0093 | 0.0145 | 0.0095 | 0.0145 | 0.0165 | 0.0165 |
| [concave_star 93/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c95c0cc829b43a7a/block.json) | 0.1175 | 0.1427 | 0.1478 | 0.2171 | 0.2606 ∗ | 0.1087 | 0.2606 ∗ |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c95c0cc829b43a7a/block.json) | 0.2009 | 0.1422 | 0.3231 ∗ | 0.5338 ∗ | 0.3231 ∗ | 0.4649 ∗ | 0.4990 ∗ |
| [narrow_notch 94/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/50e1c28f27bbef6f/block.json) | 0.0283 | 0.0319 | 0.0344 | 0.0322 | 0.0296 | 0.0248 | 0.0270 |
| [narrow_notch 94/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/50e1c28f27bbef6f/block.json) | 0.0110 | 0.0117 | 0.0106 | 0.0104 | 0.0109 | 0.0318 | 0.0249 |
| [fine_lobes 95/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/01cb38e429b18576/block.json) | 0.1092 | 0.1092 | 0.1121 | 0.1090 | 0.1121 | 0.1114 | 0.1133 |
| [fine_lobes 95/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/01cb38e429b18576/block.json) | 0.1105 | 0.1101 | 0.1079 | 0.1102 | 0.1079 | 0.1086 | 0.1078 |
| [smooth 96/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0c182bfcf9c77904/block.json) | 0.0159 | 0.0161 | 0.0121 | 0.0157 | 0.0121 | 0.0101 | 0.0121 |
| [smooth 96/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0c182bfcf9c77904/block.json) | 0.0220 | 0.0222 | 0.0197 | 0.0215 | 0.0197 | 0.0144 | 0.0197 |
| [concave_star 97/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/b14f2277a7085ae3/block.json) | 0.1832 | 0.1774 | 0.1862 | 0.1919 | 0.1862 | 0.1853 | 0.1308 |
| [concave_star 97/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/b14f2277a7085ae3/block.json) | 0.2504 ∗ | 0.1579 | 0.1734 | 0.1930 | 0.1734 | 0.1526 | 0.1828 |
| [narrow_notch 98/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/164e3077b0a79e4b/block.json) | 0.0153 | 0.0170 | 0.0143 | 0.0196 | 0.0143 | 0.0096 | 0.0096 |
| [narrow_notch 98/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/164e3077b0a79e4b/block.json) | 0.0183 | 0.0170 | 0.0197 | 0.0174 | 0.0197 | 0.0218 | 0.0209 |
| [fine_lobes 99/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/2c7d22fe56bd1778/block.json) | 0.0780 | 0.0763 | 0.0783 | 0.0763 | 0.0764 | 0.0764 | 0.0764 |
| [fine_lobes 99/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/2c7d22fe56bd1778/block.json) | 0.0792 | 0.0789 | 0.0778 | 0.0787 | 0.0780 | 0.0783 | 0.0780 |
| [smooth 100/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d319e7445d65ad78/block.json) | 0.0210 | 0.0209 | 0.0174 | 0.0210 | 0.0173 | 0.0153 | 0.0153 |
| [smooth 100/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d319e7445d65ad78/block.json) | 0.0193 | 0.0194 | 0.0192 | 0.0194 | 0.0194 | 0.0175 | 0.0175 |
| [concave_star 101/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/084b853a0fef232c/block.json) | 0.1002 | 0.0967 | 0.0900 | 0.1038 | 0.0972 | 0.0983 | 0.0972 |
| [concave_star 101/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/084b853a0fef232c/block.json) | 0.1260 | 0.1215 | 0.1772 | 0.0951 | 0.1486 | 0.1163 | 0.1486 |
| [narrow_notch 102/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/e69c3b3da501cf54/block.json) | 0.0179 | 0.0192 | 0.0168 | 0.0176 | 0.0168 | 0.0177 | 0.0218 |
| [narrow_notch 102/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/e69c3b3da501cf54/block.json) | 0.0092 | 0.0107 | 0.0193 | 0.0100 | 0.0193 | 0.0192 | 0.0187 |
| [fine_lobes 103/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/71b052a75e679c78/block.json) | 0.0753 | 0.0762 | 0.0752 | 0.0753 | 0.0753 | 0.0753 | 0.0753 |
| [fine_lobes 103/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/71b052a75e679c78/block.json) | 0.0744 | 0.0742 | 0.0715 | 0.0748 | 0.0714 | 0.0748 | 0.0714 |
| [smooth 104/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0bc26dcd94ba9c5a/block.json) | 0.0096 | 0.0094 | 0.0096 | 0.0094 | 0.0096 | 0.0096 | 0.0096 |
| [smooth 104/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0bc26dcd94ba9c5a/block.json) | 0.0148 | 0.0147 | 0.0196 | 0.0145 | 0.0172 | 0.0172 | 0.0172 |
| [concave_star 105/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6d77459d03026da9/block.json) | 0.0318 | 0.0260 | 0.0350 | 0.0262 | 0.0350 | 0.0224 | 0.0612 |
| [concave_star 105/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6d77459d03026da9/block.json) | 0.0268 | 0.0275 | 0.0232 | 0.0277 | 0.0232 | 0.0276 | 0.0315 |
| [narrow_notch 106/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a9af197c6b8dd5ef/block.json) | 0.0240 | 0.0239 | 0.0298 | 0.0240 | 0.0295 | 0.0266 | 0.0299 |
| [narrow_notch 106/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a9af197c6b8dd5ef/block.json) | 0.0205 | 0.0203 | 0.0159 | 0.0205 | 0.0159 | 0.0161 | 0.0172 |
| [fine_lobes 107/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0a1fb4422badd0c0/block.json) | 0.0938 | 0.0928 | 0.0932 | 0.0925 | 0.0932 | 0.0896 | 0.0921 |
| [fine_lobes 107/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0a1fb4422badd0c0/block.json) | 0.1056 | 0.1067 | 0.1047 | 0.1062 | 0.1047 | 0.1047 | 0.1047 |
| [smooth 108/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/805382e20cfbd94f/block.json) | 0.0057 | 0.0057 | 0.0060 | 0.0057 | 0.0059 | 0.0052 | 0.0059 |
| [smooth 108/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/805382e20cfbd94f/block.json) | 0.0088 | 0.0088 | 0.0067 | 0.0089 | 0.0065 | 0.0048 | 0.0065 |
| [concave_star 109/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c5b5ef0189602316/block.json) | 0.0300 | 0.0300 | 0.0298 | 0.0298 | 0.0298 | 0.0265 | 0.0220 |
| [concave_star 109/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c5b5ef0189602316/block.json) | 0.0279 | 0.0279 | 0.0297 | 0.1204 | 0.0297 | 0.1140 | 0.0303 |
| [narrow_notch 110/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/3d41609bc0012a26/block.json) | 0.0168 | 0.0153 | 0.0121 | 0.0162 | 0.0120 | 0.0154 | 0.0120 |
| [narrow_notch 110/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/3d41609bc0012a26/block.json) | 0.0122 | 0.0120 | 0.0113 | 0.0126 | 0.0113 | 0.0122 | 0.0161 |
| [fine_lobes 111/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/24d9f47cc81f2de8/block.json) | 0.0819 | 0.0784 | 0.0825 | 0.0785 | 0.0815 | 0.0829 | 0.0815 |
| [fine_lobes 111/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/24d9f47cc81f2de8/block.json) | 0.0819 | 0.0996 | 0.0931 | 0.0889 | 0.0914 | 0.0902 | 0.0902 |
| [smooth 112/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/4e6576d63d79a609/block.json) | 0.0154 | 0.0155 | 0.0139 | 0.0155 | 0.0139 | 0.0175 | 0.0175 |
| [smooth 112/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/4e6576d63d79a609/block.json) | 0.0132 | 0.0132 | 0.0133 | 0.0133 | 0.0133 | 0.0128 | 0.0133 |
| [concave_star 113/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc0aaee9692fb8eb/block.json) | 0.1735 | 0.1456 | 0.1463 | 0.1629 | 0.1463 | 0.1482 | 0.1482 |
| [concave_star 113/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/dc0aaee9692fb8eb/block.json) | 0.1637 | 0.1687 | 0.1651 | 0.1651 | 0.1651 | 0.1506 | 0.1619 |
| [narrow_notch 114/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ff5d76968c1b2dda/block.json) | 0.0194 | 0.0203 | 0.0170 | 0.0170 | 0.0170 | 0.0171 | 0.0170 |
| [narrow_notch 114/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/ff5d76968c1b2dda/block.json) | 0.0112 | 0.0112 | 0.0108 | 0.0111 | 0.0110 | 0.0126 | 0.0110 |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f2f2f7a8eb667c6/block.json) | 0.0771 | 0.0772 | 0.6055 ∗ | 0.5373 ∗ | 0.6055 ∗ | 0.6138 ∗ | 0.4219 ∗ |
| [fine_lobes 115/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f2f2f7a8eb667c6/block.json) | 0.0758 | 0.0544 | 0.6186 ∗ | 0.6186 ∗ | 0.6186 ∗ | 0.6382 ∗ | 0.0826 |
| [smooth 116/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/c5712767592a4be5/block.json) | 0.0295 | 0.0319 | 0.0212 | 0.0394 | 0.0212 | 0.0212 | 0.0212 |
| [smooth 116/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/c5712767592a4be5/block.json) | 0.0315 | 0.0316 | 0.0201 | 0.0301 | 0.0197 | 0.0219 | 0.0197 |
| [concave_star 117/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a918f6657762c4cd/block.json) | 0.0656 | 0.0883 | 0.0296 | 0.0722 | 0.0296 | 0.0431 | 0.0589 |
| [concave_star 117/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a918f6657762c4cd/block.json) | 0.1400 | 0.0379 | 0.0375 | 0.0380 | 0.0375 | 0.0425 | 0.0506 |
| [narrow_notch 118/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6db83775ca82ae5f/block.json) | 0.0189 | 0.0193 | 0.0243 | 0.0195 | 0.0239 | 0.0202 | 0.0239 |
| [narrow_notch 118/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6db83775ca82ae5f/block.json) | 0.0135 | 0.0121 | 0.0143 | 0.0131 | 0.0143 | 0.0189 | 0.0143 |
| [fine_lobes 119/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0a15e80b669b7ae1/block.json) | 0.1064 | 0.1103 | 0.1061 | 0.1109 | 0.1067 | 0.1067 | 0.1067 |
| [fine_lobes 119/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0a15e80b669b7ae1/block.json) | 0.1054 | 0.1073 | 0.1059 | 0.0913 | 0.1059 | 0.1149 | 0.1059 |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/dc63280fb3bae150/block.json) | 0.0081 | 0.0083 | 0.4395 ∗ | 0.3541 ∗ | 0.4395 ∗ | 0.4208 ∗ | 0.3865 ∗ |
| [smooth 120/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/dc63280fb3bae150/block.json) | 0.0105 | 0.0105 | 0.2436 | 0.2673 ∗ | 0.2436 | 0.3479 ∗ | 0.3572 ∗ |
| [concave_star 121/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/118d0640995395e1/block.json) | 0.0298 | 0.0269 | 0.0265 | 0.0273 | 0.0269 | 0.0233 | 0.0270 |
| [concave_star 121/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/118d0640995395e1/block.json) | 0.0211 | 0.0210 | 0.0322 | 0.0210 | 0.0318 | 0.0306 | 0.0313 |
| [narrow_notch 122/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/435810b72ddf47d0/block.json) | 0.0131 | 0.0132 | 0.0085 | 0.0119 | 0.0085 | 0.0127 | 0.0085 |
| [narrow_notch 122/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/435810b72ddf47d0/block.json) | 0.0139 | 0.0130 | 0.0125 | 0.0125 | 0.0125 | 0.0188 | 0.0125 |
| [fine_lobes 123/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/b75c99a3c950e02b/block.json) | 0.0611 | 0.0628 | 0.0647 | 0.0629 | 0.0647 | 0.0647 | 0.0647 |
| [fine_lobes 123/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/b75c99a3c950e02b/block.json) | 0.0657 | 0.0627 | 0.0614 | 0.0604 | 0.0542 | 0.0542 | 0.0542 |
| [smooth 124/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/5e75f4554bc4080a/block.json) | 0.0129 | 0.0129 | 0.0167 | 0.0129 | 0.0167 | 0.0259 | 0.0237 |
| [smooth 124/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/5e75f4554bc4080a/block.json) | 0.0219 | 0.0217 | 0.0292 | 0.0217 | 0.0292 | 0.0226 | 0.0207 |
| [concave_star 125/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/822af92a2e6058d1/block.json) | 0.0209 | 0.0215 | 0.0225 | 0.0212 | 0.0225 | 0.0186 | 0.0225 |
| [concave_star 125/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/822af92a2e6058d1/block.json) | 0.0150 | 0.0150 | 0.0284 | 0.0150 | 0.0284 | 0.0244 | 0.0284 |
| [narrow_notch 126/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0f0b1a86582d8148/block.json) | 0.0125 | 0.0129 | 0.0129 | 0.0129 | 0.0129 | 0.0111 | 0.0163 |
| [narrow_notch 126/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0f0b1a86582d8148/block.json) | 0.0201 | 0.0212 | 0.0198 | 0.0209 | 0.0198 | 0.0200 | 0.0198 |
| [fine_lobes 127/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/2ecd9a57179a7685/block.json) | 0.0820 | 0.0831 | 0.0835 | 0.0830 | 0.0835 | 0.0772 | 0.0642 |
| [fine_lobes 127/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/2ecd9a57179a7685/block.json) | 0.0929 | 0.0889 | 0.0869 | 0.0886 | 0.0869 | 0.0690 | 0.0681 |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/13f3d8e63a7b555e/block.json) | 0.0164 | 0.0163 | 0.7149 ∗ | 0.7133 ∗ | 0.6920 ∗ | 0.7093 ∗ | 0.7212 ∗ |
| [smooth 128/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/13f3d8e63a7b555e/block.json) | 0.0180 | 0.0169 | 0.0087 | 0.0163 | 0.0087 | 0.0127 | 0.0140 |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a26c45365b6144be/block.json) | 0.1854 | 0.0697 | 0.5304 ∗ | 0.6613 ∗ | 0.5405 ∗ | 0.4390 ∗ | 0.6102 ∗ |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a26c45365b6144be/block.json) | 0.0168 | 0.0172 | 0.4502 ∗ | 0.6204 ∗ | 0.5257 ∗ | 0.5506 ∗ | 0.6142 ∗ |
| [narrow_notch 130/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9f1d996b21cc3a71/block.json) | 0.0097 | 0.0094 | 0.0104 | 0.0114 | 0.0104 | 0.0096 | 0.0104 |
| [narrow_notch 130/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9f1d996b21cc3a71/block.json) | 0.0106 | 0.0098 | 0.0108 | 0.0101 | 0.0108 | 0.0084 | 0.0108 |
| [fine_lobes 131/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/11192a81036ab5ec/block.json) | 0.1083 | 0.1067 | 0.1083 | 0.1081 | 0.1083 | 0.1086 | 0.1086 |
| [fine_lobes 131/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/11192a81036ab5ec/block.json) | 0.1089 | 0.1075 | 0.1202 | 0.1085 | 0.1202 | 0.1078 | 0.1077 |
| [smooth 132/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/477c6d2faa592c85/block.json) | 0.0128 | 0.0127 | 0.0160 | 0.0134 | 0.0156 | 0.0168 | 0.0125 |
| [smooth 132/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/477c6d2faa592c85/block.json) | 0.0159 | 0.0157 | 0.0152 | 0.0154 | 0.0154 | 0.0190 | 0.0130 |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91ef9f324cc0e98/block.json) | 0.0686 | 0.2697 ∗ | 0.5797 ∗ | 0.5969 ∗ | 0.5797 ∗ | 0.5658 ∗ | 0.5578 ∗ |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91ef9f324cc0e98/block.json) | 0.0179 | 0.0137 | 0.5752 ∗ | 0.6366 ∗ | 0.5752 ∗ | 0.5775 ∗ | 0.4789 ∗ |
| [narrow_notch 134/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/5e1ca843502dc258/block.json) | 0.0233 | 0.0258 | 0.0208 | 0.0283 | 0.0204 | 0.0273 | 0.0204 |
| [narrow_notch 134/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/5e1ca843502dc258/block.json) | 0.0243 | 0.0226 | 0.0236 | 0.0226 | 0.0218 | 0.0223 | 0.0218 |
| [fine_lobes 135/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/2e63b52b5edbd866/block.json) | 0.1101 | 0.0949 | 0.1049 | 0.1036 | 0.1007 | 0.1007 | 0.1007 |
| [fine_lobes 135/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/2e63b52b5edbd866/block.json) | 0.1067 | 0.1012 | 0.0906 | 0.0923 | 0.0906 | 0.0906 | 0.0906 |
| [smooth 136/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/9cac49e060cf9b39/block.json) | 0.0077 | 0.0077 | 0.0078 | 0.0076 | 0.0078 | 0.0078 | 0.0078 |
| [smooth 136/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/9cac49e060cf9b39/block.json) | 0.0098 | 0.0096 | 0.0091 | 0.0096 | 0.0086 | 0.0086 | 0.0086 |
| [concave_star 137/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/1029cef56a40c022/block.json) | 0.0329 | 0.0329 | 0.0301 | 0.0330 | 0.0301 | 0.0178 | 0.0301 |
| [concave_star 137/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/1029cef56a40c022/block.json) | 0.0212 | 0.0212 | 0.0237 | 0.0212 | 0.0237 | 0.0212 | 0.0200 |
| [narrow_notch 138/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7134d8014ee416fa/block.json) | 0.0111 | 0.0116 | 0.0165 | 0.0104 | 0.0165 | 0.0277 | 0.0130 |
| [narrow_notch 138/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7134d8014ee416fa/block.json) | 0.0131 | 0.0130 | 0.0260 | 0.0503 | 0.0260 | 0.0199 | 0.0260 |
| [fine_lobes 139/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/fe1ab16a1a9471d0/block.json) | 0.0572 | 0.0474 | 0.0404 | 0.0476 | 0.0404 | 0.0386 | 0.0415 |
| [fine_lobes 139/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/fe1ab16a1a9471d0/block.json) | 0.0573 | 0.0559 | 0.0453 | 0.0555 | 0.0453 | 0.0403 | 0.0422 |
| [smooth 140/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/80e7b72952ddec2e/block.json) | 0.0110 | 0.0109 | 0.0106 | 0.0108 | 0.0105 | 0.0135 | 0.0153 |
| [smooth 140/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/80e7b72952ddec2e/block.json) | 0.0145 | 0.0144 | 0.0140 | 0.0144 | 0.0138 | 0.0170 | 0.0250 |
| [concave_star 141/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/df867bde4d341653/block.json) | 0.1626 | 0.1887 | 0.3160 ∗ | 0.2610 ∗ | 0.3160 ∗ | 0.1263 | 0.3160 ∗ |
| [concave_star 141/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/df867bde4d341653/block.json) | 0.3386 ∗ | 0.4239 ∗ | 0.1399 | 0.3323 ∗ | 0.1320 | 0.1320 | 0.1320 |
| [narrow_notch 142/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/a686b266365365c9/block.json) | 0.0126 | 0.0157 | 0.0110 | 0.0110 | 0.0110 | 0.0098 | 0.0110 |
| [narrow_notch 142/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/a686b266365365c9/block.json) | 0.0124 | 0.0125 | 0.0103 | 0.0103 | 0.0103 | 0.0162 | 0.0103 |
| [fine_lobes 143/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/80de50a757b9e8ef/block.json) | 0.1052 | 0.1042 | 0.1049 | 0.1039 | 0.1049 | 0.1022 | 0.0992 |
| [fine_lobes 143/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/80de50a757b9e8ef/block.json) | 0.1010 | 0.1003 | 0.1024 | 0.1003 | 0.1024 | 0.1077 | 0.1077 |
| [smooth 144/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/d91a12004b636f55/block.json) | 0.0261 | 0.0260 | 0.0168 | 0.0258 | 0.0168 | 0.0097 | 0.0133 |
| [smooth 144/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/d91a12004b636f55/block.json) | 0.0244 | 0.0243 | 0.0128 | 0.0232 | 0.0128 | 0.0157 | 0.0149 |
| [concave_star 145/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/6217fe70adbdfc6e/block.json) | 0.2108 | 0.1252 | 0.2129 | 0.1461 | 0.1570 | 0.1627 | 0.1625 |
| [concave_star 145/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/6217fe70adbdfc6e/block.json) | 0.2034 | 0.1511 | 0.1408 | 0.1450 | 0.1277 | 0.1717 | 0.1334 |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/ce9641e191208ab9/block.json) | 0.0120 | 0.0122 | 0.4413 ∗ | 0.5864 ∗ | 0.4413 ∗ | 0.3546 ∗ | 0.6568 ∗ |
| [narrow_notch 146/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/ce9641e191208ab9/block.json) | 0.0122 | 0.0116 | 0.0143 | 0.0125 | 0.0143 | 0.0143 | 0.0106 |
| [fine_lobes 147/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/e88ab93a5e12e276/block.json) | 0.0924 | 0.0822 | 0.0936 | 0.0936 | 0.0936 | 0.1018 | 0.0936 |
| [fine_lobes 147/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/e88ab93a5e12e276/block.json) | 0.1028 | 0.0748 | 0.0901 | 0.0778 | 0.0778 | 0.0817 | 0.0778 |
| [smooth 148/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/122aed52349ac029/block.json) | 0.0220 | 0.0218 | 0.0315 | 0.0219 | 0.0310 | 0.0314 | 0.0310 |
| [smooth 148/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/122aed52349ac029/block.json) | 0.0175 | 0.0172 | 0.0218 | 0.0173 | 0.0215 | 0.0182 | 0.0215 |
| [concave_star 149/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/5a42366764b438d0/block.json) | 0.0189 | 0.0195 | 0.0211 | 0.0195 | 0.0211 | 0.0252 | 0.0211 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/5a42366764b438d0/block.json) | 0.0247 | 0.0249 | 0.0312 | 0.0249 | 0.0312 | 0.0242 | 0.0312 |
| [narrow_notch 150/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/0d901c212a2ee6e7/block.json) | 0.0195 | 0.0194 | 0.0244 | 0.0197 | 0.0243 | 0.0288 | 0.0166 |
| [narrow_notch 150/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/0d901c212a2ee6e7/block.json) | 0.0321 | 0.0321 | 0.0208 | 0.0306 | 0.0206 | 0.0170 | 0.0110 |
| [fine_lobes 151/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/65787d2e1149478c/block.json) | 0.0867 | 0.0819 | 0.0915 | 0.0791 | 0.0960 | 0.0905 | 0.0905 |
| [fine_lobes 151/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/65787d2e1149478c/block.json) | 0.0786 | 0.0826 | 0.0897 | 0.0847 | 0.0930 | 0.0864 | 0.0864 |
| [smooth 152/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/893c612607716d8c/block.json) | 0.0142 | 0.0143 | 0.0171 | 0.0143 | 0.0171 | 0.0126 | 0.0147 |
| [smooth 152/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/893c612607716d8c/block.json) | 0.0260 | 0.0261 | 0.0156 | 0.0259 | 0.0156 | 0.0166 | 0.0172 |
| [concave_star 153/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/5050e7f39b17e8b3/block.json) | 0.0247 | 0.0246 | 0.0329 | 0.0246 | 0.0329 | 0.0241 | 0.0347 |
| [concave_star 153/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/5050e7f39b17e8b3/block.json) | 0.0249 | 0.0247 | 0.0236 | 0.0247 | 0.0236 | 0.0377 | 0.0218 |
| [narrow_notch 154/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/005f026a9b3b9ccb/block.json) | 0.0145 | 0.0121 | 0.0144 | 0.0125 | 0.0143 | 0.0115 | 0.0143 |
| [narrow_notch 154/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/005f026a9b3b9ccb/block.json) | 0.0139 | 0.0133 | 0.0135 | 0.0136 | 0.0103 | 0.0103 | 0.0103 |
| [fine_lobes 155/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/7f199c57acb473de/block.json) | 0.0521 | 0.0331 | 0.4987 ∗ | 0.4380 ∗ | 0.4987 ∗ | 0.4869 ∗ | 0.1697 |
| [fine_lobes 155/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/7f199c57acb473de/block.json) | 0.0505 | 0.0355 | 0.4484 ∗ | 0.2237 | 0.4484 ∗ | 0.4493 ∗ | 0.4936 ∗ |
| [smooth 156/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/11c546d1683f23bb/block.json) | 0.0145 | 0.0144 | 0.0152 | 0.0147 | 0.0152 | 0.0121 | 0.0152 |
| [smooth 156/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/11c546d1683f23bb/block.json) | 0.0183 | 0.0183 | 0.0280 | 0.0183 | 0.0280 | 0.0071 | 0.0071 |
| [concave_star 157/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/91b93efa42c71ef7/block.json) | 0.0978 | 0.0805 | 0.0225 | 0.0226 | 0.0226 | 0.0226 | 0.0226 |
| [concave_star 157/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/91b93efa42c71ef7/block.json) | 0.0659 | 0.0316 | 0.0338 | 0.0317 | 0.0339 | 0.0317 | 0.0339 |
| [narrow_notch 158/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/77f9b0ea48a6e048/block.json) | 0.0313 | 0.0318 | 0.0319 | 0.0302 | 0.0319 | 0.0228 | 0.0319 |
| [narrow_notch 158/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/77f9b0ea48a6e048/block.json) | 0.0174 | 0.0182 | 0.0197 | 0.0146 | 0.0200 | 0.0161 | 0.0200 |
| [fine_lobes 159/0](../../../../results/joint_inversion/2027-01-01_locked_new/draw_0/8d96a6ba3a9c4fe7/block.json) | 0.0938 | 0.0954 | 0.0962 | 0.0944 | 0.0962 | 0.0962 | 0.0962 |
| [fine_lobes 159/1](../../../../results/joint_inversion/2027-01-01_locked_new/draw_1/8d96a6ba3a9c4fe7/block.json) | 0.1054 | 0.0954 | 0.0702 | 0.1131 | 0.1238 | 0.0702 | 0.1238 |
