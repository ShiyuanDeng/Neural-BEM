# Paired noise results

Loss is one minus IoU. Area is symmetric difference over true area. Means weight objects equally. Percentiles pool individual runs. Intervals use 5,000 paired object resamples after averaging draws. Distances and material errors use valid estimates. All times in seconds.

## Hard four

| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.09705 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.0508 / 0.2607 | 0.10967 | 3 / 0 | 0.01769 | 0.1016 / 4.88 | 5.00 / 25.00 | 0.443 / 0.878 | 0.516 / 0.000 | 419.4 / 8207.2 | 3 |
| fixed_hold | 0.07782 | 0.01923 [-0.00000, 0.05770] | 19.8% | 0.0508 / 0.1760 | 0.08399 | 0 / 0 | 0.01039 | 0.0775 / 3.66 | 5.00 / 25.00 | 0.571 / 0.815 | 0.577 / 0.000 | 507.6 / 9972.2 | 0 |
| adaptive | 0.06369 | 0.03336 [-0.02889, 0.14923] | 34.4% | 0.0673 / 0.0910 | 0.06563 | 0 / 0 | 0.01080 | 0.0581 / 2.53 | 4.00 / 20.00 | 0.879 / 0.882 | 0.713 / 0.166 | 1101.2 / 13879.4 | 16 |
| late_hold | 0.11623 | -0.01918 [-0.20847, 0.15634] | -19.8% | 0.0503 / 0.3474 | 0.16183 | 3 / 0 | 0.02589 | 0.4417 / 17.43 | 4.56 / 22.81 | 0.872 / 0.879 | 0.808 / 0.000 | 805.2 / 10811.4 | 8 |
| late | 0.05084 | 0.04622 [-0.00078, 0.13877] | 47.6% | 0.0433 / 0.0661 | 0.05237 | 0 / 0 | 0.00856 | 0.0719 / 3.38 | 4.69 / 23.44 | 0.838 / 0.879 | 0.774 / 0.000 | 777.9 / 10711.1 | 7 |

| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| fixed | late | 0.04622 [-0.00078, 0.13877] | 47.6% | 1.498 | -0.18750 [-0.56250, 0.00000] |
| fixed_hold | late | 0.02698 [-0.00078, 0.08107] | 34.7% | 1.340 | 0.00000 [0.00000, 0.00000] |
| adaptive | late | 0.01286 [-0.01046, 0.02956] | 20.2% | 0.880 | 0.00000 [0.00000, 0.00000] |
| late_hold | late | 0.06539 [-0.01794, 0.20946] | 56.3% | 0.957 | -0.18750 [-0.56250, 0.00000] |

## Loss by object and draw

| Object | fixed | fixed_hold | adaptive | late_hold | late |
|---|---:|---:|---:|---:|---:|
| c_shape | 0.02957 / 0.04067 / 0.03868 / 0.02653 | 0.02957 / 0.04068 / 0.03868 / 0.02653 | 0.07603 / 0.03564 / 0.05604 / 0.03378 | 0.03417 / 0.05032 / 0.03868 / 0.05549 | 0.03552 / 0.04067 / 0.03868 / 0.02653 |
| star | 0.16889 / 0.26437 / 0.32138 / 0.25710 | 0.16369 / 0.18832 / 0.18794 / 0.16405 | 0.04084 / 0.03837 / 0.03580 / 0.06576 | 0.03464 / 0.05028 / 0.04473 / 0.03386 | 0.14274 / 0.05028 / 0.04473 / 0.03386 |
| hook | 0.05483 / 0.04765 / 0.04919 / 0.05048 | 0.05483 / 0.04765 / 0.04919 / 0.05048 | 0.10915 / 0.08050 / 0.06890 / 0.06954 | 0.28853 / 0.40629 / 0.04730 / 0.57186 | 0.04177 / 0.04765 / 0.04107 / 0.06635 |
| cross | 0.05106 / 0.06580 / 0.03438 / 0.05230 | 0.05106 / 0.06580 / 0.03438 / 0.05230 | 0.09302 / 0.07189 / 0.05484 / 0.08898 | 0.05106 / 0.06580 / 0.03438 / 0.05230 | 0.05106 / 0.06580 / 0.03438 / 0.05230 |

Draws in order 2 3 4 5

Wall 93.96 s. Peak RSS 1162.5 MiB.

## c_shape

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c5c6ac0f135/block.json) | fixed | 0.02957 | 0.03011 | 0.00401 | 0.97 | 0 | 0.4683 | 0.0000 | 5 / 5 | 5 | 28.635 | 333 / 6385 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c5c6ac0f135/block.json) | fixed_hold | 0.02957 | 0.03011 | 0.00401 | 0.97 | 0 | 0.4736 | 0.0000 | 5 / 5 | 5 | 28.635 | 300 / 5725 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c5c6ac0f135/block.json) | adaptive | 0.07603 | 0.07810 | 0.01142 | 3.30 | 0 | 0.8777 | 0.3445 | 3 / 3 | 5 | 7.343 | 1115 / 13140 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c5c6ac0f135/block.json) | late_hold | 0.03417 | 0.03488 | 0.00168 | 1.25 | 0 | 0.8803 | 0.0000 | 4 / 4 | 5 | 21.224 | 766 / 9043 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c5c6ac0f135/block.json) | late | 0.03552 | 0.03628 | 0.00174 | 1.31 | 0 | 0.8781 | 0.0000 | 4 / 4 | 5 | 20.864 | 824 / 9999 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c5c6ac0f135/block.json) | fixed | 0.04067 | 0.04172 | 0.01120 | 1.62 | 0 | 0.4520 | 0.0000 | 5 / 5 | 5 | 37.373 | 302 / 5740 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c5c6ac0f135/block.json) | fixed_hold | 0.04068 | 0.04172 | 0.01120 | 1.62 | 0 | 0.6767 | 0.0000 | 5 / 5 | 5 | 37.372 | 555 / 10800 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c5c6ac0f135/block.json) | adaptive | 0.03564 | 0.03612 | 0.00598 | 1.24 | 0 | 0.8811 | 0.1134 | 4 / 4 | 5 | 29.210 | 960 / 11750 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c5c6ac0f135/block.json) | late_hold | 0.05032 | 0.05170 | 0.00569 | 1.89 | 0 | 0.8793 | 0.0000 | 4 / 4 | 5 | 29.269 | 725 / 8761 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c5c6ac0f135/block.json) | late | 0.04067 | 0.04172 | 0.01120 | 1.62 | 0 | 0.7096 | 0.0000 | 5 / 5 | 5 | 37.373 | 504 / 7229 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c5c6ac0f135/block.json) | fixed | 0.03868 | 0.03927 | 0.01053 | 1.51 | 0 | 0.4273 | 0.0000 | 5 / 5 | 5 | 25.720 | 283 / 5385 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c5c6ac0f135/block.json) | fixed_hold | 0.03868 | 0.03927 | 0.01053 | 1.51 | 0 | 0.5849 | 0.0000 | 5 / 5 | 5 | 25.720 | 458 / 8885 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c5c6ac0f135/block.json) | adaptive | 0.05604 | 0.05715 | 0.01201 | 2.77 | 0 | 0.8775 | 0.1295 | 4 / 4 | 5 | 33.870 | 973 / 12176 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c5c6ac0f135/block.json) | late_hold | 0.03868 | 0.03927 | 0.01053 | 1.51 | 0 | 0.8775 | 0.0000 | 5 / 5 | 5 | 25.720 | 733 / 9887 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c5c6ac0f135/block.json) | late | 0.03868 | 0.03927 | 0.01053 | 1.51 | 0 | 0.6558 | 0.0000 | 5 / 5 | 5 | 25.720 | 483 / 7207 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c5c6ac0f135/block.json) | fixed | 0.02653 | 0.02683 | 0.00123 | 1.26 | 0 | 0.5224 | 0.0000 | 5 / 5 | 5 | 26.997 | 399 / 7680 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c5c6ac0f135/block.json) | fixed_hold | 0.02653 | 0.02683 | 0.00123 | 1.26 | 0 | 0.7748 | 0.0000 | 5 / 5 | 5 | 26.997 | 700 / 13700 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c5c6ac0f135/block.json) | adaptive | 0.03378 | 0.03426 | 0.00246 | 1.41 | 0 | 0.8775 | 0.3698 | 5 / 5 | 5 | 26.031 | 1136 / 13987 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c5c6ac0f135/block.json) | late_hold | 0.05549 | 0.05702 | 0.00278 | 1.75 | 0 | 0.8770 | 0.0000 | 4 / 3 | 5 | 6.301 | 725 / 8441 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c5c6ac0f135/block.json) | late | 0.02653 | 0.02683 | 0.00123 | 1.26 | 0 | 0.8039 | 0.0000 | 5 / 5 | 5 | 26.997 | 651 / 10233 |

## star

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/cbb1e156d68/block.json) | fixed | 0.16889 | 0.19039 | 0.04007 | 7.93 | 0 | 0.8788 | 0.0000 | 5 / 5 | 3 | 75.302 | 740 / 14660 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/cbb1e156d68/block.json) | fixed_hold | 0.16369 | 0.18207 | 0.02004 | 9.13 | 0 | 0.8682 | 0.0000 | 5 / 5 | 4 | 196.137 | 803 / 15920 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/cbb1e156d68/block.json) | adaptive | 0.04084 | 0.04160 | 0.00230 | 1.85 | 0 | 0.8779 | 0.2075 | 5 / 5 | 5 | 35.234 | 1179 / 15363 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/cbb1e156d68/block.json) | late_hold | 0.03464 | 0.03517 | 0.00516 | 1.49 | 0 | 0.7852 | 0.0000 | 5 / 5 | 5 | 30.842 | 865 / 12500 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/cbb1e156d68/block.json) | late | 0.14274 | 0.15123 | 0.03567 | 27.56 | 0 | 0.8781 | 0.0000 | 4 / 4 | 5 | 65.816 | 980 / 12300 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/cbb1e156d68/block.json) | fixed | 0.26437 | 0.32878 | 0.10594 | 16.05 | 1 | 0.8776 | 0.0000 | 5 / 5 | 3 | 383.808 | 699 / 13840 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/cbb1e156d68/block.json) | fixed_hold | 0.18832 | 0.21137 | 0.01674 | 9.99 | 0 | 0.5945 | 0.0000 | 5 / 5 | 4 | 217.266 | 510 / 10060 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/cbb1e156d68/block.json) | adaptive | 0.03837 | 0.03916 | 0.00396 | 2.01 | 0 | 0.8800 | 0.2426 | 5 / 5 | 5 | 24.920 | 1160 / 15155 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/cbb1e156d68/block.json) | late_hold | 0.05028 | 0.05133 | 0.00793 | 2.39 | 0 | 0.6713 | 0.0000 | 5 / 5 | 5 | 20.054 | 733 / 10796 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/cbb1e156d68/block.json) | late | 0.05028 | 0.05133 | 0.00793 | 2.39 | 0 | 0.5754 | 0.0000 | 5 / 5 | 5 | 20.054 | 626 / 9032 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/cbb1e156d68/block.json) | fixed | 0.32138 | 0.37720 | 0.02909 | 18.43 | 1 | 0.8794 | 0.0000 | 5 / 5 | 5 | 390.680 | 764 / 15140 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/cbb1e156d68/block.json) | fixed_hold | 0.18794 | 0.21333 | 0.03790 | 9.07 | 0 | 0.7946 | 0.0000 | 5 / 5 | 3 | 64.046 | 700 / 13860 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/cbb1e156d68/block.json) | adaptive | 0.03580 | 0.03634 | 0.00450 | 1.46 | 0 | 0.8803 | 0.1208 | 4 / 4 | 5 | 17.669 | 1147 / 15289 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/cbb1e156d68/block.json) | late_hold | 0.04473 | 0.04548 | 0.00793 | 2.36 | 0 | 0.7730 | 0.0000 | 5 / 5 | 5 | 14.161 | 907 / 13144 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/cbb1e156d68/block.json) | late | 0.04473 | 0.04548 | 0.00793 | 2.36 | 0 | 0.6397 | 0.0000 | 5 / 5 | 5 | 14.161 | 709 / 10888 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/cbb1e156d68/block.json) | fixed | 0.25710 | 0.30339 | 0.03161 | 14.77 | 1 | 0.8397 | 0.0000 | 5 / 5 | 5 | 2648.420 | 691 / 13680 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/cbb1e156d68/block.json) | fixed_hold | 0.16405 | 0.18204 | 0.01525 | 9.48 | 0 | 0.8347 | 0.0000 | 5 / 5 | 4 | 195.921 | 765 / 15160 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/cbb1e156d68/block.json) | adaptive | 0.06576 | 0.06778 | 0.00672 | 3.10 | 0 | 0.8779 | 0.1285 | 4 / 4 | 5 | 20.169 | 1132 / 15079 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/cbb1e156d68/block.json) | late_hold | 0.03386 | 0.03441 | 0.00532 | 1.33 | 0 | 0.7892 | 0.0000 | 5 / 5 | 5 | 13.559 | 885 / 13040 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/cbb1e156d68/block.json) | late | 0.03386 | 0.03441 | 0.00532 | 1.33 | 0 | 0.8722 | 0.0000 | 5 / 5 | 5 | 13.559 | 973 / 13656 |

## hook

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8f5aee871a/block.json) | fixed | 0.05483 | 0.05671 | 0.00782 | 1.95 | 0 | 0.4348 | 0.0000 | 5 / 5 | 5 | 30.600 | 380 / 7425 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8f5aee871a/block.json) | fixed_hold | 0.05483 | 0.05671 | 0.00782 | 1.95 | 0 | 0.5574 | 0.0000 | 5 / 5 | 5 | 30.600 | 496 / 9745 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8f5aee871a/block.json) | adaptive | 0.10915 | 0.11348 | 0.02194 | 2.92 | 0 | 0.8815 | 0.0167 | 3 / 3 | 5 | 16.352 | 1026 / 12117 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8f5aee871a/block.json) | late_hold | 0.28853 | 0.38750 | 0.11904 | 99.53 | 1 | 0.8790 | 0.0000 | 5 / 5 | 5 | 1321.690 | 743 / 9166 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8f5aee871a/block.json) | late | 0.04177 | 0.04285 | 0.00249 | 1.26 | 0 | 0.8833 | 0.0000 | 4 / 4 | 5 | 19.540 | 897 / 11674 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8f5aee871a/block.json) | fixed | 0.04765 | 0.04936 | 0.01130 | 1.53 | 0 | 0.2981 | 0.0000 | 5 / 5 | 5 | 18.508 | 189 / 3605 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8f5aee871a/block.json) | fixed_hold | 0.04765 | 0.04936 | 0.01130 | 1.53 | 0 | 0.4120 | 0.0000 | 5 / 5 | 5 | 18.508 | 320 / 6225 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8f5aee871a/block.json) | adaptive | 0.08050 | 0.08248 | 0.02165 | 2.47 | 0 | 0.8785 | 0.1051 | 4 / 4 | 5 | 19.434 | 1015 / 12810 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8f5aee871a/block.json) | late_hold | 0.40629 | 0.63351 | 0.16227 | 76.78 | 1 | 0.8778 | 0.0000 | 5 / 5 | 5 | 2709.709 | 738 / 9091 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8f5aee871a/block.json) | late | 0.04765 | 0.04936 | 0.01130 | 1.53 | 0 | 0.8776 | 0.0000 | 5 / 5 | 5 | 18.508 | 816 / 10827 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8f5aee871a/block.json) | fixed | 0.04919 | 0.05008 | 0.00983 | 1.86 | 0 | 0.5724 | 0.0000 | 5 / 5 | 5 | 18.149 | 578 / 11385 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8f5aee871a/block.json) | fixed_hold | 0.04919 | 0.05008 | 0.00983 | 1.86 | 0 | 0.7942 | 0.0000 | 5 / 5 | 5 | 18.149 | 827 / 16365 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8f5aee871a/block.json) | adaptive | 0.06890 | 0.06956 | 0.03216 | 2.74 | 0 | 0.8819 | 0.1860 | 5 / 5 | 5 | 29.167 | 1084 / 14583 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8f5aee871a/block.json) | late_hold | 0.04730 | 0.04787 | 0.02072 | 1.35 | 0 | 0.8797 | 0.0000 | 3 / 3 | 5 | 6.933 | 900 / 10695 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8f5aee871a/block.json) | late | 0.04107 | 0.04164 | 0.01214 | 1.44 | 0 | 0.8785 | 0.0000 | 4 / 4 | 5 | 13.036 | 864 / 10543 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8f5aee871a/block.json) | fixed | 0.05048 | 0.05185 | 0.00111 | 1.65 | 0 | 0.3526 | 0.0000 | 5 / 5 | 5 | 34.763 | 265 / 5125 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8f5aee871a/block.json) | fixed_hold | 0.05048 | 0.05185 | 0.00111 | 1.65 | 0 | 0.5046 | 0.0000 | 5 / 5 | 5 | 34.763 | 418 / 8185 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8f5aee871a/block.json) | adaptive | 0.06954 | 0.07310 | 0.01957 | 1.98 | 0 | 0.8796 | 0.0972 | 4 / 4 | 5 | 13.173 | 1053 / 13081 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8f5aee871a/block.json) | late_hold | 0.57186 | 0.96201 | 0.04590 | 78.77 | 1 | 0.8781 | 0.0000 | 3 / 3 | 5 | 293.657 | 813 / 9651 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8f5aee871a/block.json) | late | 0.06635 | 0.06849 | 0.01023 | 2.04 | 0 | 0.8781 | 0.0000 | 4 / 4 | 5 | 25.101 | 791 / 9567 |

## cross

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8479e6f4a0/block.json) | fixed | 0.05106 | 0.05254 | 0.00846 | 2.11 | 0 | 0.2816 | 0.0000 | 5 / 5 | 5 | 13.976 | 244 / 4780 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8479e6f4a0/block.json) | fixed_hold | 0.05106 | 0.05254 | 0.00846 | 2.11 | 0 | 0.3593 | 0.0000 | 5 / 5 | 5 | 13.976 | 355 / 7000 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8479e6f4a0/block.json) | adaptive | 0.09302 | 0.09726 | 0.01173 | 3.83 | 0 | 0.8769 | 0.3478 | 3 / 3 | 5 | 10.463 | 1288 / 15276 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8479e6f4a0/block.json) | late_hold | 0.05106 | 0.05254 | 0.00846 | 2.11 | 0 | 0.5753 | 0.0000 | 5 / 5 | 5 | 13.976 | 636 / 9137 |
| [2](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_2/c8479e6f4a0/block.json) | late | 0.05106 | 0.05254 | 0.00846 | 2.11 | 0 | 0.5673 | 0.0000 | 5 / 5 | 5 | 13.976 | 621 / 8957 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8479e6f4a0/block.json) | fixed | 0.06580 | 0.06816 | 0.00345 | 2.86 | 0 | 0.2557 | 0.0000 | 5 / 5 | 5 | 20.058 | 206 / 4020 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8479e6f4a0/block.json) | fixed_hold | 0.06580 | 0.06816 | 0.00345 | 2.86 | 0 | 0.2616 | 0.0000 | 5 / 5 | 5 | 20.058 | 227 / 4440 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8479e6f4a0/block.json) | adaptive | 0.07189 | 0.07448 | 0.00584 | 2.82 | 0 | 0.8777 | 0.0781 | 4 / 4 | 5 | 19.162 | 1110 / 15000 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8479e6f4a0/block.json) | late_hold | 0.06580 | 0.06816 | 0.00345 | 2.86 | 0 | 0.8675 | 0.0000 | 5 / 5 | 5 | 20.058 | 1046 / 14757 |
| [3](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_3/c8479e6f4a0/block.json) | late | 0.06580 | 0.06815 | 0.00345 | 2.85 | 0 | 0.8795 | 0.0000 | 5 / 5 | 5 | 20.059 | 1077 / 14849 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8479e6f4a0/block.json) | fixed | 0.03438 | 0.03485 | 0.00455 | 1.49 | 0 | 0.2954 | 0.0000 | 5 / 5 | 5 | 28.328 | 266 / 5220 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8479e6f4a0/block.json) | fixed_hold | 0.03438 | 0.03485 | 0.00455 | 1.49 | 0 | 0.3099 | 0.0000 | 5 / 5 | 5 | 28.328 | 286 / 5620 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8479e6f4a0/block.json) | adaptive | 0.05484 | 0.05635 | 0.00057 | 2.41 | 0 | 0.8819 | 0.0801 | 3 / 3 | 5 | 16.029 | 1113 / 13176 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8479e6f4a0/block.json) | late_hold | 0.03438 | 0.03485 | 0.00455 | 1.49 | 0 | 0.6973 | 0.0000 | 5 / 5 | 5 | 28.328 | 825 / 12180 |
| [4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/c8479e6f4a0/block.json) | late | 0.03438 | 0.03485 | 0.00455 | 1.49 | 0 | 0.6638 | 0.0000 | 5 / 5 | 5 | 28.328 | 784 / 11688 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8479e6f4a0/block.json) | fixed | 0.05230 | 0.05354 | 0.00283 | 2.08 | 0 | 0.4243 | 0.0000 | 5 / 5 | 5 | 38.780 | 371 / 7245 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8479e6f4a0/block.json) | fixed_hold | 0.05230 | 0.05354 | 0.00283 | 2.08 | 0 | 0.4381 | 0.0000 | 5 / 5 | 5 | 38.780 | 402 / 7865 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8479e6f4a0/block.json) | adaptive | 0.08898 | 0.09284 | 0.00998 | 4.16 | 0 | 0.8792 | 0.0840 | 4 / 4 | 5 | 40.831 | 1129 / 14088 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8479e6f4a0/block.json) | late_hold | 0.05230 | 0.05354 | 0.00283 | 2.08 | 0 | 0.7427 | 0.0000 | 5 / 5 | 5 | 38.780 | 844 / 12693 |
| [5](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_5/c8479e6f4a0/block.json) | late | 0.05230 | 0.05354 | 0.00283 | 2.08 | 0 | 0.7359 | 0.0000 | 5 / 5 | 5 | 38.780 | 847 / 12729 |

