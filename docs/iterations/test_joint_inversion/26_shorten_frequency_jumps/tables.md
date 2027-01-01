# 32 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_jump_dev/state.json)

Wall 45.10 s including setup 1.11 s. Peak worker 908 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory, no multiplicity correction. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.06760 | 0.0268 / 0.2047 | 2 / 0 | 0.0081 | 5.74 | 5.00 / 25.00 / 5.00 | 0.4430 | 0.4119 / 0.5902 | 0.4430 / 0.0000 | 133.8 / 2485.5 | 2 / 0 |
| light_five | 0.06740 | 0.0268 / 0.2047 | 2 / 0 | 0.0082 | 5.76 | 5.00 / 25.00 / 5.00 | 0.3348 | 0.3111 / 0.4441 | 0.3348 / 0.0000 | 118.9 / 2198.0 | 0 / 0 |
| direct_five | 0.05789 | 0.0252 / 0.1556 | 2 / 0 | 0.0063 | 4.21 | 5.00 / 25.00 / 5.00 | 0.3282 | 0.3103 / 0.4293 | 0.3282 / 0.0000 | 115.6 / 2131.5 | 0 / 0 |
| early_111 | 0.05084 | 0.0260 / 0.1255 | 1 / 0 | 0.0063 | 3.39 | 5.00 / 25.00 / 9.00 | 0.3582 | 0.3379 / 0.4852 | 0.3162 / 0.0420 | 143.7 / 2456.1 | 0 / 0 |
| jump_111 | 0.05082 | 0.0264 / 0.1232 | 2 / 0 | 0.0054 | 3.40 | 5.00 / 25.00 / 9.00 | 0.3586 | 0.3464 / 0.4698 | 0.3168 / 0.0418 | 142.8 / 2437.3 | 0 / 0 |
| stop_111 | 0.05079 | 0.0260 / 0.1255 | 1 / 0 | 0.0063 | 3.39 | 5.00 / 25.00 / 9.00 | 0.3537 | 0.3251 / 0.4747 | 0.3117 / 0.0420 | 137.8 / 2337.3 | 0 / 0 |
| both_111 | 0.05078 | 0.0264 / 0.1232 | 2 / 0 | 0.0054 | 3.39 | 5.00 / 25.00 / 9.00 | 0.3502 | 0.3135 / 0.4877 | 0.3092 / 0.0411 | 137.1 / 2323.2 | 0 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | light_five | 0.00019 [-0.00000, 0.00057] | 0.3% | 0.00000 [0.00000, 0.00000] | 0.10820 [0.09633, 0.12116] | 24.4% |
| five | direct_five | 0.00971 [-0.00148, 0.02328] | 14.4% | 0.00000 [0.00000, 0.00000] | 0.11482 [0.10116, 0.12946] | 25.9% |
| five | early_111 | 0.01676 [0.00531, 0.03047] | 24.8% | -0.01562 [-0.04688, 0.00000] | 0.08483 [0.06080, 0.11009] | 19.1% |
| five | jump_111 | 0.01677 [0.00547, 0.03057] | 24.8% | 0.00000 [0.00000, 0.00000] | 0.08440 [0.06061, 0.10825] | 19.1% |
| five | stop_111 | 0.01681 [0.00537, 0.03050] | 24.9% | -0.01562 [-0.04688, 0.00000] | 0.08932 [0.06609, 0.11199] | 20.2% |
| five | both_111 | 0.01681 [0.00552, 0.03063] | 24.9% | 0.00000 [0.00000, 0.00000] | 0.09282 [0.07119, 0.11505] | 21.0% |
| light_five | stop_111 | 0.01661 [0.00533, 0.02993] | 24.6% | -0.01562 [-0.04688, 0.00000] | -0.01888 [-0.03462, -0.00374] | -5.6% |
| direct_five | stop_111 | 0.00710 [0.00016, 0.01578] | 12.3% | -0.01562 [-0.04688, 0.00000] | -0.02550 [-0.04433, -0.01052] | -7.8% |
| early_111 | stop_111 | 0.00005 [0.00001, 0.00009] | 0.1% | 0.00000 [0.00000, 0.00000] | 0.00449 [-0.00500, 0.01247] | 1.3% |
| jump_111 | stop_111 | 0.00003 [-0.00189, 0.00188] | 0.1% | -0.01562 [-0.04688, 0.00000] | 0.00492 [-0.00242, 0.01192] | 1.4% |
| both_111 | stop_111 | -0.00001 [-0.00193, 0.00182] | -0.0% | -0.01562 [-0.04688, 0.00000] | -0.00350 [-0.01038, 0.00309] | -1.0% |

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 189.8 | 1033 / 1475 | 65 | 319 / 0 | 19.75 | 64.47 | +0.00022 / 62 | — | 0.716 |
| light_five | 97.8 | 1043 / 1491 | 65 | 320 / 320 | 0.0 | 66.56 | +0.00023 / 63 | — | 0.716 |
| direct_five | 96.1 | 998 / 1422 | 79 | 320 / 320 | 0.0 | 67.63 | +0.00028 / 62 | — | 0.682 |
| early_111 | 94.7 | 1007 / 1395 | 69 | 320 / 320 | 0.0 | 66.3 | -0.00019 / 64 | 118.2 | 0.735 |
| jump_111 | 95.3 | 1001 / 1381 | 69 | 320 / 320 | 0.0 | 67.42 | +0.00047 / 64 | 119.1 | 0.739 |
| stop_111 | 94.8 | 961 / 1319 | 35 | 320 / 320 | 0.0 | 67.81 | -0.00020 / 64 | 118.5 | 0.736 |
| both_111 | 94.9 | 958 / 1308 | 34 | 320 / 320 | 0.0 | 67.36 | +0.00046 / 64 | 118.3 | 0.74 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 170 / 177 | 19 | 0 | 21.84 | 8 | 0 |
| five | 2 | 152 / 213 | 0 | 0 | 31.72 | 0 | 0 |
| five | 3 | 177 / 255 | 0 | 0 | 43.99 | 0 | 0 |
| five | 4 | 166 / 261 | 1 | 0 | 52.79 | 0 | 2 |
| five | 5 | 368 / 569 | 45 | 0 | 95.72 | 19 | 4 |
| stop_111 | 1 | 141 / 150 | 8 | 0 | 17.86 | 4 | 0 |
| stop_111 | 2 | 159 / 221 | 0 | 0 | 26.51 | 0 | 0 |
| stop_111 | 3 | 168 / 235 | 0 | 0 | 34.96 | 0 | 0 |
| stop_111 | 4 | 157 / 222 | 0 | 0 | 40.76 | 0 | 0 |
| stop_111 | 5 | 336 / 491 | 27 | 0 | 87.57 | 27 | 0 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 61 | 33.8 | 120.0 |
| light_five | 0 | 0 | 0 | 63 | 33.8 | 120.0 |
| direct_five | 0 | 0 | 64 | 62 | 33.8 | 120.0 |
| early_111 | 50 | 39 | 62 | 64 | 34.1 | 100.88 |
| jump_111 | 48 | 51 | 63 | 64 | 34.04 | 100.88 |
| stop_111 | 50 | 39 | 62 | 64 | 34.1 | 100.88 |
| both_111 | 48 | 51 | 63 | 64 | 34.04 | 100.88 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/156a53f00c8a4c6b/block.json) | five | typical | 0.041 → 0.012 → 0.033 → 0.033 → 0.016 | 0.61 | 0.0036 | 10 / 13 | 0.2818 | — |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/156a53f00c8a4c6b/block.json) | stop_111 | typical | 0.042 → 0.031 → 0.051 → 0.027 → 0.014 | 0.69 | 0.0045 | 11 / 12 | 0.2084 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.3533 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/aae79ffd16448543/block.json) | light_five | failed  | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.2815 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/aae79ffd16448543/block.json) | direct_five | failed  | 0.280 → 0.279 → 0.320 → 0.348 → 1.000 | 81.81 | 0.0219 | 17 / 35 | 0.3492 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/aae79ffd16448543/block.json) | jump_111 | failed  | 0.280 → 0.279 → 0.300 → 0.322 → 0.278 | 29.20 | 0.0006 | 17 / 26 | 0.348 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/aae79ffd16448543/block.json) | both_111 | failed  | 0.280 → 0.279 → 0.300 → 0.322 → 0.278 | 29.20 | 0.0006 | 17 / 26 | 0.3125 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.3609 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | light_five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.2792 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | direct_five | failed  | 0.280 → 0.280 → 0.361 → 0.351 → 0.366 | 88.57 | 0.0034 | 19 / 35 | 0.2765 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | early_111 | failed  | 0.280 → 0.280 → 0.341 → 0.355 → 0.347 | 121.46 | 0.0502 | 21 / 35 | 0.33 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | jump_111 | failed  | 0.280 → 0.280 → 0.319 → 0.291 → 0.258 | 104.12 | 0.0135 | 19 / 32 | 0.298 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | stop_111 | failed  | 0.280 → 0.280 → 0.341 → 0.355 → 0.347 | 121.46 | 0.0502 | 21 / 35 | 0.3246 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | both_111 | failed  | 0.280 → 0.280 → 0.319 → 0.291 → 0.258 | 104.12 | 0.0135 | 19 / 32 | 0.289 | — |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/ea6481726fac9c6c/block.json) | five | worst | 0.278 → 0.274 → 0.306 → 0.205 → 0.207 | 28.11 | 0.0373 | 23 / 38 | 0.4491 | — |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/ea6481726fac9c6c/block.json) | stop_111 | worst | 0.278 → 0.272 → 0.266 → 0.242 → 0.237 | 28.69 | 0.0126 | 22 / 36 | 0.3833 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/70e199efecef5ca0/block.json) | five | win | 0.253 → 0.221 → 0.208 → 0.235 → 0.235 | 78.33 | 0.0236 | 27 / 46 | 0.8827 | stage_5 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/70e199efecef5ca0/block.json) | stop_111 | win | 0.331 → 0.300 → 0.152 → 0.057 → 0.022 | 0.65 | 0.0115 | 30 / 44 | 0.6509 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | five | 0.16687 | 2 | 0.419 | 0.7368 |
| concave_star | stop_111 | 0.1074 | 1 | 0.3713 | 0.5826 |
| fine_lobes | five | 0.06975 | 0 | 0.4699 | 0.5998 |
| fine_lobes | stop_111 | 0.06438 | 0 | 0.3576 | 0.4612 |
| narrow_notch | five | 0.01528 | 0 | 0.5346 | 0.6084 |
| narrow_notch | stop_111 | 0.01496 | 0 | 0.4421 | 0.531 |
| smooth | five | 0.01848 | 0 | 0.3136 | 0.3481 |
| smooth | stop_111 | 0.01642 | 0 | 0.2458 | 0.2993 |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 1 | 0 |
| light_five | 0 | 0 | 0 | 1 | 0 |
| direct_five | 0 | 0 | 0 | 2 | 0 |
| early_111 | 320 | 320 | 0 | 0 | 192 |
| jump_111 | 320 | 320 | 0 | 0 | 192 |
| stop_111 | 320 | 320 | 0 | 0 | 192 |
| both_111 | 320 | 320 | 0 | 0 | 192 |

## Matched variants

Warm state drift is the maximum absolute difference in each coordinate group over all cases. Gains are paired means. Positive is better. New failures count previously passing cases.

| Reference | Method | Loss gain [95%] | New fails | Saved s [95%] | Warm centre or radius mm | Warm log material | Changed links / ladder |
|---|---:|---:|---:|---:|---:|---:|---:|
| early_111 | jump_111 | 0.00001 [-0.00182, 0.00194] | 1 | -0.00042 [-0.00761, 0.00634] | 0 | 0 | 13 / 17 |
| early_111 | stop_111 | 0.00005 [0.00001, 0.00009] | 0 | 0.00449 [-0.00500, 0.01247] | 0 | 0 | 0 / 0 |
| jump_111 | both_111 | 0.00004 [0.00001, 0.00008] | 0 | 0.00841 [0.00275, 0.01413] | 0 | 0 | 0 / 0 |
| stop_111 | both_111 | 0.00001 [-0.00182, 0.00193] | 1 | 0.00350 [-0.00309, 0.01038] | 0 | 0 | 13 / 17 |
| light_five | stop_111 | 0.01661 [0.00533, 0.02993] | 0 | -0.01888 [-0.03462, -0.00374] | 22.368 | 0.57254 | 50 / 39 |

| Method | Plateau stops | Final trials | Final ms | Tiny accepts | Time saved s [95%] vs matched no stop |
|---|---:|---:|---:|---:|---:|
| stop_111 | 24 | 491 | 87.57 | 27 | 0.00449 [-0.00500, 0.01247] |
| both_111 | 24 | 495 | 88.37 | 26 | 0.00841 [0.00275, 0.01413] |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | light_five | direct_five | early_111 | jump_111 | stop_111 | both_111 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/ce618e949f24e47d/block.json) | 0.0125 | 0.0125 | 0.0125 | 0.0214 | 0.0214 | 0.0203 | 0.0203 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/ce618e949f24e47d/block.json) | 0.0252 | 0.0252 | 0.0252 | 0.0098 | 0.0098 | 0.0098 | 0.0098 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/309919798312512c/block.json) | 0.0201 | 0.0201 | 0.0204 | 0.0295 | 0.0295 | 0.0294 | 0.0294 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/309919798312512c/block.json) | 0.0260 | 0.0260 | 0.0259 | 0.0155 | 0.0155 | 0.0154 | 0.0154 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/a6c2de075fecae86/block.json) | 0.0133 | 0.0133 | 0.0122 | 0.0106 | 0.0106 | 0.0106 | 0.0106 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/a6c2de075fecae86/block.json) | 0.0083 | 0.0083 | 0.0082 | 0.0088 | 0.0088 | 0.0088 | 0.0088 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/1d086a5a259adfba/block.json) | 0.0421 | 0.0421 | 0.0542 | 0.0520 | 0.0439 | 0.0520 | 0.0439 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/1d086a5a259adfba/block.json) | 0.0445 | 0.0445 | 0.0459 | 0.0449 | 0.0563 | 0.0449 | 0.0563 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/156a53f00c8a4c6b/block.json) | 0.0209 | 0.0209 | 0.0210 | 0.0139 | 0.0139 | 0.0138 | 0.0138 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/156a53f00c8a4c6b/block.json) | 0.0155 | 0.0155 | 0.0155 | 0.0140 | 0.0140 | 0.0139 | 0.0139 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/aae79ffd16448543/block.json) | 0.3037 ∗ | 0.3037 ∗ | 0.3483 ∗ | 0.1506 | 0.2778 ∗ | 0.1506 | 0.2778 ∗ |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/aae79ffd16448543/block.json) | 0.3264 ∗ | 0.3264 ∗ | 0.3657 ∗ | 0.3473 ∗ | 0.2584 ∗ | 0.3473 ∗ | 0.2584 ∗ |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/1f925e739b6ff795/block.json) | 0.0249 | 0.0249 | 0.0253 | 0.0246 | 0.0294 | 0.0246 | 0.0294 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/1f925e739b6ff795/block.json) | 0.0192 | 0.0192 | 0.0190 | 0.0166 | 0.0205 | 0.0166 | 0.0206 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/966dd57bb3152c47/block.json) | 0.0301 | 0.0301 | 0.0262 | 0.0372 | 0.0372 | 0.0372 | 0.0372 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/966dd57bb3152c47/block.json) | 0.0237 | 0.0237 | 0.0231 | 0.0294 | 0.0294 | 0.0294 | 0.0294 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/7386e73bf0d26639/block.json) | 0.0154 | 0.0154 | 0.0154 | 0.0192 | 0.0192 | 0.0191 | 0.0191 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/7386e73bf0d26639/block.json) | 0.0319 | 0.0319 | 0.0323 | 0.0290 | 0.0290 | 0.0290 | 0.0290 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 0.2324 | 0.2324 | 0.1885 | 0.1344 | 0.1344 | 0.1344 | 0.1344 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 0.2059 | 0.2059 | 0.1510 | 0.1278 | 0.1278 | 0.1278 | 0.1278 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/9a3f50952c19e892/block.json) | 0.0192 | 0.0192 | 0.0198 | 0.0140 | 0.0140 | 0.0140 | 0.0140 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/9a3f50952c19e892/block.json) | 0.0142 | 0.0142 | 0.0145 | 0.0144 | 0.0144 | 0.0144 | 0.0144 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/c33633e731af7875/block.json) | 0.0947 | 0.0947 | 0.0957 | 0.0952 | 0.0925 | 0.0954 | 0.0925 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/c33633e731af7875/block.json) | 0.0958 | 0.0958 | 0.0952 | 0.1009 | 0.0997 | 0.1009 | 0.0997 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/51b1127eddaae43f/block.json) | 0.0145 | 0.0145 | 0.0146 | 0.0097 | 0.0097 | 0.0095 | 0.0095 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/51b1127eddaae43f/block.json) | 0.0151 | 0.0151 | 0.0151 | 0.0152 | 0.0152 | 0.0148 | 0.0148 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/cf207047e575b673/block.json) | 0.0304 | 0.0304 | 0.1001 | 0.0259 | 0.0259 | 0.0259 | 0.0259 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/cf207047e575b673/block.json) | 0.0321 | 0.0321 | 0.0320 | 0.0288 | 0.0288 | 0.0288 | 0.0288 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/43d6a5df184bb195/block.json) | 0.0130 | 0.0130 | 0.0132 | 0.0152 | 0.0152 | 0.0152 | 0.0152 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/43d6a5df184bb195/block.json) | 0.0136 | 0.0136 | 0.0160 | 0.0125 | 0.0125 | 0.0125 | 0.0125 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/5a15edffc631f193/block.json) | 0.1000 | 0.1000 | 0.0999 | 0.1043 | 0.1035 | 0.1043 | 0.1035 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/5a15edffc631f193/block.json) | 0.1079 | 0.1079 | 0.1067 | 0.0972 | 0.1007 | 0.0972 | 0.1008 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/63b8e8847f72450b/block.json) | 0.0221 | 0.0221 | 0.0222 | 0.0229 | 0.0267 | 0.0226 | 0.0267 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/63b8e8847f72450b/block.json) | 0.0277 | 0.0277 | 0.0277 | 0.0261 | 0.0261 | 0.0261 | 0.0261 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/a48265a1076ed5be/block.json) | 0.1517 | 0.1517 | 0.0351 | 0.0944 | 0.0944 | 0.0944 | 0.0944 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/a48265a1076ed5be/block.json) | 0.1794 | 0.1794 | 0.0158 | 0.0563 | 0.0563 | 0.0561 | 0.0561 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/46f248ae41ee3f64/block.json) | 0.0129 | 0.0129 | 0.0101 | 0.0104 | 0.0104 | 0.0104 | 0.0104 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/46f248ae41ee3f64/block.json) | 0.0151 | 0.0151 | 0.0137 | 0.0155 | 0.0155 | 0.0155 | 0.0155 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/0be02748b0f17cc5/block.json) | 0.0625 | 0.0625 | 0.0625 | 0.0632 | 0.0632 | 0.0633 | 0.0633 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/0be02748b0f17cc5/block.json) | 0.0637 | 0.0637 | 0.0641 | 0.0619 | 0.0619 | 0.0619 | 0.0619 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/6861c5161e76faab/block.json) | 0.0120 | 0.0120 | 0.0120 | 0.0187 | 0.0187 | 0.0187 | 0.0187 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/6861c5161e76faab/block.json) | 0.0086 | 0.0086 | 0.0086 | 0.0076 | 0.0192 | 0.0076 | 0.0190 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/ea6481726fac9c6c/block.json) | 0.1677 | 0.1677 | 0.2306 | 0.1651 | 0.1651 | 0.1651 | 0.1651 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/ea6481726fac9c6c/block.json) | 0.2069 | 0.2069 | 0.1698 | 0.2372 | 0.1920 | 0.2372 | 0.1920 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/935b6ae172a43b9b/block.json) | 0.0175 | 0.0175 | 0.0172 | 0.0193 | 0.0186 | 0.0193 | 0.0186 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/935b6ae172a43b9b/block.json) | 0.0174 | 0.0174 | 0.0208 | 0.0273 | 0.0213 | 0.0273 | 0.0213 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/e271b667cac835a4/block.json) | 0.0732 | 0.0732 | 0.0733 | 0.0592 | 0.0592 | 0.0592 | 0.0592 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/e271b667cac835a4/block.json) | 0.0759 | 0.0759 | 0.0744 | 0.0625 | 0.0625 | 0.0625 | 0.0625 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/fd949c640739fcc6/block.json) | 0.0134 | 0.0134 | 0.0135 | 0.0141 | 0.0141 | 0.0141 | 0.0141 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/fd949c640739fcc6/block.json) | 0.0312 | 0.0312 | 0.0311 | 0.0172 | 0.0143 | 0.0169 | 0.0142 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/548dbb56a5cc2192/block.json) | 0.2019 | 0.2019 | 0.1583 | 0.1201 | 0.1201 | 0.1201 | 0.1201 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/548dbb56a5cc2192/block.json) | 0.2458 | 0.2458 | 0.1576 | 0.1347 | 0.1246 | 0.1347 | 0.1246 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/3a0bd2107892b715/block.json) | 0.0149 | 0.0149 | 0.0145 | 0.0138 | 0.0138 | 0.0138 | 0.0138 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/3a0bd2107892b715/block.json) | 0.0158 | 0.0158 | 0.0151 | 0.0111 | 0.0111 | 0.0111 | 0.0111 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/d4cb9f3ebe66345b/block.json) | 0.0545 | 0.0545 | 0.0274 | 0.0278 | 0.0278 | 0.0278 | 0.0278 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/d4cb9f3ebe66345b/block.json) | 0.0713 | 0.0713 | 0.0370 | 0.0302 | 0.0302 | 0.0302 | 0.0302 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/f715f8f8b490240f/block.json) | 0.0185 | 0.0185 | 0.0185 | 0.0150 | 0.0150 | 0.0149 | 0.0149 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/f715f8f8b490240f/block.json) | 0.0111 | 0.0111 | 0.0110 | 0.0118 | 0.0118 | 0.0117 | 0.0117 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/70e199efecef5ca0/block.json) | 0.2352 | 0.2354 | 0.0830 | 0.0219 | 0.0219 | 0.0219 | 0.0219 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/70e199efecef5ca0/block.json) | 0.1044 | 0.0920 | 0.0186 | 0.0292 | 0.0292 | 0.0292 | 0.0292 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/06f77cd97d83a678/block.json) | 0.0122 | 0.0122 | 0.0107 | 0.0119 | 0.0119 | 0.0119 | 0.0119 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/06f77cd97d83a678/block.json) | 0.0133 | 0.0133 | 0.0177 | 0.0134 | 0.0134 | 0.0134 | 0.0134 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_0/52f2e6dede71928c/block.json) | 0.0868 | 0.0868 | 0.0876 | 0.0770 | 0.0770 | 0.0770 | 0.0770 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_jump_dev/draw_1/52f2e6dede71928c/block.json) | 0.0892 | 0.0892 | 0.0867 | 0.0868 | 0.0868 | 0.0868 | 0.0868 |
