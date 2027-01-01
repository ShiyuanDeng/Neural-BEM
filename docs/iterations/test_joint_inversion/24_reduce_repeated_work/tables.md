# 32 shapes × 2 draws · [State](../../../../results/joint_inversion/2027-01-01_reuse_dev/state.json)

Wall 78.67 s including setup 1.12 s. Peak worker 914 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory, no multiplicity correction. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Factors / RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.06775 | 0.0268 / 0.2047 | 2 / 0 | 0.0084 | 5.76 | 5.00 / 25.00 / 5.00 | 0.4532 | 0.4216 / 0.6219 | 0.4532 / 0.0000 | 133.3 / 2475.2 | 2 / 0 |
| 000 | 0.07028 | 0.0270 / 0.2079 | 5 / 0 | 0.0078 | 5.74 | 5.00 / 25.00 / 9.00 | 0.4627 | 0.4110 / 0.6395 | 0.4627 / 0.0000 | 136.1 / 2437.5 | 0 / 0 |
| 001 | 0.07176 | 0.0253 / 0.1818 | 5 / 0 | 0.0105 | 4.81 | 5.00 / 25.00 / 9.00 | 0.4681 | 0.4144 / 0.6586 | 0.4574 / 0.0106 | 144.9 / 2576.2 | 0 / 0 |
| 010 | 0.06466 | 0.0252 / 0.1434 | 5 / 0 | 0.0103 | 4.37 | 5.00 / 25.00 / 9.00 | 0.4568 | 0.4218 / 0.6350 | 0.4433 / 0.0135 | 141.8 / 2542.2 | 0 / 0 |
| 011 | 0.06054 | 0.0247 / 0.1515 | 3 / 0 | 0.0076 | 4.10 | 5.00 / 25.00 / 9.00 | 0.4763 | 0.4350 / 0.6504 | 0.4521 / 0.0241 | 152.1 / 2712.2 | 0 / 0 |
| 100 | 0.06484 | 0.0273 / 0.1735 | 3 / 0 | 0.0058 | 5.36 | 5.00 / 25.00 / 9.00 | 0.4818 | 0.4508 / 0.6463 | 0.4637 / 0.0181 | 154.3 / 2680.9 | 1 / 0 |
| 101 | 0.06792 | 0.0262 / 0.1883 | 3 / 0 | 0.0089 | 4.76 | 5.00 / 25.00 / 9.00 | 0.4867 | 0.4429 / 0.6567 | 0.4581 / 0.0286 | 162.2 / 2803.4 | 0 / 0 |
| 110 | 0.05919 | 0.0227 / 0.1384 | 4 / 0 | 0.0090 | 3.96 | 5.00 / 25.00 / 9.00 | 0.4842 | 0.4477 / 0.6781 | 0.4527 / 0.0316 | 157.2 / 2730.1 | 1 / 0 |
| 111 | 0.05497 | 0.0262 / 0.1303 | 2 / 0 | 0.0071 | 3.63 | 5.00 / 25.00 / 9.00 | 0.4879 | 0.4457 / 0.6570 | 0.4463 / 0.0416 | 166.7 / 2883.1 | 0 / 0 |
| frozen | 0.05767 | 0.0253 / 0.1241 | 3 / 0 | 0.0071 | 4.24 | 5.00 / 25.00 / 9.00 | 0.4976 | 0.4615 / 0.6940 | 0.4548 / 0.0428 | 167.7 / 2904.1 | 1 / 0 |
| cache_five | 0.06758 | 0.0268 / 0.2047 | 2 / 0 | 0.0081 | 5.73 | 5.00 / 25.00 / 5.00 | 0.4254 | 0.3967 / 0.5601 | 0.4254 / 0.0000 | 117.4 / 2167.1 | 2 / 0 |
| cache_111 | 0.05497 | 0.0262 / 0.1303 | 2 / 0 | 0.0071 | 3.63 | 5.00 / 25.00 / 9.00 | 0.4508 | 0.4123 / 0.6003 | 0.4084 / 0.0424 | 141.7 / 2415.1 | 0 / 0 |
| short_five | 0.07930 | 0.0303 / 0.2314 | 6 / 0 | 0.0082 | 6.82 | 5.00 / 25.00 / 5.00 | 0.3631 | 0.3332 / 0.5065 | 0.3631 / 0.0000 | 116.7 / 2228.1 | 1 / 0 |
| short_111 | 0.08818 | 0.0273 / 0.1993 | 4 / 0 | 0.0905 | 5.97 | 5.00 / 25.00 / 9.00 | 0.3675 | 0.3516 / 0.4844 | 0.3258 / 0.0417 | 135.8 / 2382.4 | 0 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | 000 | -0.00252 [-0.01289, 0.00567] | -3.7% | 0.04688 [0.00000, 0.12500] | -0.00948 [-0.04221, 0.01486] | -2.1% |
| five | 001 | -0.00401 [-0.01685, 0.00665] | -5.9% | 0.04688 [0.00000, 0.10938] | -0.01483 [-0.04804, 0.01096] | -3.3% |
| five | 010 | 0.00310 [-0.00840, 0.01565] | 4.6% | 0.04688 [0.00000, 0.10938] | -0.00362 [-0.03470, 0.02063] | -0.8% |
| five | 011 | 0.00722 [-0.00171, 0.01771] | 10.7% | 0.01562 [0.00000, 0.04688] | -0.02304 [-0.05643, 0.00461] | -5.1% |
| five | 100 | 0.00291 [-0.00314, 0.00931] | 4.3% | 0.01562 [-0.04688, 0.09375] | -0.02855 [-0.06428, -0.00162] | -6.3% |
| five | 101 | -0.00017 [-0.01387, 0.01201] | -0.3% | 0.01562 [-0.03125, 0.06250] | -0.03351 [-0.06879, -0.00548] | -7.4% |
| five | 110 | 0.00856 [-0.00493, 0.02435] | 12.6% | 0.03125 [0.00000, 0.07812] | -0.03101 [-0.06351, -0.00517] | -6.8% |
| five | 111 | 0.01279 [0.00170, 0.02656] | 18.9% | 0.00000 [0.00000, 0.00000] | -0.03463 [-0.06889, -0.00718] | -7.6% |
| five | frozen | 0.01008 [0.00079, 0.02130] | 14.9% | 0.01562 [0.00000, 0.04688] | -0.04438 [-0.07627, -0.02032] | -9.8% |
| five | cache_five | 0.00018 [0.00000, 0.00053] | 0.3% | 0.00000 [0.00000, 0.00000] | 0.02787 [0.01752, 0.03907] | 6.1% |
| five | cache_111 | 0.01279 [0.00170, 0.02656] | 18.9% | 0.00000 [0.00000, 0.00000] | 0.00247 [-0.03231, 0.03290] | 0.5% |
| five | short_five | -0.01155 [-0.03008, 0.00113] | -17.0% | 0.06250 [0.00000, 0.14062] | 0.09010 [0.07894, 0.10183] | 19.9% |
| five | short_111 | -0.02042 [-0.08032, 0.01538] | -30.1% | 0.03125 [-0.03125, 0.10938] | 0.08573 [0.06502, 0.10999] | 18.9% |
| 000 | cache_111 | 0.01531 [0.00016, 0.03704] | 21.8% | -0.04688 [-0.12500, 0.00000] | 0.01195 [-0.00200, 0.02714] | 2.6% |
| 001 | cache_111 | 0.01680 [0.00429, 0.03217] | 23.4% | -0.04688 [-0.10938, 0.00000] | 0.01729 [0.00322, 0.03377] | 3.7% |
| 010 | cache_111 | 0.00969 [0.00030, 0.02255] | 15.0% | -0.04688 [-0.10938, 0.00000] | 0.00609 [-0.00826, 0.02255] | 1.3% |
| 011 | cache_111 | 0.00557 [-0.00029, 0.01529] | 9.2% | -0.01562 [-0.04688, 0.00000] | 0.02550 [0.01267, 0.03772] | 5.4% |
| 100 | cache_111 | 0.00987 [-0.00148, 0.02379] | 15.2% | -0.01562 [-0.09375, 0.04688] | 0.03101 [0.01651, 0.04657] | 6.4% |
| 101 | cache_111 | 0.01296 [0.00099, 0.02714] | 19.1% | -0.01562 [-0.06250, 0.03125] | 0.03598 [0.02598, 0.04590] | 7.4% |
| 110 | cache_111 | 0.00423 [-0.00092, 0.01205] | 7.1% | -0.03125 [-0.07812, 0.00000] | 0.03348 [0.01954, 0.04986] | 6.9% |
| 111 | cache_111 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.00000 [0.00000, 0.00000] | 0.03709 [0.02555, 0.04801] | 7.6% |
| frozen | cache_111 | 0.00270 [-0.00647, 0.01482] | 4.7% | -0.01562 [-0.04688, 0.00000] | 0.04684 [0.02963, 0.06684] | 9.4% |
| cache_five | cache_111 | 0.01261 [0.00170, 0.02615] | 18.7% | 0.00000 [0.00000, 0.00000] | -0.02541 [-0.05956, 0.00612] | -6.0% |
| short_five | cache_111 | 0.02434 [0.00442, 0.05148] | 30.7% | -0.06250 [-0.14062, 0.00000] | -0.08763 [-0.12089, -0.05567] | -24.1% |
| short_111 | cache_111 | 0.03321 [-0.00235, 0.09510] | 37.7% | -0.03125 [-0.10938, 0.03125] | -0.08326 [-0.10680, -0.06624] | -22.7% |

Position × order gain at frequency switch 0 is 0.00003 [-0.00460, 0.00456].

Position × order gain at frequency switch 1 is 0.00173 [-0.00325, 0.00706].

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 194.4 | 1028 / 1468 | 65 | 318 / 0 | 20.49 | 65.65 | +0.00022 / 62 | — | 0.716 |
| 000 | 193.0 | 1030 / 1476 | 58 | 320 / 0 | 20.66 | 69.58 | +0.00043 / 63 | — | 0.715 |
| 001 | 192.4 | 1016 / 1448 | 56 | 320 / 0 | 20.68 | 68.65 | -0.00006 / 63 | 260.2 | 0.723 |
| 010 | 188.3 | 999 / 1423 | 71 | 320 / 0 | 20.22 | 66.9 | +0.00057 / 64 | 213.9 | 0.683 |
| 011 | 193.1 | 996 / 1419 | 71 | 320 / 0 | 20.34 | 67.78 | +0.00082 / 63 | 219.2 | 0.7 |
| 100 | 193.3 | 1041 / 1495 | 62 | 320 / 0 | 20.57 | 69.23 | +0.00155 / 64 | 267.4 | 0.73 |
| 101 | 190.6 | 1023 / 1457 | 54 | 320 / 0 | 20.53 | 68.56 | +0.00127 / 64 | 256.6 | 0.741 |
| 110 | 193.4 | 999 / 1414 | 73 | 320 / 0 | 20.52 | 69.2 | +0.00028 / 63 | 219.8 | 0.685 |
| 111 | 191.7 | 995 / 1399 | 68 | 320 / 0 | 20.24 | 67.18 | +0.00036 / 62 | 217.6 | 0.724 |
| frozen | 193.3 | 1000 / 1411 | 57 | 320 / 0 | 20.4 | 69.29 | +0.00023 / 64 | 220.1 | 0.715 |
| cache_five | 186.3 | 1028 / 1464 | 65 | 318 / 318 | 0.0 | 66.98 | +0.00022 / 61 | — | 0.716 |
| cache_111 | 184.0 | 995 / 1399 | 68 | 320 / 320 | 0.0 | 68.17 | +0.00036 / 62 | 207.9 | 0.724 |
| short_five | 107.7 | 1151 / 1698 | 52 | 320 / 320 | 0.0 | 68.41 | +0.00032 / 63 | — | 0.749 |
| short_111 | 93.9 | 1135 / 1664 | 78 | 320 / 320 | 0.0 | 67.58 | +0.00056 / 60 | 128.3 | 0.736 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 170 / 177 | 19 | 0 | 22.23 | 8 | 0 |
| five | 2 | 152 / 213 | 0 | 0 | 33.23 | 0 | 0 |
| five | 3 | 177 / 255 | 0 | 0 | 44.98 | 0 | 0 |
| five | 4 | 162 / 256 | 1 | 0 | 53.85 | 0 | 2 |
| five | 5 | 367 / 567 | 45 | 0 | 98.13 | 19 | 4 |
| cache_111 | 1 | 141 / 150 | 8 | 0 | 17.84 | 4 | 0 |
| cache_111 | 2 | 159 / 221 | 0 | 0 | 27.08 | 0 | 0 |
| cache_111 | 3 | 173 / 249 | 0 | 0 | 35.89 | 0 | 0 |
| cache_111 | 4 | 144 / 213 | 0 | 0 | 39.17 | 0 | 1 |
| cache_111 | 5 | 378 / 566 | 60 | 0 | 95.13 | 22 | 7 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 61 | 33.8 | 120.0 |
| 000 | 0 | 0 | 0 | 63 | 33.8 | 120.0 |
| 001 | 0 | 39 | 0 | 63 | 33.79 | 120.0 |
| 010 | 0 | 0 | 60 | 64 | 33.8 | 120.0 |
| 011 | 0 | 39 | 59 | 63 | 33.79 | 120.0 |
| 100 | 55 | 0 | 0 | 63 | 34.21 | 101.06 |
| 101 | 50 | 39 | 0 | 64 | 34.15 | 101.06 |
| 110 | 58 | 0 | 62 | 62 | 34.14 | 100.88 |
| 111 | 50 | 39 | 59 | 62 | 34.09 | 100.88 |
| frozen | 49 | 52 | 58 | 63 | 34.24 | 120.0 |
| cache_five | 0 | 0 | 0 | 61 | 33.8 | 120.0 |
| cache_111 | 50 | 39 | 59 | 62 | 34.09 | 100.88 |
| short_five | 0 | 0 | 0 | 62 | 33.8 | 120.0 |
| short_111 | 49 | 42 | 60 | 60 | 34.09 | 100.11 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/309919798312512c/block.json) | short_five | failed  | 0.297 → 0.269 → 0.294 → 0.408 → 0.433 | 24.18 | 0.0102 | 30 / 47 | 0.333 | — |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/156a53f00c8a4c6b/block.json) | five | typical | 0.041 → 0.012 → 0.033 → 0.033 → 0.016 | 0.61 | 0.0036 | 10 / 13 | 0.2575 | — |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/156a53f00c8a4c6b/block.json) | cache_111 | typical | 0.042 → 0.031 → 0.051 → 0.026 → 0.014 | 0.69 | 0.0045 | 13 / 15 | 0.276 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | five | failed worst | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.3887 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 000 | failed worst | 0.280 → 0.279 → 0.321 → 0.303 → 1.000 | 181.22 | 0.0535 | 16 / 35 | 0.3837 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 001 | failed worst | 0.280 → 0.279 → 0.321 → 0.303 → 1.000 | 181.22 | 0.0535 | 16 / 35 | 0.4115 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 010 | failed worst | 0.280 → 0.279 → 0.321 → 0.365 → 0.339 | 67.66 | 0.0537 | 20 / 31 | 0.4301 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 011 | failed worst | 0.280 → 0.279 → 0.321 → 0.365 → 0.339 | 67.66 | 0.0537 | 20 / 31 | 0.5024 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 100 | failed worst | 0.280 → 0.279 → 0.317 → 0.352 → 0.341 | 58.36 | 0.001 | 20 / 32 | 0.517 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 101 | failed worst | 0.280 → 0.279 → 0.317 → 0.352 → 0.341 | 58.36 | 0.001 | 20 / 32 | 0.4828 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 110 | failed worst | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.5115 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 111 | failed worst | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.4808 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | frozen | failed worst | 0.280 → 0.279 → 0.287 → 0.335 → 0.254 | 10.50 | 0.0108 | 18 / 28 | 0.4955 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | cache_five | failed worst | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.67 | 0.0534 | 17 / 35 | 0.3619 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | cache_111 | failed worst | 0.280 → 0.279 → 0.317 → 0.367 → 0.352 | 62.97 | 0.044 | 20 / 34 | 0.4096 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | short_five | failed worst | 0.280 → 0.279 → 0.321 → 0.304 → 1.000 | 181.58 | 0.0534 | 16 / 35 | 0.3074 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | short_111 | failed worst | 0.280 → 0.279 → 0.314 → 0.351 → 0.349 | 97.30 | 0.0404 | 20 / 36 | 0.3225 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.351 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | 000 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 335.65 | 0.0243 | 17 / 37 | 0.3378 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | 001 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 335.65 | 0.0243 | 17 / 37 | 0.3445 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | 010 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 333.94 | 0.0243 | 17 / 37 | 0.3425 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | 011 | failed  | 0.280 → 0.280 → 0.382 → 0.381 → 0.381 | 333.94 | 0.0243 | 17 / 37 | 0.3509 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | 110 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.327 | 151.00 | 0.0559 | 18 / 37 | 0.3901 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | 111 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.327 | 151.00 | 0.0559 | 18 / 37 | 0.3876 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | frozen | failed  | 0.280 → 0.280 → 0.326 → 0.309 → 0.309 | 190.11 | 0.0405 | 19 / 37 | 0.3973 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | cache_five | failed  | 0.280 → 0.280 → 0.327 → 0.330 → 0.326 | 169.86 | 0.0162 | 19 / 36 | 0.3277 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | cache_111 | failed  | 0.280 → 0.280 → 0.325 → 0.330 → 0.327 | 151.00 | 0.0559 | 18 / 37 | 0.348 | — |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | short_five | failed  | 0.280 → 0.280 → 0.327 → 0.323 → 0.274 | 108.86 | 0.0128 | 21 / 37 | 0.2792 | — |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 010 | failed  | 0.262 → 0.265 → 0.300 → 0.307 → 0.290 | 143.08 | 0.0343 | 18 / 35 | 0.3803 | — |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 110 | failed  | 0.262 → 0.265 → 0.300 → 0.307 → 0.290 | 143.08 | 0.0343 | 18 / 35 | 0.3935 | — |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/0cdf55c5dd6fd27b/block.json) | short_five | failed  | 0.264 → 0.265 → 0.301 → 0.280 → 0.271 | 78.60 | 0.0668 | 20 / 34 | 0.3086 | — |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 001 | failed  | 0.265 → 0.264 → 0.268 → 0.352 → 0.436 | 90.02 | 0.1155 | 16 / 27 | 0.3721 | — |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 101 | failed  | 0.265 → 0.264 → 0.268 → 0.352 → 0.436 | 90.02 | 0.1155 | 16 / 27 | 0.3929 | — |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/46f248ae41ee3f64/block.json) | short_111 | failed  | 0.919 → 0.917 → 0.907 → 0.908 → 1.000 | 1491.80 | 3.1312 | 24 / 55 | 0.3727 | — |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/46f248ae41ee3f64/block.json) | short_111 | failed  | 0.920 → 0.929 → 0.858 → 0.859 → 0.850 | 788.01 | 1.8696 | 27 / 53 | 0.3927 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/ea6481726fac9c6c/block.json) | 001 | failed  | 0.278 → 0.282 → 0.291 → 0.386 → 0.446 | 124.61 | 0.075 | 20 / 31 | 0.5114 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/ea6481726fac9c6c/block.json) | 010 | failed  | 0.278 → 0.282 → 0.311 → 0.392 → 0.402 | 115.97 | 0.1558 | 21 / 37 | 0.5068 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/ea6481726fac9c6c/block.json) | 101 | failed  | 0.278 → 0.282 → 0.291 → 0.386 → 0.446 | 124.61 | 0.075 | 20 / 31 | 0.6286 | — |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/ea6481726fac9c6c/block.json) | 110 | failed  | 0.278 → 0.282 → 0.311 → 0.392 → 0.402 | 115.97 | 0.1558 | 21 / 37 | 0.4949 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/548dbb56a5cc2192/block.json) | 000 | failed  | 0.244 → 0.241 → 0.215 → 0.233 → 0.255 | 66.64 | 0.0375 | 25 / 42 | 0.4561 | — |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/548dbb56a5cc2192/block.json) | 100 | failed  | 0.244 → 0.241 → 0.248 → 0.295 → 0.277 | 44.68 | 0.028 | 24 / 41 | 0.4615 | — |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/548dbb56a5cc2192/block.json) | 100 | failed  | 0.248 → 0.248 → 0.235 → 0.269 → 0.261 | 25.84 | 0.0159 | 25 / 40 | 0.4722 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/70e199efecef5ca0/block.json) | five | win | 0.253 → 0.221 → 0.208 → 0.235 → 0.235 | 78.53 | 0.0236 | 26 / 44 | 0.8788 | stage_5 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/70e199efecef5ca0/block.json) | 000 | failed win | 0.331 → 0.228 → 0.247 → 0.265 → 0.292 | 43.66 | 0.0361 | 30 / 43 | 0.7614 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/70e199efecef5ca0/block.json) | 001 | failed win | 0.331 → 0.228 → 0.247 → 0.265 → 0.292 | 43.66 | 0.0361 | 30 / 43 | 0.7754 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/70e199efecef5ca0/block.json) | cache_111 | win | 0.331 → 0.300 → 0.152 → 0.057 → 0.022 | 0.65 | 0.0115 | 30 / 44 | 0.7262 | — |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/70e199efecef5ca0/block.json) | short_five | failed win | 0.350 → 0.227 → 0.302 → 0.321 → 0.347 | 24.00 | 0.0026 | 30 / 48 | 0.8929 | stage_5 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/70e199efecef5ca0/block.json) | 000 | failed  | 0.356 → 0.248 → 0.286 → 0.279 → 0.301 | 35.44 | 0.0435 | 30 / 45 | 0.791 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/70e199efecef5ca0/block.json) | 010 | failed  | 0.356 → 0.341 → 0.237 → 0.323 → 0.327 | 24.21 | 0.0234 | 29 / 48 | 0.8492 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/70e199efecef5ca0/block.json) | 011 | failed  | 0.356 → 0.341 → 0.237 → 0.323 → 0.310 | 42.61 | 0.021 | 30 / 48 | 0.6486 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/70e199efecef5ca0/block.json) | frozen | failed  | 0.356 → 0.341 → 0.280 → 0.337 → 0.328 | 24.80 | 0.0364 | 30 / 47 | 0.9023 | stage_5 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/70e199efecef5ca0/block.json) | short_five | failed  | 0.375 → 0.229 → 0.328 → 0.324 → 0.345 | 18.83 | 0.0162 | 30 / 48 | 0.8151 | — |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/70e199efecef5ca0/block.json) | short_111 | failed  | 0.530 → 0.524 → 0.430 → 1.000 → 1.000 | 514.57 | 0.3709 | 25 / 56 | 0.5897 | — |

## Shape families

| Family | Method | Mean loss | Fail | Median s | p90 s |
|---|---:|---:|---:|---:|---:|
| concave_star | five | 0.1675 | 2 | 0.4362 | 0.7159 |
| concave_star | cache_111 | 0.12191 | 2 | 0.4344 | 0.6174 |
| fine_lobes | five | 0.06975 | 0 | 0.4596 | 0.6305 |
| fine_lobes | cache_111 | 0.06562 | 0 | 0.4996 | 0.5395 |
| narrow_notch | five | 0.01528 | 0 | 0.5245 | 0.6255 |
| narrow_notch | cache_111 | 0.01554 | 0 | 0.5452 | 0.7663 |
| smooth | five | 0.01848 | 0 | 0.3175 | 0.3528 |
| smooth | cache_111 | 0.0168 | 0 | 0.3346 | 0.3934 |

## Matched reuse

Exclude pairs interrupted by the clock from exact path checks only. The primary tables above include every return.

| Base | Uninterrupted pairs | Exactly equal accepted paths | Mean factors saved | Mean s saved [95%], all pairs |
|---|---:|---:|---:|---:|
| five | 62 | 62 | 16.0 | 0.02787 [0.01752, 0.03907] |
| 111 | 64 | 64 | 25.0 | 0.03709 [0.02555, 0.04801] |

## Decision execution

Counts of returned decisions, consumed choices and duplicate exposures. A position or frequency choice is consumed when its data enter the next fit. An order choice is consumed on stage entry.

| Method | Decided | Consumed | Duplicate exposures | Invalid final polygons | Reused probes |
|---|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 1 | 0 |
| 000 | 0 | 0 | 0 | 1 | 0 |
| 001 | 64 | 64 | 0 | 1 | 0 |
| 010 | 192 | 192 | 0 | 0 | 0 |
| 011 | 256 | 256 | 0 | 1 | 0 |
| 100 | 64 | 64 | 0 | 0 | 0 |
| 101 | 128 | 128 | 0 | 0 | 0 |
| 110 | 256 | 256 | 0 | 1 | 0 |
| 111 | 320 | 320 | 0 | 2 | 0 |
| frozen | 320 | 320 | 0 | 0 | 0 |
| cache_five | 0 | 0 | 0 | 1 | 0 |
| cache_111 | 320 | 320 | 0 | 2 | 192 |
| short_five | 0 | 0 | 0 | 1 | 0 |
| short_111 | 320 | 320 | 0 | 4 | 192 |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 | frozen | cache_five | cache_111 | short_five | short_111 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/ce618e949f24e47d/block.json) | 0.0125 | 0.0126 | 0.0108 | 0.0126 | 0.0108 | 0.0141 | 0.0235 | 0.0141 | 0.0214 | 0.0214 | 0.0125 | 0.0214 | 0.0125 | 0.0201 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/ce618e949f24e47d/block.json) | 0.0252 | 0.0252 | 0.0168 | 0.0252 | 0.0169 | 0.0179 | 0.0133 | 0.0179 | 0.0133 | 0.0119 | 0.0252 | 0.0133 | 0.0252 | 0.0125 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/309919798312512c/block.json) | 0.0201 | 0.0216 | 0.0216 | 0.0205 | 0.0205 | 0.0451 | 0.0451 | 0.0295 | 0.0295 | 0.0247 | 0.0201 | 0.0295 | 0.0220 | 0.0222 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/309919798312512c/block.json) | 0.0260 | 0.0263 | 0.0263 | 0.0260 | 0.0260 | 0.0256 | 0.0256 | 0.0155 | 0.0155 | 0.0223 | 0.0260 | 0.0155 | 0.4334 ∗ | 0.0219 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/a6c2de075fecae86/block.json) | 0.0133 | 0.0110 | 0.0110 | 0.0108 | 0.0108 | 0.0113 | 0.0113 | 0.0108 | 0.0108 | 0.0115 | 0.0133 | 0.0108 | 0.0282 | 0.0107 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/a6c2de075fecae86/block.json) | 0.0083 | 0.0083 | 0.0083 | 0.0082 | 0.0082 | 0.0088 | 0.0088 | 0.0088 | 0.0088 | 0.0081 | 0.0083 | 0.0088 | 0.0092 | 0.0086 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/1d086a5a259adfba/block.json) | 0.0421 | 0.0451 | 0.0451 | 0.0522 | 0.0522 | 0.0451 | 0.0451 | 0.0522 | 0.0522 | 0.0429 | 0.0421 | 0.0522 | 0.0420 | 0.0515 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/1d086a5a259adfba/block.json) | 0.0445 | 0.0440 | 0.0440 | 0.0441 | 0.0441 | 0.0440 | 0.0440 | 0.0441 | 0.0441 | 0.0553 | 0.0445 | 0.0441 | 0.0445 | 0.0442 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/156a53f00c8a4c6b/block.json) | 0.0209 | 0.0208 | 0.0149 | 0.0211 | 0.0149 | 0.0224 | 0.0137 | 0.0175 | 0.0133 | 0.0126 | 0.0209 | 0.0133 | 0.0209 | 0.0149 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/156a53f00c8a4c6b/block.json) | 0.0155 | 0.0155 | 0.0182 | 0.0155 | 0.0182 | 0.0183 | 0.0140 | 0.0138 | 0.0140 | 0.0140 | 0.0155 | 0.0140 | 0.0155 | 0.0140 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/aae79ffd16448543/block.json) | 0.3037 ∗ | 0.3032 ∗ | 0.3032 ∗ | 0.3388 ∗ | 0.3388 ∗ | 0.3409 ∗ | 0.3409 ∗ | 0.3519 ∗ | 0.3519 ∗ | 0.2544 ∗ | 0.3037 ∗ | 0.3519 ∗ | 0.3038 ∗ | 0.3495 ∗ |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/aae79ffd16448543/block.json) | 0.3264 ∗ | 0.3809 ∗ | 0.3809 ∗ | 0.3811 ∗ | 0.3811 ∗ | 0.2138 | 0.2138 | 0.3275 ∗ | 0.3275 ∗ | 0.3091 ∗ | 0.3264 ∗ | 0.3275 ∗ | 0.2736 ∗ | 0.2461 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/1f925e739b6ff795/block.json) | 0.0249 | 0.0249 | 0.0249 | 0.0251 | 0.0251 | 0.0240 | 0.0240 | 0.0247 | 0.0247 | 0.0294 | 0.0249 | 0.0247 | 0.0249 | 0.0243 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/1f925e739b6ff795/block.json) | 0.0192 | 0.0186 | 0.0186 | 0.0186 | 0.0186 | 0.0167 | 0.0167 | 0.0166 | 0.0166 | 0.0209 | 0.0192 | 0.0166 | 0.0192 | 0.0238 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/966dd57bb3152c47/block.json) | 0.0301 | 0.0312 | 0.0418 | 0.0261 | 0.0408 | 0.0364 | 0.0324 | 0.0220 | 0.0372 | 0.0372 | 0.0301 | 0.0372 | 0.0301 | 0.0368 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/966dd57bb3152c47/block.json) | 0.0237 | 0.0238 | 0.0249 | 0.0231 | 0.0243 | 0.0329 | 0.0265 | 0.0322 | 0.0294 | 0.0227 | 0.0237 | 0.0294 | 0.0237 | 0.0276 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/7386e73bf0d26639/block.json) | 0.0154 | 0.0154 | 0.0211 | 0.0154 | 0.0214 | 0.0144 | 0.0192 | 0.0145 | 0.0194 | 0.0119 | 0.0154 | 0.0194 | 0.0154 | 0.0194 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/7386e73bf0d26639/block.json) | 0.0319 | 0.0322 | 0.0302 | 0.0323 | 0.0301 | 0.0187 | 0.0288 | 0.0187 | 0.0280 | 0.0297 | 0.0319 | 0.0280 | 0.0319 | 0.0280 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 0.2324 | 0.1468 | 0.2353 | 0.2895 ∗ | 0.1645 | 0.1468 | 0.2353 | 0.2895 ∗ | 0.1645 | 0.1668 | 0.2324 | 0.1645 | 0.2707 ∗ | 0.2141 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 0.2059 | 0.1429 | 0.4357 ∗ | 0.1299 | 0.2422 | 0.1850 | 0.4357 ∗ | 0.1379 | 0.2422 | 0.1258 | 0.2059 | 0.2422 | 0.1926 | 0.2450 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/9a3f50952c19e892/block.json) | 0.0192 | 0.0194 | 0.0215 | 0.0195 | 0.0215 | 0.0194 | 0.0189 | 0.0232 | 0.0264 | 0.0155 | 0.0192 | 0.0264 | 0.0192 | 0.0200 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/9a3f50952c19e892/block.json) | 0.0142 | 0.0142 | 0.0176 | 0.0150 | 0.0178 | 0.0142 | 0.0203 | 0.0129 | 0.0144 | 0.0201 | 0.0142 | 0.0144 | 0.0142 | 0.0175 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/c33633e731af7875/block.json) | 0.0947 | 0.0945 | 0.0981 | 0.0953 | 0.0981 | 0.0948 | 0.0956 | 0.0948 | 0.0956 | 0.0923 | 0.0947 | 0.0956 | 0.0947 | 0.0926 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/c33633e731af7875/block.json) | 0.0958 | 0.0960 | 0.0960 | 0.0956 | 0.0956 | 0.0957 | 0.0957 | 0.1170 | 0.1170 | 0.1115 | 0.0958 | 0.1170 | 0.0959 | 0.0950 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/51b1127eddaae43f/block.json) | 0.0145 | 0.0145 | 0.0096 | 0.0145 | 0.0097 | 0.0149 | 0.0096 | 0.0149 | 0.0097 | 0.0126 | 0.0145 | 0.0097 | 0.0145 | 0.0096 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/51b1127eddaae43f/block.json) | 0.0151 | 0.0150 | 0.0156 | 0.0152 | 0.0156 | 0.0215 | 0.0156 | 0.0217 | 0.0156 | 0.0140 | 0.0151 | 0.0156 | 0.0151 | 0.0155 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/cf207047e575b673/block.json) | 0.0304 | 0.0282 | 0.0282 | 0.0758 | 0.0758 | 0.0259 | 0.0259 | 0.0259 | 0.0259 | 0.0886 | 0.0304 | 0.0259 | 0.0305 | 0.0271 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/cf207047e575b673/block.json) | 0.0321 | 0.0321 | 0.0321 | 0.0321 | 0.0321 | 0.0427 | 0.0427 | 0.0288 | 0.0288 | 0.0312 | 0.0321 | 0.0288 | 0.0321 | 0.0277 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/43d6a5df184bb195/block.json) | 0.0130 | 0.0130 | 0.0149 | 0.0131 | 0.0178 | 0.0130 | 0.0149 | 0.0225 | 0.0178 | 0.0178 | 0.0130 | 0.0178 | 0.0130 | 0.0178 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/43d6a5df184bb195/block.json) | 0.0136 | 0.0132 | 0.0108 | 0.0162 | 0.0125 | 0.0132 | 0.0108 | 0.0182 | 0.0125 | 0.0110 | 0.0136 | 0.0125 | 0.0136 | 0.0125 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/5a15edffc631f193/block.json) | 0.1000 | 0.1002 | 0.1046 | 0.1000 | 0.1005 | 0.1178 | 0.1042 | 0.1078 | 0.1040 | 0.1003 | 0.1000 | 0.1040 | 0.1001 | 0.1047 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/5a15edffc631f193/block.json) | 0.1079 | 0.1079 | 0.1036 | 0.1067 | 0.1062 | 0.1117 | 0.0978 | 0.1132 | 0.0972 | 0.1011 | 0.1079 | 0.0972 | 0.1079 | 0.1037 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/63b8e8847f72450b/block.json) | 0.0221 | 0.0222 | 0.0222 | 0.0219 | 0.0219 | 0.0270 | 0.0270 | 0.0229 | 0.0229 | 0.0219 | 0.0221 | 0.0229 | 0.0221 | 0.0229 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/63b8e8847f72450b/block.json) | 0.0277 | 0.0277 | 0.0260 | 0.0277 | 0.0260 | 0.0277 | 0.0260 | 0.0277 | 0.0260 | 0.0260 | 0.0277 | 0.0260 | 0.0277 | 0.0260 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/a48265a1076ed5be/block.json) | 0.1517 | 0.1257 | 0.0965 | 0.0351 | 0.0497 | 0.1196 | 0.0965 | 0.0393 | 0.0497 | 0.0610 | 0.1517 | 0.0497 | 0.1452 | 0.0498 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/a48265a1076ed5be/block.json) | 0.1794 | 0.1468 | 0.1023 | 0.0159 | 0.0546 | 0.1351 | 0.1023 | 0.0195 | 0.0546 | 0.0461 | 0.1794 | 0.0546 | 0.1785 | 0.0546 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/46f248ae41ee3f64/block.json) | 0.0129 | 0.0127 | 0.0127 | 0.0109 | 0.0109 | 0.0115 | 0.0115 | 0.0104 | 0.0104 | 0.0142 | 0.0129 | 0.0104 | 0.0460 | 0.9078 ∗ |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/46f248ae41ee3f64/block.json) | 0.0151 | 0.0172 | 0.0172 | 0.0147 | 0.0147 | 0.0087 | 0.0087 | 0.0130 | 0.0130 | 0.0148 | 0.0151 | 0.0130 | 0.0128 | 0.8496 ∗ |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/0be02748b0f17cc5/block.json) | 0.0625 | 0.0625 | 0.0626 | 0.0625 | 0.0626 | 0.0627 | 0.0632 | 0.0628 | 0.0632 | 0.0632 | 0.0625 | 0.0632 | 0.0624 | 0.0632 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/0be02748b0f17cc5/block.json) | 0.0637 | 0.0637 | 0.0632 | 0.0641 | 0.0633 | 0.0629 | 0.0620 | 0.0629 | 0.0637 | 0.0613 | 0.0637 | 0.0637 | 0.0637 | 0.0614 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/6861c5161e76faab/block.json) | 0.0120 | 0.0120 | 0.0141 | 0.0120 | 0.0141 | 0.0155 | 0.0187 | 0.0155 | 0.0187 | 0.0132 | 0.0120 | 0.0187 | 0.0120 | 0.0187 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/6861c5161e76faab/block.json) | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0086 | 0.0078 | 0.0078 | 0.0077 | 0.0077 | 0.0212 | 0.0086 | 0.0077 | 0.0086 | 0.0209 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/ea6481726fac9c6c/block.json) | 0.1677 | 0.2262 | 0.4459 ∗ | 0.4019 ∗ | 0.1846 | 0.2262 | 0.4459 ∗ | 0.4019 ∗ | 0.1846 | 0.1846 | 0.1677 | 0.1846 | 0.1677 | 0.1572 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/ea6481726fac9c6c/block.json) | 0.2069 | 0.1802 | 0.1802 | 0.1785 | 0.1785 | 0.1871 | 0.1871 | 0.1699 | 0.1699 | 0.1895 | 0.2069 | 0.1699 | 0.2069 | 0.1646 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/935b6ae172a43b9b/block.json) | 0.0175 | 0.0174 | 0.0174 | 0.0173 | 0.0173 | 0.0188 | 0.0188 | 0.0193 | 0.0193 | 0.0213 | 0.0175 | 0.0193 | 0.0175 | 0.0228 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/935b6ae172a43b9b/block.json) | 0.0174 | 0.0178 | 0.0178 | 0.0207 | 0.0207 | 0.0275 | 0.0275 | 0.0273 | 0.0273 | 0.0189 | 0.0174 | 0.0273 | 0.0174 | 0.0223 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/e271b667cac835a4/block.json) | 0.0732 | 0.0731 | 0.0693 | 0.0731 | 0.0642 | 0.0747 | 0.0663 | 0.0749 | 0.0592 | 0.0642 | 0.0732 | 0.0592 | 0.0733 | 0.0619 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/e271b667cac835a4/block.json) | 0.0759 | 0.0758 | 0.0654 | 0.0748 | 0.0645 | 0.0808 | 0.0723 | 0.0801 | 0.0625 | 0.0645 | 0.0759 | 0.0625 | 0.0759 | 0.0626 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/fd949c640739fcc6/block.json) | 0.0134 | 0.0134 | 0.0112 | 0.0135 | 0.0115 | 0.0150 | 0.0139 | 0.0157 | 0.0139 | 0.0139 | 0.0134 | 0.0139 | 0.0134 | 0.0137 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/fd949c640739fcc6/block.json) | 0.0312 | 0.0312 | 0.0213 | 0.0311 | 0.0213 | 0.0173 | 0.0172 | 0.0178 | 0.0172 | 0.0172 | 0.0312 | 0.0172 | 0.0312 | 0.0172 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/548dbb56a5cc2192/block.json) | 0.2019 | 0.2551 ∗ | 0.1768 | 0.1445 | 0.1211 | 0.2774 ∗ | 0.1888 | 0.1420 | 0.1201 | 0.1201 | 0.2019 | 0.1201 | 0.2020 | 0.1197 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/548dbb56a5cc2192/block.json) | 0.2458 | 0.2198 | 0.1824 | 0.1407 | 0.1173 | 0.2608 ∗ | 0.2133 | 0.1386 | 0.1347 | 0.1121 | 0.2458 | 0.1347 | 0.2419 | 0.1281 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/3a0bd2107892b715/block.json) | 0.0149 | 0.0144 | 0.0144 | 0.0143 | 0.0143 | 0.0136 | 0.0136 | 0.0138 | 0.0138 | 0.0149 | 0.0149 | 0.0138 | 0.0149 | 0.0216 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/3a0bd2107892b715/block.json) | 0.0158 | 0.0158 | 0.0158 | 0.0151 | 0.0151 | 0.0116 | 0.0116 | 0.0111 | 0.0111 | 0.0135 | 0.0158 | 0.0111 | 0.0158 | 0.0139 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/d4cb9f3ebe66345b/block.json) | 0.0545 | 0.0565 | 0.0593 | 0.0272 | 0.0279 | 0.0363 | 0.0414 | 0.0266 | 0.0278 | 0.0368 | 0.0545 | 0.0278 | 0.0546 | 0.0318 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/d4cb9f3ebe66345b/block.json) | 0.0713 | 0.0813 | 0.0680 | 0.0346 | 0.0340 | 0.0571 | 0.0645 | 0.0335 | 0.0340 | 0.0342 | 0.0713 | 0.0340 | 0.0494 | 0.0312 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/f715f8f8b490240f/block.json) | 0.0185 | 0.0185 | 0.0195 | 0.0185 | 0.0195 | 0.0173 | 0.0153 | 0.0173 | 0.0156 | 0.0195 | 0.0185 | 0.0156 | 0.0185 | 0.0168 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/f715f8f8b490240f/block.json) | 0.0111 | 0.0111 | 0.0121 | 0.0109 | 0.0121 | 0.0162 | 0.0121 | 0.0165 | 0.0121 | 0.0288 | 0.0111 | 0.0121 | 0.0111 | 0.0121 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/70e199efecef5ca0/block.json) | 0.2352 | 0.2921 ∗ | 0.2921 ∗ | 0.0163 | 0.0163 | 0.1385 | 0.1385 | 0.0219 | 0.0219 | 0.0211 | 0.2345 | 0.0219 | 0.3472 ∗ | 0.0702 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/70e199efecef5ca0/block.json) | 0.1145 | 0.3012 ∗ | 0.0257 | 0.3275 ∗ | 0.3103 ∗ | 0.1270 | 0.0257 | 0.0173 | 0.0292 | 0.3277 ∗ | 0.1038 | 0.0292 | 0.3451 ∗ | 0.4300 ∗ |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/06f77cd97d83a678/block.json) | 0.0122 | 0.0118 | 0.0118 | 0.0115 | 0.0115 | 0.0085 | 0.0085 | 0.0085 | 0.0085 | 0.0115 | 0.0122 | 0.0085 | 0.0124 | 0.0085 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/06f77cd97d83a678/block.json) | 0.0133 | 0.0137 | 0.0137 | 0.0155 | 0.0155 | 0.0125 | 0.0125 | 0.0134 | 0.0134 | 0.0141 | 0.0133 | 0.0134 | 0.0153 | 0.0124 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_0/52f2e6dede71928c/block.json) | 0.0868 | 0.0860 | 0.0792 | 0.0782 | 0.0759 | 0.0911 | 0.0762 | 0.0883 | 0.0770 | 0.0890 | 0.0868 | 0.0770 | 0.0867 | 0.0786 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_reuse_dev/draw_1/52f2e6dede71928c/block.json) | 0.0892 | 0.0877 | 0.0823 | 0.0837 | 0.0820 | 0.0892 | 0.0831 | 0.0904 | 0.0857 | 0.0823 | 0.0892 | 0.0857 | 0.0881 | 0.0925 |
