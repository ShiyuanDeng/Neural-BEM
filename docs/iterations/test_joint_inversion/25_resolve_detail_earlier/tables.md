# 32 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_detail_dev/state.json)

Wall 45.75 s including setup 1.11 s. Peak worker 900 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory, no multiplicity correction. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.06761 | 0.0268 / 0.2047 | 2 / 0 | 0.0081 | 5.74 | 5.00 / 25.00 / 5.00 | 0.4582 | 0.4213 / 0.6407 | 0.4582 / 0.0000 | 134.0 / 2489.9 | 2 / 0 |
| cache_five | 0.06759 | 0.0268 / 0.2047 | 2 / 0 | 0.0081 | 5.74 | 5.00 / 25.00 / 5.00 | 0.4215 | 0.3956 / 0.5696 | 0.4215 / 0.0000 | 117.8 / 2176.2 | 2 / 0 |
| light_five | 0.06740 | 0.0268 / 0.2047 | 2 / 0 | 0.0082 | 5.76 | 5.00 / 25.00 / 5.00 | 0.3420 | 0.3285 / 0.4491 | 0.3420 / 0.0000 | 118.9 / 2198.0 | 0 / 0 |
| cache_111 | 0.05497 | 0.0262 / 0.1303 | 2 / 0 | 0.0071 | 3.63 | 5.00 / 25.00 / 9.00 | 0.4480 | 0.4116 / 0.5952 | 0.4058 / 0.0422 | 141.7 / 2415.1 | 0 / 0 |
| light_111 | 0.05449 | 0.0259 / 0.1303 | 2 / 0 | 0.0069 | 3.56 | 5.00 / 25.00 / 9.00 | 0.3695 | 0.3442 / 0.5148 | 0.3266 / 0.0429 | 142.1 / 2424.2 | 0 / 0 |
| detail_111 | 0.05132 | 0.0263 / 0.1255 | 1 / 0 | 0.0064 | 3.47 | 5.00 / 25.00 / 9.00 | 0.4498 | 0.4149 / 0.6157 | 0.4081 / 0.0417 | 143.0 / 2441.4 | 0 / 0 |
| early_111 | 0.05084 | 0.0260 / 0.1255 | 1 / 0 | 0.0063 | 3.39 | 5.00 / 25.00 / 9.00 | 0.3620 | 0.3295 / 0.4968 | 0.3204 / 0.0416 | 143.7 / 2456.1 | 0 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | cache_five | 0.00001 [0.00000, 0.00004] | 0.0% | 0.00000 [0.00000, 0.00000] | 0.03668 [0.02625, 0.04879] | 8.0% |
| five | light_five | 0.00020 [-0.00000, 0.00060] | 0.3% | 0.00000 [0.00000, 0.00000] | 0.11622 [0.10106, 0.13302] | 25.4% |
| five | cache_111 | 0.01264 [0.00170, 0.02621] | 18.7% | 0.00000 [0.00000, 0.00000] | 0.01018 [-0.02141, 0.03491] | 2.2% |
| five | light_111 | 0.01311 [0.00228, 0.02658] | 19.4% | 0.00000 [0.00000, 0.00000] | 0.08871 [0.06536, 0.11224] | 19.4% |
| five | detail_111 | 0.01628 [0.00479, 0.03005] | 24.1% | -0.01562 [-0.04688, 0.00000] | 0.00838 [-0.02392, 0.03443] | 1.8% |
| five | early_111 | 0.01677 [0.00532, 0.03050] | 24.8% | -0.01562 [-0.04688, 0.00000] | 0.09622 [0.07184, 0.12055] | 21.0% |
| cache_five | early_111 | 0.01676 [0.00531, 0.03045] | 24.8% | -0.01562 [-0.04688, 0.00000] | 0.05955 [0.03763, 0.08202] | 14.1% |
| light_five | early_111 | 0.01657 [0.00528, 0.02989] | 24.6% | -0.01562 [-0.04688, 0.00000] | -0.01999 [-0.03858, -0.00103] | -5.8% |
| cache_111 | early_111 | 0.00413 [-0.00186, 0.01243] | 7.5% | -0.01562 [-0.04688, 0.00000] | 0.08604 [0.07196, 0.10276] | 19.2% |
| light_111 | early_111 | 0.00366 [-0.00220, 0.01209] | 6.7% | -0.01562 [-0.04688, 0.00000] | 0.00751 [0.00066, 0.01471] | 2.0% |
| detail_111 | early_111 | 0.00049 [-0.00006, 0.00121] | 0.9% | 0.00000 [0.00000, 0.00000] | 0.08784 [0.07489, 0.10390] | 19.5% |

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 195.6 | 1036 / 1479 | 65 | 319 / 0 | 20.51 | 67.46 | +0.00022 / 62 | — | 0.716 |
| cache_five | 184.1 | 1032 / 1468 | 65 | 318 / 318 | 0.0 | 66.35 | +0.00022 / 61 | — | 0.716 |
| light_five | 97.2 | 1043 / 1491 | 65 | 320 / 320 | 0.0 | 68.73 | +0.00023 / 63 | — | 0.716 |
| cache_111 | 183.5 | 995 / 1399 | 68 | 320 / 320 | 0.0 | 67.65 | +0.00036 / 62 | 207.3 | 0.724 |
| light_111 | 96.6 | 998 / 1404 | 71 | 320 / 320 | 0.0 | 69.79 | +0.00035 / 62 | 120.8 | 0.725 |
| detail_111 | 183.0 | 1001 / 1383 | 64 | 320 / 320 | 0.0 | 67.71 | -0.00021 / 64 | 207.4 | 0.724 |
| early_111 | 95.4 | 1007 / 1395 | 69 | 320 / 320 | 0.0 | 67.68 | -0.00019 / 64 | 119.1 | 0.735 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 170 / 177 | 19 | 0 | 22.64 | 8 | 0 |
| five | 2 | 152 / 213 | 0 | 0 | 32.88 | 0 | 0 |
| five | 3 | 177 / 255 | 0 | 0 | 45.28 | 0 | 0 |
| five | 4 | 167 / 262 | 1 | 0 | 54.25 | 0 | 2 |
| five | 5 | 370 / 572 | 45 | 0 | 100.11 | 19 | 4 |
| early_111 | 1 | 141 / 150 | 8 | 0 | 17.78 | 4 | 0 |
| early_111 | 2 | 159 / 221 | 0 | 0 | 26.22 | 0 | 0 |
| early_111 | 3 | 168 / 235 | 0 | 0 | 34.63 | 0 | 0 |
| early_111 | 4 | 157 / 222 | 0 | 0 | 40.27 | 0 | 0 |
| early_111 | 5 | 382 / 567 | 61 | 0 | 96.69 | 20 | 5 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 61 | 33.8 | 120.0 |
| cache_five | 0 | 0 | 0 | 61 | 33.8 | 120.0 |
| light_five | 0 | 0 | 0 | 63 | 33.8 | 120.0 |
| cache_111 | 50 | 39 | 59 | 62 | 34.09 | 100.88 |
| light_111 | 50 | 39 | 59 | 62 | 34.1 | 100.88 |
| detail_111 | 50 | 39 | 62 | 64 | 34.09 | 100.88 |
| early_111 | 50 | 39 | 62 | 64 | 34.1 | 100.88 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/156a53f00c8a4c6b/block.json) | five | typical | 0.041 → 0.012 → 0.033 → 0.033 → 0.016 | 0.61 | 0.0036 | 10 / 13 | 0.2606 | — |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/156a53f00c8a4c6b/block.json) | early_111 | typical | 0.042 → 0.031 → 0.051 → 0.027 → 0.014 | 0.69 | 0.0045 | 13 / 15 | 0.2128 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.3707 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/aae79ffd16448543/block.json) | cache_five | failed  | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.36 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/aae79ffd16448543/block.json) | light_five | failed  | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.3551 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/aae79ffd16448543/block.json) | cache_111 | failed  | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.4858 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/aae79ffd16448543/block.json) | light_111 | failed  | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.3874 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.3579 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | cache_five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.3338 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | light_five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.2793 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | cache_111 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.327 | 151.00 | 0.0559 | 18 / 37 | 0.3757 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | light_111 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.327 | 151.00 | 0.0559 | 18 / 37 | 0.3086 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | detail_111 | failed  | 0.280 → 0.280 → 0.341 → 0.355 → 0.347 | 121.46 | 0.0502 | 21 / 35 | 0.378 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | early_111 | failed  | 0.280 → 0.280 → 0.341 → 0.355 → 0.347 | 121.46 | 0.0502 | 21 / 35 | 0.318 | — |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/ea6481726fac9c6c/block.json) | five | worst | 0.278 → 0.274 → 0.306 → 0.205 → 0.207 | 28.11 | 0.0373 | 23 / 38 | 0.3952 | — |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/ea6481726fac9c6c/block.json) | early_111 | worst | 0.278 → 0.272 → 0.266 → 0.242 → 0.237 | 28.69 | 0.0126 | 22 / 36 | 0.3258 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/70e199efecef5ca0/block.json) | five | win | 0.253 → 0.221 → 0.208 → 0.235 → 0.235 | 77.50 | 0.0236 | 29 / 49 | 0.8797 | stage_5 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/70e199efecef5ca0/block.json) | early_111 | win | 0.331 → 0.300 → 0.152 → 0.057 → 0.022 | 0.65 | 0.0115 | 30 / 44 | 0.6436 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | five | 0.16691 | 2 | 0.4242 | 0.7418 |
| concave_star | early_111 | 0.10742 | 1 | 0.3785 | 0.5603 |
| fine_lobes | five | 0.06975 | 0 | 0.4803 | 0.6438 |
| fine_lobes | early_111 | 0.06436 | 0 | 0.3721 | 0.4467 |
| narrow_notch | five | 0.01528 | 0 | 0.5488 | 0.6721 |
| narrow_notch | early_111 | 0.01496 | 0 | 0.4295 | 0.5303 |
| smooth | five | 0.01848 | 0 | 0.3126 | 0.3659 |
| smooth | early_111 | 0.0166 | 0 | 0.2617 | 0.3009 |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 1 | 0 |
| cache_five | 0 | 0 | 0 | 1 | 0 |
| light_five | 0 | 0 | 0 | 1 | 0 |
| cache_111 | 320 | 320 | 0 | 2 | 192 |
| light_111 | 320 | 320 | 0 | 2 | 192 |
| detail_111 | 320 | 320 | 0 | 0 | 192 |
| early_111 | 320 | 320 | 0 | 0 | 192 |

## Matched variants

Warm state drift is the maximum absolute difference in each coordinate group over all cases. Gains are paired means. Positive is better. New failures count previously passing cases.

| Reference | Method | Loss gain [95%] | New fails | Saved s [95%] | Warm centre or radius mm | Warm log material | Changed links / ladder |
|---|---:|---:|---:|---:|---:|---:|---:|
| cache_five | light_five | 0.00019 [-0.00000, 0.00056] | 0 | 0.07954 [0.06826, 0.09066] | 1.4197e-07 | 5.2071e-09 | 0 / 0 |
| cache_111 | light_111 | 0.00047 [-0.00007, 0.00120] | 0 | 0.07853 [0.06534, 0.09422] | 3.246e-06 | 1.4117e-07 | 11 / 0 |
| detail_111 | early_111 | 0.00049 [-0.00006, 0.00121] | 0 | 0.08784 [0.07489, 0.10390] | 3.246e-06 | 1.4117e-07 | 11 / 0 |
| cache_111 | detail_111 | 0.00364 [-0.00221, 0.01209] | 0 | -0.00180 [-0.00927, 0.00551] | 0 | 0 | 0 / 0 |
| light_111 | early_111 | 0.00366 [-0.00220, 0.01209] | 0 | 0.00751 [0.00066, 0.01471] | 0 | 0 | 0 / 0 |
| light_five | early_111 | 0.01657 [0.00528, 0.02989] | 0 | -0.01999 [-0.03858, -0.00103] | 22.368 | 0.57254 | 50 / 39 |
| cache_111 | early_111 | 0.00413 [-0.00186, 0.01243] | 0 | 0.08604 [0.07196, 0.10276] | 3.246e-06 | 1.4117e-07 | 11 / 0 |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | cache_five | light_five | cache_111 | light_111 | detail_111 | early_111 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/ce618e949f24e47d/block.json) | 0.0125 | 0.0125 | 0.0125 | 0.0214 | 0.0214 | 0.0214 | 0.0214 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/ce618e949f24e47d/block.json) | 0.0252 | 0.0252 | 0.0252 | 0.0133 | 0.0098 | 0.0133 | 0.0098 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/309919798312512c/block.json) | 0.0201 | 0.0201 | 0.0201 | 0.0295 | 0.0295 | 0.0295 | 0.0295 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/309919798312512c/block.json) | 0.0260 | 0.0260 | 0.0260 | 0.0155 | 0.0155 | 0.0155 | 0.0155 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/a6c2de075fecae86/block.json) | 0.0133 | 0.0133 | 0.0133 | 0.0108 | 0.0108 | 0.0106 | 0.0106 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/a6c2de075fecae86/block.json) | 0.0083 | 0.0083 | 0.0083 | 0.0088 | 0.0088 | 0.0088 | 0.0088 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/1d086a5a259adfba/block.json) | 0.0421 | 0.0421 | 0.0421 | 0.0522 | 0.0522 | 0.0520 | 0.0520 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/1d086a5a259adfba/block.json) | 0.0445 | 0.0445 | 0.0445 | 0.0441 | 0.0441 | 0.0449 | 0.0449 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/156a53f00c8a4c6b/block.json) | 0.0209 | 0.0209 | 0.0209 | 0.0133 | 0.0145 | 0.0128 | 0.0139 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/156a53f00c8a4c6b/block.json) | 0.0155 | 0.0155 | 0.0155 | 0.0140 | 0.0140 | 0.0140 | 0.0140 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/aae79ffd16448543/block.json) | 0.3037 ∗ | 0.3037 ∗ | 0.3037 ∗ | 0.3519 ∗ | 0.3519 ∗ | 0.1506 | 0.1506 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/aae79ffd16448543/block.json) | 0.3264 ∗ | 0.3264 ∗ | 0.3264 ∗ | 0.3275 ∗ | 0.3275 ∗ | 0.3473 ∗ | 0.3473 ∗ |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/1f925e739b6ff795/block.json) | 0.0249 | 0.0249 | 0.0249 | 0.0247 | 0.0247 | 0.0246 | 0.0246 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/1f925e739b6ff795/block.json) | 0.0192 | 0.0192 | 0.0192 | 0.0166 | 0.0166 | 0.0166 | 0.0166 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/966dd57bb3152c47/block.json) | 0.0301 | 0.0301 | 0.0301 | 0.0372 | 0.0372 | 0.0372 | 0.0372 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/966dd57bb3152c47/block.json) | 0.0237 | 0.0237 | 0.0237 | 0.0294 | 0.0294 | 0.0294 | 0.0294 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/7386e73bf0d26639/block.json) | 0.0154 | 0.0154 | 0.0154 | 0.0194 | 0.0194 | 0.0192 | 0.0192 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/7386e73bf0d26639/block.json) | 0.0319 | 0.0319 | 0.0319 | 0.0280 | 0.0280 | 0.0290 | 0.0290 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 0.2324 | 0.2324 | 0.2324 | 0.1645 | 0.1645 | 0.1344 | 0.1344 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 0.2059 | 0.2059 | 0.2059 | 0.2422 | 0.2422 | 0.1278 | 0.1278 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/9a3f50952c19e892/block.json) | 0.0192 | 0.0192 | 0.0192 | 0.0264 | 0.0140 | 0.0264 | 0.0140 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/9a3f50952c19e892/block.json) | 0.0142 | 0.0142 | 0.0142 | 0.0144 | 0.0144 | 0.0144 | 0.0144 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/c33633e731af7875/block.json) | 0.0947 | 0.0947 | 0.0947 | 0.0956 | 0.0952 | 0.0956 | 0.0952 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/c33633e731af7875/block.json) | 0.0958 | 0.0958 | 0.0958 | 0.1170 | 0.1009 | 0.1170 | 0.1009 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/51b1127eddaae43f/block.json) | 0.0145 | 0.0145 | 0.0145 | 0.0097 | 0.0097 | 0.0097 | 0.0097 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/51b1127eddaae43f/block.json) | 0.0151 | 0.0151 | 0.0151 | 0.0156 | 0.0156 | 0.0152 | 0.0152 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/cf207047e575b673/block.json) | 0.0304 | 0.0304 | 0.0304 | 0.0259 | 0.0259 | 0.0259 | 0.0259 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/cf207047e575b673/block.json) | 0.0321 | 0.0321 | 0.0321 | 0.0288 | 0.0288 | 0.0288 | 0.0288 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/43d6a5df184bb195/block.json) | 0.0130 | 0.0130 | 0.0130 | 0.0178 | 0.0178 | 0.0152 | 0.0152 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/43d6a5df184bb195/block.json) | 0.0136 | 0.0136 | 0.0136 | 0.0125 | 0.0125 | 0.0125 | 0.0125 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/5a15edffc631f193/block.json) | 0.1000 | 0.1000 | 0.1000 | 0.1040 | 0.1043 | 0.1040 | 0.1043 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/5a15edffc631f193/block.json) | 0.1079 | 0.1079 | 0.1079 | 0.0972 | 0.0972 | 0.0972 | 0.0972 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/63b8e8847f72450b/block.json) | 0.0221 | 0.0221 | 0.0221 | 0.0229 | 0.0229 | 0.0229 | 0.0229 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/63b8e8847f72450b/block.json) | 0.0277 | 0.0277 | 0.0277 | 0.0260 | 0.0260 | 0.0261 | 0.0261 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/a48265a1076ed5be/block.json) | 0.1517 | 0.1517 | 0.1517 | 0.0497 | 0.0497 | 0.0944 | 0.0944 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/a48265a1076ed5be/block.json) | 0.1794 | 0.1794 | 0.1794 | 0.0546 | 0.0546 | 0.0563 | 0.0563 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/46f248ae41ee3f64/block.json) | 0.0129 | 0.0129 | 0.0129 | 0.0104 | 0.0104 | 0.0104 | 0.0104 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/46f248ae41ee3f64/block.json) | 0.0151 | 0.0151 | 0.0151 | 0.0130 | 0.0155 | 0.0130 | 0.0155 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/0be02748b0f17cc5/block.json) | 0.0625 | 0.0625 | 0.0625 | 0.0632 | 0.0632 | 0.0632 | 0.0632 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/0be02748b0f17cc5/block.json) | 0.0637 | 0.0637 | 0.0637 | 0.0637 | 0.0622 | 0.0636 | 0.0619 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/6861c5161e76faab/block.json) | 0.0120 | 0.0120 | 0.0120 | 0.0187 | 0.0187 | 0.0187 | 0.0187 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/6861c5161e76faab/block.json) | 0.0086 | 0.0086 | 0.0086 | 0.0077 | 0.0077 | 0.0076 | 0.0076 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/ea6481726fac9c6c/block.json) | 0.1677 | 0.1677 | 0.1677 | 0.1846 | 0.1846 | 0.1651 | 0.1651 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/ea6481726fac9c6c/block.json) | 0.2069 | 0.2069 | 0.2069 | 0.1699 | 0.1699 | 0.2372 | 0.2372 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/935b6ae172a43b9b/block.json) | 0.0175 | 0.0175 | 0.0175 | 0.0193 | 0.0193 | 0.0193 | 0.0193 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/935b6ae172a43b9b/block.json) | 0.0174 | 0.0174 | 0.0174 | 0.0273 | 0.0273 | 0.0273 | 0.0273 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/e271b667cac835a4/block.json) | 0.0732 | 0.0732 | 0.0732 | 0.0592 | 0.0592 | 0.0592 | 0.0592 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/e271b667cac835a4/block.json) | 0.0759 | 0.0759 | 0.0759 | 0.0625 | 0.0625 | 0.0625 | 0.0625 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/fd949c640739fcc6/block.json) | 0.0134 | 0.0134 | 0.0134 | 0.0139 | 0.0139 | 0.0141 | 0.0141 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/fd949c640739fcc6/block.json) | 0.0312 | 0.0312 | 0.0312 | 0.0172 | 0.0172 | 0.0172 | 0.0172 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/548dbb56a5cc2192/block.json) | 0.2019 | 0.2019 | 0.2019 | 0.1201 | 0.1201 | 0.1201 | 0.1201 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/548dbb56a5cc2192/block.json) | 0.2458 | 0.2458 | 0.2458 | 0.1347 | 0.1347 | 0.1347 | 0.1347 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/3a0bd2107892b715/block.json) | 0.0149 | 0.0149 | 0.0149 | 0.0138 | 0.0138 | 0.0138 | 0.0138 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/3a0bd2107892b715/block.json) | 0.0158 | 0.0158 | 0.0158 | 0.0111 | 0.0111 | 0.0111 | 0.0111 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/d4cb9f3ebe66345b/block.json) | 0.0545 | 0.0545 | 0.0545 | 0.0278 | 0.0278 | 0.0278 | 0.0278 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/d4cb9f3ebe66345b/block.json) | 0.0713 | 0.0713 | 0.0713 | 0.0340 | 0.0304 | 0.0342 | 0.0302 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/f715f8f8b490240f/block.json) | 0.0185 | 0.0185 | 0.0185 | 0.0156 | 0.0153 | 0.0155 | 0.0150 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/f715f8f8b490240f/block.json) | 0.0111 | 0.0111 | 0.0111 | 0.0121 | 0.0121 | 0.0118 | 0.0118 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/70e199efecef5ca0/block.json) | 0.2354 | 0.2345 | 0.2354 | 0.0219 | 0.0219 | 0.0219 | 0.0219 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/70e199efecef5ca0/block.json) | 0.1048 | 0.1048 | 0.0920 | 0.0292 | 0.0292 | 0.0292 | 0.0292 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/06f77cd97d83a678/block.json) | 0.0122 | 0.0122 | 0.0122 | 0.0085 | 0.0119 | 0.0085 | 0.0119 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/06f77cd97d83a678/block.json) | 0.0133 | 0.0133 | 0.0133 | 0.0134 | 0.0134 | 0.0134 | 0.0134 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_0/52f2e6dede71928c/block.json) | 0.0868 | 0.0868 | 0.0868 | 0.0770 | 0.0770 | 0.0770 | 0.0770 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_detail_dev/draw_1/52f2e6dede71928c/block.json) | 0.0892 | 0.0892 | 0.0892 | 0.0857 | 0.0857 | 0.0868 | 0.0868 |
