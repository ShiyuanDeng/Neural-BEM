# Paired noise results

Loss is one minus IoU. Area is symmetric difference over true area. Means weight objects equally. Percentiles pool individual runs. Intervals use 5,000 paired object resamples after averaging draws. Distances and material errors use valid estimates. All times in seconds.

## Hard four

| Method | Mean loss | Gain vs 000 [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.04574 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.0480 / 0.0542 | 0.04667 | 0 / 0 | 0.00785 | 0.0442 / 1.97 | 5.00 / 25.00 | 0.859 / 1.160 | 0.924 / 0.000 | 990.9 / 14082.0 | 0 |
| fixed | 0.07616 | -0.03042 [-0.09127, 0.00000] | -66.5% | 0.0510 / 0.1650 | 0.08117 | 0 / 0 | 0.00782 | 0.0772 / 3.65 | 5.00 / 25.00 | 0.422 / 0.818 | 0.491 / 0.000 | 396.9 / 7736.9 | 0 |
| fixed_hold | 0.07970 | -0.03396 [-0.10189, 0.00000] | -74.3% | 0.0510 / 0.1769 | 0.08611 | 0 / 0 | 0.01120 | 0.0759 / 3.59 | 5.00 / 25.00 | 0.612 / 0.854 | 0.589 / 0.000 | 518.8 / 10174.4 | 0 |
| adaptive | 0.08122 | -0.03549 [-0.08047, -0.00470] | -77.6% | 0.0593 / 0.1400 | 0.08750 | 1 / 0 | 0.00563 | 0.1069 / 5.10 | 5.00 / 25.00 | 1.176 / 1.482 | 0.935 / 0.280 | 1658.8 / 23311.2 | 0 |
| 001 | 0.04707 | -0.00133 [-0.00400, 0.00000] | -2.9% | 0.0480 / 0.0555 | 0.04808 | 0 / 0 | 0.00725 | 0.0438 / 1.96 | 5.00 / 25.00 | 0.867 / 1.137 | 0.909 / 0.005 | 972.4 / 13667.5 | 0 |
| 111 | 0.16466 | -0.11893 [-0.19289, -0.03419] | -260.0% | 0.0888 / 0.3342 | 0.20594 | 3 / 0 | 0.04985 | 0.2464 / 10.63 | 5.00 / 25.00 | 1.209 / 1.410 | 1.130 / 0.030 | 1238.5 / 17233.5 | 0 |
| fixed_quarter_freq | 0.05190 | -0.00616 [-0.02603, 0.01031] | -13.5% | 0.0364 / 0.0880 | 0.05467 | 0 / 0 | 0.01161 | 0.0538 / 2.50 | 5.00 / 25.00 | 0.461 / 0.719 | 0.488 / 0.005 | 426.5 / 8343.8 | 0 |
| fixed_quarter | 0.05415 | -0.00842 [-0.03046, 0.01031] | -18.4% | 0.0369 / 0.0880 | 0.05701 | 0 / 0 | 0.01104 | 0.0557 / 2.59 | 5.00 / 25.00 | 0.473 / 0.692 | 0.490 / 0.000 | 425.0 / 8313.8 | 0 |

| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| 000 | fixed_quarter | -0.00842 [-0.03046, 0.01031] | -18.4% | 0.531 | 0.00000 [0.00000, 0.00000] |
| fixed | fixed_quarter | 0.02200 [-0.00510, 0.06081] | 28.9% | 1.000 | 0.00000 [0.00000, 0.00000] |
| fixed_hold | fixed_quarter | 0.02555 [-0.00510, 0.07143] | 32.1% | 0.832 | 0.00000 [0.00000, 0.00000] |
| adaptive | fixed_quarter | 0.02707 [0.00341, 0.05072] | 33.3% | 0.404 | -0.12500 [-0.37500, 0.00000] |
| 001 | fixed_quarter | -0.00708 [-0.02646, 0.01031] | -15.1% | 0.536 | 0.00000 [0.00000, 0.00000] |
| 111 | fixed_quarter | 0.11051 [0.02734, 0.19533] | 67.1% | 0.423 | -0.37500 [-0.50000, -0.12500] |
| fixed_quarter_freq | fixed_quarter | -0.00225 [-0.00451, 0.00000] | -4.3% | 0.995 | 0.00000 [0.00000, 0.00000] |

## Loss by object and draw

| Object | 000 | fixed | fixed_hold | adaptive | 001 | 111 | fixed_quarter_freq | fixed_quarter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| c_shape | 0.02982 / 0.04015 | 0.02982 / 0.04015 | 0.02982 / 0.04015 | 0.03835 / 0.02826 | 0.02982 / 0.04015 | 0.30093 / 0.04258 | 0.03718 / 0.02666 | 0.03718 / 0.03600 |
| star | 0.04016 / 0.04994 | 0.17113 / 0.16235 | 0.17092 / 0.19088 | 0.04141 / 0.25081 | 0.04586 / 0.05490 | 0.29928 / 0.03608 | 0.13360 / 0.02796 | 0.13360 / 0.03665 |
| hook | 0.05689 / 0.04699 | 0.05689 / 0.04699 | 0.05689 / 0.04699 | 0.05914 / 0.09245 | 0.05689 / 0.04699 | 0.41197 / 0.12454 | 0.03503 / 0.03564 | 0.03503 / 0.03564 |
| cross | 0.05300 / 0.04893 | 0.05300 / 0.04893 | 0.05300 / 0.04893 | 0.05952 / 0.07983 | 0.05300 / 0.04893 | 0.05300 / 0.04893 | 0.06843 / 0.05070 | 0.06843 / 0.05070 |

Draws in order 10 11

Wall 61.59 s. Peak RSS 1162.5 MiB.

## c_shape

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | 000 | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.8283 | 0.0000 | 5 / 5 | 5 | 33.171 | 663 / 9327 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | fixed | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.3923 | 0.0000 | 5 / 5 | 5 | 33.171 | 236 / 4420 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | fixed_hold | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.6646 | 0.0000 | 5 / 5 | 5 | 33.171 | 560 / 10900 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | adaptive | 0.03835 | 0.03892 | 0.00634 | 1.79 | 0 | 1.2499 | 0.3184 | 5 / 5 | 5 | 23.739 | 1604 / 22058 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | 001 | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.8328 | 0.0046 | 5 / 5 | 5 | 33.171 | 672 / 9435 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | 111 | 0.30093 | 0.31487 | 0.16247 | 18.23 | 1 | 1.0412 | 0.0305 | 5 / 3 | 5 | 1664.851 | 812 / 10415 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.03718 | 0.03806 | 0.01077 | 1.66 | 0 | 0.4003 | 0.0049 | 5 / 5 | 5 | 35.939 | 228 / 4235 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c5c6ac0f135/block.json) | fixed_quarter | 0.03718 | 0.03806 | 0.01077 | 1.66 | 0 | 0.4100 | 0.0000 | 5 / 5 | 5 | 35.939 | 219 / 4055 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | 000 | 0.04015 | 0.04086 | 0.00512 | 2.31 | 0 | 1.1303 | 0.0000 | 5 / 5 | 5 | 28.806 | 1173 / 16752 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | fixed | 0.04015 | 0.04086 | 0.00512 | 2.31 | 0 | 0.4602 | 0.0000 | 5 / 5 | 5 | 28.806 | 331 / 6320 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | fixed_hold | 0.04015 | 0.04086 | 0.00512 | 2.31 | 0 | 0.8442 | 0.0000 | 5 / 5 | 5 | 28.806 | 813 / 15960 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | adaptive | 0.02826 | 0.02862 | 0.00103 | 1.25 | 0 | 0.9984 | 0.2428 | 5 / 5 | 5 | 31.992 | 1231 / 16582 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | 001 | 0.04015 | 0.04086 | 0.00512 | 2.31 | 0 | 1.1355 | 0.0045 | 5 / 5 | 5 | 28.806 | 1182 / 16860 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | 111 | 0.04258 | 0.04339 | 0.00465 | 2.40 | 0 | 1.4466 | 0.0299 | 5 / 5 | 5 | 30.921 | 1602 / 22800 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.02666 | 0.02700 | 0.00116 | 1.18 | 0 | 0.4680 | 0.0047 | 5 / 5 | 5 | 26.656 | 353 / 6785 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c5c6ac0f135/block.json) | fixed_quarter | 0.03600 | 0.03668 | 0.00096 | 1.46 | 0 | 0.5225 | 0.0000 | 5 / 5 | 5 | 23.427 | 434 / 8405 |

## star

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | 000 | 0.04016 | 0.04070 | 0.01096 | 2.38 | 0 | 0.6928 | 0.0000 | 5 / 5 | 5 | 20.907 | 807 / 12224 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | fixed | 0.17113 | 0.19042 | 0.01659 | 9.26 | 0 | 0.8062 | 0.0000 | 5 / 5 | 4 | 176.156 | 700 / 13860 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | fixed_hold | 0.17092 | 0.19013 | 0.01631 | 9.09 | 0 | 0.6209 | 0.0000 | 5 / 5 | 4 | 176.427 | 541 / 10680 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | adaptive | 0.04141 | 0.04236 | 0.00330 | 2.25 | 0 | 1.3982 | 0.4467 | 5 / 5 | 5 | 15.568 | 2125 / 30765 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | 001 | 0.04586 | 0.04676 | 0.00621 | 2.00 | 0 | 0.6409 | 0.0044 | 5 / 5 | 5 | 19.453 | 726 / 10132 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | 111 | 0.29928 | 0.34285 | 0.05578 | 18.89 | 1 | 1.2785 | 0.0296 | 5 / 3 | 5 | 844.930 | 1384 / 19508 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | fixed_quarter_freq | 0.13360 | 0.14895 | 0.05376 | 8.88 | 0 | 0.7100 | 0.0062 | 5 / 5 | 3 | 92.730 | 587 / 11600 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/cbb1e156d68/block.json) | fixed_quarter | 0.13360 | 0.14895 | 0.05376 | 8.88 | 0 | 0.6892 | 0.0000 | 5 / 5 | 3 | 92.730 | 588 / 11620 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | 000 | 0.04994 | 0.05081 | 0.01410 | 2.76 | 0 | 1.2278 | 0.0000 | 5 / 5 | 5 | 37.744 | 1340 / 18460 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | fixed | 0.16235 | 0.17715 | 0.00822 | 9.31 | 0 | 0.8460 | 0.0000 | 5 / 5 | 4 | 134.055 | 702 / 13800 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | fixed_hold | 0.19088 | 0.21693 | 0.03555 | 8.95 | 0 | 0.8763 | 0.0000 | 5 / 5 | 3 | 101.801 | 721 / 14180 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | adaptive | 0.25081 | 0.28789 | 0.00674 | 26.25 | 1 | 1.0563 | 0.1574 | 5 / 3 | 4 | 14.527 | 1203 / 17341 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | 001 | 0.05490 | 0.05605 | 0.01402 | 3.00 | 0 | 1.1394 | 0.0045 | 5 / 5 | 5 | 39.717 | 1219 / 16588 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | 111 | 0.03608 | 0.03663 | 0.00492 | 2.08 | 0 | 1.1398 | 0.0294 | 5 / 5 | 5 | 50.338 | 1291 / 18952 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | fixed_quarter_freq | 0.02796 | 0.02820 | 0.00751 | 1.67 | 0 | 0.7386 | 0.0047 | 5 / 5 | 5 | 54.909 | 707 / 13940 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/cbb1e156d68/block.json) | fixed_quarter | 0.03665 | 0.03724 | 0.00320 | 2.12 | 0 | 0.6989 | 0.0000 | 5 / 5 | 5 | 54.901 | 658 / 12960 |

## hook

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | 000 | 0.05689 | 0.05803 | 0.01372 | 1.69 | 0 | 1.0211 | 0.0000 | 5 / 5 | 5 | 24.422 | 1042 / 15334 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | fixed | 0.05689 | 0.05803 | 0.01372 | 1.69 | 0 | 0.4523 | 0.0000 | 5 / 5 | 5 | 24.422 | 404 / 7905 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | fixed_hold | 0.05689 | 0.05803 | 0.01372 | 1.69 | 0 | 0.6021 | 0.0000 | 5 / 5 | 5 | 24.422 | 552 / 10865 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | adaptive | 0.05914 | 0.06143 | 0.00784 | 1.49 | 0 | 1.1025 | 0.2073 | 5 / 5 | 5 | 26.426 | 1437 / 20199 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | 001 | 0.05689 | 0.05803 | 0.01372 | 1.69 | 0 | 1.0408 | 0.0068 | 5 / 5 | 5 | 24.422 | 1051 / 15442 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | 111 | 0.41197 | 0.67148 | 0.15232 | 30.00 | 1 | 1.3605 | 0.0308 | 5 / 3 | 5 | 1937.047 | 1408 / 17946 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | fixed_quarter_freq | 0.03503 | 0.03553 | 0.00374 | 1.03 | 0 | 0.5006 | 0.0061 | 5 / 5 | 5 | 32.251 | 452 / 8865 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8f5aee871a/block.json) | fixed_quarter | 0.03503 | 0.03553 | 0.00374 | 1.03 | 0 | 0.4947 | 0.0000 | 5 / 5 | 5 | 32.251 | 443 / 8685 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | 000 | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.8165 | 0.0000 | 5 / 5 | 5 | 20.434 | 805 / 10870 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | fixed | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.3188 | 0.0000 | 5 / 5 | 5 | 20.434 | 221 / 4245 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | fixed_hold | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.4027 | 0.0000 | 5 / 5 | 5 | 20.434 | 311 / 6045 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | adaptive | 0.09245 | 0.09609 | 0.00800 | 2.77 | 0 | 1.6763 | 0.2653 | 5 / 5 | 5 | 27.411 | 2361 / 33177 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | 001 | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.8272 | 0.0045 | 5 / 5 | 5 | 20.434 | 814 / 10978 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | 111 | 0.12454 | 0.13391 | 0.00759 | 9.17 | 0 | 1.3937 | 0.0308 | 5 / 5 | 5 | 102.608 | 1504 / 20458 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | fixed_quarter_freq | 0.03564 | 0.03644 | 0.00731 | 1.03 | 0 | 0.4536 | 0.0046 | 5 / 5 | 5 | 34.718 | 404 / 7905 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8f5aee871a/block.json) | fixed_quarter | 0.03564 | 0.03644 | 0.00731 | 1.03 | 0 | 0.4509 | 0.0000 | 5 / 5 | 5 | 34.718 | 395 / 7725 |

## cross

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | 000 | 0.05300 | 0.05439 | 0.00279 | 2.16 | 0 | 0.7839 | 0.0000 | 5 / 5 | 5 | 22.171 | 981 / 14352 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | fixed | 0.05300 | 0.05438 | 0.00279 | 2.16 | 0 | 0.2807 | 0.0000 | 5 / 5 | 5 | 22.171 | 262 / 5140 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | fixed_hold | 0.05300 | 0.05438 | 0.00279 | 2.16 | 0 | 0.2978 | 0.0000 | 5 / 5 | 5 | 22.171 | 281 / 5520 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | adaptive | 0.05952 | 0.06106 | 0.00395 | 2.14 | 0 | 0.9460 | 0.1503 | 5 / 5 | 5 | 25.030 | 1269 / 18463 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | 001 | 0.05300 | 0.05439 | 0.00279 | 2.16 | 0 | 0.7959 | 0.0043 | 5 / 5 | 5 | 22.171 | 990 / 14460 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | 111 | 0.05300 | 0.05439 | 0.00279 | 2.16 | 0 | 0.8431 | 0.0293 | 5 / 5 | 5 | 22.171 | 1013 / 15156 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.06843 | 0.07120 | 0.00852 | 2.67 | 0 | 0.3005 | 0.0047 | 5 / 5 | 5 | 26.044 | 291 / 5720 |
| [10](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_10/c8479e6f4a0/block.json) | fixed_quarter | 0.06843 | 0.07120 | 0.00852 | 2.67 | 0 | 0.2957 | 0.0000 | 5 / 5 | 5 | 26.044 | 282 / 5540 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | 000 | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.8893 | 0.0000 | 5 / 5 | 5 | 22.411 | 1116 / 15337 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | fixed | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.3679 | 0.0000 | 5 / 5 | 5 | 22.411 | 319 / 6205 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | fixed_hold | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.4034 | 0.0000 | 5 / 5 | 5 | 22.411 | 371 / 7245 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | adaptive | 0.07983 | 0.08366 | 0.00787 | 2.86 | 0 | 1.2926 | 0.4551 | 5 / 5 | 5 | 38.534 | 2040 / 27905 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | 001 | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.9009 | 0.0044 | 5 / 5 | 5 | 22.411 | 1125 / 15445 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | 111 | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.7772 | 0.0303 | 5 / 5 | 5 | 22.411 | 894 / 12633 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.05070 | 0.05200 | 0.00008 | 1.88 | 0 | 0.3691 | 0.0046 | 5 / 5 | 5 | 19.819 | 390 / 7700 |
| [11](../../../../results/joint_inversion/2027-01-01_test_double_time/draw_11/c8479e6f4a0/block.json) | fixed_quarter | 0.05070 | 0.05200 | 0.00008 | 1.88 | 0 | 0.3607 | 0.0000 | 5 / 5 | 5 | 19.819 | 381 / 7520 |

