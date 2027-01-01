## Matched clock results

One CPU thread. Time cap 0.926518 s, five links, 25 readings. Wall 60.12 s. Peak process RSS 1162.5 MiB.
Execution errors or overruns 0

### All eight

| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Fail / invalid | Ratio error | Boundary p95 in radii | Mean pairs / reads | Median / p90 s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.0789 | 0.0000 [0.0000, 0.0000] | 0.0% | 0.0427 / 0.1414 | 1 / 0 | 0.0093 | 0.1046 | 5.00 / 25.00 | 0.480 / 0.746 | 477.6 / 9375.6 | 0 |
| adaptive | 0.0698 | 0.0091 [-0.0495, 0.0952] | 11.5% | 0.0598 / 0.1096 | 0 / 0 | 0.0116 | 0.0878 | 3.75 / 18.75 | 0.878 / 0.881 | 1125.5 / 13701.6 | 8 |
| late | 0.0440 | 0.0349 [-0.0086, 0.1148] | 44.2% | 0.0401 / 0.0601 | 0 / 0 | 0.0059 | 0.0689 | 4.88 / 24.38 | 0.876 / 0.880 | 903.4 / 12913.1 | 4 |
| early | 0.0560 | 0.0229 [-0.0000, 0.0681] | 29.0% | 0.0427 / 0.0872 | 0 / 0 | 0.0057 | 0.0940 | 5.00 / 25.00 | 0.769 / 0.885 | 731.9 / 12210.6 | 4 |
| late_hold | 0.0477 | 0.0312 [-0.0138, 0.1123] | 39.6% | 0.0428 / 0.0649 | 0 / 0 | 0.0074 | 0.0963 | 4.75 / 23.75 | 0.878 / 0.879 | 930.0 / 12932.6 | 6 |
| early_hold | 0.0560 | 0.0229 [-0.0000, 0.0681] | 29.1% | 0.0428 / 0.0872 | 0 / 0 | 0.0058 | 0.0936 | 5.00 / 25.00 | 0.775 / 0.878 | 730.5 / 12198.6 | 2 |
| fixed_hold | 0.0572 | 0.0217 [-0.0000, 0.0652] | 27.5% | 0.0427 / 0.0893 | 0 / 0 | 0.0094 | 0.0731 | 5.00 / 25.00 | 0.552 / 0.739 | 525.8 / 10338.1 | 0 |

Early gain with hold minus early gain without hold 0.0037 [0.0004, 0.0094].

### Hard four

| Method | Mean loss | Gain vs fixed [95%] | Relative | Median / p90 loss | Fail / invalid | Ratio error | Boundary p95 in radii | Mean pairs / reads | Median / p90 s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.1192 | 0.0000 [0.0000, 0.0000] | 0.0% | 0.0515 / 0.2533 | 1 / 0 | 0.0128 | 0.1350 | 5.00 / 25.00 | 0.440 / 0.737 | 423.2 / 8286.2 | 0 |
| adaptive | 0.0634 | 0.0558 [-0.0370, 0.2141] | 46.8% | 0.0609 / 0.0889 | 0 / 0 | 0.0115 | 0.0629 | 3.75 / 18.75 | 0.878 / 0.881 | 1058.5 / 13032.0 | 4 |
| late | 0.0419 | 0.0773 [-0.0000, 0.2318] | 64.8% | 0.0410 / 0.0539 | 0 / 0 | 0.0050 | 0.0375 | 5.00 / 25.00 | 0.876 / 0.878 | 920.2 / 13663.2 | 2 |
| early | 0.0740 | 0.0452 [-0.0000, 0.1355] | 37.9% | 0.0515 / 0.1268 | 0 / 0 | 0.0061 | 0.0780 | 5.00 / 25.00 | 0.769 / 0.883 | 705.2 / 11943.2 | 2 |
| late_hold | 0.0426 | 0.0765 [-0.0022, 0.2318] | 64.2% | 0.0425 / 0.0539 | 0 / 0 | 0.0058 | 0.0394 | 4.75 / 23.75 | 0.878 / 0.878 | 928.8 / 13300.2 | 3 |
| early_hold | 0.0740 | 0.0452 [-0.0000, 0.1356] | 37.9% | 0.0515 / 0.1267 | 0 / 0 | 0.0061 | 0.0772 | 5.00 / 25.00 | 0.795 / 0.865 | 735.0 / 12409.2 | 1 |
| fixed_hold | 0.0757 | 0.0435 [-0.0000, 0.1304] | 36.5% | 0.0515 / 0.1316 | 0 / 0 | 0.0131 | 0.0720 | 5.00 / 25.00 | 0.545 / 0.756 | 499.8 / 9816.2 | 0 |

Early gain with hold minus early gain without hold 0.0008 [-0.0000, 0.0022].

## Each object

Area is symmetric difference divided by true area. Loss is one minus IoU. Time includes selection. The residual is the checkpoint loss in squared noise units.

| Object | Method | Loss | Area | Ratio error | Boundary p95 mm | Failure | Seconds | Choice s | Pairs | Residual |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [circle](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c90d9c5089e/block.json) | fixed | 0.0288 | 0.0293 | 0.0041 | 2.58 | 0 | 0.6072 | 0.0000 | 5 | 29.024 |
| [circle](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c90d9c5089e/block.json) | adaptive | 0.0404 | 0.0412 | 0.0002 | 4.64 | 0 | 0.8775 | 0.4653 | 4 | 17.549 |
| [circle](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c90d9c5089e/block.json) | late | 0.0380 | 0.0389 | 0.0018 | 5.26 | 0 | 0.8797 | 0.0000 | 4 | 13.842 |
| [circle](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c90d9c5089e/block.json) | early | 0.0262 | 0.0266 | 0.0028 | 9.67 | 0 | 0.8860 | 0.0000 | 5 | 28.727 |
| [circle](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c90d9c5089e/block.json) | late_hold | 0.0380 | 0.0389 | 0.0018 | 5.26 | 0 | 0.8794 | 0.0000 | 4 | 13.842 |
| [circle](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c90d9c5089e/block.json) | early_hold | 0.0262 | 0.0266 | 0.0028 | 9.67 | 0 | 0.8777 | 0.0000 | 5 | 28.727 |
| [circle](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c90d9c5089e/block.json) | fixed_hold | 0.0288 | 0.0293 | 0.0041 | 2.58 | 0 | 0.6044 | 0.0000 | 5 | 29.024 |
| [peanut](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5ef15b4ba5/block.json) | fixed | 0.0452 | 0.0459 | 0.0128 | 6.07 | 0 | 0.7075 | 0.0000 | 5 | 31.715 |
| [peanut](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5ef15b4ba5/block.json) | adaptive | 0.0620 | 0.0637 | 0.0077 | 5.53 | 0 | 0.8775 | 0.1030 | 4 | 13.264 |
| [peanut](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5ef15b4ba5/block.json) | late | 0.0659 | 0.0674 | 0.0196 | 8.07 | 0 | 0.8801 | 0.0000 | 5 | 32.025 |
| [peanut](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5ef15b4ba5/block.json) | early | 0.0452 | 0.0459 | 0.0127 | 6.14 | 0 | 0.8797 | 0.0000 | 5 | 31.716 |
| [peanut](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5ef15b4ba5/block.json) | late_hold | 0.0694 | 0.0711 | 0.0199 | 5.85 | 0 | 0.8781 | 0.0000 | 5 | 32.899 |
| [peanut](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5ef15b4ba5/block.json) | early_hold | 0.0453 | 0.0460 | 0.0127 | 6.14 | 0 | 0.7931 | 0.0000 | 5 | 31.718 |
| [peanut](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5ef15b4ba5/block.json) | fixed_hold | 0.0452 | 0.0459 | 0.0128 | 6.07 | 0 | 0.7174 | 0.0000 | 5 | 31.715 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5c6ac0f135/block.json) | fixed | 0.0366 | 0.0373 | 0.0006 | 1.31 | 0 | 0.5047 | 0.0000 | 5 | 25.816 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5c6ac0f135/block.json) | adaptive | 0.0374 | 0.0381 | 0.0019 | 1.46 | 0 | 0.8781 | 0.1850 | 4 | 13.983 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5c6ac0f135/block.json) | late | 0.0366 | 0.0373 | 0.0006 | 1.31 | 0 | 0.8628 | 0.0000 | 5 | 25.816 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5c6ac0f135/block.json) | early | 0.0366 | 0.0373 | 0.0006 | 1.31 | 0 | 0.6597 | 0.0000 | 5 | 25.816 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5c6ac0f135/block.json) | late_hold | 0.0396 | 0.0403 | 0.0038 | 1.65 | 0 | 0.8781 | 0.0000 | 4 | 19.590 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5c6ac0f135/block.json) | early_hold | 0.0366 | 0.0373 | 0.0006 | 1.31 | 0 | 0.8336 | 0.0000 | 5 | 25.816 |
| [c_shape](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c5c6ac0f135/block.json) | fixed_hold | 0.0366 | 0.0373 | 0.0006 | 1.31 | 0 | 0.7908 | 0.0000 | 5 | 25.816 |
| [kite](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c00f5ac22e8/block.json) | fixed | 0.0401 | 0.0408 | 0.0045 | 1.45 | 0 | 0.4552 | 0.0000 | 5 | 35.317 |
| [kite](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c00f5ac22e8/block.json) | adaptive | 0.1451 | 0.1533 | 0.0318 | 4.73 | 0 | 0.8784 | 0.0299 | 3 | 17.246 |
| [kite](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c00f5ac22e8/block.json) | late | 0.0401 | 0.0408 | 0.0045 | 1.45 | 0 | 0.8060 | 0.0000 | 5 | 35.317 |
| [kite](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c00f5ac22e8/block.json) | early | 0.0401 | 0.0408 | 0.0045 | 1.45 | 0 | 0.5733 | 0.0000 | 5 | 35.317 |
| [kite](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c00f5ac22e8/block.json) | late_hold | 0.0630 | 0.0647 | 0.0124 | 9.68 | 0 | 0.8789 | 0.0000 | 5 | 23.049 |
| [kite](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c00f5ac22e8/block.json) | early_hold | 0.0401 | 0.0408 | 0.0045 | 1.45 | 0 | 0.5686 | 0.0000 | 5 | 35.317 |
| [kite](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c00f5ac22e8/block.json) | fixed_hold | 0.0401 | 0.0408 | 0.0045 | 1.45 | 0 | 0.4995 | 0.0000 | 5 | 35.317 |
| [star](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cbb1e156d68/block.json) | fixed | 0.3372 | 0.3988 | 0.0391 | 20.97 | 1 | 0.8362 | 0.0000 | 5 | 467.063 |
| [star](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cbb1e156d68/block.json) | adaptive | 0.0455 | 0.0464 | 0.0041 | 2.79 | 0 | 0.8825 | 0.1833 | 4 | 22.917 |
| [star](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cbb1e156d68/block.json) | late | 0.0280 | 0.0283 | 0.0079 | 1.17 | 0 | 0.8747 | 0.0000 | 5 | 25.510 |
| [star](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cbb1e156d68/block.json) | early | 0.1565 | 0.1718 | 0.0122 | 9.38 | 0 | 0.8785 | 0.0000 | 5 | 71.863 |
| [star](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cbb1e156d68/block.json) | late_hold | 0.0280 | 0.0283 | 0.0079 | 1.17 | 0 | 0.8650 | 0.0000 | 5 | 25.510 |
| [star](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cbb1e156d68/block.json) | early_hold | 0.1563 | 0.1716 | 0.0125 | 9.23 | 0 | 0.7559 | 0.0000 | 5 | 71.858 |
| [star](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cbb1e156d68/block.json) | fixed_hold | 0.1634 | 0.1836 | 0.0404 | 8.16 | 0 | 0.6757 | 0.0000 | 5 | 47.281 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cddeb126fb6/block.json) | fixed | 0.0402 | 0.0411 | 0.0016 | 1.95 | 0 | 0.3481 | 0.0000 | 5 | 25.084 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cddeb126fb6/block.json) | adaptive | 0.0575 | 0.0590 | 0.0069 | 2.89 | 0 | 0.8798 | 0.4770 | 4 | 18.792 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cddeb126fb6/block.json) | late | 0.0402 | 0.0411 | 0.0016 | 1.95 | 0 | 0.5806 | 0.0000 | 5 | 25.084 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cddeb126fb6/block.json) | early | 0.0402 | 0.0411 | 0.0016 | 1.95 | 0 | 0.4681 | 0.0000 | 5 | 25.084 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cddeb126fb6/block.json) | late_hold | 0.0402 | 0.0411 | 0.0016 | 1.95 | 0 | 0.7003 | 0.0000 | 5 | 25.084 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cddeb126fb6/block.json) | early_hold | 0.0402 | 0.0411 | 0.0016 | 1.95 | 0 | 0.4590 | 0.0000 | 5 | 25.084 |
| [asymmetric](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/cddeb126fb6/block.json) | fixed_hold | 0.0402 | 0.0411 | 0.0016 | 1.95 | 0 | 0.3751 | 0.0000 | 5 | 25.084 |
| [hook](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8f5aee871a/block.json) | fixed | 0.0575 | 0.0588 | 0.0112 | 1.98 | 0 | 0.3761 | 0.0000 | 5 | 30.249 |
| [hook](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8f5aee871a/block.json) | adaptive | 0.0762 | 0.0780 | 0.0287 | 2.50 | 0 | 0.8775 | 0.0417 | 3 | 10.150 |
| [hook](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8f5aee871a/block.json) | late | 0.0575 | 0.0588 | 0.0112 | 1.97 | 0 | 0.8780 | 0.0000 | 5 | 30.250 |
| [hook](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8f5aee871a/block.json) | early | 0.0575 | 0.0588 | 0.0112 | 1.98 | 0 | 0.4496 | 0.0000 | 5 | 30.249 |
| [hook](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8f5aee871a/block.json) | late_hold | 0.0575 | 0.0588 | 0.0112 | 1.98 | 0 | 0.8777 | 0.0000 | 5 | 30.249 |
| [hook](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8f5aee871a/block.json) | early_hold | 0.0575 | 0.0588 | 0.0112 | 1.98 | 0 | 0.5341 | 0.0000 | 5 | 30.249 |
| [hook](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8f5aee871a/block.json) | fixed_hold | 0.0575 | 0.0588 | 0.0112 | 1.98 | 0 | 0.4152 | 0.0000 | 5 | 30.249 |
| [cross](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8479e6f4a0/block.json) | fixed | 0.0454 | 0.0464 | 0.0003 | 2.01 | 0 | 0.3240 | 0.0000 | 5 | 21.219 |
| [cross](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8479e6f4a0/block.json) | adaptive | 0.0944 | 0.0985 | 0.0115 | 4.24 | 0 | 0.8772 | 0.1701 | 4 | 20.070 |
| [cross](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8479e6f4a0/block.json) | late | 0.0454 | 0.0464 | 0.0003 | 2.01 | 0 | 0.8783 | 0.0000 | 5 | 21.218 |
| [cross](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8479e6f4a0/block.json) | early | 0.0454 | 0.0464 | 0.0003 | 2.01 | 0 | 0.8846 | 0.0000 | 5 | 21.218 |
| [cross](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8479e6f4a0/block.json) | late_hold | 0.0454 | 0.0464 | 0.0003 | 2.01 | 0 | 0.8775 | 0.0000 | 5 | 21.218 |
| [cross](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8479e6f4a0/block.json) | early_hold | 0.0454 | 0.0464 | 0.0003 | 2.01 | 0 | 0.8787 | 0.0000 | 5 | 21.218 |
| [cross](../../../../results/joint_inversion/2027-01-01_repeat_on_paired_noise/c8479e6f4a0/block.json) | fixed_hold | 0.0454 | 0.0464 | 0.0003 | 2.01 | 0 | 0.4140 | 0.0000 | 5 | 21.218 |
