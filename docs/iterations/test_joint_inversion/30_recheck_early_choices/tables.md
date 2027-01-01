# 160 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_early_new/state.json)

Wall 276.66 s including setup 1.11 s. Peak worker 946 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory 95% intervals are unadjusted. Primary comparisons below use 97.5% when specified. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| directstop_five | 0.05200 | 0.0237 / 0.1046 | 9 / 0 | 0.0141 | 3.93 | 5.00 / 25.00 / 5.00 | 0.3731 | 0.3375 / 0.5647 | 0.3731 / 0.0000 | 113.6 / 2060.7 | 0 / 0 |
| independent_110 | 0.07990 | 0.0266 / 0.1916 | 26 / 0 | 0.0597 | 6.80 | 5.00 / 25.00 / 9.00 | 0.4129 | 0.3675 / 0.6536 | 0.3775 / 0.0354 | 133.3 / 2232.9 | 9 / 0 |
| stop_111 | 0.07140 | 0.0276 / 0.1447 | 17 / 0 | 0.0449 | 6.17 | 5.00 / 25.00 / 9.00 | 0.4212 | 0.3762 / 0.6432 | 0.3742 / 0.0470 | 141.6 / 2361.5 | 10 / 0 |
| before_001 | 0.04700 | 0.0242 / 0.0995 | 6 / 0 | 0.0068 | 3.64 | 5.00 / 25.00 / 10.00 | 0.3853 | 0.3530 / 0.5900 | 0.3733 / 0.0120 | 122.3 / 2234.5 | 2 / 0 |
| before_101 | 0.05080 | 0.0243 / 0.1047 | 7 / 0 | 0.0094 | 3.98 | 5.00 / 25.00 / 10.00 | 0.3968 | 0.3657 / 0.5937 | 0.3740 / 0.0229 | 127.8 / 2291.7 | 3 / 0 |
| before_frozen | 0.05684 | 0.0254 / 0.1134 | 10 / 0 | 0.0202 | 4.54 | 5.00 / 25.00 / 10.00 | 0.3998 | 0.3641 / 0.5882 | 0.3620 / 0.0378 | 129.9 / 2332.2 | 2 / 0 |
| before_111 | 0.05300 | 0.0252 / 0.1119 | 7 / 0 | 0.0133 | 4.35 | 5.00 / 25.00 / 10.00 | 0.4026 | 0.3748 / 0.6130 | 0.3644 / 0.0382 | 129.7 / 2329.9 | 5 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| directstop_five | independent_110 | -0.02790 [-0.04871, -0.00906] | -53.6% | 0.05312 [0.01250, 0.09375] | -0.03976 [-0.05193, -0.02835] | -10.7% |
| directstop_five | stop_111 | -0.01940 [-0.03711, -0.00387] | -37.3% | 0.02500 [-0.00937, 0.05937] | -0.04811 [-0.05939, -0.03727] | -12.9% |
| directstop_five | before_001 | 0.00500 [-0.00002, 0.01164] | 9.6% | -0.00937 [-0.02500, 0.00000] | -0.01217 [-0.01697, -0.00752] | -3.3% |
| directstop_five | before_101 | 0.00120 [-0.00701, 0.00975] | 2.3% | -0.00625 [-0.02813, 0.01250] | -0.02371 [-0.02960, -0.01780] | -6.4% |
| directstop_five | before_frozen | -0.00484 [-0.01635, 0.00512] | -9.3% | 0.00313 [-0.02500, 0.02813] | -0.02669 [-0.03297, -0.02029] | -7.2% |
| directstop_five | before_111 | -0.00100 [-0.00915, 0.00727] | -1.9% | -0.00625 [-0.03125, 0.01562] | -0.02948 [-0.03568, -0.02327] | -7.9% |
| independent_110 | before_111 | 0.02690 [0.00998, 0.04597] | 33.7% | -0.05937 [-0.09688, -0.02500] | 0.01029 [-0.00068, 0.02184] | 2.5% |
| stop_111 | before_111 | 0.01840 [0.00528, 0.03453] | 25.8% | -0.03125 [-0.05937, -0.00930] | 0.01864 [0.00793, 0.02941] | 4.4% |
| before_001 | before_111 | -0.00599 [-0.01283, -0.00012] | -12.8% | 0.00313 [-0.01562, 0.02187] | -0.01730 [-0.02350, -0.01110] | -4.5% |
| before_101 | before_111 | -0.00220 [-0.01015, 0.00473] | -4.3% | 0.00000 [-0.01562, 0.01562] | -0.00577 [-0.01123, -0.00048] | -1.5% |
| before_frozen | before_111 | 0.00385 [-0.00066, 0.00971] | 6.8% | -0.00937 [-0.02500, 0.00313] | -0.00279 [-0.00702, 0.00115] | -0.7% |

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| directstop_five | 116.6 | 4961 / 6774 | 233 | 1600 / 1600 | 0.0 | 77.53 | +0.00024 / 311 | — | 0.623 |
| independent_110 | 125.2 | 5239 / 7542 | 211 | 1596 / 1596 | 0.0 | 76.79 | +0.00071 / 306 | 154.7 | 0.678 |
| stop_111 | 124.3 | 5203 / 7506 | 210 | 1595 / 1595 | 0.0 | 76.62 | +0.00070 / 306 | 153.6 | 0.691 |
| before_001 | 116.8 | 4936 / 6697 | 243 | 1600 / 1600 | 0.0 | 77.77 | +0.00026 / 313 | 190.1 | 0.619 |
| before_101 | 115.9 | 4978 / 6793 | 248 | 1600 / 1600 | 0.0 | 77.96 | +0.00014 / 313 | 11.4 | 0.664 |
| before_frozen | 115.7 | 5143 / 7149 | 236 | 1600 / 1600 | 0.0 | 76.75 | +0.00008 / 315 | 11.4 | 0.669 |
| before_111 | 116.5 | 5151 / 7160 | 226 | 1599 / 1599 | 0.0 | 77.56 | +0.00031 / 313 | 11.7 | 0.665 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| directstop_five | 1 | 997 / 1072 | 90 | 0 | 23.36 | 45 | 0 |
| directstop_five | 2 | 829 / 1139 | 13 | 0 | 34.13 | 5 | 0 |
| directstop_five | 3 | 742 / 1067 | 1 | 0 | 42.27 | 0 | 1 |
| directstop_five | 4 | 692 / 1001 | 5 | 0 | 49.59 | 2 | 11 |
| directstop_five | 5 | 1701 / 2495 | 124 | 0 | 97.48 | 124 | 5 |
| before_111 | 1 | 1022 / 1106 | 92 | 0 | 23.8 | 44 | 0 |
| before_111 | 2 | 866 / 1259 | 2 | 0 | 31.66 | 0 | 0 |
| before_111 | 3 | 830 / 1195 | 0 | 0 | 39.99 | 0 | 0 |
| before_111 | 4 | 763 / 1128 | 10 | 0 | 46.53 | 6 | 12 |
| before_111 | 5 | 1670 / 2472 | 122 | 0 | 96.03 | 122 | 14 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| directstop_five | 0 | 0 | 320 | 312 | 34.11 | 120.0 |
| independent_110 | 280 | 0 | 313 | 306 | 34.34 | 100.15 |
| stop_111 | 273 | 181 | 319 | 307 | 34.42 | 100.15 |
| before_001 | 0 | 159 | 320 | 312 | 34.16 | 120.0 |
| before_101 | 320 | 153 | 320 | 314 | 34.09 | 110.12 |
| before_frozen | 320 | 200 | 317 | 315 | 34.1 | 110.12 |
| before_111 | 320 | 175 | 316 | 311 | 34.13 | 110.12 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b34cca371637c4b4/block.json) | directstop_five | failed  | 0.283 → 0.288 → 0.332 → 0.270 → 0.257 | 22.45 | 0.0048 | 18 / 32 | 0.3135 | — |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b34cca371637c4b4/block.json) | independent_110 | failed  | 0.283 → 0.290 → 0.340 → 0.327 → 0.327 | 256.79 | 0.0641 | 14 / 32 | 0.2851 | — |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b34cca371637c4b4/block.json) | before_001 | failed  | 0.283 → 0.288 → 0.332 → 0.270 → 0.257 | 22.45 | 0.0048 | 18 / 32 | 0.3173 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b34cca371637c4b4/block.json) | directstop_five | failed  | 0.283 → 0.290 → 0.334 → 0.330 → 0.330 | 260.85 | 0.0565 | 17 / 35 | 0.2899 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b34cca371637c4b4/block.json) | before_001 | failed  | 0.283 → 0.290 → 0.334 → 0.330 → 0.330 | 260.85 | 0.0565 | 17 / 35 | 0.2968 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b34cca371637c4b4/block.json) | before_101 | failed  | 0.283 → 0.290 → 0.334 → 1.000 → 1.000 | 1.13 | 0.0425 | 12 / 31 | 0.2652 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b34cca371637c4b4/block.json) | before_frozen | failed  | 0.283 → 0.290 → 0.334 → 1.000 → 1.000 | 1.13 | 0.0425 | 12 / 31 | 0.2776 | — |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b34cca371637c4b4/block.json) | before_111 | failed  | 0.283 → 0.290 → 0.334 → 1.000 → 1.000 | 1.13 | 0.0425 | 12 / 31 | 0.2602 | — |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2440245bead907ff/block.json) | independent_110 | failed  | 0.263 → 0.264 → 0.306 → 0.309 → 0.309 | 92.59 | 0.0359 | 18 / 34 | 0.3896 | — |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2440245bead907ff/block.json) | independent_110 | failed  | 0.265 → 0.261 → 0.303 → 0.305 → 0.308 | 125.91 | 0.0358 | 18 / 34 | 0.4169 | — |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/470b94fe95d5457c/block.json) | stop_111 | failed  | 0.584 → 0.536 → 0.359 → 0.312 → 0.312 | 234.89 | 0.2792 | 22 / 50 | 0.6475 | — |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7f9909768013f212/block.json) | independent_110 | failed  | 0.404 → 0.397 → 1.000 → 1.000 → 1.000 | 330.49 | 0.3489 | 21 / 52 | 0.3357 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/cad307016a5a94e0/block.json) | independent_110 | failed  | 0.362 → 0.369 → 0.348 → 0.357 → 0.357 | 507.43 | 0.1571 | 24 / 49 | 0.3839 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/cad307016a5a94e0/block.json) | stop_111 | failed  | 0.362 → 0.369 → 0.273 → 0.278 → 0.257 | 67.15 | 0.1151 | 29 / 53 | 0.3934 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f669ed79b6a52068/block.json) | before_101 | failed  | 0.258 → 0.265 → 0.350 → 0.346 → 0.345 | 462.49 | 0.2603 | 22 / 47 | 0.656 | — |
| [smooth 48/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/72852b971ba1041a/block.json) | independent_110 | failed  | 0.416 → 0.405 → 0.253 → 1.000 → 1.000 | 63.85 | 0.1009 | 24 / 45 | 0.7356 | — |
| [smooth 48/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/72852b971ba1041a/block.json) | stop_111 | failed  | 0.416 → 0.405 → 0.347 → 0.265 → 0.265 | 453.60 | 0.0605 | 24 / 49 | 0.9028 | stage_5 |
| [concave_star 49/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/da38e7de8ea50054/block.json) | before_frozen | failed  | 0.257 → 0.254 → 0.275 → 0.322 → 0.303 | 148.91 | 0.0394 | 17 / 29 | 0.4996 | — |
| [narrow_notch 50/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/a9bee45b54597741/block.json) | directstop_five | typical | 0.096 → 0.067 → 0.042 → 0.026 → 0.017 | 0.65 | 0.0044 | 17 / 21 | 0.3789 | — |
| [narrow_notch 50/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/a9bee45b54597741/block.json) | before_111 | typical | 0.095 → 0.062 → 0.041 → 0.029 → 0.017 | 0.67 | 0.0053 | 18 / 23 | 0.3807 | — |
| [concave_star 65/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5a818d83b0ea9c8d/block.json) | before_101 | failed  | 0.223 → 0.222 → 0.171 → 0.217 → 0.302 | 3.37 | 0.0043 | 16 / 25 | 0.6213 | — |
| [concave_star 65/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5a818d83b0ea9c8d/block.json) | before_frozen | failed  | 0.223 → 0.222 → 0.171 → 0.217 → 0.302 | 3.37 | 0.0043 | 16 / 25 | 0.7319 | — |
| [concave_star 65/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5a818d83b0ea9c8d/block.json) | before_111 | failed  | 0.223 → 0.222 → 0.171 → 0.217 → 0.302 | 3.37 | 0.0043 | 16 / 25 | 0.6145 | — |
| [fine_lobes 79/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2f2cf9eafca73a56/block.json) | independent_110 | failed  | 0.830 → 0.875 → 0.872 → 0.872 | 2204.54 | 2.5618 | 20 / 42 | 0.8796 | stage_4 |
| [fine_lobes 79/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2f2cf9eafca73a56/block.json) | stop_111 | failed  | 0.830 → 0.875 → 0.828 → 0.817 | 935.86 | 1.9097 | 22 / 42 | 0.8812 | stage_4 |
| [fine_lobes 79/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2f2cf9eafca73a56/block.json) | independent_110 | failed  | 0.771 → 0.858 → 0.826 → 0.828 → 0.839 | 856.39 | 1.622 | 26 / 56 | 0.9012 | stage_5 |
| [fine_lobes 79/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2f2cf9eafca73a56/block.json) | stop_111 | failed  | 0.771 → 0.858 → 0.826 → 0.828 | 1172.15 | 1.6035 | 22 / 45 | 0.899 | stage_4 |
| [narrow_notch 82/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7876ea6b90780d99/block.json) | independent_110 | failed  | 0.571 → 0.581 → 0.525 → 0.396 → 0.373 | 137.97 | 0.3507 | 28 / 53 | 0.7049 | — |
| [narrow_notch 82/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7876ea6b90780d99/block.json) | independent_110 | failed  | 0.578 → 0.588 → 0.569 → 0.556 → 0.565 | 363.42 | 0.7072 | 25 / 53 | 0.7345 | — |
| [fine_lobes 87/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f1b2df51ce347adc/block.json) | before_frozen | failed  | 0.585 → 0.591 → 0.680 → 0.685 → 0.676 | 318.51 | 1.1275 | 30 / 52 | 0.5671 | — |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | directstop_five | failed  | 0.643 → 0.644 → 0.683 → 0.711 → 0.723 | 492.22 | 1.3886 | 30 / 55 | 0.5224 | — |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | independent_110 | failed  | 0.499 → 0.505 → 0.504 → 0.457 → 0.489 | 174.70 | 0.5432 | 28 / 50 | 0.5259 | — |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | stop_111 | failed  | 0.499 → 0.505 → 0.438 → 0.334 → 0.320 | 175.98 | 0.1992 | 29 / 50 | 0.557 | — |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | before_001 | failed  | 0.643 → 0.644 → 0.650 → 0.648 → 0.422 | 240.84 | 0.3783 | 30 / 54 | 0.5322 | — |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | before_frozen | failed  | 0.579 → 0.585 → 0.706 → 0.747 → 0.759 | 1043.85 | 1.3595 | 29 / 54 | 0.5308 | — |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | before_111 | failed  | 0.579 → 0.585 → 0.706 → 0.747 → 0.733 | 724.47 | 1.2927 | 28 / 52 | 0.549 | — |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/05d20c7c0787676a/block.json) | directstop_five | failed  | 0.428 → 0.287 → 0.371 → 0.371 → 0.371 | 534.14 | 0.1632 | 21 / 46 | 0.4459 | — |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/05d20c7c0787676a/block.json) | directstop_five | failed  | 0.421 → 0.279 → 0.372 → 1.000 → 1.000 | 349.38 | 0.1934 | 22 / 48 | 0.4133 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | directstop_five | failed  | 0.271 → 0.271 → 0.333 → 0.359 → 1.000 | 86.39 | 0.0366 | 15 / 34 | 0.3204 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | independent_110 | failed  | 0.272 → 0.271 → 0.340 → 0.290 → 0.290 | 222.83 | 0.068 | 14 / 29 | 0.2963 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | stop_111 | failed  | 0.272 → 0.271 → 0.286 → 0.349 → 0.417 | 41.87 | 0.1278 | 17 / 26 | 0.3604 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | before_001 | failed  | 0.271 → 0.271 → 0.333 → 0.359 → 1.000 | 86.39 | 0.0366 | 15 / 34 | 0.3184 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | before_101 | failed  | 0.272 → 0.272 → 0.355 → 0.348 → 0.356 | 141.56 | 0.0366 | 16 / 32 | 0.3015 | — |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | before_111 | failed  | 0.272 → 0.272 → 0.355 → 0.348 → 0.356 | 141.56 | 0.0366 | 16 / 32 | 0.2952 | — |
| [narrow_notch 94/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f3e373c56a1a1cbe/block.json) | independent_110 | failed  | 0.368 → 0.348 → 0.298 → 0.243 → 0.256 | 263.43 | 0.1554 | 29 / 49 | 0.3851 | — |
| [concave_star 97/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b22116810447d1a4/block.json) | before_frozen | failed  | 0.236 → 0.242 → 0.345 → 0.372 → 0.361 | 117.91 | 0.0049 | 26 / 43 | 0.5286 | — |
| [concave_star 97/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b22116810447d1a4/block.json) | before_111 | failed  | 0.236 → 0.242 → 0.345 → 0.372 → 0.361 | 117.91 | 0.0049 | 26 / 43 | 0.5669 | — |
| [concave_star 97/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b22116810447d1a4/block.json) | stop_111 | failed  | 0.236 → 0.242 → 0.277 → 0.382 → 0.408 | 176.89 | 0.2292 | 25 / 40 | 0.4792 | — |
| [narrow_notch 102/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/af5fa3d025696327/block.json) | independent_110 | failed  | 0.530 → 0.541 → 0.488 → 0.446 → 0.351 | 134.26 | 0.3261 | 30 / 53 | 0.6841 | — |
| [narrow_notch 102/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/af5fa3d025696327/block.json) | independent_110 | failed  | 0.556 → 0.564 → 0.513 → 0.390 → 0.453 | 191.71 | 0.3594 | 30 / 54 | 0.6909 | — |
| [narrow_notch 106/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/0da8da9a2c4477d3/block.json) | before_frozen | failed  | 0.474 → 0.469 → 0.216 → 0.206 → 0.206 | 40.45 | 0.2129 | 24 / 48 | 0.5603 | — |
| [narrow_notch 106/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0da8da9a2c4477d3/block.json) | directstop_five | failed win | 0.594 → 0.576 → 0.609 → 0.618 → 0.619 | 500.50 | 0.9451 | 25 / 52 | 0.6595 | — |
| [narrow_notch 106/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0da8da9a2c4477d3/block.json) | before_111 | win | 0.445 → 0.432 → 0.236 → 0.040 → 0.018 | 0.71 | 0.0107 | 28 / 48 | 0.6198 | — |
| [narrow_notch 110/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/811243ff6621ab24/block.json) | independent_110 | failed  | 0.482 → 0.475 → 0.317 → 0.387 → 0.382 | 161.71 | 0.2834 | 27 / 46 | 0.8635 | — |
| [narrow_notch 110/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/811243ff6621ab24/block.json) | stop_111 | failed  | 0.482 → 0.475 → 0.464 → 0.437 → 0.404 | 143.06 | 0.3444 | 30 / 49 | 0.7263 | — |
| [narrow_notch 110/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/811243ff6621ab24/block.json) | before_frozen | failed  | 0.556 → 0.570 → 0.594 → 0.645 → 0.614 | 484.30 | 0.9403 | 30 / 53 | 0.8753 | — |
| [narrow_notch 110/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/811243ff6621ab24/block.json) | directstop_five | worst | 0.568 → 0.076 → 0.038 → 0.017 → 0.012 | 0.53 | 0.0016 | 24 / 37 | 0.6074 | — |
| [narrow_notch 110/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/811243ff6621ab24/block.json) | stop_111 | failed worst | 0.470 → 0.457 → 0.284 → 0.283 → 0.283 | 338.26 | 0.3284 | 22 / 49 | 0.5057 | — |
| [narrow_notch 110/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/811243ff6621ab24/block.json) | before_frozen | failed worst | 0.505 → 0.516 → 0.600 → 0.616 → 0.612 | 410.91 | 0.8695 | 29 / 50 | 0.7292 | — |
| [narrow_notch 110/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/811243ff6621ab24/block.json) | before_111 | failed worst | 0.505 → 0.516 → 0.600 → 0.616 → 0.612 | 410.91 | 0.8695 | 29 / 50 | 0.725 | — |
| [fine_lobes 111/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e514fc9faaed2df7/block.json) | independent_110 | failed  | 0.891 → 0.906 → 0.904 → 0.904 | 1868.27 | 3.0699 | 20 / 43 | 0.8844 | stage_4 |
| [fine_lobes 111/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e514fc9faaed2df7/block.json) | stop_111 | failed  | 0.891 → 0.906 → 0.904 → 1.000 | 1688.11 | 3.07 | 20 / 47 | 0.8778 | stage_5 |
| [narrow_notch 122/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/71f8d48bc9c353e3/block.json) | independent_110 | failed  | 0.498 → 0.501 → 0.503 → 0.394 → 0.402 | 309.38 | 0.3284 | 27 / 50 | 0.449 | — |
| [narrow_notch 122/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/71f8d48bc9c353e3/block.json) | independent_110 | failed  | 0.502 → 0.507 → 0.479 → 0.461 → 0.464 | 178.86 | 0.3499 | 30 / 54 | 0.4267 | — |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2370c031520f4bdf/block.json) | independent_110 | failed  | 0.539 → 0.546 → 0.580 → 0.574 → 0.549 | 275.80 | 0.6698 | 30 / 50 | 0.6302 | — |
| [smooth 128/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2370c031520f4bdf/block.json) | independent_110 | failed  | 0.755 → 0.751 → 0.743 → 0.729 → 0.714 | 557.60 | 1.7773 | 30 / 55 | 0.6776 | — |
| [smooth 128/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2370c031520f4bdf/block.json) | stop_111 | failed  | 0.755 → 0.751 → 0.572 → 0.532 → 0.504 | 902.73 | 0.4593 | 29 / 55 | 0.7206 | — |
| [concave_star 137/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/67adf65c86e50032/block.json) | directstop_five | failed  | 0.251 → 0.253 → 0.371 → 0.347 → 0.344 | 381.77 | 0.0696 | 27 / 50 | 0.39 | — |
| [concave_star 137/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/67adf65c86e50032/block.json) | before_001 | failed  | 0.251 → 0.253 → 0.371 → 0.347 → 0.344 | 381.77 | 0.0696 | 27 / 50 | 0.4766 | — |
| [concave_star 137/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/67adf65c86e50032/block.json) | directstop_five | failed  | 0.251 → 0.254 → 0.346 → 1.000 → 1.000 | 173.31 | 0.0647 | 21 / 45 | 0.3664 | — |
| [concave_star 137/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/67adf65c86e50032/block.json) | before_001 | failed  | 0.251 → 0.254 → 0.346 → 1.000 → 1.000 | 173.31 | 0.0647 | 21 / 45 | 0.4105 | — |
| [concave_star 137/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/67adf65c86e50032/block.json) | before_101 | failed  | 0.251 → 0.253 → 0.379 → 0.329 → 0.328 | 375.09 | 0.0817 | 22 / 44 | 0.4429 | — |
| [fine_lobes 143/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/15e970513cc07638/block.json) | independent_110 | failed  | 0.623 → 0.628 → 0.678 → 0.683 | 532.37 | 1.1131 | 24 / 44 | 0.8771 | stage_5 |
| [fine_lobes 143/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/15e970513cc07638/block.json) | stop_111 | failed  | 0.623 → 0.628 → 0.616 → 0.614 | 468.79 | 0.9441 | 21 / 38 | 0.882 | stage_4 |
| [fine_lobes 143/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/15e970513cc07638/block.json) | before_101 | failed  | 0.554 → 0.524 → 0.661 → 0.663 | 242.43 | 0.9056 | 24 / 53 | 0.897 | stage_5 |
| [concave_star 149/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/abccce86b48aab57/block.json) | independent_110 | failed  | 0.498 → 0.499 → 0.398 → 0.373 | 144.12 | 0.2212 | 21 / 37 | 0.8798 | stage_4 |
| [concave_star 149/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/abccce86b48aab57/block.json) | stop_111 | failed  | 0.498 → 0.499 → 0.442 → 0.600 | 226.26 | 0.5231 | 24 / 40 | 0.8912 | stage_4 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/abccce86b48aab57/block.json) | independent_110 | failed  | 0.595 → 0.596 → 0.594 → 0.575 | 391.68 | 0.7898 | 22 / 40 | 0.879 | stage_4 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/abccce86b48aab57/block.json) | stop_111 | failed  | 0.595 → 0.596 → 0.487 → 0.466 | 356.42 | 0.4884 | 22 / 37 | 0.8792 | stage_4 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/abccce86b48aab57/block.json) | before_101 | failed  | 0.441 → 0.268 → 0.416 → 0.416 → 0.442 | 55.62 | 0.0058 | 27 / 43 | 0.8893 | stage_5 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/abccce86b48aab57/block.json) | before_frozen | failed  | 0.441 → 0.434 → 0.406 → 0.294 → 0.292 | 200.53 | 0.2543 | 26 / 47 | 0.8883 | stage_5 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/abccce86b48aab57/block.json) | before_111 | failed  | 0.441 → 0.434 → 0.406 → 0.294 → 0.292 | 199.28 | 0.2543 | 28 / 52 | 0.878 | — |
| [concave_star 153/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/359e6fd4dc78b44e/block.json) | independent_110 | failed  | 0.502 → 0.558 → 0.562 → 0.597 → 0.641 | 401.34 | 0.7529 | 29 / 50 | 0.4683 | — |
| [concave_star 153/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/359e6fd4dc78b44e/block.json) | stop_111 | failed  | 0.502 → 0.558 → 0.568 → 0.595 → 0.612 | 418.80 | 0.8468 | 30 / 49 | 0.4789 | — |
| [concave_star 153/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/359e6fd4dc78b44e/block.json) | independent_110 | failed  | 0.531 → 0.579 → 0.560 → 0.503 → 0.503 | 666.26 | 0.4817 | 29 / 53 | 0.4656 | — |
| [concave_star 153/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/359e6fd4dc78b44e/block.json) | stop_111 | failed  | 0.531 → 0.579 → 0.569 → 0.588 → 0.571 | 377.98 | 0.7907 | 30 / 52 | 0.4674 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | directstop_five | 0.08519 | 7 | 0.4114 | 0.6486 |
| concave_star | before_111 | 0.08685 | 5 | 0.4364 | 0.6354 |
| fine_lobes | directstop_five | 0.08203 | 1 | 0.3133 | 0.536 |
| fine_lobes | before_111 | 0.08133 | 1 | 0.3373 | 0.6562 |
| narrow_notch | directstop_five | 0.02552 | 1 | 0.3585 | 0.5645 |
| narrow_notch | before_111 | 0.02725 | 1 | 0.3858 | 0.5762 |
| smooth | directstop_five | 0.01525 | 0 | 0.2628 | 0.4686 |
| smooth | before_111 | 0.01655 | 0 | 0.2942 | 0.4742 |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| directstop_five | 0 | 0 | 0 | 8 | 0 |
| independent_110 | 1280 | 1280 | 0 | 5 | 960 |
| stop_111 | 1600 | 1600 | 0 | 4 | 960 |
| before_001 | 320 | 320 | 0 | 6 | 0 |
| before_101 | 640 | 640 | 0 | 3 | 0 |
| before_frozen | 1600 | 1600 | 0 | 3 | 960 |
| before_111 | 1600 | 1600 | 0 | 4 | 960 |

## Matched variants

Warm state drift is the maximum absolute difference in each coordinate group over all cases. Gains are paired means. Positive is better. New failures count previously passing cases.

| Reference | Method | Loss gain [95%] | New fails | Saved s [95%] | Warm centre or radius mm | Warm log material | Changed links / ladder |
|---|---:|---:|---:|---:|---:|---:|---:|

## Paired comparisons with the full joint fit

Loss intervals here use 97.5% for two primary rivals. Other contrasts are descriptive. Planning N uses the observed paired SD and 5% of the reference mean, rounded up to four shapes. New failures count independent shapes with any newly failed draw. The one-sided 95% exact upper bound for this event conservatively bounds excess failure rate.

| Reference | Gain [97.5%] | SD | Planning N | Newly failing shapes | Upper bound | Fixed old failures / new failures in draws |
|---|---:|---:|---:|---:|---:|---:|
| directstop_five | -0.00100 [-0.01044, 0.00828] | 0.05310 | 4012 | 4 | 5.63% | 6 / 4 |
| independent_110 | 0.02690 [0.00842, 0.05018] | 0.11752 | 8320 | 4 | 5.63% | 23 / 4 |
| stop_111 | 0.01840 [0.00375, 0.03685] | 0.09429 | 6704 | 3 | 4.77% | 13 / 3 |
| before_001 | -0.00599 [-0.01409, 0.00046] | 0.04163 | 3016 | 4 | 5.63% | 3 / 4 |
| before_101 | -0.00220 [-0.01101, 0.00578] | 0.04656 | 3232 | 3 | 4.77% | 3 / 3 |
| before_frozen | 0.00385 [-0.00107, 0.01083] | 0.03357 | 1344 | 1 | 2.93% | 4 / 1 |

## Early acquisition checks

The fifth pair precedes the fit. Feedback from fitted order to position is structurally absent. Check that the scored location enters the warm-up and that every completed fifth stage uses all 25 readings.

| Method | Warm median loss | Stage one over .25 | Changed Tx/Rx | Distinct frequency lists | Stage five plateau stops | Mean final ms |
|---|---:|---:|---:|---:|---:|---:|
| directstop_five | 0.2185 | 74 | 0 | 1 | 100 | 97.48 |
| independent_110 | 0.2217 | 88 | 280 | 1 | 96 | 96.92 |
| stop_111 | 0.2217 | 88 | 273 | 7 | 104 | 96.17 |
| before_001 | 0.2185 | 74 | 0 | 8 | 112 | 97.22 |
| before_101 | 0.2119 | 72 | 320 | 7 | 111 | 96.8 |
| before_frozen | 0.2119 | 72 | 320 | 7 | 107 | 95.83 |
| before_111 | 0.2119 | 72 | 320 | 7 | 102 | 96.03 |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | directstop_five | independent_110 | stop_111 | before_001 | before_101 | before_frozen | before_111 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/48bdb57ee46d2472/block.json) | 0.0047 | 0.0059 | 0.0059 | 0.0047 | 0.0067 | 0.0091 | 0.0091 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/48bdb57ee46d2472/block.json) | 0.0057 | 0.0078 | 0.0078 | 0.0057 | 0.0056 | 0.0056 | 0.0056 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b34cca371637c4b4/block.json) | 0.2566 ∗ | 0.3266 ∗ | 0.1823 | 0.2566 ∗ | 0.2350 | 0.2350 | 0.2350 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b34cca371637c4b4/block.json) | 0.3302 ∗ | 0.2084 | 0.2027 | 0.3302 ∗ | 0.3343 ∗ | 0.3343 ∗ | 0.3343 ∗ |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b90ecd1c0422dde9/block.json) | 0.0088 | 0.0130 | 0.0130 | 0.0088 | 0.0072 | 0.0077 | 0.0077 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b90ecd1c0422dde9/block.json) | 0.0103 | 0.0128 | 0.0128 | 0.0103 | 0.0125 | 0.0126 | 0.0126 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/4d577e1ccab15832/block.json) | 0.0841 | 0.0863 | 0.0795 | 0.0801 | 0.0803 | 0.0782 | 0.0782 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/4d577e1ccab15832/block.json) | 0.0767 | 0.0739 | 0.0803 | 0.0804 | 0.0801 | 0.0800 | 0.0800 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/66092ee798a1fe42/block.json) | 0.0195 | 0.0120 | 0.0139 | 0.0209 | 0.0137 | 0.0117 | 0.0156 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/66092ee798a1fe42/block.json) | 0.0232 | 0.0146 | 0.0146 | 0.0170 | 0.0201 | 0.2178 | 0.1509 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/bec3c5fcb2daa189/block.json) | 0.0240 | 0.0249 | 0.0249 | 0.0240 | 0.0198 | 0.0198 | 0.0198 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/bec3c5fcb2daa189/block.json) | 0.0214 | 0.0244 | 0.0244 | 0.0214 | 0.0220 | 0.0220 | 0.0220 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5eea50f3d93c2449/block.json) | 0.0189 | 0.0257 | 0.0237 | 0.0209 | 0.0219 | 0.0211 | 0.0211 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/5eea50f3d93c2449/block.json) | 0.0216 | 0.0217 | 0.0168 | 0.0174 | 0.0184 | 0.0180 | 0.0180 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/31f68c89801ef327/block.json) | 0.0422 | 0.0322 | 0.0287 | 0.0286 | 0.0283 | 0.0283 | 0.0283 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/31f68c89801ef327/block.json) | 0.0357 | 0.0366 | 0.0405 | 0.0400 | 0.0339 | 0.0339 | 0.0339 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/9e56e23ad49ccbd7/block.json) | 0.0209 | 0.0299 | 0.0193 | 0.0209 | 0.0195 | 0.0213 | 0.0195 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/9e56e23ad49ccbd7/block.json) | 0.0206 | 0.0115 | 0.0117 | 0.0206 | 0.0168 | 0.0168 | 0.0168 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2440245bead907ff/block.json) | 0.2342 | 0.3087 ∗ | 0.1766 | 0.2342 | 0.2254 | 0.2254 | 0.2254 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2440245bead907ff/block.json) | 0.1560 | 0.3076 ∗ | 0.1713 | 0.1560 | 0.1614 | 0.1614 | 0.1614 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b484aaa09eff348c/block.json) | 0.0274 | 0.0225 | 0.0225 | 0.0274 | 0.0253 | 0.0256 | 0.0256 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b484aaa09eff348c/block.json) | 0.0181 | 0.0172 | 0.0172 | 0.0181 | 0.0154 | 0.0196 | 0.0154 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/14f2eca1ccd98584/block.json) | 0.0990 | 0.1061 | 0.1068 | 0.0990 | 0.0980 | 0.0980 | 0.0980 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/14f2eca1ccd98584/block.json) | 0.1046 | 0.1101 | 0.1088 | 0.1046 | 0.1098 | 0.1098 | 0.1098 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/fac8ec493785e783/block.json) | 0.0224 | 0.0224 | 0.0186 | 0.0220 | 0.0191 | 0.0188 | 0.0188 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/fac8ec493785e783/block.json) | 0.0119 | 0.0119 | 0.0163 | 0.0167 | 0.0161 | 0.0161 | 0.0161 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/46e32089a69bf8b7/block.json) | 0.0389 | 0.0394 | 0.1294 | 0.0404 | 0.0428 | 0.0428 | 0.0428 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/46e32089a69bf8b7/block.json) | 0.0354 | 0.0607 | 0.0551 | 0.0934 | 0.0267 | 0.1235 | 0.1235 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/470b94fe95d5457c/block.json) | 0.0134 | 0.1897 | 0.3116 ∗ | 0.0133 | 0.0115 | 0.0157 | 0.0110 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/470b94fe95d5457c/block.json) | 0.0254 | 0.1050 | 0.1050 | 0.0197 | 0.0248 | 0.0183 | 0.0196 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/dc97671b18d462fe/block.json) | 0.0833 | 0.0839 | 0.0839 | 0.0833 | 0.0844 | 0.0844 | 0.0844 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/dc97671b18d462fe/block.json) | 0.0836 | 0.0823 | 0.0817 | 0.0836 | 0.0868 | 0.0868 | 0.0868 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f823c8958a162a6b/block.json) | 0.0057 | 0.0054 | 0.0054 | 0.0057 | 0.0083 | 0.0458 | 0.0418 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f823c8958a162a6b/block.json) | 0.0135 | 0.0072 | 0.0073 | 0.0135 | 0.0089 | 0.0089 | 0.0089 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7f9909768013f212/block.json) | 0.0196 | 0.0138 | 0.0294 | 0.0196 | 0.0185 | 0.0240 | 0.0240 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7f9909768013f212/block.json) | 0.0187 | 0.3971 ∗ | 0.2164 | 0.0187 | 0.0126 | 0.0244 | 0.0279 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e2f6a2aea9ebbf3c/block.json) | 0.0171 | 0.0182 | 0.0169 | 0.0133 | 0.0143 | 0.0142 | 0.0142 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/e2f6a2aea9ebbf3c/block.json) | 0.0230 | 0.0167 | 0.0172 | 0.0157 | 0.0144 | 0.0140 | 0.0140 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2de49ec6073e0584/block.json) | 0.0244 | 0.0286 | 0.0260 | 0.0295 | 0.0291 | 0.0247 | 0.0247 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2de49ec6073e0584/block.json) | 0.0280 | 0.0280 | 0.0220 | 0.0230 | 0.0216 | 0.0217 | 0.0217 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/1d8fec2915ed3411/block.json) | 0.0222 | 0.0225 | 0.0217 | 0.0222 | 0.0200 | 0.0200 | 0.0200 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/1d8fec2915ed3411/block.json) | 0.0171 | 0.0167 | 0.0169 | 0.0171 | 0.0244 | 0.0244 | 0.0244 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/cad307016a5a94e0/block.json) | 0.1226 | 0.3570 ∗ | 0.2574 ∗ | 0.1226 | 0.2134 | 0.1876 | 0.1876 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/cad307016a5a94e0/block.json) | 0.1230 | 0.1441 | 0.1441 | 0.1230 | 0.1024 | 0.2145 | 0.2145 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/0c017a85fd4be3a8/block.json) | 0.0182 | 0.0157 | 0.0157 | 0.0182 | 0.0166 | 0.0199 | 0.0166 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0c017a85fd4be3a8/block.json) | 0.0164 | 0.0191 | 0.0191 | 0.0164 | 0.0198 | 0.0221 | 0.0198 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/95024c328e41c08c/block.json) | 0.0954 | 0.1019 | 0.0938 | 0.0954 | 0.0918 | 0.0923 | 0.0923 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/95024c328e41c08c/block.json) | 0.1036 | 0.0852 | 0.0836 | 0.1036 | 0.0984 | 0.1397 | 0.1397 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7b40fa1ddf795f3c/block.json) | 0.0216 | 0.0208 | 0.0207 | 0.0216 | 0.0234 | 0.0234 | 0.0234 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7b40fa1ddf795f3c/block.json) | 0.0195 | 0.0216 | 0.0216 | 0.0195 | 0.0179 | 0.0179 | 0.0179 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f669ed79b6a52068/block.json) | 0.0220 | 0.0222 | 0.0222 | 0.0254 | 0.3454 ∗ | 0.1621 | 0.1621 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f669ed79b6a52068/block.json) | 0.0253 | 0.0217 | 0.0157 | 0.0235 | 0.0977 | 0.1600 | 0.1600 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/1a6af7357db31c63/block.json) | 0.0206 | 0.0235 | 0.0231 | 0.0206 | 0.0254 | 0.0254 | 0.0254 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/1a6af7357db31c63/block.json) | 0.0283 | 0.0221 | 0.0184 | 0.0283 | 0.0246 | 0.0239 | 0.0239 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/d45596fe0c40b0a1/block.json) | 0.0987 | 0.0983 | 0.0983 | 0.0981 | 0.0983 | 0.0983 | 0.0983 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/d45596fe0c40b0a1/block.json) | 0.1016 | 0.1031 | 0.1011 | 0.0985 | 0.0967 | 0.0967 | 0.0967 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/8260ae44c56a7bc7/block.json) | 0.0181 | 0.0156 | 0.0126 | 0.0095 | 0.0121 | 0.0121 | 0.0121 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/8260ae44c56a7bc7/block.json) | 0.0158 | 0.0157 | 0.0115 | 0.0121 | 0.0114 | 0.0115 | 0.0115 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/429c07c5be68dfe3/block.json) | 0.0184 | 0.0197 | 0.2017 | 0.0184 | 0.0178 | 0.0257 | 0.0257 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/429c07c5be68dfe3/block.json) | 0.0183 | 0.0204 | 0.0204 | 0.0183 | 0.0209 | 0.0281 | 0.0281 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5cf36ca0557641ec/block.json) | 0.0182 | 0.0184 | 0.0263 | 0.0416 | 0.0296 | 0.0338 | 0.0338 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/5cf36ca0557641ec/block.json) | 0.0177 | 0.0210 | 0.0227 | 0.0172 | 0.0166 | 0.0173 | 0.0173 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/bd0bb6af1ec9839c/block.json) | 0.0886 | 0.0873 | 0.0831 | 0.0795 | 0.0850 | 0.0850 | 0.0850 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/bd0bb6af1ec9839c/block.json) | 0.0890 | 0.0812 | 0.0846 | 0.0840 | 0.0897 | 0.0897 | 0.0897 |
| [smooth 32/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/eca3ec24384de4c5/block.json) | 0.0191 | 0.0126 | 0.0137 | 0.0115 | 0.0101 | 0.0101 | 0.0101 |
| [smooth 32/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/eca3ec24384de4c5/block.json) | 0.0175 | 0.0220 | 0.0221 | 0.0154 | 0.0113 | 0.0113 | 0.0113 |
| [concave_star 33/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/48f81eada7933594/block.json) | 0.0230 | 0.0228 | 0.0280 | 0.0280 | 0.0259 | 0.0268 | 0.0259 |
| [concave_star 33/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/48f81eada7933594/block.json) | 0.0434 | 0.0266 | 0.0355 | 0.0357 | 0.0287 | 0.0472 | 0.0285 |
| [narrow_notch 34/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/36dbd61398a115d4/block.json) | 0.0236 | 0.0231 | 0.0187 | 0.0218 | 0.0219 | 0.0219 | 0.0219 |
| [narrow_notch 34/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/36dbd61398a115d4/block.json) | 0.0403 | 0.0431 | 0.0298 | 0.0345 | 0.0345 | 0.0284 | 0.0345 |
| [fine_lobes 35/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/1b012579e165fe84/block.json) | 0.0253 | 0.0314 | 0.0513 | 0.0253 | 0.0301 | 0.0301 | 0.0301 |
| [fine_lobes 35/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/1b012579e165fe84/block.json) | 0.0382 | 0.0320 | 0.0322 | 0.0382 | 0.0415 | 0.0415 | 0.0415 |
| [smooth 36/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/ff3542a5e0766a7a/block.json) | 0.0252 | 0.0229 | 0.0240 | 0.0252 | 0.0265 | 0.0265 | 0.0265 |
| [smooth 36/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/ff3542a5e0766a7a/block.json) | 0.0250 | 0.0208 | 0.0203 | 0.0250 | 0.0298 | 0.0298 | 0.0298 |
| [concave_star 37/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/d0c82fa7cbe6ab43/block.json) | 0.0342 | 0.0409 | 0.0311 | 0.0550 | 0.0451 | 0.0489 | 0.0553 |
| [concave_star 37/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/d0c82fa7cbe6ab43/block.json) | 0.0273 | 0.0282 | 0.0166 | 0.0481 | 0.0450 | 0.0891 | 0.0192 |
| [narrow_notch 38/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/c0947cd5ea8b2faa/block.json) | 0.0257 | 0.0281 | 0.0208 | 0.0224 | 0.0229 | 0.0227 | 0.0227 |
| [narrow_notch 38/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/c0947cd5ea8b2faa/block.json) | 0.0120 | 0.0176 | 0.0184 | 0.0196 | 0.0185 | 0.0183 | 0.0183 |
| [fine_lobes 39/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7b4772fee6cd64ff/block.json) | 0.0684 | 0.0676 | 0.0669 | 0.0720 | 0.0755 | 0.0755 | 0.0755 |
| [fine_lobes 39/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7b4772fee6cd64ff/block.json) | 0.0825 | 0.0928 | 0.0851 | 0.0699 | 0.0717 | 0.0666 | 0.0666 |
| [smooth 40/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/42d93e1e4a22215a/block.json) | 0.0204 | 0.0164 | 0.0157 | 0.0204 | 0.0160 | 0.0160 | 0.0160 |
| [smooth 40/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/42d93e1e4a22215a/block.json) | 0.0252 | 0.0171 | 0.0172 | 0.0252 | 0.0193 | 0.0222 | 0.0222 |
| [concave_star 41/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/c5125f7f7e5dc406/block.json) | 0.1713 | 0.2436 | 0.1752 | 0.1713 | 0.1699 | 0.1546 | 0.1546 |
| [concave_star 41/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/c5125f7f7e5dc406/block.json) | 0.1635 | 0.1777 | 0.1727 | 0.1734 | 0.1704 | 0.1659 | 0.1659 |
| [narrow_notch 42/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/c91930681eb4381d/block.json) | 0.0126 | 0.0126 | 0.0130 | 0.0126 | 0.0137 | 0.0120 | 0.0120 |
| [narrow_notch 42/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/c91930681eb4381d/block.json) | 0.0142 | 0.0132 | 0.0132 | 0.0142 | 0.0161 | 0.0157 | 0.0157 |
| [fine_lobes 43/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/3e7f28ce9d097c52/block.json) | 0.1034 | 0.1043 | 0.1043 | 0.1034 | 0.1053 | 0.1028 | 0.1028 |
| [fine_lobes 43/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/3e7f28ce9d097c52/block.json) | 0.1047 | 0.1051 | 0.1051 | 0.1047 | 0.1030 | 0.1028 | 0.1028 |
| [smooth 44/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/3bc7310d20a42aa3/block.json) | 0.0204 | 0.0253 | 0.0353 | 0.0204 | 0.0256 | 0.0256 | 0.0256 |
| [smooth 44/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/3bc7310d20a42aa3/block.json) | 0.0180 | 0.0190 | 0.0337 | 0.0180 | 0.0187 | 0.0187 | 0.0187 |
| [concave_star 45/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/c338cef495c8a871/block.json) | 0.1033 | 0.1180 | 0.1101 | 0.1037 | 0.1064 | 0.1028 | 0.0991 |
| [concave_star 45/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/c338cef495c8a871/block.json) | 0.1146 | 0.1083 | 0.1237 | 0.1294 | 0.1108 | 0.1276 | 0.1276 |
| [narrow_notch 46/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/55685883ca6eb955/block.json) | 0.0262 | 0.0241 | 0.0265 | 0.0262 | 0.0249 | 0.0249 | 0.0249 |
| [narrow_notch 46/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/55685883ca6eb955/block.json) | 0.0228 | 0.0180 | 0.0180 | 0.0228 | 0.0260 | 0.0260 | 0.0260 |
| [fine_lobes 47/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/51f3606a834739a8/block.json) | 0.0992 | 0.0774 | 0.0769 | 0.0992 | 0.0828 | 0.0808 | 0.0808 |
| [fine_lobes 47/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/51f3606a834739a8/block.json) | 0.1018 | 0.0972 | 0.0978 | 0.1018 | 0.0953 | 0.0961 | 0.0961 |
| [smooth 48/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/72852b971ba1041a/block.json) | 0.0076 | 0.2532 ∗ | 0.2646 ∗ | 0.0076 | 0.0087 | 0.0114 | 0.0078 |
| [smooth 48/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/72852b971ba1041a/block.json) | 0.0083 | 0.0078 | 0.0078 | 0.0083 | 0.0093 | 0.0095 | 0.0087 |
| [concave_star 49/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/da38e7de8ea50054/block.json) | 0.1401 | 0.1359 | 0.1433 | 0.1124 | 0.1504 | 0.3031 ∗ | 0.1504 |
| [concave_star 49/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/da38e7de8ea50054/block.json) | 0.1137 | 0.1475 | 0.1485 | 0.1113 | 0.1158 | 0.1293 | 0.1158 |
| [narrow_notch 50/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/a9bee45b54597741/block.json) | 0.0173 | 0.0204 | 0.0230 | 0.0205 | 0.0171 | 0.0170 | 0.0170 |
| [narrow_notch 50/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/a9bee45b54597741/block.json) | 0.0210 | 0.0209 | 0.0184 | 0.0184 | 0.0158 | 0.0157 | 0.0157 |
| [fine_lobes 51/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/95a9dba3235a0659/block.json) | 0.0831 | 0.0830 | 0.0831 | 0.0831 | 0.0838 | 0.0839 | 0.0839 |
| [fine_lobes 51/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/95a9dba3235a0659/block.json) | 0.0801 | 0.0802 | 0.0798 | 0.0801 | 0.0812 | 0.0814 | 0.0814 |
| [smooth 52/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/d2c81ee94e42ad84/block.json) | 0.0206 | 0.0151 | 0.0128 | 0.0127 | 0.0134 | 0.0135 | 0.0135 |
| [smooth 52/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/d2c81ee94e42ad84/block.json) | 0.0213 | 0.0215 | 0.0104 | 0.0148 | 0.0158 | 0.0158 | 0.0158 |
| [concave_star 53/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/4e0c8de1ed66c0e8/block.json) | 0.0311 | 0.0312 | 0.0312 | 0.0290 | 0.0994 | 0.0272 | 0.0272 |
| [concave_star 53/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/4e0c8de1ed66c0e8/block.json) | 0.1264 | 0.0256 | 0.0256 | 0.1264 | 0.0940 | 0.0931 | 0.0931 |
| [narrow_notch 54/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/c15a97175017433a/block.json) | 0.0236 | 0.0303 | 0.0303 | 0.0236 | 0.0309 | 0.0309 | 0.0309 |
| [narrow_notch 54/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/c15a97175017433a/block.json) | 0.0302 | 0.0233 | 0.0233 | 0.0302 | 0.0231 | 0.0231 | 0.0231 |
| [fine_lobes 55/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f5afd529a94e9059/block.json) | 0.0933 | 0.0968 | 0.1004 | 0.1018 | 0.1058 | 0.1060 | 0.1060 |
| [fine_lobes 55/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f5afd529a94e9059/block.json) | 0.1063 | 0.1089 | 0.1103 | 0.1172 | 0.1189 | 0.1185 | 0.1185 |
| [smooth 56/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/4011bde9c2e941fc/block.json) | 0.0153 | 0.0150 | 0.0258 | 0.0258 | 0.0259 | 0.0257 | 0.0257 |
| [smooth 56/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/4011bde9c2e941fc/block.json) | 0.0183 | 0.0222 | 0.0150 | 0.0153 | 0.0163 | 0.0163 | 0.0163 |
| [concave_star 57/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/656f61c63a338a2f/block.json) | 0.0241 | 0.0300 | 0.0320 | 0.0306 | 0.0310 | 0.0334 | 0.0306 |
| [concave_star 57/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/656f61c63a338a2f/block.json) | 0.0305 | 0.0300 | 0.0331 | 0.0307 | 0.0301 | 0.0296 | 0.0296 |
| [narrow_notch 58/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/083cc360fc3ffd51/block.json) | 0.0140 | 0.0137 | 0.0137 | 0.0136 | 0.0125 | 0.0143 | 0.0126 |
| [narrow_notch 58/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/083cc360fc3ffd51/block.json) | 0.0128 | 0.0123 | 0.0123 | 0.0128 | 0.0163 | 0.0135 | 0.0125 |
| [fine_lobes 59/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5a353bc44069fc8a/block.json) | 0.0871 | 0.0840 | 0.0840 | 0.0871 | 0.0878 | 0.0863 | 0.0877 |
| [fine_lobes 59/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/5a353bc44069fc8a/block.json) | 0.0868 | 0.0879 | 0.0891 | 0.0868 | 0.0838 | 0.0841 | 0.0841 |
| [smooth 60/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f5e1e7a672d50b1a/block.json) | 0.0103 | 0.0063 | 0.0060 | 0.0103 | 0.0055 | 0.0055 | 0.0055 |
| [smooth 60/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f5e1e7a672d50b1a/block.json) | 0.0099 | 0.0085 | 0.0087 | 0.0099 | 0.0070 | 0.0069 | 0.0069 |
| [concave_star 61/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/fbc4b9aa1eb088ab/block.json) | 0.1278 | 0.0373 | 0.0373 | 0.0470 | 0.0381 | 0.0322 | 0.0391 |
| [concave_star 61/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/fbc4b9aa1eb088ab/block.json) | 0.0301 | 0.0362 | 0.0323 | 0.0380 | 0.0370 | 0.0370 | 0.0370 |
| [narrow_notch 62/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f4ffb630bfd3e68e/block.json) | 0.0250 | 0.0189 | 0.0189 | 0.0250 | 0.0279 | 0.0279 | 0.0279 |
| [narrow_notch 62/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f4ffb630bfd3e68e/block.json) | 0.0277 | 0.0305 | 0.0305 | 0.0277 | 0.0223 | 0.0223 | 0.0223 |
| [fine_lobes 63/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/47a1e3cb9c872ed7/block.json) | 0.0681 | 0.0675 | 0.0658 | 0.0681 | 0.0691 | 0.0690 | 0.0690 |
| [fine_lobes 63/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/47a1e3cb9c872ed7/block.json) | 0.0707 | 0.0710 | 0.0710 | 0.0707 | 0.0679 | 0.0678 | 0.0678 |
| [smooth 64/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/990f3b96504b21ba/block.json) | 0.0162 | 0.0148 | 0.0164 | 0.0167 | 0.0157 | 0.0158 | 0.0158 |
| [smooth 64/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/990f3b96504b21ba/block.json) | 0.0164 | 0.0145 | 0.0108 | 0.0108 | 0.0121 | 0.0121 | 0.0121 |
| [concave_star 65/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5a818d83b0ea9c8d/block.json) | 0.0358 | 0.0354 | 0.0354 | 0.0368 | 0.3020 ∗ | 0.3020 ∗ | 0.3020 ∗ |
| [concave_star 65/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/5a818d83b0ea9c8d/block.json) | 0.0320 | 0.0331 | 0.0244 | 0.0244 | 0.0254 | 0.0254 | 0.0254 |
| [narrow_notch 66/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b6c8c7ee10763d96/block.json) | 0.0129 | 0.0226 | 0.0158 | 0.0171 | 0.0147 | 0.0147 | 0.0147 |
| [narrow_notch 66/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b6c8c7ee10763d96/block.json) | 0.0126 | 0.0208 | 0.0190 | 0.0191 | 0.0220 | 0.0220 | 0.0220 |
| [fine_lobes 67/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/ed0d72f5ef40ee99/block.json) | 0.0437 | 0.0564 | 0.0485 | 0.0420 | 0.0444 | 0.0450 | 0.0392 |
| [fine_lobes 67/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/ed0d72f5ef40ee99/block.json) | 0.0492 | 0.0956 | 0.0415 | 0.0432 | 0.0474 | 0.0474 | 0.0474 |
| [smooth 68/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/6ee42502d7b9326b/block.json) | 0.0273 | 0.0272 | 0.0273 | 0.0273 | 0.0231 | 0.0231 | 0.0231 |
| [smooth 68/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/6ee42502d7b9326b/block.json) | 0.0162 | 0.0162 | 0.0163 | 0.0162 | 0.0174 | 0.0174 | 0.0174 |
| [concave_star 69/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/1c43c74d6284d733/block.json) | 0.0249 | 0.0299 | 0.0276 | 0.0249 | 0.0315 | 0.0270 | 0.0315 |
| [concave_star 69/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/1c43c74d6284d733/block.json) | 0.0256 | 0.0228 | 0.0243 | 0.0269 | 0.0243 | 0.0243 | 0.0243 |
| [narrow_notch 70/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7d760c027e4e6f6c/block.json) | 0.0157 | 0.0168 | 0.0168 | 0.0157 | 0.0140 | 0.0182 | 0.0182 |
| [narrow_notch 70/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7d760c027e4e6f6c/block.json) | 0.0147 | 0.0142 | 0.0159 | 0.0147 | 0.0114 | 0.0116 | 0.0116 |
| [fine_lobes 71/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/0f6ba2101312502b/block.json) | 0.1293 | 0.1091 | 0.1049 | 0.0991 | 0.1085 | 0.1115 | 0.1115 |
| [fine_lobes 71/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0f6ba2101312502b/block.json) | 0.1184 | 0.1127 | 0.1149 | 0.1097 | 0.1047 | 0.1050 | 0.1050 |
| [smooth 72/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b6a97bae8ae4e55c/block.json) | 0.0155 | 0.0185 | 0.0138 | 0.0138 | 0.0137 | 0.0137 | 0.0137 |
| [smooth 72/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b6a97bae8ae4e55c/block.json) | 0.0239 | 0.0190 | 0.0218 | 0.0328 | 0.0230 | 0.0230 | 0.0230 |
| [concave_star 73/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f2b0819bbcfa8355/block.json) | 0.0281 | 0.0276 | 0.0276 | 0.0281 | 0.0274 | 0.0274 | 0.0274 |
| [concave_star 73/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f2b0819bbcfa8355/block.json) | 0.0241 | 0.0220 | 0.0220 | 0.0241 | 0.0214 | 0.0214 | 0.0214 |
| [narrow_notch 74/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/28d273a8d3fd1f0b/block.json) | 0.0224 | 0.0274 | 0.0219 | 0.0241 | 0.0180 | 0.0169 | 0.0169 |
| [narrow_notch 74/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/28d273a8d3fd1f0b/block.json) | 0.0203 | 0.0194 | 0.0210 | 0.0223 | 0.0242 | 0.0175 | 0.0175 |
| [fine_lobes 75/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f9e8fd5d828a6842/block.json) | 0.0706 | 0.0731 | 0.0708 | 0.0706 | 0.0710 | 0.0712 | 0.0712 |
| [fine_lobes 75/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f9e8fd5d828a6842/block.json) | 0.0670 | 0.0714 | 0.0624 | 0.0670 | 0.0730 | 0.0712 | 0.0712 |
| [smooth 76/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/dc8248a221befdbc/block.json) | 0.0087 | 0.0071 | 0.0071 | 0.0087 | 0.0088 | 0.0168 | 0.0076 |
| [smooth 76/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/dc8248a221befdbc/block.json) | 0.0064 | 0.0063 | 0.0062 | 0.0064 | 0.0068 | 0.0102 | 0.0102 |
| [concave_star 77/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/03862eb7d4c2b79f/block.json) | 0.0244 | 0.0207 | 0.0275 | 0.0244 | 0.0254 | 0.0371 | 0.0252 |
| [concave_star 77/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/03862eb7d4c2b79f/block.json) | 0.0238 | 0.0263 | 0.0263 | 0.0238 | 0.0872 | 0.0184 | 0.0229 |
| [narrow_notch 78/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/1a35812fa6ee8f95/block.json) | 0.0220 | 0.0205 | 0.0187 | 0.0220 | 0.0213 | 0.0169 | 0.0169 |
| [narrow_notch 78/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/1a35812fa6ee8f95/block.json) | 0.0152 | 0.0174 | 0.0159 | 0.0152 | 0.0120 | 0.0248 | 0.0248 |
| [fine_lobes 79/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2f2cf9eafca73a56/block.json) | 0.0760 | 0.8721 ∗ | 0.8169 ∗ | 0.0760 | 0.0705 | 0.0675 | 0.0675 |
| [fine_lobes 79/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2f2cf9eafca73a56/block.json) | 0.0657 | 0.8392 ∗ | 0.8280 ∗ | 0.0657 | 0.0639 | 0.0738 | 0.0738 |
| [smooth 80/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/3f00ad41b81787a1/block.json) | 0.0176 | 0.0157 | 0.0097 | 0.0135 | 0.0120 | 0.0099 | 0.0119 |
| [smooth 80/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/3f00ad41b81787a1/block.json) | 0.0140 | 0.0138 | 0.0161 | 0.0119 | 0.0110 | 0.0165 | 0.0110 |
| [concave_star 81/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b3b81524646164ab/block.json) | 0.0401 | 0.0352 | 0.0294 | 0.0401 | 0.0243 | 0.0245 | 0.0217 |
| [concave_star 81/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b3b81524646164ab/block.json) | 0.0230 | 0.0257 | 0.0307 | 0.0230 | 0.0222 | 0.0218 | 0.0206 |
| [narrow_notch 82/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7876ea6b90780d99/block.json) | 0.0143 | 0.3732 ∗ | 0.0665 | 0.0168 | 0.0138 | 0.0130 | 0.0130 |
| [narrow_notch 82/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7876ea6b90780d99/block.json) | 0.0126 | 0.5648 ∗ | 0.1102 | 0.0128 | 0.0124 | 0.0233 | 0.0139 |
| [fine_lobes 83/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/999644cce0b2753c/block.json) | 0.1474 | 0.1408 | 0.1350 | 0.1474 | 0.1478 | 0.1346 | 0.1346 |
| [fine_lobes 83/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/999644cce0b2753c/block.json) | 0.1483 | 0.1421 | 0.1421 | 0.1483 | 0.1438 | 0.0594 | 0.0594 |
| [smooth 84/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/51b36dc49037a610/block.json) | 0.0150 | 0.0113 | 0.0195 | 0.0216 | 0.0201 | 0.0155 | 0.0200 |
| [smooth 84/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/51b36dc49037a610/block.json) | 0.0167 | 0.0144 | 0.0147 | 0.0081 | 0.0107 | 0.0165 | 0.0165 |
| [concave_star 85/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/cecbb7ad0c33b57c/block.json) | 0.2254 | 0.1442 | 0.1442 | 0.2254 | 0.1128 | 0.1338 | 0.1338 |
| [concave_star 85/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/cecbb7ad0c33b57c/block.json) | 0.2305 | 0.1293 | 0.1293 | 0.2305 | 0.2288 | 0.1338 | 0.1338 |
| [narrow_notch 86/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/8d64951d5bf43356/block.json) | 0.0117 | 0.0110 | 0.0107 | 0.0118 | 0.0113 | 0.0111 | 0.0111 |
| [narrow_notch 86/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/8d64951d5bf43356/block.json) | 0.0204 | 0.0130 | 0.0285 | 0.0231 | 0.0187 | 0.0187 | 0.0187 |
| [fine_lobes 87/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f1b2df51ce347adc/block.json) | 0.1148 | 0.2420 | 0.1721 | 0.0762 | 0.1163 | 0.6755 ∗ | 0.1295 |
| [fine_lobes 87/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f1b2df51ce347adc/block.json) | 0.7226 ∗ | 0.4894 ∗ | 0.3199 ∗ | 0.4222 ∗ | 0.0817 | 0.7592 ∗ | 0.7326 ∗ |
| [smooth 88/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/90bbaba66eb8b909/block.json) | 0.0077 | 0.0077 | 0.0077 | 0.0077 | 0.0080 | 0.0079 | 0.0079 |
| [smooth 88/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/90bbaba66eb8b909/block.json) | 0.0103 | 0.0106 | 0.0105 | 0.0103 | 0.0096 | 0.0096 | 0.0096 |
| [concave_star 89/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/05d20c7c0787676a/block.json) | 0.3706 ∗ | 0.0164 | 0.2216 | 0.0317 | 0.0322 | 0.0257 | 0.0171 |
| [concave_star 89/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/05d20c7c0787676a/block.json) | 0.3719 ∗ | 0.0205 | 0.0205 | 0.0303 | 0.2390 | 0.0262 | 0.0956 |
| [narrow_notch 90/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/ac2922bff6a5518a/block.json) | 0.0152 | 0.0157 | 0.0157 | 0.0152 | 0.0148 | 0.0151 | 0.0151 |
| [narrow_notch 90/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/ac2922bff6a5518a/block.json) | 0.0145 | 0.0160 | 0.0161 | 0.0145 | 0.0180 | 0.0189 | 0.0189 |
| [fine_lobes 91/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/819f44f30d15cd7a/block.json) | 0.0655 | 0.0697 | 0.0699 | 0.0666 | 0.0698 | 0.0698 | 0.0698 |
| [fine_lobes 91/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/819f44f30d15cd7a/block.json) | 0.0725 | 0.0748 | 0.0667 | 0.0635 | 0.0698 | 0.0698 | 0.0698 |
| [smooth 92/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/89107ba58ef09f17/block.json) | 0.0208 | 0.0208 | 0.0208 | 0.0208 | 0.0174 | 0.0174 | 0.0174 |
| [smooth 92/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/89107ba58ef09f17/block.json) | 0.0202 | 0.0202 | 0.0202 | 0.0202 | 0.0190 | 0.0175 | 0.0190 |
| [concave_star 93/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/22fee51856a9dce9/block.json) | 0.1747 | 0.1542 | 0.1562 | 0.1361 | 0.1463 | 0.1463 | 0.1463 |
| [concave_star 93/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22fee51856a9dce9/block.json) | 0.3593 ∗ | 0.2904 ∗ | 0.4168 ∗ | 0.3593 ∗ | 0.3558 ∗ | 0.1365 | 0.3558 ∗ |
| [narrow_notch 94/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f3e373c56a1a1cbe/block.json) | 0.0154 | 0.2559 ∗ | 0.0121 | 0.0154 | 0.0146 | 0.0138 | 0.0138 |
| [narrow_notch 94/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f3e373c56a1a1cbe/block.json) | 0.0085 | 0.0786 | 0.1369 | 0.0085 | 0.0096 | 0.0373 | 0.0373 |
| [fine_lobes 95/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/6ad4509f4bffb5fe/block.json) | 0.0736 | 0.0798 | 0.0917 | 0.0919 | 0.0906 | 0.0908 | 0.0908 |
| [fine_lobes 95/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/6ad4509f4bffb5fe/block.json) | 0.0791 | 0.0787 | 0.0864 | 0.0913 | 0.0898 | 0.0895 | 0.0895 |
| [smooth 96/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f355d3e27215f4b3/block.json) | 0.0074 | 0.0063 | 0.0098 | 0.0074 | 0.0068 | 0.0067 | 0.0067 |
| [smooth 96/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f355d3e27215f4b3/block.json) | 0.0064 | 0.0071 | 0.0076 | 0.0064 | 0.0049 | 0.0050 | 0.0050 |
| [concave_star 97/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b22116810447d1a4/block.json) | 0.1972 | 0.2252 | 0.2330 | 0.1972 | 0.1188 | 0.3609 ∗ | 0.3609 ∗ |
| [concave_star 97/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b22116810447d1a4/block.json) | 0.2281 | 0.2234 | 0.4084 ∗ | 0.2281 | 0.1628 | 0.1513 | 0.1513 |
| [narrow_notch 98/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/addccfae86ac7cb2/block.json) | 0.0204 | 0.0206 | 0.0206 | 0.0265 | 0.0241 | 0.0241 | 0.0241 |
| [narrow_notch 98/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/addccfae86ac7cb2/block.json) | 0.0216 | 0.0194 | 0.0194 | 0.0185 | 0.0199 | 0.0205 | 0.0199 |
| [fine_lobes 99/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/6609557c90783f46/block.json) | 0.0430 | 0.0410 | 0.0548 | 0.0430 | 0.0453 | 0.0450 | 0.0450 |
| [fine_lobes 99/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/6609557c90783f46/block.json) | 0.0398 | 0.0410 | 0.0410 | 0.0398 | 0.0426 | 0.0449 | 0.0429 |
| [smooth 100/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e1af59ab8e4219c8/block.json) | 0.0181 | 0.0247 | 0.0162 | 0.0181 | 0.0117 | 0.0107 | 0.0117 |
| [smooth 100/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/e1af59ab8e4219c8/block.json) | 0.0194 | 0.0214 | 0.0112 | 0.0194 | 0.0182 | 0.0182 | 0.0182 |
| [concave_star 101/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/0acf072b9dde9185/block.json) | 0.0338 | 0.0305 | 0.0305 | 0.0338 | 0.0373 | 0.0354 | 0.0373 |
| [concave_star 101/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0acf072b9dde9185/block.json) | 0.0431 | 0.0430 | 0.0430 | 0.0431 | 0.0494 | 0.0501 | 0.0494 |
| [narrow_notch 102/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/af5fa3d025696327/block.json) | 0.0140 | 0.3505 ∗ | 0.0821 | 0.0140 | 0.0181 | 0.0144 | 0.0144 |
| [narrow_notch 102/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/af5fa3d025696327/block.json) | 0.0172 | 0.4527 ∗ | 0.0152 | 0.0172 | 0.0179 | 0.0124 | 0.0182 |
| [fine_lobes 103/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/94aba0dceffbf3a1/block.json) | 0.0907 | 0.0878 | 0.0847 | 0.0942 | 0.0900 | 0.0894 | 0.0894 |
| [fine_lobes 103/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/94aba0dceffbf3a1/block.json) | 0.0919 | 0.0915 | 0.0831 | 0.0925 | 0.0885 | 0.0880 | 0.0880 |
| [smooth 104/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5932a7290d9ac755/block.json) | 0.0134 | 0.0095 | 0.0124 | 0.0119 | 0.0115 | 0.0127 | 0.0115 |
| [smooth 104/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/5932a7290d9ac755/block.json) | 0.0201 | 0.0201 | 0.0156 | 0.0156 | 0.0190 | 0.0191 | 0.0191 |
| [concave_star 105/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/3b7a272016db5825/block.json) | 0.0482 | 0.0531 | 0.0537 | 0.0482 | 0.0529 | 0.0529 | 0.0529 |
| [concave_star 105/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/3b7a272016db5825/block.json) | 0.0559 | 0.0354 | 0.0340 | 0.0559 | 0.0517 | 0.0517 | 0.0517 |
| [narrow_notch 106/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/0da8da9a2c4477d3/block.json) | 0.0190 | 0.0153 | 0.0153 | 0.0190 | 0.0143 | 0.2061 ∗ | 0.0108 |
| [narrow_notch 106/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0da8da9a2c4477d3/block.json) | 0.6187 ∗ | 0.0165 | 0.1194 | 0.0394 | 0.0176 | 0.0180 | 0.0180 |
| [fine_lobes 107/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/65fbdebf0fa09b6a/block.json) | 0.0311 | 0.0339 | 0.0316 | 0.0281 | 0.0283 | 0.0315 | 0.0315 |
| [fine_lobes 107/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/65fbdebf0fa09b6a/block.json) | 0.0250 | 0.0387 | 0.0303 | 0.0237 | 0.0256 | 0.0340 | 0.0260 |
| [smooth 108/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/0f77598c8c7e3866/block.json) | 0.0160 | 0.0222 | 0.0223 | 0.0160 | 0.0297 | 0.0297 | 0.0297 |
| [smooth 108/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0f77598c8c7e3866/block.json) | 0.0227 | 0.0267 | 0.0265 | 0.0227 | 0.0199 | 0.0200 | 0.0200 |
| [concave_star 109/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e101df7a3b696f11/block.json) | 0.0219 | 0.0169 | 0.0169 | 0.0219 | 0.0187 | 0.0270 | 0.0253 |
| [concave_star 109/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/e101df7a3b696f11/block.json) | 0.0206 | 0.0153 | 0.0153 | 0.0206 | 0.0205 | 0.0160 | 0.0238 |
| [narrow_notch 110/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/811243ff6621ab24/block.json) | 0.0127 | 0.3817 ∗ | 0.4042 ∗ | 0.0171 | 0.0211 | 0.6136 ∗ | 0.1008 |
| [narrow_notch 110/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/811243ff6621ab24/block.json) | 0.0118 | 0.2205 | 0.2828 ∗ | 0.0085 | 0.0133 | 0.6118 ∗ | 0.6118 ∗ |
| [fine_lobes 111/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e514fc9faaed2df7/block.json) | 0.0774 | 0.9042 ∗ | 0.9043 ∗ | 0.0774 | 0.0777 | 0.0778 | 0.0778 |
| [fine_lobes 111/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/e514fc9faaed2df7/block.json) | 0.0787 | 0.0765 | 0.0784 | 0.0787 | 0.0798 | 0.0798 | 0.0798 |
| [smooth 112/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/4633dd3863fa355d/block.json) | 0.0249 | 0.0149 | 0.0149 | 0.0149 | 0.0156 | 0.0156 | 0.0156 |
| [smooth 112/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/4633dd3863fa355d/block.json) | 0.0124 | 0.0122 | 0.0161 | 0.0161 | 0.0168 | 0.0170 | 0.0170 |
| [concave_star 113/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/f87b4b23a2760f3f/block.json) | 0.0296 | 0.0321 | 0.0328 | 0.0312 | 0.0275 | 0.0275 | 0.0275 |
| [concave_star 113/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/f87b4b23a2760f3f/block.json) | 0.0177 | 0.0219 | 0.0263 | 0.0301 | 0.0207 | 0.0216 | 0.0216 |
| [narrow_notch 114/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/a7ebeac7d3ec03af/block.json) | 0.0151 | 0.0154 | 0.0198 | 0.0151 | 0.0173 | 0.0171 | 0.0171 |
| [narrow_notch 114/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/a7ebeac7d3ec03af/block.json) | 0.0096 | 0.0118 | 0.0115 | 0.0096 | 0.0133 | 0.0137 | 0.0137 |
| [fine_lobes 115/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/9fe6bc3140e665ea/block.json) | 0.0461 | 0.0468 | 0.0455 | 0.0460 | 0.0441 | 0.0388 | 0.0388 |
| [fine_lobes 115/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/9fe6bc3140e665ea/block.json) | 0.0467 | 0.0442 | 0.0408 | 0.0408 | 0.0411 | 0.0410 | 0.0410 |
| [smooth 116/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/9e872b903e8395af/block.json) | 0.0249 | 0.0154 | 0.0185 | 0.0191 | 0.0169 | 0.0169 | 0.0169 |
| [smooth 116/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/9e872b903e8395af/block.json) | 0.0182 | 0.0165 | 0.0174 | 0.0166 | 0.0128 | 0.0128 | 0.0128 |
| [concave_star 117/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/42478d496e442a49/block.json) | 0.0211 | 0.0282 | 0.0275 | 0.0211 | 0.0244 | 0.0260 | 0.0268 |
| [concave_star 117/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/42478d496e442a49/block.json) | 0.0263 | 0.0239 | 0.1114 | 0.0284 | 0.0294 | 0.0276 | 0.0276 |
| [narrow_notch 118/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/79fa79c5191a8773/block.json) | 0.0138 | 0.0158 | 0.0158 | 0.0138 | 0.0217 | 0.0172 | 0.0215 |
| [narrow_notch 118/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/79fa79c5191a8773/block.json) | 0.0220 | 0.0328 | 0.0328 | 0.0193 | 0.0148 | 0.0152 | 0.0152 |
| [fine_lobes 119/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7f0f23f04535a71b/block.json) | 0.0374 | 0.0312 | 0.0325 | 0.0374 | 0.0376 | 0.0376 | 0.0376 |
| [fine_lobes 119/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7f0f23f04535a71b/block.json) | 0.0326 | 0.0319 | 0.0643 | 0.0326 | 0.0334 | 0.0353 | 0.0353 |
| [smooth 120/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/dbd0cb0a5e187b3e/block.json) | 0.0135 | 0.0111 | 0.0116 | 0.0111 | 0.0142 | 0.0144 | 0.0144 |
| [smooth 120/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/dbd0cb0a5e187b3e/block.json) | 0.0112 | 0.0198 | 0.0208 | 0.0152 | 0.0205 | 0.0205 | 0.0205 |
| [concave_star 121/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/6c99614ead1077d5/block.json) | 0.0297 | 0.0334 | 0.0334 | 0.0297 | 0.0777 | 0.0316 | 0.0777 |
| [concave_star 121/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/6c99614ead1077d5/block.json) | 0.0292 | 0.0241 | 0.0241 | 0.0292 | 0.0252 | 0.0289 | 0.0252 |
| [narrow_notch 122/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/71f8d48bc9c353e3/block.json) | 0.0075 | 0.4022 ∗ | 0.1217 | 0.0075 | 0.0064 | 0.0065 | 0.0065 |
| [narrow_notch 122/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/71f8d48bc9c353e3/block.json) | 0.0119 | 0.4644 ∗ | 0.0413 | 0.0119 | 0.0126 | 0.0144 | 0.0144 |
| [fine_lobes 123/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/c4a28b6339df0ead/block.json) | 0.0261 | 0.0255 | 0.0323 | 0.0261 | 0.0280 | 0.0253 | 0.0280 |
| [fine_lobes 123/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/c4a28b6339df0ead/block.json) | 0.0285 | 0.0280 | 0.0348 | 0.0285 | 0.0289 | 0.0303 | 0.0303 |
| [smooth 124/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/385a8ac8ca4b760a/block.json) | 0.0056 | 0.0048 | 0.0047 | 0.0056 | 0.0068 | 0.0063 | 0.0063 |
| [smooth 124/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/385a8ac8ca4b760a/block.json) | 0.0067 | 0.0061 | 0.0061 | 0.0067 | 0.0059 | 0.0059 | 0.0059 |
| [concave_star 125/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/d8e26b8a4794f487/block.json) | 0.0222 | 0.0248 | 0.0306 | 0.0289 | 0.0314 | 0.0278 | 0.0278 |
| [concave_star 125/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/d8e26b8a4794f487/block.json) | 0.0227 | 0.0262 | 0.0306 | 0.0258 | 0.0292 | 0.0284 | 0.0284 |
| [narrow_notch 126/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/33c46cd269114260/block.json) | 0.0180 | 0.0228 | 0.0168 | 0.0176 | 0.0196 | 0.0196 | 0.0196 |
| [narrow_notch 126/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/33c46cd269114260/block.json) | 0.0208 | 0.0209 | 0.0289 | 0.0233 | 0.0225 | 0.0227 | 0.0216 |
| [fine_lobes 127/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/341eb7a4fa37c82e/block.json) | 0.0338 | 0.0426 | 0.0263 | 0.0284 | 0.0289 | 0.0359 | 0.0286 |
| [fine_lobes 127/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/341eb7a4fa37c82e/block.json) | 0.0453 | 0.0466 | 0.0270 | 0.0256 | 0.0278 | 0.0437 | 0.0278 |
| [smooth 128/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2370c031520f4bdf/block.json) | 0.0083 | 0.5493 ∗ | 0.0099 | 0.0083 | 0.0069 | 0.0054 | 0.0069 |
| [smooth 128/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2370c031520f4bdf/block.json) | 0.0105 | 0.7138 ∗ | 0.5038 ∗ | 0.0105 | 0.0112 | 0.0138 | 0.0138 |
| [concave_star 129/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/0bca24b15de9961f/block.json) | 0.0201 | 0.0217 | 0.0317 | 0.0421 | 0.0428 | 0.0431 | 0.0313 |
| [concave_star 129/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/0bca24b15de9961f/block.json) | 0.0365 | 0.0424 | 0.0460 | 0.0451 | 0.0489 | 0.0446 | 0.0446 |
| [narrow_notch 130/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/660da3c268c9ae62/block.json) | 0.0152 | 0.0163 | 0.0165 | 0.0167 | 0.0183 | 0.0182 | 0.0182 |
| [narrow_notch 130/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/660da3c268c9ae62/block.json) | 0.0168 | 0.0149 | 0.0304 | 0.0127 | 0.0148 | 0.0148 | 0.0148 |
| [fine_lobes 131/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/6fa0fbdcf1d2b708/block.json) | 0.0926 | 0.0903 | 0.0991 | 0.0975 | 0.0976 | 0.0973 | 0.0973 |
| [fine_lobes 131/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/6fa0fbdcf1d2b708/block.json) | 0.0902 | 0.0906 | 0.0871 | 0.0886 | 0.0885 | 0.0884 | 0.0884 |
| [smooth 132/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/bdf9a15423832db9/block.json) | 0.0072 | 0.0064 | 0.0064 | 0.0072 | 0.0091 | 0.0090 | 0.0090 |
| [smooth 132/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/bdf9a15423832db9/block.json) | 0.0093 | 0.0093 | 0.0093 | 0.0093 | 0.0070 | 0.0070 | 0.0070 |
| [concave_star 133/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/db0ef2a9ba0db067/block.json) | 0.0327 | 0.0344 | 0.0294 | 0.0327 | 0.0243 | 0.0222 | 0.0222 |
| [concave_star 133/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/db0ef2a9ba0db067/block.json) | 0.0290 | 0.0334 | 0.0193 | 0.0290 | 0.0227 | 0.0188 | 0.0188 |
| [narrow_notch 134/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/ff8883d0ca25c7bd/block.json) | 0.0164 | 0.0211 | 0.0209 | 0.0158 | 0.0183 | 0.0186 | 0.0186 |
| [narrow_notch 134/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/ff8883d0ca25c7bd/block.json) | 0.0274 | 0.0334 | 0.0239 | 0.0213 | 0.0167 | 0.0241 | 0.0241 |
| [fine_lobes 135/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b58c95d7b11f7292/block.json) | 0.0679 | 0.0601 | 0.0601 | 0.0679 | 0.0695 | 0.0743 | 0.0743 |
| [fine_lobes 135/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b58c95d7b11f7292/block.json) | 0.0792 | 0.0692 | 0.0681 | 0.0792 | 0.0755 | 0.0735 | 0.0735 |
| [smooth 136/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/25dfd40bd16af6b2/block.json) | 0.0161 | 0.0102 | 0.0128 | 0.0161 | 0.0113 | 0.0113 | 0.0113 |
| [smooth 136/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/25dfd40bd16af6b2/block.json) | 0.0167 | 0.0317 | 0.0317 | 0.0167 | 0.0204 | 0.0204 | 0.0204 |
| [concave_star 137/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/67adf65c86e50032/block.json) | 0.3442 ∗ | 0.1436 | 0.1436 | 0.3442 ∗ | 0.1715 | 0.1129 | 0.1436 |
| [concave_star 137/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/67adf65c86e50032/block.json) | 0.3461 ∗ | 0.1320 | 0.1397 | 0.3461 ∗ | 0.3280 ∗ | 0.2399 | 0.2399 |
| [narrow_notch 138/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/22f3c722478524d2/block.json) | 0.0140 | 0.0138 | 0.0349 | 0.0172 | 0.0184 | 0.0189 | 0.0189 |
| [narrow_notch 138/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/22f3c722478524d2/block.json) | 0.0187 | 0.0213 | 0.0418 | 0.0360 | 0.0356 | 0.0341 | 0.0341 |
| [fine_lobes 139/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/5837d3026e921c5c/block.json) | 0.0698 | 0.0743 | 0.0853 | 0.0853 | 0.0876 | 0.0868 | 0.0868 |
| [fine_lobes 139/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/5837d3026e921c5c/block.json) | 0.0685 | 0.0655 | 0.0846 | 0.0874 | 0.0885 | 0.0884 | 0.0884 |
| [smooth 140/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e5efd2d6890c891e/block.json) | 0.0059 | 0.0054 | 0.0054 | 0.0059 | 0.0062 | 0.0062 | 0.0062 |
| [smooth 140/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/e5efd2d6890c891e/block.json) | 0.0121 | 0.0109 | 0.0109 | 0.0121 | 0.0116 | 0.0116 | 0.0116 |
| [concave_star 141/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/fd149a818f81eb88/block.json) | 0.0246 | 0.0180 | 0.0224 | 0.0274 | 0.0279 | 0.0283 | 0.0283 |
| [concave_star 141/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/fd149a818f81eb88/block.json) | 0.0147 | 0.0268 | 0.0215 | 0.0182 | 0.0220 | 0.0221 | 0.0221 |
| [narrow_notch 142/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/d19ea4cf2e91ab60/block.json) | 0.0218 | 0.0168 | 0.0241 | 0.0221 | 0.0195 | 0.0232 | 0.0108 |
| [narrow_notch 142/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/d19ea4cf2e91ab60/block.json) | 0.0114 | 0.0114 | 0.0134 | 0.0111 | 0.0148 | 0.0083 | 0.0120 |
| [fine_lobes 143/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/15e970513cc07638/block.json) | 0.0577 | 0.6832 ∗ | 0.6144 ∗ | 0.0621 | 0.0556 | 0.0751 | 0.0838 |
| [fine_lobes 143/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/15e970513cc07638/block.json) | 0.0590 | 0.0303 | 0.0234 | 0.0616 | 0.6631 ∗ | 0.0778 | 0.0792 |
| [smooth 144/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/a130d0481d1696bc/block.json) | 0.0113 | 0.0164 | 0.0126 | 0.0113 | 0.0112 | 0.0107 | 0.0110 |
| [smooth 144/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/a130d0481d1696bc/block.json) | 0.0094 | 0.0120 | 0.0128 | 0.0094 | 0.0080 | 0.0088 | 0.0088 |
| [concave_star 145/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/8f778d8d9f447903/block.json) | 0.0844 | 0.1076 | 0.0975 | 0.0844 | 0.0859 | 0.0859 | 0.0859 |
| [concave_star 145/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/8f778d8d9f447903/block.json) | 0.0920 | 0.0883 | 0.1669 | 0.0920 | 0.0988 | 0.0988 | 0.0988 |
| [narrow_notch 146/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/c4faa85319048b19/block.json) | 0.0199 | 0.0190 | 0.0190 | 0.0199 | 0.0200 | 0.0200 | 0.0190 |
| [narrow_notch 146/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/c4faa85319048b19/block.json) | 0.0110 | 0.0108 | 0.0119 | 0.0110 | 0.0098 | 0.0112 | 0.0112 |
| [fine_lobes 147/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e0005bd6b39eeada/block.json) | 0.0720 | 0.0759 | 0.0679 | 0.0669 | 0.0672 | 0.0654 | 0.0654 |
| [fine_lobes 147/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/e0005bd6b39eeada/block.json) | 0.0849 | 0.0810 | 0.0812 | 0.0754 | 0.0724 | 0.0697 | 0.0730 |
| [smooth 148/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2cd1ce1c1860fdbd/block.json) | 0.0103 | 0.0090 | 0.0090 | 0.0144 | 0.0167 | 0.0170 | 0.0136 |
| [smooth 148/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2cd1ce1c1860fdbd/block.json) | 0.0161 | 0.0123 | 0.0114 | 0.0161 | 0.0143 | 0.0113 | 0.0139 |
| [concave_star 149/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/abccce86b48aab57/block.json) | 0.0161 | 0.3732 ∗ | 0.6001 ∗ | 0.0264 | 0.0321 | 0.1069 | 0.1752 |
| [concave_star 149/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/abccce86b48aab57/block.json) | 0.0216 | 0.5747 ∗ | 0.4658 ∗ | 0.0333 | 0.4422 ∗ | 0.2923 ∗ | 0.2918 ∗ |
| [narrow_notch 150/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/7ef2ff28dbed81e4/block.json) | 0.0238 | 0.0266 | 0.0173 | 0.0202 | 0.0226 | 0.0219 | 0.0219 |
| [narrow_notch 150/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/7ef2ff28dbed81e4/block.json) | 0.0237 | 0.0334 | 0.0308 | 0.0352 | 0.0296 | 0.0300 | 0.0300 |
| [fine_lobes 151/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/8310b639a0808c0e/block.json) | 0.0786 | 0.0763 | 0.0747 | 0.0777 | 0.0790 | 0.0790 | 0.0790 |
| [fine_lobes 151/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/8310b639a0808c0e/block.json) | 0.0746 | 0.0687 | 0.0744 | 0.0725 | 0.0780 | 0.0780 | 0.0780 |
| [smooth 152/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/b081e5cfc6597934/block.json) | 0.0144 | 0.0140 | 0.0136 | 0.0105 | 0.0108 | 0.0111 | 0.0193 |
| [smooth 152/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/b081e5cfc6597934/block.json) | 0.0134 | 0.0095 | 0.0146 | 0.0148 | 0.0119 | 0.0118 | 0.0110 |
| [concave_star 153/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/359e6fd4dc78b44e/block.json) | 0.0190 | 0.6412 ∗ | 0.6117 ∗ | 0.0190 | 0.0206 | 0.0208 | 0.0208 |
| [concave_star 153/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/359e6fd4dc78b44e/block.json) | 0.0191 | 0.5032 ∗ | 0.5712 ∗ | 0.0184 | 0.0188 | 0.0234 | 0.0194 |
| [narrow_notch 154/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/a9dc1f0b574e58e6/block.json) | 0.0166 | 0.0182 | 0.0182 | 0.0166 | 0.0200 | 0.0199 | 0.0230 |
| [narrow_notch 154/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/a9dc1f0b574e58e6/block.json) | 0.0194 | 0.0215 | 0.0225 | 0.0194 | 0.0218 | 0.0173 | 0.0284 |
| [fine_lobes 155/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/8cf2b305abeea6b5/block.json) | 0.0864 | 0.1052 | 0.1052 | 0.0864 | 0.0990 | 0.0899 | 0.0899 |
| [fine_lobes 155/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/8cf2b305abeea6b5/block.json) | 0.0954 | 0.0984 | 0.1014 | 0.0921 | 0.0965 | 0.0962 | 0.0894 |
| [smooth 156/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/093282b5d9c894ec/block.json) | 0.0094 | 0.0101 | 0.0167 | 0.0094 | 0.0109 | 0.0108 | 0.0108 |
| [smooth 156/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/093282b5d9c894ec/block.json) | 0.0103 | 0.0138 | 0.0138 | 0.0103 | 0.0092 | 0.0092 | 0.0092 |
| [concave_star 157/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/428964ecadac209c/block.json) | 0.0472 | 0.0650 | 0.0563 | 0.0556 | 0.0574 | 0.0574 | 0.0574 |
| [concave_star 157/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/428964ecadac209c/block.json) | 0.0376 | 0.0307 | 0.1506 | 0.0337 | 0.0351 | 0.0351 | 0.0351 |
| [narrow_notch 158/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/2ae205af69cd3366/block.json) | 0.0195 | 0.0191 | 0.0124 | 0.0127 | 0.0174 | 0.0170 | 0.0170 |
| [narrow_notch 158/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/2ae205af69cd3366/block.json) | 0.0116 | 0.0150 | 0.0141 | 0.0129 | 0.0118 | 0.0171 | 0.0115 |
| [fine_lobes 159/0](../../../../results/joint_inversion/2027-01-01_early_new/draw_0/e695c6140eaf826a/block.json) | 0.0635 | 0.0622 | 0.0565 | 0.0592 | 0.0551 | 0.0545 | 0.0545 |
| [fine_lobes 159/1](../../../../results/joint_inversion/2027-01-01_early_new/draw_1/e695c6140eaf826a/block.json) | 0.0666 | 0.0680 | 0.0595 | 0.0616 | 0.0528 | 0.0527 | 0.0527 |
