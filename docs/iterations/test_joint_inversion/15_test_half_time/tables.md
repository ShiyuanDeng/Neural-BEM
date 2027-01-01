# Paired noise results

Loss is one minus IoU. Area is symmetric difference over true area. Means weight objects equally. Percentiles pool individual runs. Intervals use 5,000 paired object resamples after averaging draws. Distances and material errors use valid estimates. All times in seconds.

## Hard four

| Method | Mean loss | Gain vs 000 [95%] | Relative | Median / p90 loss | Area | Fail / invalid | Ratio error | Boundary p95 radii / mm | Mean pairs / reads | Median / p90 s | Fit / choice mean s | Mean factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 000 | 0.24856 | 0.00000 [0.00000, 0.00000] | 0.0% | 0.2059 / 0.4863 | 0.33937 | 4 / 0 | 0.04847 | 0.3050 / 13.05 | 3.12 / 15.62 | 0.415 / 0.417 | 0.415 / 0.000 | 288.6 / 3350.0 | 8 |
| fixed | 0.08781 | 0.16074 [0.00986, 0.34929] | 64.7% | 0.0510 / 0.2015 | 0.09687 | 0 / 0 | 0.01405 | 0.0784 / 3.71 | 5.00 / 25.00 | 0.414 / 0.419 | 0.386 / 0.000 | 259.8 / 4994.4 | 5 |
| fixed_hold | 0.09767 | 0.15089 [0.02627, 0.35086] | 60.7% | 0.0807 / 0.1769 | 0.10579 | 0 / 0 | 0.01346 | 0.0921 / 4.33 | 5.00 / 25.00 | 0.415 / 0.418 | 0.403 / 0.000 | 262.4 / 5046.9 | 6 |
| adaptive | 0.15122 | 0.09733 [-0.02595, 0.29910] | 39.2% | 0.1044 / 0.2959 | 0.18561 | 2 / 0 | 0.03736 | 0.2066 / 9.55 | 3.00 / 15.00 | 0.416 / 0.420 | 0.402 / 0.015 | 339.9 / 3954.8 | 8 |
| 001 | 0.25250 | -0.00394 [-0.01125, 0.00000] | -1.6% | 0.2059 / 0.4876 | 0.34360 | 4 / 0 | 0.04794 | 0.3075 / 13.18 | 3.00 / 15.00 | 0.415 / 0.417 | 0.409 / 0.006 | 290.6 / 3361.5 | 8 |
| 111 | 0.29988 | -0.05133 [-0.08113, -0.02152] | -20.6% | 0.2614 / 0.5289 | 0.42380 | 5 / 0 | 0.07988 | 0.4185 / 18.07 | 3.00 / 15.00 | 0.415 / 0.416 | 0.405 / 0.010 | 277.4 / 3202.5 | 8 |
| fixed_quarter_freq | 0.06660 | 0.18196 [0.04266, 0.36459] | 73.2% | 0.0439 / 0.1372 | 0.07093 | 0 / 0 | 0.01235 | 0.0740 / 3.53 | 5.00 / 25.00 | 0.415 / 0.416 | 0.395 / 0.006 | 285.0 / 5513.8 | 6 |
| fixed_quarter | 0.06774 | 0.18082 [0.04266, 0.36469] | 72.7% | 0.0439 / 0.1372 | 0.07211 | 0 / 0 | 0.01233 | 0.0748 / 3.56 | 5.00 / 25.00 | 0.415 / 0.417 | 0.398 / 0.000 | 280.9 / 5431.2 | 6 |

| Reference | Candidate | Gain [95%] | Relative | Mean time ratio | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| 000 | fixed_quarter | 0.18082 [0.04266, 0.36469] | 72.7% | 0.959 | -0.50000 [-0.87500, -0.12500] |
| fixed | fixed_quarter | 0.02008 [-0.00527, 0.05516] | 22.9% | 1.032 | 0.00000 [0.00000, 0.00000] |
| fixed_hold | fixed_quarter | 0.02993 [0.00299, 0.05792] | 30.6% | 0.988 | 0.00000 [0.00000, 0.00000] |
| adaptive | fixed_quarter | 0.08349 [0.02380, 0.17089] | 55.2% | 0.956 | -0.25000 [-0.50000, 0.00000] |
| 001 | fixed_quarter | 0.18476 [0.05016, 0.36901] | 73.2% | 0.958 | -0.50000 [-0.87500, -0.12500] |
| 111 | fixed_quarter | 0.23215 [0.12379, 0.40393] | 77.4% | 0.960 | -0.62500 [-1.00000, -0.25000] |
| fixed_quarter_freq | fixed_quarter | -0.00114 [-0.00351, 0.00010] | -1.7% | 0.991 | 0.00000 [0.00000, 0.00000] |

## Loss by object and draw

| Object | 000 | fixed | fixed_hold | adaptive | 001 | 111 | fixed_quarter_freq | fixed_quarter |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| c_shape | 0.30506 / 0.10671 | 0.02982 / 0.03946 | 0.10950 / 0.10840 | 0.40112 / 0.10551 | 0.30506 / 0.10671 | 0.30523 / 0.13662 | 0.03716 / 0.02666 | 0.03717 / 0.03600 |
| star | 0.06339 / 0.32112 | 0.18323 / 0.24419 | 0.17092 / 0.19088 | 0.05672 / 0.25081 | 0.09339 / 0.32112 | 0.26520 / 0.25753 | 0.13360 / 0.14544 | 0.13360 / 0.14544 |
| hook | 0.54808 / 0.45980 | 0.05689 / 0.04699 | 0.05272 / 0.04699 | 0.10843 / 0.10133 | 0.54754 / 0.46186 | 0.53963 / 0.52424 | 0.03516 / 0.03564 | 0.03490 / 0.03564 |
| cross | 0.09240 / 0.09189 | 0.05300 / 0.04893 | 0.05300 / 0.04893 | 0.08255 / 0.10330 | 0.09240 / 0.09189 | 0.18362 / 0.18698 | 0.06843 / 0.05070 | 0.06843 / 0.05070 |

Draws in order 10 11

Wall 33.00 s. Peak RSS 1162.5 MiB.

## c_shape

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | 000 | 0.30506 | 0.41808 | 0.12767 | 26.76 | 1 | 0.4146 | 0.0000 | 3 / 3 | 2 | 31.000 | 109 / 1059 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | fixed | 0.02982 | 0.03032 | 0.00471 | 1.10 | 0 | 0.4219 | 0.0000 | 5 / 5 | 5 | 33.171 | 236 / 4420 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | fixed_hold | 0.10950 | 0.11743 | 0.01702 | 4.75 | 0 | 0.4150 | 0.0000 | 5 / 5 | 3 | 39.028 | 184 / 3380 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | adaptive | 0.40112 | 0.60459 | 0.19440 | 26.65 | 1 | 0.4143 | 0.0000 | 3 / 3 | 3 | 487.946 | 185 / 2070 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | 001 | 0.30506 | 0.41808 | 0.12767 | 26.76 | 1 | 0.4155 | 0.0065 | 3 / 3 | 2 | 31.000 | 118 / 1167 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | 111 | 0.30523 | 0.41843 | 0.12773 | 26.84 | 1 | 0.4143 | 0.0063 | 3 / 3 | 2 | 31.005 | 138 / 1407 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.03716 | 0.03805 | 0.01077 | 1.66 | 0 | 0.4158 | 0.0071 | 5 / 5 | 5 | 35.940 | 178 / 3235 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c5c6ac0f135/block.json) | fixed_quarter | 0.03717 | 0.03806 | 0.01077 | 1.66 | 0 | 0.4144 | 0.0000 | 5 / 5 | 5 | 35.940 | 179 / 3255 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | 000 | 0.10671 | 0.11432 | 0.00746 | 4.84 | 0 | 0.4195 | 0.0000 | 3 / 3 | 3 | 3.710 | 108 / 1032 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | fixed | 0.03946 | 0.04015 | 0.00468 | 2.20 | 0 | 0.4174 | 0.0000 | 5 / 5 | 5 | 29.304 | 196 / 3620 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | fixed_hold | 0.10840 | 0.11567 | 0.00844 | 4.95 | 0 | 0.4144 | 0.0000 | 5 / 5 | 3 | 43.984 | 179 / 3280 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | adaptive | 0.10551 | 0.11344 | 0.03569 | 4.09 | 0 | 0.4160 | 0.0000 | 3 / 3 | 4 | 60.536 | 194 / 2178 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | 001 | 0.10671 | 0.11432 | 0.00746 | 4.84 | 0 | 0.4192 | 0.0070 | 3 / 3 | 3 | 3.710 | 117 / 1140 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | 111 | 0.13662 | 0.14771 | 0.00147 | 6.28 | 0 | 0.4148 | 0.0097 | 3 / 3 | 3 | 23.392 | 117 / 1140 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | fixed_quarter_freq | 0.02666 | 0.02699 | 0.00116 | 1.18 | 0 | 0.4167 | 0.0074 | 5 / 5 | 5 | 26.655 | 198 / 3685 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c5c6ac0f135/block.json) | fixed_quarter | 0.03600 | 0.03668 | 0.00096 | 1.46 | 0 | 0.4169 | 0.0000 | 5 / 5 | 5 | 23.427 | 209 / 3905 |

## star

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | 000 | 0.06339 | 0.06502 | 0.00852 | 3.09 | 0 | 0.4143 | 0.0000 | 4 / 4 | 5 | 13.449 | 412 / 4984 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | fixed | 0.18323 | 0.20728 | 0.03607 | 8.54 | 0 | 0.4148 | 0.0000 | 5 / 5 | 3 | 62.175 | 309 / 6040 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | fixed_hold | 0.17092 | 0.19013 | 0.01631 | 9.09 | 0 | 0.4144 | 0.0000 | 5 / 5 | 4 | 176.427 | 316 / 6180 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | adaptive | 0.05672 | 0.05877 | 0.01282 | 2.87 | 0 | 0.4194 | 0.0806 | 3 / 3 | 5 | 9.028 | 450 / 5235 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | 001 | 0.09339 | 0.09732 | 0.00445 | 4.25 | 0 | 0.4144 | 0.0066 | 3 / 3 | 5 | 4.632 | 411 / 4872 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | 111 | 0.26520 | 0.30826 | 0.02574 | 16.40 | 1 | 0.4151 | 0.0103 | 3 / 3 | 4 | 370.593 | 371 / 4392 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | fixed_quarter_freq | 0.13360 | 0.14895 | 0.05376 | 8.88 | 0 | 0.4153 | 0.0058 | 5 / 5 | 3 | 92.730 | 306 / 5980 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/cbb1e156d68/block.json) | fixed_quarter | 0.13360 | 0.14895 | 0.05376 | 8.88 | 0 | 0.4145 | 0.0000 | 5 / 5 | 3 | 92.730 | 301 / 5880 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | 000 | 0.32112 | 0.38535 | 0.00991 | 14.45 | 1 | 0.4150 | 0.0000 | 3 / 3 | 3 | 43.406 | 287 / 3324 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | fixed | 0.24419 | 0.28654 | 0.03897 | 10.61 | 0 | 0.4145 | 0.0000 | 5 / 5 | 3 | 130.997 | 241 / 4580 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | fixed_hold | 0.19088 | 0.21693 | 0.03555 | 8.95 | 0 | 0.4203 | 0.0000 | 5 / 5 | 3 | 101.801 | 209 / 3940 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | adaptive | 0.25081 | 0.28789 | 0.00674 | 26.25 | 1 | 0.4153 | 0.0000 | 3 / 3 | 4 | 14.527 | 363 / 4281 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | 001 | 0.32112 | 0.38535 | 0.00991 | 14.45 | 1 | 0.4153 | 0.0069 | 3 / 3 | 3 | 43.406 | 254 / 2928 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | 111 | 0.25753 | 0.29755 | 0.01930 | 17.41 | 1 | 0.4155 | 0.0127 | 3 / 3 | 4 | 436.683 | 257 / 2964 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | fixed_quarter_freq | 0.14544 | 0.15817 | 0.01345 | 9.87 | 0 | 0.4159 | 0.0059 | 5 / 5 | 4 | 141.921 | 306 / 5920 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/cbb1e156d68/block.json) | fixed_quarter | 0.14544 | 0.15817 | 0.01345 | 9.87 | 0 | 0.4164 | 0.0000 | 5 / 5 | 4 | 141.921 | 297 / 5740 |

## hook

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | 000 | 0.54808 | 0.93328 | 0.19750 | 29.60 | 1 | 0.4149 | 0.0000 | 3 / 3 | 3 | 305.581 | 230 / 2670 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | fixed | 0.05689 | 0.05803 | 0.01372 | 1.69 | 0 | 0.4144 | 0.0000 | 5 / 5 | 5 | 24.422 | 294 / 5705 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | fixed_hold | 0.05272 | 0.05358 | 0.01615 | 1.36 | 0 | 0.4151 | 0.0000 | 5 / 5 | 4 | 23.456 | 248 / 4785 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | adaptive | 0.10843 | 0.11674 | 0.01900 | 3.86 | 0 | 0.4162 | 0.0000 | 3 / 3 | 5 | 9.943 | 282 / 3279 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | 001 | 0.54754 | 0.93069 | 0.19774 | 29.40 | 1 | 0.4149 | 0.0066 | 3 / 3 | 3 | 307.497 | 236 / 2742 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | 111 | 0.53963 | 0.93066 | 0.21360 | 29.76 | 1 | 0.4149 | 0.0096 | 3 / 3 | 3 | 333.522 | 230 / 2670 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | fixed_quarter_freq | 0.03516 | 0.03567 | 0.00374 | 1.03 | 0 | 0.4144 | 0.0071 | 5 / 5 | 5 | 32.258 | 267 / 5165 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8f5aee871a/block.json) | fixed_quarter | 0.03490 | 0.03539 | 0.00376 | 1.03 | 0 | 0.4147 | 0.0000 | 5 / 5 | 5 | 32.257 | 263 / 5085 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | 000 | 0.45980 | 0.60562 | 0.02164 | 18.47 | 1 | 0.4144 | 0.0000 | 3 / 3 | 3 | 40.533 | 291 / 3402 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | fixed | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.3256 | 0.0000 | 5 / 5 | 5 | 20.434 | 221 / 4245 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | fixed_hold | 0.04699 | 0.04824 | 0.00316 | 1.29 | 0 | 0.4124 | 0.0000 | 5 / 5 | 5 | 20.434 | 311 / 6045 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | adaptive | 0.10133 | 0.10853 | 0.02426 | 3.78 | 0 | 0.4155 | 0.0000 | 3 / 3 | 5 | 10.404 | 356 / 4167 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | 001 | 0.46186 | 0.60975 | 0.02124 | 18.55 | 1 | 0.4142 | 0.0057 | 3 / 3 | 3 | 41.708 | 294 / 3438 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | 111 | 0.52424 | 0.88655 | 0.20049 | 30.21 | 1 | 0.4156 | 0.0080 | 3 / 3 | 3 | 362.743 | 294 / 3438 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | fixed_quarter_freq | 0.03564 | 0.03644 | 0.00730 | 1.03 | 0 | 0.4147 | 0.0058 | 5 / 5 | 5 | 34.718 | 344 / 6705 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8f5aee871a/block.json) | fixed_quarter | 0.03564 | 0.03644 | 0.00730 | 1.03 | 0 | 0.4148 | 0.0000 | 5 / 5 | 5 | 34.718 | 335 / 6525 |

## cross

| Draw | Method | Loss | Area | Ratio error | Boundary p95 mm | Failed | Seconds | Choice s | Pairs paid / used | Bands used | Residual | Factors / RHS |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | 000 | 0.09240 | 0.09752 | 0.00454 | 3.44 | 0 | 0.4159 | 0.0000 | 3 / 3 | 5 | 6.982 | 441 / 5232 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | fixed | 0.05300 | 0.05438 | 0.00279 | 2.16 | 0 | 0.3058 | 0.0000 | 5 / 5 | 5 | 22.171 | 262 / 5140 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | fixed_hold | 0.05300 | 0.05438 | 0.00279 | 2.16 | 0 | 0.3157 | 0.0000 | 5 / 5 | 5 | 22.171 | 281 / 5520 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | adaptive | 0.08255 | 0.08581 | 0.00195 | 3.82 | 0 | 0.4213 | 0.0383 | 3 / 3 | 5 | 12.552 | 439 / 5103 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | 001 | 0.09240 | 0.09752 | 0.00454 | 3.44 | 0 | 0.4151 | 0.0059 | 3 / 3 | 5 | 6.982 | 455 / 5400 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | 111 | 0.18362 | 0.19877 | 0.02279 | 8.87 | 0 | 0.4150 | 0.0136 | 3 / 3 | 5 | 230.781 | 413 / 4896 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.06843 | 0.07120 | 0.00852 | 2.67 | 0 | 0.3378 | 0.0062 | 5 / 5 | 5 | 26.044 | 291 / 5720 |
| [10](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_10/c8479e6f4a0/block.json) | fixed_quarter | 0.06843 | 0.07120 | 0.00852 | 2.67 | 0 | 0.3189 | 0.0000 | 5 / 5 | 5 | 26.044 | 282 / 5540 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | 000 | 0.09189 | 0.09580 | 0.01054 | 3.74 | 0 | 0.4142 | 0.0000 | 3 / 3 | 5 | 11.872 | 431 / 5097 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | fixed | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.3729 | 0.0000 | 5 / 5 | 5 | 22.411 | 319 / 6205 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | fixed_hold | 0.04893 | 0.04999 | 0.00828 | 2.12 | 0 | 0.4176 | 0.0000 | 5 / 5 | 5 | 22.411 | 371 / 7245 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | adaptive | 0.10330 | 0.10911 | 0.00397 | 5.05 | 0 | 0.4151 | 0.0000 | 3 / 3 | 5 | 8.228 | 450 / 5325 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | 001 | 0.09189 | 0.09580 | 0.01054 | 3.74 | 0 | 0.4157 | 0.0046 | 3 / 3 | 5 | 11.872 | 440 / 5205 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | 111 | 0.18698 | 0.20248 | 0.02793 | 8.80 | 0 | 0.4148 | 0.0136 | 3 / 3 | 5 | 272.322 | 399 / 4713 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | fixed_quarter_freq | 0.05070 | 0.05200 | 0.00008 | 1.88 | 0 | 0.3843 | 0.0060 | 5 / 5 | 5 | 19.819 | 390 / 7700 |
| [11](../../../../results/joint_inversion/2027-01-01_test_half_time/draw_11/c8479e6f4a0/block.json) | fixed_quarter | 0.05070 | 0.05200 | 0.00008 | 1.88 | 0 | 0.3751 | 0.0000 | 5 / 5 | 5 | 19.819 | 381 / 7520 |

