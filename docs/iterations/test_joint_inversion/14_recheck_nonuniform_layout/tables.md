# Paired noise results

Loss is one minus IoU. Area is symmetric difference over true area. Means weight objects equally. Percentiles pool individual runs. Intervals use 5,000 paired object resamples after averaging draws. Distances and material errors use valid estimates. All times in seconds.

## Hard four

| Method | Mean loss | Gain vs 000 [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.05625 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.0510 / 0.0866 | 0.05780 | 0 / 0 | 0.00979 | 0.0565 / 2.53 | 4.44 / 22.19 | 0.878 / 0.880 | 0.832 / 0.000 | 842.9 / 11399.1 | 9 |
| fixed | 0.07825 | -0.02199 [-0.07488, 0.00720] | -39.1% | 0.0542 / 0.1667 | 0.08403 | 0 / 0 | 0.00893 | 0.0813 / 3.81 | 5.00 / 25.00 | 0.454 / 0.847 | 0.522 / 0.000 | 437.1 / 8551.6 | 1 |
| fixed_hold | 0.08232 | -0.02607 [-0.08709, 0.00721] | -46.3% | 0.0542 / 0.1902 | 0.08943 | 0 / 0 | 0.01187 | 0.0802 / 3.76 | 5.00 / 25.00 | 0.652 / 0.835 | 0.622 / 0.000 | 559.3 / 10996.6 | 1 |
| adaptive | 0.07872 | -0.02247 [-0.03137, -0.01363] | -39.9% | 0.0673 / 0.1277 | 0.08291 | 0 / 0 | 0.01170 | 0.0836 / 3.76 | 4.38 / 21.88 | 0.878 / 0.880 | 0.681 / 0.198 | 1124.2 / 14258.4 | 16 |
| 001 | 0.05786 | -0.00161 [-0.00480, 0.00000] | -2.9% | 0.0510 / 0.0867 | 0.05958 | 0 / 0 | 0.00906 | 0.0581 / 2.60 | 4.50 / 22.50 | 0.878 / 0.879 | 0.817 / 0.005 | 838.1 / 11250.9 | 8 |
| 111 | 0.16897 | -0.11272 [-0.21874, -0.02230] | -200.4% | 0.1054 / 0.3620 | 0.22581 | 5 / 0 | 0.04272 | 0.2396 / 10.26 | 4.12 / 20.62 | 0.878 / 0.879 | 0.845 / 0.022 | 867.1 / 11438.1 | 13 |
| fixed_quarter_freq | 0.04769 | 0.00856 [-0.00054, 0.01766] | 15.2% | 0.0392 / 0.0671 | 0.04971 | 0 / 0 | 0.00907 | 0.0457 / 2.07 | 5.00 / 25.00 | 0.440 / 0.734 | 0.495 / 0.005 | 412.6 / 8068.1 | 1 |
| fixed_quarter | 0.04802 | 0.00824 [-0.00171, 0.01818] | 14.6% | 0.0392 / 0.0671 | 0.05005 | 0 / 0 | 0.00878 | 0.0462 / 2.09 | 5.00 / 25.00 | 0.433 / 0.727 | 0.494 / 0.000 | 415.4 / 8125.6 | 1 |

| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| 000 | fixed_quarter | 0.00824 [-0.00171, 0.01818] | 14.6% | 0.593 | 0.00000 [0.00000, 0.00000] |
| fixed | fixed_quarter | 0.03023 [-0.00340, 0.08762] | 38.6% | 0.945 | 0.00000 [0.00000, 0.00000] |
| fixed_hold | fixed_quarter | 0.03430 [-0.00340, 0.09984] | 41.7% | 0.794 | 0.00000 [0.00000, 0.00000] |
| adaptive | fixed_quarter | 0.03070 [0.01281, 0.04955] | 39.0% | 0.562 | 0.00000 [0.00000, 0.00000] |
| 001 | fixed_quarter | 0.00985 [-0.00168, 0.02138] | 17.0% | 0.601 | 0.00000 [0.00000, 0.00000] |
| 111 | fixed_quarter | 0.12096 [0.02767, 0.23258] | 71.6% | 0.569 | -0.31250 [-0.62500, -0.06250] |
| fixed_quarter_freq | fixed_quarter | -0.00032 [-0.00175, 0.00079] | -0.7% | 0.988 | 0.00000 [0.00000, 0.00000] |

## Loss by object and draw

| Object | 000 | fixed | fixed_hold | adaptive | 001 | 111 | fixed_quarter_freq | fixed_quarter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| c_shape | 0.02982 / 0.04828 / 0.02321 / 0.01648 | 0.02982 / 0.04015 / 0.02321 / 0.01648 | 0.02982 / 0.04015 / 0.02321 / 0.01648 | 0.04844 / 0.02522 / 0.02501 / 0.06585 | 0.02982 / 0.04831 / 0.02321 / 0.01648 | 0.30093 / 0.14254 / 0.02321 / 0.02923 | 0.03718 / 0.02666 / 0.02322 / 0.04213 | 0.03718 / 0.03600 / 0.02322 / 0.04213 |
| star | 0.04016 / 0.12910 / 0.04343 / 0.06542 | 0.17113 / 0.16235 / 0.15322 / 0.19347 | 0.17092 / 0.19088 / 0.18955 / 0.19397 | 0.05604 / 0.19622 / 0.05185 / 0.03635 | 0.04586 / 0.14516 / 0.06548 / 0.04720 | 0.19990 / 0.05696 / 0.29779 / 0.12238 | 0.13360 / 0.02796 / 0.03064 / 0.02542 | 0.13360 / 0.03665 / 0.01969 / 0.02347 |
| hook | 0.05686 / 0.04699 / 0.08478 / 0.06825 | 0.05689 / 0.04699 / 0.06096 / 0.05542 | 0.05689 / 0.04699 / 0.06096 / 0.05542 | 0.07749 / 0.11071 / 0.12965 / 0.08554 | 0.05687 / 0.04699 / 0.08489 / 0.06809 | 0.41200 / 0.31198 / 0.07564 / 0.49783 | 0.03503 / 0.03564 / 0.06424 / 0.04121 | 0.03503 / 0.03564 / 0.06424 / 0.04121 |
| cross | 0.05300 / 0.04892 / 0.08849 / 0.05682 | 0.05300 / 0.04893 / 0.08856 / 0.05134 | 0.05300 / 0.04893 / 0.08855 / 0.05134 | 0.05951 / 0.09723 / 0.06873 / 0.12567 | 0.05300 / 0.04892 / 0.08849 / 0.05702 | 0.05300 / 0.04893 / 0.08850 / 0.04278 | 0.06843 / 0.05070 / 0.05531 / 0.06576 | 0.06843 / 0.05070 / 0.05531 / 0.06576 |

Draws in order 10 11 12 13

Wall 170.65 s. Peak RSS 1162.5 MiB.

## c_shape

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | 000 | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.8377 | 0.0000 | 5 / 5 | 5 | 33.171 | 663 / 9327 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | fixed | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.3998 | 0.0000 | 5 / 5 | 5 | 33.171 | 236 / 4420 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | fixed_hold | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.6680 | 0.0000 | 5 / 5 | 5 | 33.171 | 560 / 10900 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | adaptive | 0.04844 | 0.04921 | 0.01246 | 2.37 | 0 | 0.8777 | 0.2327 | 4 / 4 | 5 | 18.198 | 1019 / 12248 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | 001 | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.8477 | 0.0049 | 5 / 5 | 5 | 33.171 | 672 / 9435 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | 111 | 0.30093 | 0.31487 | 0.16247 | 18.23 | 1 | 0.8784 | 0.0213 | 4 / 3 | 5 | 1664.851 | 642 / 7705 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.03718 | 0.03806 | 0.01077 | 1.66 | 0 | 0.4049 | 0.0048 | 5 / 5 | 5 | 35.939 | 228 / 4235 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c5c6ac0f135/block.json) | fixed_quarter | 0.03718 | 0.03806 | 0.01077 | 1.66 | 0 | 0.3992 | 0.0000 | 5 / 5 | 5 | 35.939 | 219 / 4055 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | 000 | 0.04828 | 0.04930 | 0.00914 | 2.37 | 0 | 0.8803 | 0.0000 | 4 / 4 | 5 | 19.068 | 818 / 10472 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | fixed | 0.04015 | 0.04086 | 0.00512 | 2.31 | 0 | 0.4643 | 0.0000 | 5 / 5 | 5 | 28.806 | 331 / 6320 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | fixed_hold | 0.04015 | 0.04086 | 0.00512 | 2.31 | 0 | 0.8597 | 0.0000 | 5 / 5 | 5 | 28.806 | 813 / 15960 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | adaptive | 0.02522 | 0.02552 | 0.00140 | 1.13 | 0 | 0.8779 | 0.2158 | 4 / 4 | 5 | 23.789 | 1026 / 13082 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | 001 | 0.04831 | 0.04934 | 0.00919 | 2.41 | 0 | 0.8780 | 0.0046 | 4 / 4 | 5 | 19.065 | 802 / 10180 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | 111 | 0.14254 | 0.15130 | 0.00405 | 5.68 | 0 | 0.8776 | 0.0127 | 3 / 3 | 5 | 523.872 | 817 / 9540 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.02666 | 0.02700 | 0.00116 | 1.18 | 0 | 0.4724 | 0.0048 | 5 / 5 | 5 | 26.656 | 353 / 6785 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c5c6ac0f135/block.json) | fixed_quarter | 0.03600 | 0.03668 | 0.00096 | 1.46 | 0 | 0.5322 | 0.0000 | 5 / 5 | 5 | 23.427 | 434 / 8405 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | 000 | 0.02321 | 0.02348 | 0.00049 | 1.03 | 0 | 0.7698 | 0.0000 | 5 / 5 | 5 | 30.221 | 659 / 9319 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | fixed | 0.02321 | 0.02348 | 0.00049 | 1.03 | 0 | 0.3609 | 0.0000 | 5 / 5 | 5 | 30.221 | 180 / 3300 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | fixed_hold | 0.02321 | 0.02348 | 0.00049 | 1.03 | 0 | 0.7121 | 0.0000 | 5 / 5 | 5 | 30.221 | 576 / 11220 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | adaptive | 0.02501 | 0.02531 | 0.00257 | 1.24 | 0 | 0.8803 | 0.2224 | 5 / 5 | 5 | 20.610 | 1089 / 14243 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | 001 | 0.02321 | 0.02348 | 0.00049 | 1.03 | 0 | 0.8160 | 0.0046 | 5 / 5 | 5 | 30.221 | 668 / 9427 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | 111 | 0.02321 | 0.02348 | 0.00049 | 1.03 | 0 | 0.8010 | 0.0295 | 5 / 5 | 5 | 30.221 | 704 / 9859 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.02322 | 0.02346 | 0.00432 | 0.92 | 0 | 0.4178 | 0.0048 | 5 / 5 | 5 | 38.199 | 245 / 4575 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c5c6ac0f135/block.json) | fixed_quarter | 0.02322 | 0.02346 | 0.00432 | 0.92 | 0 | 0.4108 | 0.0000 | 5 / 5 | 5 | 38.199 | 236 / 4395 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | 000 | 0.01648 | 0.01662 | 0.00117 | 0.68 | 0 | 0.7880 | 0.0000 | 5 / 5 | 5 | 31.586 | 651 / 9288 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | fixed | 0.01648 | 0.01662 | 0.00117 | 0.68 | 0 | 0.3993 | 0.0000 | 5 / 5 | 5 | 31.586 | 248 / 4685 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | fixed_hold | 0.01648 | 0.01662 | 0.00117 | 0.68 | 0 | 0.8096 | 0.0000 | 5 / 5 | 5 | 31.586 | 782 / 15365 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | adaptive | 0.06585 | 0.06764 | 0.01028 | 3.09 | 0 | 0.8797 | 0.0000 | 3 / 3 | 5 | 3.201 | 835 / 9870 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | 001 | 0.01648 | 0.01662 | 0.00117 | 0.68 | 0 | 0.7872 | 0.0050 | 5 / 5 | 5 | 31.586 | 660 / 9396 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | 111 | 0.02923 | 0.02950 | 0.00991 | 0.95 | 0 | 0.8778 | 0.0296 | 5 / 5 | 5 | 35.875 | 807 / 10460 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.04213 | 0.04304 | 0.00384 | 1.60 | 0 | 0.5306 | 0.0062 | 5 / 5 | 5 | 25.011 | 293 / 5560 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c5c6ac0f135/block.json) | fixed_quarter | 0.04213 | 0.04304 | 0.00384 | 1.60 | 0 | 0.4967 | 0.0000 | 5 / 5 | 5 | 25.011 | 284 / 5380 |

## star

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | 000 | 0.04016 | 0.04070 | 0.01096 | 2.38 | 0 | 0.7197 | 0.0000 | 5 / 5 | 5 | 20.907 | 807 / 12224 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | fixed | 0.17113 | 0.19042 | 0.01659 | 9.26 | 0 | 0.8200 | 0.0000 | 5 / 5 | 4 | 176.156 | 700 / 13860 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | fixed_hold | 0.17092 | 0.19013 | 0.01631 | 9.09 | 0 | 0.6353 | 0.0000 | 5 / 5 | 4 | 176.427 | 541 / 10680 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | adaptive | 0.05604 | 0.05779 | 0.00507 | 3.22 | 0 | 0.8779 | 0.3384 | 4 / 4 | 5 | 12.164 | 1325 / 16895 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | 001 | 0.04586 | 0.04676 | 0.00621 | 2.00 | 0 | 0.6402 | 0.0050 | 5 / 5 | 5 | 19.453 | 726 / 10132 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | 111 | 0.19990 | 0.22118 | 0.01977 | 14.28 | 0 | 0.8789 | 0.0207 | 4 / 4 | 5 | 347.925 | 929 / 11278 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | fixed_quarter_freq | 0.13360 | 0.14895 | 0.05376 | 8.88 | 0 | 0.7090 | 0.0050 | 5 / 5 | 3 | 92.730 | 587 / 11600 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/cbb1e156d68/block.json) | fixed_quarter | 0.13360 | 0.14895 | 0.05376 | 8.88 | 0 | 0.7217 | 0.0000 | 5 / 5 | 3 | 92.730 | 588 / 11620 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | 000 | 0.12910 | 0.13515 | 0.02649 | 7.44 | 0 | 0.8802 | 0.0000 | 3 / 3 | 5 | 11.974 | 850 / 10080 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | fixed | 0.16235 | 0.17715 | 0.00822 | 9.31 | 0 | 0.8749 | 0.0000 | 5 / 5 | 4 | 134.055 | 702 / 13800 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | fixed_hold | 0.19088 | 0.21693 | 0.03555 | 8.95 | 0 | 0.8775 | 0.0000 | 5 / 5 | 3 | 101.801 | 716 / 14080 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | adaptive | 0.19622 | 0.22191 | 0.02226 | 16.96 | 0 | 0.8791 | 0.1621 | 5 / 5 | 5 | 1049.264 | 998 / 13241 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | 001 | 0.14516 | 0.15301 | 0.02911 | 8.93 | 0 | 0.8788 | 0.0046 | 3 / 3 | 5 | 9.955 | 819 / 9708 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | 111 | 0.05696 | 0.05829 | 0.00599 | 3.10 | 0 | 0.8777 | 0.0214 | 4 / 4 | 5 | 41.215 | 906 / 11762 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | fixed_quarter_freq | 0.02796 | 0.02820 | 0.00751 | 1.67 | 0 | 0.7460 | 0.0048 | 5 / 5 | 5 | 54.909 | 707 / 13940 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/cbb1e156d68/block.json) | fixed_quarter | 0.03665 | 0.03724 | 0.00320 | 2.12 | 0 | 0.7323 | 0.0000 | 5 / 5 | 5 | 54.901 | 658 / 12960 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | 000 | 0.04343 | 0.04413 | 0.00911 | 2.30 | 0 | 0.6670 | 0.0000 | 5 / 5 | 5 | 26.308 | 751 / 11352 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | fixed | 0.15322 | 0.16842 | 0.01177 | 9.94 | 0 | 0.7835 | 0.0000 | 5 / 5 | 4 | 139.749 | 642 / 12700 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | fixed_hold | 0.18955 | 0.21478 | 0.03259 | 9.53 | 0 | 0.6868 | 0.0000 | 5 / 5 | 3 | 80.374 | 556 / 10980 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | adaptive | 0.05185 | 0.05308 | 0.00331 | 2.94 | 0 | 0.8795 | 0.1658 | 5 / 5 | 5 | 31.178 | 1136 / 14337 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | 001 | 0.06548 | 0.06751 | 0.00576 | 2.94 | 0 | 0.6785 | 0.0045 | 5 / 5 | 5 | 29.897 | 795 / 10260 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | 111 | 0.29779 | 0.35663 | 0.02339 | 19.44 | 1 | 0.8780 | 0.0299 | 5 / 3 | 4 | 365.245 | 894 / 12528 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | fixed_quarter_freq | 0.03064 | 0.03110 | 0.00079 | 1.46 | 0 | 0.7223 | 0.0047 | 5 / 5 | 5 | 19.204 | 735 / 14560 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/cbb1e156d68/block.json) | fixed_quarter | 0.01969 | 0.01990 | 0.00277 | 0.93 | 0 | 0.7027 | 0.0000 | 5 / 5 | 5 | 20.971 | 706 / 13980 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | 000 | 0.06542 | 0.06722 | 0.00820 | 2.86 | 0 | 0.8781 | 0.0000 | 4 / 4 | 5 | 17.550 | 829 / 10828 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | fixed | 0.19347 | 0.22197 | 0.04912 | 8.78 | 0 | 0.8798 | 0.0000 | 5 / 5 | 3 | 48.035 | 742 / 14700 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | fixed_hold | 0.19397 | 0.22250 | 0.04832 | 8.87 | 0 | 0.7370 | 0.0000 | 5 / 5 | 3 | 47.908 | 637 / 12600 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | adaptive | 0.03635 | 0.03683 | 0.00694 | 1.58 | 0 | 0.8778 | 0.1849 | 5 / 5 | 5 | 31.096 | 1141 / 14617 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | 001 | 0.04720 | 0.04829 | 0.00203 | 2.25 | 0 | 0.6666 | 0.0046 | 5 / 5 | 5 | 35.481 | 748 / 11276 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | 111 | 0.12238 | 0.12905 | 0.01594 | 5.97 | 0 | 0.8797 | 0.0215 | 4 / 4 | 5 | 38.908 | 969 / 12578 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | fixed_quarter_freq | 0.02542 | 0.02589 | 0.00842 | 1.06 | 0 | 0.8801 | 0.0050 | 5 / 5 | 5 | 22.513 | 718 / 14235 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/cbb1e156d68/block.json) | fixed_quarter | 0.02347 | 0.02386 | 0.00635 | 1.24 | 0 | 0.8780 | 0.0000 | 5 / 5 | 5 | 19.147 | 859 / 17055 |

## hook

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | 000 | 0.05686 | 0.05800 | 0.01371 | 1.68 | 0 | 0.8776 | 0.0000 | 5 / 5 | 5 | 24.443 | 837 / 11234 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | fixed | 0.05689 | 0.05803 | 0.01372 | 1.69 | 0 | 0.4443 | 0.0000 | 5 / 5 | 5 | 24.422 | 404 / 7905 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | fixed_hold | 0.05689 | 0.05803 | 0.01372 | 1.69 | 0 | 0.5997 | 0.0000 | 5 / 5 | 5 | 24.422 | 552 / 10865 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | adaptive | 0.07749 | 0.08048 | 0.00430 | 2.42 | 0 | 0.8783 | 0.1500 | 4 / 4 | 5 | 17.998 | 1087 / 14159 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | 001 | 0.05687 | 0.05801 | 0.01371 | 1.69 | 0 | 0.8777 | 0.0045 | 5 / 5 | 5 | 24.438 | 851 / 11442 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | 111 | 0.41200 | 0.67159 | 0.15240 | 30.01 | 1 | 0.8788 | 0.0126 | 3 / 3 | 5 | 1937.053 | 838 / 9966 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | fixed_quarter_freq | 0.03503 | 0.03553 | 0.00374 | 1.03 | 0 | 0.5053 | 0.0048 | 5 / 5 | 5 | 32.251 | 452 / 8865 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8f5aee871a/block.json) | fixed_quarter | 0.03503 | 0.03553 | 0.00374 | 1.03 | 0 | 0.4967 | 0.0000 | 5 / 5 | 5 | 32.251 | 443 / 8685 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | 000 | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.8237 | 0.0000 | 5 / 5 | 5 | 20.434 | 805 / 10870 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | fixed | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.3111 | 0.0000 | 5 / 5 | 5 | 20.434 | 221 / 4245 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | fixed_hold | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.4131 | 0.0000 | 5 / 5 | 5 | 20.434 | 311 / 6045 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | adaptive | 0.11071 | 0.11627 | 0.00428 | 3.38 | 0 | 0.8779 | 0.1673 | 4 / 4 | 5 | 16.981 | 1141 / 13617 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | 001 | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.8776 | 0.0044 | 5 / 5 | 5 | 20.434 | 814 / 10978 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | 111 | 0.31198 | 0.39527 | 0.01226 | 20.14 | 1 | 0.8791 | 0.0126 | 3 / 3 | 5 | 734.747 | 859 / 10218 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | fixed_quarter_freq | 0.03564 | 0.03644 | 0.00731 | 1.03 | 0 | 0.4561 | 0.0048 | 5 / 5 | 5 | 34.718 | 404 / 7905 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8f5aee871a/block.json) | fixed_quarter | 0.03564 | 0.03644 | 0.00731 | 1.03 | 0 | 0.4551 | 0.0000 | 5 / 5 | 5 | 34.718 | 395 / 7725 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | 000 | 0.08478 | 0.08603 | 0.03676 | 3.06 | 0 | 0.8781 | 0.0000 | 3 / 3 | 5 | 12.407 | 854 / 10158 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | fixed | 0.06096 | 0.06228 | 0.01200 | 2.45 | 0 | 0.6155 | 0.0000 | 5 / 5 | 5 | 27.915 | 646 / 12745 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | fixed_hold | 0.06096 | 0.06228 | 0.01200 | 2.45 | 0 | 0.7167 | 0.0000 | 5 / 5 | 5 | 27.915 | 727 / 14365 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | adaptive | 0.12965 | 0.13205 | 0.06429 | 3.79 | 0 | 0.8790 | 0.1255 | 4 / 4 | 5 | 27.282 | 1081 / 14017 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | 001 | 0.08489 | 0.08614 | 0.03687 | 3.10 | 0 | 0.8780 | 0.0045 | 3 / 3 | 5 | 12.409 | 868 / 10326 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | 111 | 0.07564 | 0.07691 | 0.02896 | 2.67 | 0 | 0.8786 | 0.0127 | 3 / 3 | 5 | 15.313 | 843 / 10026 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | fixed_quarter_freq | 0.06424 | 0.06738 | 0.01787 | 1.93 | 0 | 0.4140 | 0.0047 | 5 / 5 | 5 | 21.267 | 334 / 6505 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8f5aee871a/block.json) | fixed_quarter | 0.06424 | 0.06738 | 0.01787 | 1.93 | 0 | 0.4065 | 0.0000 | 5 / 5 | 5 | 21.267 | 325 / 6325 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | 000 | 0.06825 | 0.07030 | 0.01552 | 2.19 | 0 | 0.8798 | 0.0000 | 3 / 3 | 5 | 17.796 | 682 / 8124 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | fixed | 0.05542 | 0.05695 | 0.00350 | 1.86 | 0 | 0.3622 | 0.0000 | 5 / 5 | 5 | 31.513 | 275 / 5325 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | fixed_hold | 0.05542 | 0.05695 | 0.00350 | 1.86 | 0 | 0.5054 | 0.0000 | 5 / 5 | 5 | 31.513 | 416 / 8145 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | adaptive | 0.08554 | 0.09191 | 0.03115 | 2.95 | 0 | 0.8776 | 0.1951 | 5 / 5 | 5 | 20.601 | 1112 / 14654 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | 001 | 0.06809 | 0.07013 | 0.01545 | 2.19 | 0 | 0.8790 | 0.0045 | 3 / 3 | 5 | 17.817 | 686 / 8172 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | 111 | 0.49783 | 0.94424 | 0.22815 | 30.85 | 1 | 0.8789 | 0.0094 | 3 / 3 | 4 | 1372.333 | 694 / 8268 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | fixed_quarter_freq | 0.04121 | 0.04189 | 0.00799 | 1.04 | 0 | 0.3783 | 0.0048 | 5 / 5 | 5 | 23.252 | 289 / 5605 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8f5aee871a/block.json) | fixed_quarter | 0.04121 | 0.04189 | 0.00799 | 1.04 | 0 | 0.3758 | 0.0000 | 5 / 5 | 5 | 23.252 | 280 / 5425 |

## cross

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | 000 | 0.05300 | 0.05439 | 0.00279 | 2.16 | 0 | 0.7955 | 0.0000 | 5 / 5 | 5 | 22.171 | 981 / 14352 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | fixed | 0.05300 | 0.05438 | 0.00279 | 2.16 | 0 | 0.2848 | 0.0000 | 5 / 5 | 5 | 22.171 | 262 / 5140 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | fixed_hold | 0.05300 | 0.05438 | 0.00279 | 2.16 | 0 | 0.3021 | 0.0000 | 5 / 5 | 5 | 22.171 | 281 / 5520 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | adaptive | 0.05951 | 0.06106 | 0.00395 | 2.14 | 0 | 0.8775 | 0.1509 | 5 / 5 | 5 | 25.031 | 1179 / 16663 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | 001 | 0.05300 | 0.05439 | 0.00279 | 2.16 | 0 | 0.8003 | 0.0044 | 5 / 5 | 5 | 22.171 | 990 / 14460 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | 111 | 0.05300 | 0.05439 | 0.00279 | 2.16 | 0 | 0.8542 | 0.0296 | 5 / 5 | 5 | 22.171 | 1013 / 15156 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.06843 | 0.07120 | 0.00852 | 2.67 | 0 | 0.3028 | 0.0047 | 5 / 5 | 5 | 26.044 | 291 / 5720 |
| [10](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_10/c8479e6f4a0/block.json) | fixed_quarter | 0.06843 | 0.07120 | 0.00852 | 2.67 | 0 | 0.2971 | 0.0000 | 5 / 5 | 5 | 26.044 | 282 / 5540 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | 000 | 0.04892 | 0.04998 | 0.00828 | 2.12 | 0 | 0.8784 | 0.0000 | 5 / 5 | 5 | 22.411 | 1091 / 14837 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | fixed | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.3619 | 0.0000 | 5 / 5 | 5 | 22.411 | 319 / 6205 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | fixed_hold | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.4141 | 0.0000 | 5 / 5 | 5 | 22.411 | 371 / 7245 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | adaptive | 0.09723 | 0.10275 | 0.00384 | 4.29 | 0 | 0.8780 | 0.3965 | 4 / 4 | 5 | 19.762 | 1370 / 16355 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | 001 | 0.04892 | 0.04998 | 0.00828 | 2.12 | 0 | 0.8775 | 0.0044 | 5 / 5 | 5 | 22.411 | 1095 / 14845 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | 111 | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.7925 | 0.0298 | 5 / 5 | 5 | 22.411 | 894 / 12633 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.05070 | 0.05200 | 0.00008 | 1.88 | 0 | 0.3903 | 0.0048 | 5 / 5 | 5 | 19.819 | 390 / 7700 |
| [11](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_11/c8479e6f4a0/block.json) | fixed_quarter | 0.05070 | 0.05200 | 0.00008 | 1.88 | 0 | 0.3834 | 0.0000 | 5 / 5 | 5 | 19.819 | 381 / 7520 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | 000 | 0.08849 | 0.09266 | 0.00079 | 5.14 | 0 | 0.8789 | 0.0000 | 5 / 5 | 5 | 36.679 | 1077 / 15889 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | fixed | 0.08856 | 0.09274 | 0.00078 | 5.15 | 0 | 0.4816 | 0.0000 | 5 / 5 | 5 | 36.676 | 518 / 10235 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | fixed_hold | 0.08855 | 0.09272 | 0.00079 | 5.14 | 0 | 0.5010 | 0.0000 | 5 / 5 | 5 | 36.677 | 541 / 10695 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | adaptive | 0.06873 | 0.07121 | 0.00325 | 3.29 | 0 | 0.8805 | 0.2025 | 5 / 4 | 5 | 14.006 | 1167 / 14564 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | 001 | 0.08849 | 0.09266 | 0.00079 | 5.14 | 0 | 0.8782 | 0.0044 | 5 / 5 | 5 | 36.679 | 1086 / 15997 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | 111 | 0.08850 | 0.09267 | 0.00078 | 5.14 | 0 | 0.8778 | 0.0306 | 5 / 5 | 5 | 36.679 | 1002 / 15209 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.05531 | 0.05705 | 0.00401 | 2.28 | 0 | 0.2381 | 0.0048 | 5 / 5 | 5 | 16.689 | 191 / 3720 |
| [12](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_12/c8479e6f4a0/block.json) | fixed_quarter | 0.05531 | 0.05705 | 0.00401 | 2.28 | 0 | 0.2445 | 0.0000 | 5 / 5 | 5 | 16.689 | 182 / 3540 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | 000 | 0.05682 | 0.05823 | 0.00530 | 2.63 | 0 | 0.8782 | 0.0000 | 4 / 4 | 5 | 9.525 | 1131 / 14032 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | fixed | 0.05134 | 0.05263 | 0.00146 | 1.87 | 0 | 0.5119 | 0.0000 | 5 / 5 | 5 | 20.984 | 567 / 11240 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | fixed_hold | 0.05134 | 0.05263 | 0.00146 | 1.87 | 0 | 0.5098 | 0.0000 | 5 / 5 | 5 | 20.984 | 569 / 11280 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | adaptive | 0.12567 | 0.13359 | 0.00781 | 5.38 | 0 | 0.8797 | 0.2568 | 4 / 4 | 5 | 15.392 | 1281 / 15572 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | 001 | 0.05702 | 0.05845 | 0.00530 | 2.62 | 0 | 0.8789 | 0.0043 | 4 / 4 | 5 | 9.527 | 1130 / 13980 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | 111 | 0.04278 | 0.04356 | 0.00786 | 2.35 | 0 | 0.8799 | 0.0301 | 5 / 5 | 5 | 20.867 | 1062 / 15824 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.06576 | 0.06818 | 0.00496 | 2.78 | 0 | 0.4231 | 0.0057 | 5 / 5 | 5 | 31.976 | 384 / 7580 |
| [13](../../../../results/joint_inversion/2027-01-01_recheck_nonuniform_layout/draw_13/c8479e6f4a0/block.json) | fixed_quarter | 0.06576 | 0.06818 | 0.00496 | 2.78 | 0 | 0.3652 | 0.0000 | 5 / 5 | 5 | 31.976 | 375 / 7400 |

