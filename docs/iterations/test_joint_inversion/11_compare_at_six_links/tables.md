# Paired noise results

Loss is one minus IoU. Area is symmetric difference over true area. Means weight objects equally. Percentiles pool individual runs. Intervals use 5,000 paired object resamples after averaging draws. Distances and material errors use valid estimates. All times in seconds.

## Hard four

| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.06958 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.0470 / 0.1520 | 0.07424 | 0 / 0 | 0.00633 | 0.0772 / 3.67 | 6.00 / 30.00 | 0.489 / 0.841 | 0.531 / 0.000 | 433.4 / 10182.8 | 1 |
| fixed_hold | 0.06958 | -0.00000 [-0.00001, -0.00000] | -0.0% | 0.0470 / 0.1520 | 0.07424 | 0 / 0 | 0.00633 | 0.0773 / 3.67 | 6.00 / 30.00 | 0.576 / 0.897 | 0.609 / 0.000 | 534.2 / 12603.8 | 0 |
| adaptive | 0.05503 | 0.01455 [-0.02275, 0.07965] | 20.9% | 0.0520 / 0.0731 | 0.05640 | 0 / 0 | 0.00773 | 0.0547 / 2.39 | 4.38 / 21.88 | 0.960 / 0.961 | 0.793 / 0.167 | 1206.4 / 15473.4 | 8 |
| late_hold | 0.04637 | 0.02321 [-0.00546, 0.07462] | 33.4% | 0.0470 / 0.0731 | 0.04785 | 0 / 0 | 0.00846 | 0.0449 / 2.02 | 5.38 / 26.88 | 0.959 / 0.960 | 0.942 / 0.000 | 1021.1 / 15356.5 | 7 |
| late | 0.05894 | 0.01064 [-0.00000, 0.03193] | 15.3% | 0.0432 / 0.1101 | 0.06354 | 0 / 0 | 0.00932 | 0.1517 / 7.45 | 5.88 / 29.38 | 0.942 / 0.959 | 0.909 / 0.000 | 956.1 / 15596.5 | 4 |

| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| fixed | late | 0.01064 [-0.00000, 0.03193] | 15.3% | 1.712 | 0.00000 [0.00000, 0.00000] |
| fixed_hold | late | 0.01064 [-0.00000, 0.03193] | 15.3% | 1.491 | 0.00000 [0.00000, 0.00000] |
| adaptive | late | -0.00391 [-0.04772, 0.02275] | -7.1% | 0.947 | 0.00000 [0.00000, 0.00000] |
| late_hold | late | -0.01257 [-0.04270, 0.00546] | -27.1% | 0.965 | 0.00000 [0.00000, 0.00000] |

## Loss by object and draw

| Object | fixed | fixed_hold | adaptive | late_hold | late |
|---|---:|---:|---:|---:|---:|
| c_shape | 0.02383 / 0.01580 | 0.02384 / 0.01581 | 0.04267 / 0.03923 | 0.02388 / 0.01388 | 0.02384 / 0.01580 |
| star | 0.15846 / 0.14921 | 0.15846 / 0.14922 | 0.03489 / 0.04630 | 0.07361 / 0.03506 | 0.02566 / 0.19687 |
| hook | 0.04243 / 0.05005 | 0.04243 / 0.05005 | 0.07029 / 0.07092 | 0.05761 / 0.05005 | 0.04243 / 0.05005 |
| cross | 0.04395 / 0.07288 | 0.04395 / 0.07288 | 0.05770 / 0.07821 | 0.04396 / 0.07289 | 0.04396 / 0.07289 |

Draws in order 6 7

Wall 52.32 s. Peak RSS 1162.5 MiB.

## c_shape

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c5c6ac0f135/block.json) | fixed | 0.02383 | 0.02417 | 0.00326 | 1.04 | 0 | 0.4649 | 0.0000 | 6 / 6 | 5 | 35.711 | 319 / 7326 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c5c6ac0f135/block.json) | fixed_hold | 0.02384 | 0.02417 | 0.00326 | 1.04 | 0 | 0.5652 | 0.0000 | 6 / 6 | 5 | 35.711 | 421 / 9774 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c5c6ac0f135/block.json) | adaptive | 0.04267 | 0.04346 | 0.00496 | 1.94 | 0 | 0.9596 | 0.2656 | 4 / 4 | 5 | 17.611 | 1157 / 14254 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c5c6ac0f135/block.json) | late_hold | 0.02388 | 0.02426 | 0.00448 | 1.17 | 0 | 0.9586 | 0.0000 | 5 / 5 | 5 | 26.500 | 974 / 14079 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c5c6ac0f135/block.json) | late | 0.02384 | 0.02417 | 0.00326 | 1.04 | 0 | 0.9605 | 0.0000 | 6 / 6 | 5 | 35.710 | 983 / 17207 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c5c6ac0f135/block.json) | fixed | 0.01580 | 0.01595 | 0.00087 | 0.66 | 0 | 0.4905 | 0.0000 | 6 / 6 | 5 | 28.214 | 359 / 8286 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c5c6ac0f135/block.json) | fixed_hold | 0.01581 | 0.01595 | 0.00087 | 0.66 | 0 | 0.9239 | 0.0000 | 6 / 6 | 5 | 28.214 | 897 / 21198 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c5c6ac0f135/block.json) | adaptive | 0.03923 | 0.03979 | 0.01011 | 1.66 | 0 | 0.9597 | 0.2210 | 5 / 5 | 5 | 23.981 | 1114 / 14888 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c5c6ac0f135/block.json) | late_hold | 0.01388 | 0.01400 | 0.00134 | 0.56 | 0 | 0.9604 | 0.0000 | 6 / 6 | 5 | 28.757 | 935 / 15531 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c5c6ac0f135/block.json) | late | 0.01580 | 0.01595 | 0.00087 | 0.66 | 0 | 0.8993 | 0.0000 | 6 / 6 | 5 | 28.214 | 867 / 16515 |

## star

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/cbb1e156d68/block.json) | fixed | 0.15846 | 0.17452 | 0.00593 | 10.63 | 0 | 0.7905 | 0.0000 | 6 / 6 | 4 | 137.858 | 673 / 15984 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/cbb1e156d68/block.json) | fixed_hold | 0.15846 | 0.17452 | 0.00592 | 10.64 | 0 | 0.7876 | 0.0000 | 6 / 6 | 4 | 137.856 | 690 / 16392 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/cbb1e156d68/block.json) | adaptive | 0.03489 | 0.03554 | 0.00394 | 1.83 | 0 | 0.9599 | 0.1771 | 5 / 5 | 5 | 21.507 | 1266 / 17297 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/cbb1e156d68/block.json) | late_hold | 0.07361 | 0.07599 | 0.01285 | 4.63 | 0 | 0.9583 | 0.0000 | 4 / 4 | 5 | 70.884 | 1040 / 12936 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/cbb1e156d68/block.json) | late | 0.02566 | 0.02600 | 0.00011 | 1.34 | 0 | 0.9590 | 0.0000 | 5 / 5 | 5 | 45.584 | 1014 / 13864 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/cbb1e156d68/block.json) | fixed | 0.14921 | 0.16295 | 0.00288 | 9.37 | 0 | 0.9583 | 0.0000 | 6 / 6 | 4 | 176.384 | 762 / 18030 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/cbb1e156d68/block.json) | fixed_hold | 0.14922 | 0.16297 | 0.00290 | 9.38 | 0 | 0.8859 | 0.0000 | 6 / 6 | 4 | 176.394 | 744 / 17598 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/cbb1e156d68/block.json) | adaptive | 0.04630 | 0.04729 | 0.00860 | 2.71 | 0 | 0.9604 | 0.2011 | 5 / 5 | 5 | 24.920 | 1240 / 15805 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/cbb1e156d68/block.json) | late_hold | 0.03506 | 0.03586 | 0.00820 | 1.95 | 0 | 0.9599 | 0.0000 | 4 / 4 | 5 | 21.742 | 1028 / 13452 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/cbb1e156d68/block.json) | late | 0.19687 | 0.22585 | 0.03263 | 48.88 | 0 | 0.7870 | 0.0000 | 6 / 3 | 4 | 86.716 | 624 / 7764 |

## hook

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8f5aee871a/block.json) | fixed | 0.04243 | 0.04390 | 0.01496 | 1.47 | 0 | 0.4877 | 0.0000 | 6 / 6 | 5 | 32.746 | 435 / 10230 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8f5aee871a/block.json) | fixed_hold | 0.04243 | 0.04390 | 0.01496 | 1.47 | 0 | 0.5858 | 0.0000 | 6 / 6 | 5 | 32.746 | 544 / 12846 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8f5aee871a/block.json) | adaptive | 0.07029 | 0.07267 | 0.00009 | 2.78 | 0 | 0.9624 | 0.2311 | 4 / 4 | 5 | 18.462 | 1261 / 16442 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8f5aee871a/block.json) | late_hold | 0.05761 | 0.06029 | 0.01811 | 1.67 | 0 | 0.9586 | 0.0000 | 6 / 5 | 5 | 22.079 | 1000 / 14890 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8f5aee871a/block.json) | late | 0.04243 | 0.04390 | 0.01496 | 1.47 | 0 | 0.9590 | 0.0000 | 6 / 6 | 5 | 32.746 | 1020 / 17650 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8f5aee871a/block.json) | fixed | 0.05005 | 0.05208 | 0.01837 | 1.43 | 0 | 0.5082 | 0.0000 | 6 / 6 | 5 | 41.356 | 452 / 10638 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8f5aee871a/block.json) | fixed_hold | 0.05005 | 0.05208 | 0.01837 | 1.43 | 0 | 0.5193 | 0.0000 | 6 / 6 | 5 | 41.356 | 434 / 10206 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8f5aee871a/block.json) | adaptive | 0.07092 | 0.07252 | 0.01734 | 2.18 | 0 | 0.9598 | 0.0944 | 4 / 4 | 5 | 14.412 | 1156 / 13957 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8f5aee871a/block.json) | late_hold | 0.05005 | 0.05208 | 0.01837 | 1.43 | 0 | 0.9596 | 0.0000 | 6 / 6 | 5 | 41.357 | 1041 / 17152 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8f5aee871a/block.json) | late | 0.05005 | 0.05208 | 0.01837 | 1.43 | 0 | 0.9258 | 0.0000 | 6 / 6 | 5 | 41.356 | 990 / 16960 |

## cross

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8479e6f4a0/block.json) | fixed | 0.04395 | 0.04483 | 0.00276 | 1.69 | 0 | 0.2666 | 0.0000 | 6 / 6 | 5 | 37.238 | 225 / 5280 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8479e6f4a0/block.json) | fixed_hold | 0.04395 | 0.04483 | 0.00276 | 1.69 | 0 | 0.3293 | 0.0000 | 6 / 6 | 5 | 37.238 | 304 / 7176 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8479e6f4a0/block.json) | adaptive | 0.05770 | 0.05927 | 0.00636 | 2.55 | 0 | 0.9592 | 0.0722 | 4 / 4 | 5 | 20.510 | 1226 / 15492 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8479e6f4a0/block.json) | late_hold | 0.04396 | 0.04484 | 0.00276 | 1.69 | 0 | 0.9599 | 0.0000 | 6 / 6 | 5 | 37.239 | 1179 / 18208 |
| [6](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_6/c8479e6f4a0/block.json) | late | 0.04396 | 0.04484 | 0.00276 | 1.69 | 0 | 0.9581 | 0.0000 | 6 / 6 | 5 | 37.239 | 1179 / 18208 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8479e6f4a0/block.json) | fixed | 0.07288 | 0.07550 | 0.00158 | 3.05 | 0 | 0.2804 | 0.0000 | 6 / 6 | 5 | 31.674 | 242 / 5688 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8479e6f4a0/block.json) | fixed_hold | 0.07288 | 0.07550 | 0.00158 | 3.05 | 0 | 0.2780 | 0.0000 | 6 / 6 | 5 | 31.674 | 240 / 5640 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8479e6f4a0/block.json) | adaptive | 0.07821 | 0.08065 | 0.01044 | 3.45 | 0 | 0.9590 | 0.0719 | 4 / 4 | 5 | 31.487 | 1231 / 15652 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8479e6f4a0/block.json) | late_hold | 0.07289 | 0.07551 | 0.00158 | 3.05 | 0 | 0.8168 | 0.0000 | 6 / 6 | 5 | 31.673 | 972 / 16604 |
| [7](../../../../results/joint_inversion/2027-01-01_compare_at_six_links/draw_7/c8479e6f4a0/block.json) | late | 0.07289 | 0.07551 | 0.00158 | 3.05 | 0 | 0.8207 | 0.0000 | 6 / 6 | 5 | 31.673 | 972 / 16604 |

