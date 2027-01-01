## Matched clock results

One CPU thread. Time cap 0.926518 s, five links, 25 readings. Wall 49.38 s. Peak process RSS 1162.5 MiB.
Execution errors or overruns 0

### All eight

| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Fail / invalid | Ratio error | Boundary p95 in radii | Mean pairs / reads | Median / p90 s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.0630 | 0.0000 [0.0000, 0.0000] | 0.0% | 0.0475 / 0.1190 | 0 / 0 | 0.0080 | 0.0843 | 5.00 / 25.00 | 0.641 / 0.878 | 600.4 / 11824.4 | 2 |
| adaptive | 0.0722 | -0.0092 [-0.0280, 0.0167] | -14.7% | 0.0685 / 0.1040 | 0 / 0 | 0.0114 | 0.0860 | 3.75 / 18.75 | 0.879 / 0.880 | 1009.5 / 12529.1 | 8 |
| late | 0.0463 | 0.0167 [0.0002, 0.0414] | 26.6% | 0.0439 / 0.0726 | 0 / 0 | 0.0070 | 0.0514 | 4.50 / 22.50 | 0.878 / 0.879 | 858.1 / 11993.9 | 5 |
| early | 0.0631 | -0.0001 [-0.0023, 0.0019] | -0.1% | 0.0449 / 0.1209 | 0 / 0 | 0.0086 | 0.0790 | 4.88 / 24.38 | 0.878 / 0.879 | 782.2 / 13364.4 | 5 |
| late_hold | 0.0484 | 0.0146 [-0.0058, 0.0443] | 23.2% | 0.0495 / 0.0726 | 0 / 0 | 0.0081 | 0.0527 | 4.50 / 22.50 | 0.879 / 0.880 | 884.9 / 12399.9 | 6 |
| early_hold | 0.0632 | -0.0002 [-0.0024, 0.0017] | -0.3% | 0.0452 / 0.1209 | 0 / 0 | 0.0086 | 0.0790 | 5.00 / 25.00 | 0.869 / 0.878 | 802.0 / 13607.9 | 4 |
| fixed_hold | 0.0496 | 0.0134 [-0.0002, 0.0403] | 21.2% | 0.0397 / 0.0823 | 0 / 0 | 0.0065 | 0.0641 | 5.00 / 25.00 | 0.677 / 0.883 | 648.8 / 12791.9 | 2 |

Early gain with hold minus early gain without hold 0.0021 [-0.0033, 0.0095].

### Hard four

| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Fail / invalid | Ratio error | Boundary p95 in radii | Mean pairs / reads | Median / p90 s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.0697 | 0.0000 [0.0000, 0.0000] | 0.0% | 0.0533 / 0.1262 | 0 / 0 | 0.0077 | 0.0800 | 5.00 / 25.00 | 0.634 / 0.851 | 544.5 / 10711.2 | 1 |
| adaptive | 0.0758 | -0.0061 [-0.0382, 0.0486] | -8.8% | 0.0694 / 0.0947 | 0 / 0 | 0.0104 | 0.0707 | 4.00 / 20.00 | 0.879 / 0.880 | 975.2 / 12175.5 | 4 |
| late | 0.0443 | 0.0254 [-0.0000, 0.0742] | 36.5% | 0.0411 / 0.0656 | 0 / 0 | 0.0069 | 0.0406 | 4.50 / 22.50 | 0.818 / 0.879 | 755.2 / 9949.5 | 2 |
| early | 0.0712 | -0.0016 [-0.0047, 0.0000] | -2.2% | 0.0533 / 0.1306 | 0 / 0 | 0.0090 | 0.0733 | 4.75 / 23.75 | 0.728 / 0.878 | 642.8 / 11005.5 | 2 |
| late_hold | 0.0486 | 0.0211 [-0.0170, 0.0805] | 30.3% | 0.0495 / 0.0676 | 0 / 0 | 0.0091 | 0.0432 | 4.50 / 22.50 | 0.880 / 0.880 | 821.8 / 10772.5 | 3 |
| early_hold | 0.0713 | -0.0016 [-0.0048, 0.0000] | -2.3% | 0.0533 / 0.1307 | 0 / 0 | 0.0090 | 0.0729 | 5.00 / 25.00 | 0.824 / 0.872 | 683.8 / 11551.5 | 1 |
| fixed_hold | 0.0428 | 0.0269 [-0.0000, 0.0806] | 38.6% | 0.0381 / 0.0630 | 0 / 0 | 0.0047 | 0.0390 | 5.00 / 25.00 | 0.677 / 0.827 | 597.8 / 11776.2 | 1 |

Early gain with hold minus early gain without hold 0.0043 [-0.0064, 0.0190].

## Each object

Area is symmetric difference divided by true area. Loss is one minus IoU. Time includes selection. The residual is the checkpoint loss in squared noise units.

| Object | Method | Loss | Area | Ratio error | Boundary p95 mm | Failure | Seconds | Choice s | Pairs | Residual |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [circle](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c90d9c5089e/block.json) | fixed | 0.0243 | 0.0246 | 0.0015 | 3.97 | 0 | 0.8247 | 0.0000 | 5 | 24.758 |
| [circle](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c90d9c5089e/block.json) | adaptive | 0.0422 | 0.0432 | 0.0019 | 5.14 | 0 | 0.8776 | 0.0580 | 3 | 18.295 |
| [circle](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c90d9c5089e/block.json) | late | 0.0237 | 0.0240 | 0.0004 | 1.32 | 0 | 0.8778 | 0.0000 | 4 | 25.243 |
| [circle](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c90d9c5089e/block.json) | early | 0.0239 | 0.0242 | 0.0013 | 4.29 | 0 | 0.8775 | 0.0000 | 5 | 24.900 |
| [circle](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c90d9c5089e/block.json) | late_hold | 0.0237 | 0.0240 | 0.0004 | 1.32 | 0 | 0.8798 | 0.0000 | 4 | 25.243 |
| [circle](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c90d9c5089e/block.json) | early_hold | 0.0239 | 0.0242 | 0.0013 | 4.29 | 0 | 0.8780 | 0.0000 | 5 | 24.900 |
| [circle](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c90d9c5089e/block.json) | fixed_hold | 0.0243 | 0.0246 | 0.0015 | 3.97 | 0 | 0.8205 | 0.0000 | 5 | 24.758 |
| [peanut](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5ef15b4ba5/block.json) | fixed | 0.1060 | 0.1115 | 0.0049 | 5.91 | 0 | 0.4941 | 0.0000 | 5 | 24.542 |
| [peanut](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5ef15b4ba5/block.json) | adaptive | 0.1050 | 0.1084 | 0.0327 | 5.58 | 0 | 0.8800 | 0.0117 | 3 | 10.852 |
| [peanut](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5ef15b4ba5/block.json) | late | 0.0739 | 0.0766 | 0.0012 | 3.78 | 0 | 0.8798 | 0.0000 | 4 | 16.850 |
| [peanut](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5ef15b4ba5/block.json) | early | 0.1060 | 0.1115 | 0.0049 | 5.91 | 0 | 0.8787 | 0.0000 | 5 | 24.542 |
| [peanut](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5ef15b4ba5/block.json) | late_hold | 0.0737 | 0.0764 | 0.0012 | 3.77 | 0 | 0.8779 | 0.0000 | 4 | 16.868 |
| [peanut](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5ef15b4ba5/block.json) | early_hold | 0.1060 | 0.1115 | 0.0049 | 5.92 | 0 | 0.8778 | 0.0000 | 5 | 24.541 |
| [peanut](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5ef15b4ba5/block.json) | fixed_hold | 0.1060 | 0.1115 | 0.0049 | 5.91 | 0 | 0.5960 | 0.0000 | 5 | 24.542 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5c6ac0f135/block.json) | fixed | 0.0227 | 0.0231 | 0.0062 | 1.01 | 0 | 0.4810 | 0.0000 | 5 | 24.298 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5c6ac0f135/block.json) | adaptive | 0.0648 | 0.0669 | 0.0053 | 2.41 | 0 | 0.8789 | 0.2176 | 4 | 14.652 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5c6ac0f135/block.json) | late | 0.0227 | 0.0231 | 0.0062 | 1.01 | 0 | 0.6514 | 0.0000 | 5 | 24.298 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5c6ac0f135/block.json) | early | 0.0227 | 0.0231 | 0.0062 | 1.01 | 0 | 0.5772 | 0.0000 | 5 | 24.298 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5c6ac0f135/block.json) | late_hold | 0.0232 | 0.0236 | 0.0064 | 1.08 | 0 | 0.8801 | 0.0000 | 5 | 24.439 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5c6ac0f135/block.json) | early_hold | 0.0227 | 0.0231 | 0.0062 | 1.01 | 0 | 0.8606 | 0.0000 | 5 | 24.298 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c5c6ac0f135/block.json) | fixed_hold | 0.0227 | 0.0231 | 0.0062 | 1.01 | 0 | 0.7043 | 0.0000 | 5 | 24.298 |
| [kite](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c00f5ac22e8/block.json) | fixed | 0.0576 | 0.0600 | 0.0210 | 2.38 | 0 | 0.8798 | 0.0000 | 5 | 30.810 |
| [kite](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c00f5ac22e8/block.json) | adaptive | 0.0723 | 0.0758 | 0.0091 | 3.04 | 0 | 0.8798 | 0.1027 | 4 | 19.585 |
| [kite](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c00f5ac22e8/block.json) | late | 0.0580 | 0.0605 | 0.0210 | 2.45 | 0 | 0.8779 | 0.0000 | 5 | 30.784 |
| [kite](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c00f5ac22e8/block.json) | early | 0.0524 | 0.0545 | 0.0213 | 1.73 | 0 | 0.8779 | 0.0000 | 5 | 31.102 |
| [kite](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c00f5ac22e8/block.json) | late_hold | 0.0580 | 0.0605 | 0.0210 | 2.45 | 0 | 0.8787 | 0.0000 | 5 | 30.784 |
| [kite](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c00f5ac22e8/block.json) | early_hold | 0.0529 | 0.0550 | 0.0212 | 1.76 | 0 | 0.8797 | 0.0000 | 5 | 31.083 |
| [kite](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c00f5ac22e8/block.json) | fixed_hold | 0.0581 | 0.0606 | 0.0210 | 2.45 | 0 | 0.8896 | 0.0000 | 5 | 30.778 |
| [star](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cbb1e156d68/block.json) | fixed | 0.1494 | 0.1641 | 0.0134 | 10.22 | 0 | 0.8776 | 0.0000 | 5 | 148.021 |
| [star](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cbb1e156d68/block.json) | adaptive | 0.0740 | 0.0767 | 0.0040 | 3.68 | 0 | 0.8798 | 0.1562 | 4 | 16.315 |
| [star](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cbb1e156d68/block.json) | late | 0.0504 | 0.0516 | 0.0050 | 2.38 | 0 | 0.8780 | 0.0000 | 4 | 19.476 |
| [star](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cbb1e156d68/block.json) | early | 0.1556 | 0.1711 | 0.0182 | 8.84 | 0 | 0.8785 | 0.0000 | 4 | 97.412 |
| [star](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cbb1e156d68/block.json) | late_hold | 0.0419 | 0.0427 | 0.0013 | 1.89 | 0 | 0.8804 | 0.0000 | 5 | 24.562 |
| [star](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cbb1e156d68/block.json) | early_hold | 0.1558 | 0.1714 | 0.0183 | 8.76 | 0 | 0.7870 | 0.0000 | 5 | 97.517 |
| [star](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cbb1e156d68/block.json) | fixed_hold | 0.0419 | 0.0427 | 0.0013 | 1.89 | 0 | 0.6492 | 0.0000 | 5 | 24.561 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cddeb126fb6/block.json) | fixed | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.3636 | 0.0000 | 5 | 27.220 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cddeb126fb6/block.json) | adaptive | 0.0552 | 0.0569 | 0.0059 | 2.80 | 0 | 0.8787 | 0.1304 | 4 | 21.066 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cddeb126fb6/block.json) | late | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.7605 | 0.0000 | 5 | 27.220 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cddeb126fb6/block.json) | early | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.6625 | 0.0000 | 5 | 27.220 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cddeb126fb6/block.json) | late_hold | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.7217 | 0.0000 | 5 | 27.220 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cddeb126fb6/block.json) | early_hold | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.6729 | 0.0000 | 5 | 27.220 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/cddeb126fb6/block.json) | fixed_hold | 0.0374 | 0.0380 | 0.0058 | 2.11 | 0 | 0.3977 | 0.0000 | 5 | 27.220 |
| [hook](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8f5aee871a/block.json) | fixed | 0.0344 | 0.0350 | 0.0017 | 1.15 | 0 | 0.7879 | 0.0000 | 5 | 17.175 |
| [hook](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8f5aee871a/block.json) | adaptive | 0.0608 | 0.0611 | 0.0293 | 1.43 | 0 | 0.8796 | 0.3144 | 5 | 30.210 |
| [hook](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8f5aee871a/block.json) | late | 0.0318 | 0.0325 | 0.0066 | 1.02 | 0 | 0.8789 | 0.0000 | 4 | 11.652 |
| [hook](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8f5aee871a/block.json) | early | 0.0344 | 0.0350 | 0.0017 | 1.15 | 0 | 0.8780 | 0.0000 | 5 | 17.176 |
| [hook](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8f5aee871a/block.json) | late_hold | 0.0571 | 0.0597 | 0.0190 | 1.75 | 0 | 0.8791 | 0.0000 | 3 | 7.067 |
| [hook](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8f5aee871a/block.json) | early_hold | 0.0344 | 0.0350 | 0.0017 | 1.15 | 0 | 0.8776 | 0.0000 | 5 | 17.177 |
| [hook](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8f5aee871a/block.json) | fixed_hold | 0.0344 | 0.0351 | 0.0017 | 1.15 | 0 | 0.8801 | 0.0000 | 5 | 17.176 |
| [cross](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8479e6f4a0/block.json) | fixed | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.3395 | 0.0000 | 5 | 24.944 |
| [cross](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8479e6f4a0/block.json) | adaptive | 0.1035 | 0.1094 | 0.0032 | 5.11 | 0 | 0.8769 | 0.0618 | 3 | 6.487 |
| [cross](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8479e6f4a0/block.json) | late | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.7576 | 0.0000 | 5 | 24.944 |
| [cross](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8479e6f4a0/block.json) | early | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.4430 | 0.0000 | 5 | 24.944 |
| [cross](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8479e6f4a0/block.json) | late_hold | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.7069 | 0.0000 | 5 | 24.944 |
| [cross](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8479e6f4a0/block.json) | early_hold | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.4375 | 0.0000 | 5 | 24.944 |
| [cross](../../../../results/joint_inversion/2027-01-01_compare_link_and_mode_timing/c8479e6f4a0/block.json) | fixed_hold | 0.0721 | 0.0743 | 0.0097 | 2.84 | 0 | 0.3359 | 0.0000 | 5 | 24.944 |
