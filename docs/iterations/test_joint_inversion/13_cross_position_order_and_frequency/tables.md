# Paired noise results

Loss is one minus IoU. Area is symmetric difference over true area. Means weight objects equally. Percentiles pool individual runs. Intervals use 5,000 paired object resamples after averaging draws. Distances and material errors use valid estimates. All times in seconds.

## Hard four

| Method | Mean loss | Gain vs 000 [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.09090 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.0548 / 0.2196 | 0.09705 | 0 / 0 | 0.01786 | 0.1421 / 6.94 | 4.62 / 23.12 | 0.878 / 0.880 | 0.814 / 0.000 | 834.2 / 11458.8 | 5 |
| 001 | 0.06794 | 0.02296 [-0.00011, 0.06902] | 25.3% | 0.0548 / 0.1027 | 0.07199 | 0 / 0 | 0.00608 | 0.0706 / 3.31 | 4.50 / 22.50 | 0.877 / 0.878 | 0.828 / 0.005 | 885.1 / 11986.8 | 6 |
| 010 | 0.16538 | -0.07448 [-0.14937, 0.00042] | -81.9% | 0.1450 / 0.3420 | 0.19140 | 2 / 0 | 0.01583 | 0.1828 / 8.36 | 4.25 / 21.25 | 0.878 / 0.880 | 0.837 / 0.008 | 857.1 / 11433.2 | 6 |
| 011 | 0.17192 | -0.08102 [-0.16230, 0.00026] | -89.1% | 0.1450 / 0.3703 | 0.20121 | 2 / 0 | 0.02781 | 0.1858 / 8.42 | 4.38 / 21.88 | 0.878 / 0.880 | 0.825 / 0.013 | 841.1 / 11093.8 | 5 |
| 100 | 0.07315 | 0.01776 [-0.00051, 0.05383] | 19.5% | 0.0501 / 0.1184 | 0.07765 | 1 / 0 | 0.01483 | 0.0998 / 4.81 | 4.50 / 22.50 | 0.878 / 0.879 | 0.837 / 0.013 | 901.8 / 12368.8 | 6 |
| 101 | 0.06804 | 0.02287 [-0.00043, 0.06903] | 25.2% | 0.0554 / 0.1027 | 0.07203 | 0 / 0 | 0.00802 | 0.0684 / 3.22 | 4.38 / 21.88 | 0.878 / 0.880 | 0.823 / 0.017 | 892.0 / 11960.5 | 6 |
| 110 | 0.15895 | -0.06805 [-0.13636, 0.00026] | -74.9% | 0.1450 / 0.3117 | 0.18382 | 2 / 0 | 0.02304 | 0.1799 / 8.12 | 4.25 / 21.25 | 0.878 / 0.880 | 0.831 / 0.019 | 858.4 / 11323.2 | 6 |
| 111 | 0.17166 | -0.08075 [-0.16192, 0.00041] | -88.8% | 0.1450 / 0.3699 | 0.20089 | 2 / 0 | 0.02783 | 0.1856 / 8.41 | 4.38 / 21.88 | 0.879 / 0.880 | 0.823 / 0.025 | 865.5 / 11345.0 | 5 |
| fixed | 0.10042 | -0.00952 [-0.03936, 0.00782] | -10.5% | 0.0522 / 0.2744 | 0.11422 | 2 / 0 | 0.00933 | 0.1108 / 5.38 | 5.00 / 25.00 | 0.460 / 0.878 | 0.541 / 0.000 | 459.4 / 9005.6 | 2 |
| fixed_hold | 0.07332 | 0.01758 [0.00020, 0.04547] | 19.3% | 0.0522 / 0.1594 | 0.07833 | 0 / 0 | 0.00779 | 0.0795 / 3.79 | 5.00 / 25.00 | 0.617 / 0.816 | 0.614 / 0.000 | 560.4 / 11025.6 | 1 |
| adaptive | 0.05810 | 0.03280 [-0.02487, 0.12952] | 36.1% | 0.0549 / 0.0804 | 0.05976 | 0 / 0 | 0.00689 | 0.0509 / 2.22 | 4.38 / 21.88 | 0.878 / 0.880 | 0.713 / 0.166 | 1133.2 / 14677.8 | 8 |
| fixed_quarter | 0.05080 | 0.04010 [-0.00065, 0.11127] | 44.1% | 0.0437 / 0.0854 | 0.05363 | 0 / 0 | 0.00960 | 0.0556 / 2.57 | 5.00 / 25.00 | 0.512 / 0.878 | 0.576 / 0.000 | 530.5 / 10428.1 | 2 |
| frozen | 0.17223 | -0.08132 [-0.16228, -0.00037] | -89.5% | 0.1483 / 0.3703 | 0.20151 | 2 / 0 | 0.02936 | 0.1868 / 8.46 | 4.25 / 21.25 | 0.878 / 0.880 | 0.820 / 0.024 | 854.2 / 11088.8 | 5 |

| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| 000 | 111 | -0.08075 [-0.16192, 0.00041] | -88.8% | 1.043 | 0.25000 [0.00000, 0.75000] |
| 001 | 111 | -0.10371 [-0.20794, 0.00052] | -152.6% | 1.018 | 0.25000 [0.00000, 0.75000] |
| 010 | 111 | -0.00627 [-0.01923, 0.00041] | -3.8% | 1.004 | 0.00000 [0.00000, 0.00000] |
| 011 | 111 | 0.00027 [0.00002, 0.00056] | 0.2% | 1.012 | 0.00000 [0.00000, 0.00000] |
| 100 | 111 | -0.09851 [-0.19747, 0.00045] | -134.7% | 0.997 | 0.12500 [0.00000, 0.37500] |
| 101 | 111 | -0.10362 [-0.20764, 0.00041] | -152.3% | 1.010 | 0.25000 [0.00000, 0.75000] |
| 110 | 111 | -0.01270 [-0.03833, 0.00023] | -8.0% | 0.998 | 0.00000 [0.00000, 0.00000] |
| fixed | 111 | -0.07123 [-0.14120, -0.00302] | -70.9% | 1.567 | 0.00000 [0.00000, 0.00000] |
| fixed_hold | 111 | -0.09833 [-0.19688, 0.00021] | -134.1% | 1.382 | 0.25000 [0.00000, 0.75000] |
| adaptive | 111 | -0.11355 [-0.24033, 0.00666] | -195.4% | 0.965 | 0.25000 [0.00000, 0.75000] |
| fixed_quarter | 111 | -0.12086 [-0.24024, -0.00147] | -237.9% | 1.471 | 0.25000 [0.00000, 0.75000] |
| frozen | 111 | 0.00057 [-0.00013, 0.00136] | 0.3% | 1.006 | 0.00000 [0.00000, 0.00000] |

Position × order, F=0 -0.01133 [-0.03472, 0.00085].

Position × order, F=1 0.00036 [-0.00001, 0.00069].

## Loss by object and draw

| Object | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 | fixed | fixed_hold | adaptive | fixed_quarter | frozen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| c_shape | 0.04057 / 0.02334 | 0.04073 / 0.02334 | 0.04045 / 0.02334 | 0.04105 / 0.02334 | 0.04057 / 0.02334 | 0.04073 / 0.02334 | 0.04105 / 0.02335 | 0.04045 / 0.02335 | 0.02842 / 0.02333 | 0.02842 / 0.03624 | 0.02713 / 0.04741 | 0.02797 / 0.01930 | 0.03634 / 0.03108 |
| star | 0.21422 / 0.23216 | 0.06016 / 0.20211 | 0.33795 / 0.35142 | 0.36915 / 0.37296 | 0.04678 / 0.25600 | 0.06015 / 0.20211 | 0.33795 / 0.30047 | 0.36915 / 0.37150 | 0.26941 / 0.28596 | 0.17129 / 0.15435 | 0.05073 / 0.04546 | 0.13403 / 0.02116 | 0.36915 / 0.37296 |
| hook | 0.05903 / 0.05056 | 0.05903 / 0.05056 | 0.23072 / 0.23337 | 0.23074 / 0.23233 | 0.05193 / 0.05902 | 0.05192 / 0.05888 | 0.23064 / 0.23233 | 0.23064 / 0.23233 | 0.05796 / 0.03251 | 0.05796 / 0.03251 | 0.07184 / 0.10053 | 0.04154 / 0.04591 | 0.23064 / 0.23233 |
| cross | 0.05936 / 0.04800 | 0.05936 / 0.04826 | 0.05935 / 0.04645 | 0.05936 / 0.04645 | 0.05936 / 0.04817 | 0.05935 / 0.04782 | 0.05938 / 0.04645 | 0.05938 / 0.04645 | 0.05936 / 0.04645 | 0.05936 / 0.04644 | 0.06258 / 0.05916 | 0.05192 / 0.06454 | 0.06592 / 0.03938 |

Draws in order 8 9

Wall 129.03 s. Peak RSS 1162.5 MiB.

## c_shape

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 000 | 0.04057 | 0.04166 | 0.00745 | 1.59 | 0 | 0.8786 | 0.0000 | 4 / 4 | 5 | 20.570 | 769 / 10984 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 001 | 0.04073 | 0.04183 | 0.00744 | 1.59 | 0 | 0.8779 | 0.0045 | 4 / 4 | 5 | 20.574 | 833 / 11972 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 010 | 0.04045 | 0.04154 | 0.00745 | 1.59 | 0 | 0.8795 | 0.0077 | 4 / 4 | 5 | 20.572 | 822 / 10640 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 011 | 0.04105 | 0.04217 | 0.00743 | 1.59 | 0 | 0.8800 | 0.0153 | 4 / 4 | 5 | 20.586 | 776 / 9868 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 100 | 0.04057 | 0.04166 | 0.00744 | 1.59 | 0 | 0.8777 | 0.0082 | 4 / 4 | 5 | 20.570 | 804 / 11454 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 101 | 0.04073 | 0.04183 | 0.00744 | 1.59 | 0 | 0.8778 | 0.0129 | 4 / 4 | 5 | 20.574 | 828 / 11802 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 110 | 0.04105 | 0.04217 | 0.00743 | 1.59 | 0 | 0.8784 | 0.0168 | 4 / 4 | 5 | 20.586 | 787 / 9990 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | 111 | 0.04045 | 0.04154 | 0.00745 | 1.59 | 0 | 0.8800 | 0.0205 | 4 / 4 | 5 | 20.573 | 831 / 10658 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | fixed | 0.02842 | 0.02892 | 0.00594 | 1.11 | 0 | 0.3859 | 0.0000 | 5 / 5 | 5 | 27.982 | 229 / 4305 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | fixed_hold | 0.02842 | 0.02893 | 0.00594 | 1.11 | 0 | 0.6817 | 0.0000 | 5 / 5 | 5 | 27.982 | 601 / 11745 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | adaptive | 0.02713 | 0.02751 | 0.00117 | 1.30 | 0 | 0.8790 | 0.2084 | 4 / 4 | 5 | 27.413 | 1030 / 12600 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | fixed_quarter | 0.02797 | 0.02840 | 0.00055 | 1.24 | 0 | 0.4458 | 0.0000 | 5 / 5 | 5 | 28.539 | 298 / 5660 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c5c6ac0f135/block.json) | frozen | 0.03634 | 0.03724 | 0.01045 | 1.26 | 0 | 0.8801 | 0.0212 | 4 / 4 | 5 | 25.356 | 781 / 9858 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 000 | 0.02334 | 0.02354 | 0.00117 | 1.00 | 0 | 0.8137 | 0.0000 | 5 / 5 | 5 | 33.277 | 713 / 11177 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 001 | 0.02334 | 0.02354 | 0.00117 | 1.00 | 0 | 0.8092 | 0.0063 | 5 / 5 | 5 | 33.277 | 722 / 11285 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 010 | 0.02334 | 0.02355 | 0.00117 | 1.00 | 0 | 0.8787 | 0.0079 | 5 / 5 | 5 | 33.276 | 831 / 11813 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 011 | 0.02334 | 0.02355 | 0.00117 | 1.00 | 0 | 0.8795 | 0.0144 | 5 / 5 | 5 | 33.276 | 845 / 12021 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 100 | 0.02334 | 0.02354 | 0.00117 | 1.00 | 0 | 0.8257 | 0.0191 | 5 / 5 | 5 | 33.277 | 743 / 11497 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 101 | 0.02334 | 0.02354 | 0.00117 | 1.00 | 0 | 0.8348 | 0.0252 | 5 / 5 | 5 | 33.277 | 752 / 11605 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 110 | 0.02335 | 0.02356 | 0.00117 | 1.01 | 0 | 0.8782 | 0.0283 | 5 / 5 | 5 | 33.276 | 821 / 11333 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | 111 | 0.02335 | 0.02356 | 0.00117 | 1.01 | 0 | 0.8795 | 0.0334 | 5 / 5 | 5 | 33.276 | 840 / 11641 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | fixed | 0.02333 | 0.02354 | 0.00117 | 1.00 | 0 | 0.5476 | 0.0000 | 5 / 5 | 5 | 33.278 | 446 / 8645 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | fixed_hold | 0.03624 | 0.03668 | 0.00508 | 1.27 | 0 | 0.7887 | 0.0000 | 5 / 5 | 5 | 27.841 | 736 / 14445 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | adaptive | 0.04741 | 0.04897 | 0.00720 | 1.92 | 0 | 0.8792 | 0.1734 | 4 / 4 | 5 | 19.010 | 986 / 11952 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | fixed_quarter | 0.01930 | 0.01943 | 0.00141 | 0.84 | 0 | 0.4291 | 0.0000 | 5 / 5 | 5 | 24.033 | 237 / 4415 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c5c6ac0f135/block.json) | frozen | 0.03108 | 0.03164 | 0.00475 | 1.30 | 0 | 0.8797 | 0.0236 | 4 / 4 | 5 | 25.377 | 855 / 11351 |

## star

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 000 | 0.21422 | 0.23222 | 0.04854 | 20.85 | 0 | 0.7708 | 0.0000 | 5 / 4 | 5 | 176.568 | 813 / 12156 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 001 | 0.06016 | 0.06181 | 0.00473 | 3.39 | 0 | 0.8775 | 0.0058 | 4 / 4 | 5 | 31.293 | 1092 / 14764 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 010 | 0.33795 | 0.40523 | 0.01630 | 18.01 | 1 | 0.8777 | 0.0078 | 4 / 4 | 5 | 2911.547 | 888 / 11436 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 011 | 0.36915 | 0.44712 | 0.01974 | 18.55 | 1 | 0.8149 | 0.0132 | 5 / 5 | 5 | 9161.988 | 762 / 9264 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 100 | 0.04678 | 0.04782 | 0.00404 | 2.12 | 0 | 0.8799 | 0.0169 | 5 / 5 | 5 | 33.330 | 1043 / 15136 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 101 | 0.06015 | 0.06180 | 0.00472 | 3.39 | 0 | 0.8795 | 0.0144 | 4 / 4 | 5 | 31.289 | 1087 / 14594 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 110 | 0.33795 | 0.40523 | 0.01630 | 18.01 | 1 | 0.8797 | 0.0161 | 4 / 4 | 5 | 2911.547 | 893 / 11426 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | 111 | 0.36915 | 0.44712 | 0.01974 | 18.55 | 1 | 0.8274 | 0.0301 | 5 / 5 | 5 | 8950.520 | 792 / 9584 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | fixed | 0.26941 | 0.32064 | 0.02786 | 18.19 | 1 | 0.8774 | 0.0000 | 5 / 5 | 4 | 409.835 | 797 / 15800 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | fixed_hold | 0.17129 | 0.19042 | 0.01419 | 10.59 | 0 | 0.7600 | 0.0000 | 5 / 5 | 4 | 155.134 | 671 / 13280 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | adaptive | 0.05073 | 0.05188 | 0.00474 | 2.41 | 0 | 0.8801 | 0.1681 | 5 / 5 | 5 | 30.398 | 1203 / 16601 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | fixed_quarter | 0.13403 | 0.14995 | 0.06131 | 10.02 | 0 | 0.8783 | 0.0000 | 5 / 5 | 3 | 115.589 | 741 / 14680 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/cbb1e156d68/block.json) | frozen | 0.36915 | 0.44712 | 0.01974 | 18.55 | 1 | 0.8250 | 0.0289 | 5 / 5 | 5 | 9161.988 | 792 / 9584 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 000 | 0.23216 | 0.25627 | 0.06154 | 24.22 | 0 | 0.5278 | 0.0000 | 5 / 5 | 5 | 710.340 | 544 / 7968 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 001 | 0.20211 | 0.22577 | 0.01119 | 12.61 | 0 | 0.5890 | 0.0044 | 5 / 3 | 4 | 27.875 | 548 / 7816 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 010 | 0.35142 | 0.42518 | 0.00347 | 21.24 | 1 | 0.7873 | 0.0080 | 5 / 5 | 5 | 5955.705 | 796 / 10712 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 011 | 0.37296 | 0.44854 | 0.03574 | 18.82 | 1 | 0.7894 | 0.0124 | 5 / 5 | 5 | 8721.485 | 815 / 10560 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 100 | 0.25600 | 0.28434 | 0.06639 | 26.65 | 1 | 0.7083 | 0.0170 | 5 / 4 | 5 | 130.033 | 759 / 11608 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 101 | 0.20211 | 0.22577 | 0.01119 | 12.61 | 0 | 0.6106 | 0.0215 | 5 / 3 | 4 | 27.875 | 578 / 8136 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 110 | 0.30047 | 0.35144 | 0.00097 | 16.95 | 1 | 0.7975 | 0.0244 | 5 / 5 | 5 | 5214.340 | 821 / 10952 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | 111 | 0.37150 | 0.44668 | 0.03587 | 18.73 | 1 | 0.8379 | 0.0289 | 5 / 5 | 5 | 7768.428 | 890 / 11680 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | fixed | 0.28596 | 0.33999 | 0.01374 | 15.62 | 1 | 0.8783 | 0.0000 | 5 / 5 | 5 | 2667.702 | 741 / 14680 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | fixed_hold | 0.15435 | 0.16998 | 0.01117 | 10.18 | 0 | 0.8799 | 0.0000 | 5 / 5 | 4 | 190.324 | 820 / 16260 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | adaptive | 0.04546 | 0.04636 | 0.00395 | 2.14 | 0 | 0.8801 | 0.1741 | 4 / 4 | 5 | 16.556 | 1228 / 15471 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | fixed_quarter | 0.02116 | 0.02137 | 0.00127 | 0.88 | 0 | 0.8781 | 0.0000 | 5 / 5 | 5 | 21.136 | 933 / 18520 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/cbb1e156d68/block.json) | frozen | 0.37296 | 0.44854 | 0.03574 | 18.82 | 1 | 0.7997 | 0.0287 | 5 / 5 | 5 | 8721.485 | 845 / 10880 |

## hook

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 000 | 0.05903 | 0.06085 | 0.00290 | 2.10 | 0 | 0.8782 | 0.0000 | 4 / 4 | 5 | 22.557 | 774 / 9543 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 001 | 0.05903 | 0.06085 | 0.00290 | 2.10 | 0 | 0.8786 | 0.0043 | 4 / 4 | 5 | 22.557 | 788 / 9731 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 010 | 0.23072 | 0.25323 | 0.07813 | 7.73 | 0 | 0.8797 | 0.0079 | 3 / 3 | 5 | 886.297 | 838 / 9951 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 011 | 0.23074 | 0.25325 | 0.07812 | 7.72 | 0 | 0.8777 | 0.0125 | 3 / 3 | 5 | 886.297 | 827 / 9819 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 100 | 0.05193 | 0.05282 | 0.01617 | 1.19 | 0 | 0.8774 | 0.0081 | 4 / 4 | 5 | 25.806 | 779 / 9533 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 101 | 0.05192 | 0.05280 | 0.01616 | 1.19 | 0 | 0.8794 | 0.0128 | 4 / 4 | 5 | 25.805 | 783 / 9561 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 110 | 0.23064 | 0.25314 | 0.07809 | 7.73 | 0 | 0.8797 | 0.0081 | 3 / 3 | 5 | 886.302 | 833 / 9891 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | 111 | 0.23064 | 0.25314 | 0.07809 | 7.73 | 0 | 0.8790 | 0.0123 | 3 / 3 | 5 | 886.302 | 837 / 9939 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | fixed | 0.05796 | 0.05950 | 0.00888 | 1.86 | 0 | 0.4706 | 0.0000 | 5 / 5 | 5 | 32.717 | 396 / 7745 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | fixed_hold | 0.05796 | 0.05950 | 0.00888 | 1.86 | 0 | 0.5519 | 0.0000 | 5 / 5 | 5 | 32.717 | 519 / 10205 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | adaptive | 0.07184 | 0.07440 | 0.00043 | 2.12 | 0 | 0.8780 | 0.1656 | 5 / 5 | 5 | 37.583 | 1124 / 15943 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | fixed_quarter | 0.04154 | 0.04248 | 0.00318 | 1.16 | 0 | 0.5787 | 0.0000 | 5 / 5 | 5 | 27.199 | 585 / 11525 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8f5aee871a/block.json) | frozen | 0.23064 | 0.25314 | 0.07809 | 7.73 | 0 | 0.8775 | 0.0124 | 3 / 3 | 5 | 886.302 | 837 / 9939 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 000 | 0.05056 | 0.05205 | 0.00554 | 1.42 | 0 | 0.8790 | 0.0000 | 5 / 4 | 5 | 9.345 | 865 / 10940 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 001 | 0.05056 | 0.05205 | 0.00554 | 1.42 | 0 | 0.8766 | 0.0044 | 5 / 4 | 5 | 9.345 | 879 / 11148 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 010 | 0.23337 | 0.27435 | 0.00411 | 12.77 | 0 | 0.8796 | 0.0079 | 3 / 3 | 5 | 1042.753 | 849 / 10128 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 011 | 0.23233 | 0.28688 | 0.06427 | 15.16 | 0 | 0.8775 | 0.0123 | 3 / 3 | 4 | 393.967 | 848 / 10116 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 100 | 0.05902 | 0.06109 | 0.00765 | 1.66 | 0 | 0.8780 | 0.0082 | 4 / 4 | 5 | 12.159 | 890 / 11230 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 101 | 0.05888 | 0.06094 | 0.00767 | 1.67 | 0 | 0.8798 | 0.0126 | 4 / 4 | 5 | 12.174 | 894 / 11258 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 110 | 0.23233 | 0.28688 | 0.06427 | 15.16 | 0 | 0.8773 | 0.0079 | 3 / 3 | 4 | 393.967 | 844 / 10068 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | 111 | 0.23233 | 0.28688 | 0.06427 | 15.16 | 0 | 0.8788 | 0.0124 | 3 / 3 | 4 | 393.967 | 848 / 10116 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | fixed | 0.03251 | 0.03302 | 0.00104 | 0.79 | 0 | 0.3748 | 0.0000 | 5 / 5 | 5 | 19.058 | 301 / 5845 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | fixed_hold | 0.03251 | 0.03302 | 0.00104 | 0.79 | 0 | 0.5025 | 0.0000 | 5 / 5 | 5 | 19.058 | 441 / 8645 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | adaptive | 0.10053 | 0.10314 | 0.03014 | 2.79 | 0 | 0.8779 | 0.0956 | 4 / 4 | 5 | 14.816 | 1103 / 13731 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | fixed_quarter | 0.04591 | 0.04721 | 0.00433 | 1.40 | 0 | 0.4003 | 0.0000 | 5 / 5 | 5 | 31.370 | 316 / 6145 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8f5aee871a/block.json) | frozen | 0.23233 | 0.28688 | 0.06427 | 15.16 | 0 | 0.8791 | 0.0122 | 3 / 3 | 4 | 393.967 | 843 / 10056 |

## cross

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 000 | 0.05936 | 0.06060 | 0.01488 | 2.50 | 0 | 0.8800 | 0.0000 | 5 / 5 | 5 | 22.427 | 1093 / 15341 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 001 | 0.05936 | 0.06060 | 0.01488 | 2.50 | 0 | 0.8779 | 0.0061 | 5 / 5 | 5 | 22.427 | 1097 / 15349 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 010 | 0.05935 | 0.06059 | 0.01489 | 2.49 | 0 | 0.8779 | 0.0077 | 5 / 5 | 5 | 22.439 | 1043 / 15521 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 011 | 0.05936 | 0.06060 | 0.01490 | 2.48 | 0 | 0.8775 | 0.0137 | 5 / 5 | 5 | 22.437 | 1057 / 15729 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 100 | 0.05936 | 0.06060 | 0.01491 | 2.49 | 0 | 0.8777 | 0.0174 | 5 / 5 | 5 | 22.452 | 1083 / 14861 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 101 | 0.05935 | 0.06060 | 0.01488 | 2.50 | 0 | 0.8783 | 0.0225 | 5 / 5 | 5 | 22.426 | 1097 / 15069 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 110 | 0.05938 | 0.06062 | 0.01490 | 2.48 | 0 | 0.8775 | 0.0261 | 5 / 5 | 5 | 22.435 | 1048 / 15341 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | 111 | 0.05938 | 0.06062 | 0.01490 | 2.48 | 0 | 0.8797 | 0.0332 | 5 / 5 | 5 | 22.435 | 1057 / 15449 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | fixed | 0.05936 | 0.06060 | 0.01489 | 2.48 | 0 | 0.4487 | 0.0000 | 5 / 5 | 5 | 22.438 | 491 / 9720 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | fixed_hold | 0.05936 | 0.06060 | 0.01490 | 2.49 | 0 | 0.3255 | 0.0000 | 5 / 5 | 5 | 22.436 | 313 / 6160 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | adaptive | 0.06258 | 0.06448 | 0.00122 | 2.48 | 0 | 0.8769 | 0.1265 | 4 / 4 | 5 | 21.425 | 1168 / 15146 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | fixed_quarter | 0.05192 | 0.05336 | 0.00269 | 2.00 | 0 | 0.7571 | 0.0000 | 5 / 5 | 5 | 25.563 | 935 / 18600 |
| [8](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_8/c8479e6f4a0/block.json) | frozen | 0.06592 | 0.06740 | 0.02145 | 3.39 | 0 | 0.8789 | 0.0320 | 5 / 5 | 5 | 28.526 | 1052 / 15349 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 000 | 0.04800 | 0.04916 | 0.00090 | 1.81 | 0 | 0.8802 | 0.0000 | 4 / 4 | 5 | 26.429 | 1103 / 13561 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 001 | 0.04826 | 0.04944 | 0.00083 | 1.82 | 0 | 0.8775 | 0.0058 | 4 / 4 | 5 | 26.420 | 1122 / 13829 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 010 | 0.04645 | 0.04755 | 0.00115 | 2.01 | 0 | 0.6990 | 0.0078 | 5 / 5 | 5 | 35.107 | 790 / 11265 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 011 | 0.04645 | 0.04755 | 0.00115 | 2.01 | 0 | 0.7074 | 0.0125 | 5 / 5 | 5 | 35.107 | 799 / 11373 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 100 | 0.04817 | 0.04934 | 0.00084 | 1.81 | 0 | 0.8783 | 0.0082 | 4 / 4 | 5 | 26.424 | 1113 / 13631 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 101 | 0.04782 | 0.04898 | 0.00092 | 1.80 | 0 | 0.8776 | 0.0143 | 4 / 4 | 5 | 26.440 | 1117 / 13659 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 110 | 0.04645 | 0.04755 | 0.00115 | 2.01 | 0 | 0.7319 | 0.0252 | 5 / 5 | 5 | 35.107 | 820 / 11585 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | 111 | 0.04645 | 0.04755 | 0.00115 | 2.01 | 0 | 0.7233 | 0.0302 | 5 / 5 | 5 | 35.107 | 829 / 11693 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | fixed | 0.04645 | 0.04755 | 0.00115 | 2.01 | 0 | 0.3471 | 0.0000 | 5 / 5 | 5 | 35.107 | 274 / 5305 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | fixed_hold | 0.04644 | 0.04755 | 0.00115 | 2.01 | 0 | 0.4189 | 0.0000 | 5 / 5 | 5 | 35.107 | 382 / 7465 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | adaptive | 0.05916 | 0.06131 | 0.00629 | 2.63 | 0 | 0.8778 | 0.2147 | 5 / 5 | 5 | 40.531 | 1224 / 15978 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | fixed_quarter | 0.06454 | 0.06684 | 0.00205 | 3.02 | 0 | 0.2442 | 0.0000 | 5 / 5 | 5 | 29.026 | 199 / 3880 |
| [9](../../../../results/joint_inversion/2027-01-01_cross_position_order_and_frequency/draw_9/c8479e6f4a0/block.json) | frozen | 0.03938 | 0.04015 | 0.00038 | 1.46 | 0 | 0.7271 | 0.0302 | 5 / 5 | 5 | 30.617 | 829 / 11693 |

