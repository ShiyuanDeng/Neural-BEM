# Dev · 32 shapes, two draws each

Wall 49.46 s. Peak worker 908 MiB. Mean loss is one minus IoU. Lower is better. Invalid or late answers score one. Material and boundary errors use valid returns. Paired 95% intervals resample shapes 5,000 times.

| Method | Mean | Median / p90 | Fail / missing | Material | Boundary p95 mm | Pairs / reads | Seconds p50 / p90 | Fit / choose | Factors / RHS | Overruns |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 0.32420 | 0.0802 / 1.0000 | 24 / 15 | 0.0265 | 8.65 | 3.06 / 15.31 | 0.881 / 0.889 | 0.863 / 0.019 | 286 / 3167 | 0 |
| short | 0.10344 | 0.0551 / 0.3153 | 9 / 0 | 0.0188 | 8.32 | 3.12 / 15.62 | 0.880 / 0.884 | 0.853 / 0.028 | 443 / 5235 | 0 |
| bounded | 0.10857 | 0.0516 / 0.3812 | 8 / 0 | 0.0422 | 9.48 | 3.91 / 19.53 | 0.881 / 0.889 | 0.549 / 0.323 | 497 / 5971 | 0 |
| three | 0.12078 | 0.0663 / 0.3812 | 10 / 0 | 0.0435 | 10.12 | 3.00 / 15.00 | 0.426 / 0.698 | 0.475 / 0.000 | 133 / 1477 | 0 |
| five | 0.06763 | 0.0268 / 0.2047 | 2 / 0 | 0.0082 | 5.73 | 5.00 / 25.00 | 0.434 / 0.671 | 0.480 / 0.000 | 133 / 2473 | 0 |
| mixed | 0.08231 | 0.0258 / 0.2151 | 5 / 0 | 0.0321 | 6.31 | 5.00 / 25.00 | 0.426 / 0.777 | 0.492 / 0.000 | 137 / 2488 | 0 |
| original | 0.27525 | 0.0692 / 1.0000 | 21 / 12 | 0.0113 | 8.60 | 3.05 / 15.23 | 0.881 / 0.888 | 0.859 / 0.023 | 356 / 4012 | 0 |

| Reference | Method | Fixed | Newly failed | Loss gain [95%] | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| adaptive | short | 15 | 0 | 0.2208 [0.1036, 0.3525] | -0.2344 [-0.3750, -0.1094] |
| adaptive | bounded | 16 | 0 | 0.2156 [0.0985, 0.3458] | -0.2500 [-0.3906, -0.1250] |
| adaptive | three | 14 | 0 | 0.2034 [0.0885, 0.3306] | -0.2188 [-0.3594, -0.0938] |
| adaptive | five | 22 | 0 | 0.2566 [0.1348, 0.3935] | -0.3438 [-0.5000, -0.1875] |
| adaptive | mixed | 19 | 0 | 0.2419 [0.1244, 0.3704] | -0.2969 [-0.4531, -0.1562] |
| original | adaptive | 1 | 4 | -0.0489 [-0.1251, 0.0177] | 0.0469 [-0.0156, 0.1094] |
| original | short | 12 | 0 | 0.1718 [0.0617, 0.2951] | -0.1875 [-0.3125, -0.0781] |
| original | bounded | 13 | 0 | 0.1667 [0.0610, 0.2862] | -0.2031 [-0.3438, -0.0781] |
| original | three | 12 | 1 | 0.1545 [0.0510, 0.2727] | -0.1719 [-0.3125, -0.0469] |
| original | five | 19 | 0 | 0.2076 [0.0934, 0.3360] | -0.2969 [-0.4531, -0.1562] |
| original | mixed | 16 | 0 | 0.1929 [0.0885, 0.3099] | -0.2500 [-0.3906, -0.1250] |

Failures marked with an asterisk.

| Shape / draw | adaptive | short | bounded | three | five | mixed | original |
|---|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/ce618e949f24e47d/block.json) | 0.0149 | 0.0149 | 0.0147 | 0.0147 | 0.0125 | 0.0142 | 0.0150 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/ce618e949f24e47d/block.json) | 0.0220 | 0.0220 | 0.0203 | 0.0193 | 0.0252 | 0.0156 | 0.0220 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/309919798312512c/block.json) | 1.0000 ∗ | 0.2721 ∗ | 0.0295 | 0.0723 | 0.0201 | 0.0213 | 1.0000 ∗ |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/309919798312512c/block.json) | 1.0000 ∗ | 0.2434 | 0.0296 | 0.1311 | 0.0260 | 0.1477 | 1.0000 ∗ |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/a6c2de075fecae86/block.json) | 1.0000 ∗ | 0.0240 | 0.0107 | 0.0237 | 0.0133 | 0.0060 | 1.0000 ∗ |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/a6c2de075fecae86/block.json) | 0.0767 | 0.0161 | 0.0113 | 0.0141 | 0.0083 | 0.0120 | 1.0000 ∗ |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/1d086a5a259adfba/block.json) | 0.0986 | 0.0987 | 0.0565 | 0.1021 | 0.0421 | 0.0482 | 0.0987 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/1d086a5a259adfba/block.json) | 0.0837 | 0.0839 | 0.0718 | 0.0718 | 0.0445 | 0.0442 | 0.0837 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/156a53f00c8a4c6b/block.json) | 1.0000 ∗ | 0.0162 | 0.0164 | 0.0164 | 0.0209 | 0.0138 | 1.0000 ∗ |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/156a53f00c8a4c6b/block.json) | 1.0000 ∗ | 0.0150 | 0.0114 | 0.0150 | 0.0155 | 0.0179 | 0.0264 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/aae79ffd16448543/block.json) | 0.4199 ∗ | 0.4199 ∗ | 0.4397 ∗ | 0.4397 ∗ | 0.3037 ∗ | 0.2905 ∗ | 0.4455 ∗ |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/aae79ffd16448543/block.json) | 0.4198 ∗ | 0.4198 ∗ | 0.4268 ∗ | 0.4268 ∗ | 0.3264 ∗ | 0.4272 ∗ | 0.4198 ∗ |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/1f925e739b6ff795/block.json) | 0.0256 | 0.0275 | 0.0396 | 0.0396 | 0.0249 | 0.0180 | 0.0408 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/1f925e739b6ff795/block.json) | 0.0222 | 0.0225 | 0.0290 | 0.0327 | 0.0192 | 0.0145 | 0.0292 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/966dd57bb3152c47/block.json) | 0.0505 | 0.0561 | 0.0993 | 0.0993 | 0.0301 | 0.0328 | 0.0565 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/966dd57bb3152c47/block.json) | 1.0000 ∗ | 0.0764 | 0.0286 | 0.0777 | 0.0237 | 0.0267 | 0.0768 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/7386e73bf0d26639/block.json) | 0.0358 | 0.0358 | 0.0365 | 0.0365 | 0.0154 | 0.0213 | 0.0358 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/7386e73bf0d26639/block.json) | 0.0187 | 0.0304 | 0.0132 | 0.0288 | 0.0319 | 0.0122 | 0.0187 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/0cdf55c5dd6fd27b/block.json) | 0.3753 ∗ | 0.3753 ∗ | 0.3929 ∗ | 0.4293 ∗ | 0.2324 | 0.2580 ∗ | 0.3753 ∗ |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/0cdf55c5dd6fd27b/block.json) | 0.3668 ∗ | 0.3668 ∗ | 0.3884 ∗ | 0.3884 ∗ | 0.2059 | 0.2784 ∗ | 0.3668 ∗ |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/9a3f50952c19e892/block.json) | 0.0508 | 0.0517 | 0.0204 | 0.0523 | 0.0192 | 0.0242 | 0.0513 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/9a3f50952c19e892/block.json) | 0.0259 | 0.0269 | 0.0281 | 0.0237 | 0.0142 | 0.0164 | 0.0230 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/c33633e731af7875/block.json) | 0.1009 | 0.1037 | 0.0976 | 0.0976 | 0.0947 | 0.0860 | 0.1066 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/c33633e731af7875/block.json) | 0.0999 | 0.0999 | 0.0967 | 0.1003 | 0.0958 | 0.0919 | 0.0984 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/51b1127eddaae43f/block.json) | 0.0264 | 0.0275 | 0.0167 | 0.0261 | 0.0145 | 0.0178 | 0.0264 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/51b1127eddaae43f/block.json) | 0.0335 | 0.0365 | 0.0174 | 0.0233 | 0.0151 | 0.0184 | 0.0277 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/cf207047e575b673/block.json) | 0.1040 | 0.1039 | 0.1251 | 0.1113 | 0.0304 | 0.0266 | 0.1091 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/cf207047e575b673/block.json) | 0.0418 | 0.0418 | 0.1544 | 0.1302 | 0.0321 | 0.1305 | 0.0418 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/43d6a5df184bb195/block.json) | 0.0676 | 0.0165 | 0.0148 | 0.0176 | 0.0130 | 0.0148 | 0.0163 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/43d6a5df184bb195/block.json) | 0.0725 | 0.0174 | 0.0179 | 0.0179 | 0.0136 | 0.0178 | 0.0162 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/5a15edffc631f193/block.json) | 0.1093 | 0.1105 | 0.1018 | 0.1018 | 0.1000 | 0.1049 | 0.1105 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/5a15edffc631f193/block.json) | 0.0990 | 0.0996 | 0.0946 | 0.1024 | 0.1079 | 0.1049 | 0.0996 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/63b8e8847f72450b/block.json) | 0.0255 | 0.0255 | 0.0212 | 0.0258 | 0.0221 | 0.0180 | 0.0255 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/63b8e8847f72450b/block.json) | 0.0532 | 0.0542 | 0.0468 | 0.0468 | 0.0277 | 0.0121 | 0.0586 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/a48265a1076ed5be/block.json) | 0.1985 | 0.0679 | 0.0676 | 0.0676 | 0.1517 | 0.1249 | 0.0581 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/a48265a1076ed5be/block.json) | 0.0688 | 0.0687 | 0.0794 | 0.0794 | 0.1794 | 0.0789 | 0.0290 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/46f248ae41ee3f64/block.json) | 1.0000 ∗ | 0.1395 | 0.0774 | 0.1240 | 0.0129 | 0.0196 | 1.0000 ∗ |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/46f248ae41ee3f64/block.json) | 1.0000 ∗ | 0.0184 | 0.0145 | 0.0190 | 0.0151 | 0.0135 | 1.0000 ∗ |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/0be02748b0f17cc5/block.json) | 0.0650 | 0.0665 | 0.0650 | 0.0650 | 0.0625 | 0.0579 | 0.0677 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/0be02748b0f17cc5/block.json) | 0.0636 | 0.0643 | 0.0637 | 0.0637 | 0.0637 | 0.0627 | 0.0643 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/6861c5161e76faab/block.json) | 0.0446 | 0.0451 | 0.0338 | 0.0404 | 0.0120 | 0.0207 | 0.0450 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/6861c5161e76faab/block.json) | 0.0308 | 0.0308 | 0.0187 | 0.0355 | 0.0086 | 0.0122 | 0.0308 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/ea6481726fac9c6c/block.json) | 0.2674 ∗ | 0.3308 ∗ | 0.3643 ∗ | 0.3643 ∗ | 0.1677 | 0.1720 | 0.3319 ∗ |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/ea6481726fac9c6c/block.json) | 0.2793 ∗ | 0.2793 ∗ | 0.2010 | 0.2010 | 0.2069 | 0.1910 | 0.2793 ∗ |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/935b6ae172a43b9b/block.json) | 0.0274 | 0.0273 | 0.0129 | 0.0268 | 0.0175 | 0.0147 | 0.0278 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/935b6ae172a43b9b/block.json) | 0.0201 | 0.0185 | 0.0194 | 0.0211 | 0.0174 | 0.0249 | 0.0210 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/e271b667cac835a4/block.json) | 1.0000 ∗ | 0.0784 | 0.0670 | 0.0800 | 0.0732 | 0.0765 | 1.0000 ∗ |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/e271b667cac835a4/block.json) | 1.0000 ∗ | 0.0796 | 0.0638 | 0.0811 | 0.0759 | 0.0764 | 0.0775 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/fd949c640739fcc6/block.json) | 0.0251 | 0.0253 | 0.0246 | 0.0246 | 0.0134 | 0.0112 | 0.0253 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/fd949c640739fcc6/block.json) | 0.0539 | 0.0246 | 0.0259 | 0.0532 | 0.0312 | 0.0231 | 0.0539 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/548dbb56a5cc2192/block.json) | 0.4245 ∗ | 0.2420 | 0.2215 | 0.2215 | 0.2019 | 0.1384 | 0.3686 ∗ |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/548dbb56a5cc2192/block.json) | 0.4438 ∗ | 0.4438 ∗ | 0.2297 | 0.3269 ∗ | 0.2458 | 0.2320 | 0.4019 ∗ |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/3a0bd2107892b715/block.json) | 0.0185 | 0.0130 | 0.0094 | 0.0206 | 0.0149 | 0.0165 | 0.0185 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/3a0bd2107892b715/block.json) | 0.0261 | 0.0321 | 0.0081 | 0.0229 | 0.0158 | 0.0156 | 0.0290 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/d4cb9f3ebe66345b/block.json) | 0.0650 | 0.0653 | 0.0632 | 0.0632 | 0.0545 | 0.0292 | 0.0706 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/d4cb9f3ebe66345b/block.json) | 0.0655 | 0.0655 | 0.0686 | 0.0686 | 0.0713 | 0.0349 | 0.0655 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/f715f8f8b490240f/block.json) | 0.0419 | 0.0417 | 0.0136 | 0.0365 | 0.0185 | 0.0185 | 0.0416 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/f715f8f8b490240f/block.json) | 0.0235 | 0.0376 | 0.0142 | 0.0280 | 0.0111 | 0.0168 | 0.0280 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/70e199efecef5ca0/block.json) | 1.0000 ∗ | 0.1890 | 0.2492 | 0.2961 ∗ | 0.2345 | 0.2254 | 0.1812 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/70e199efecef5ca0/block.json) | 1.0000 ∗ | 0.4183 ∗ | 0.4833 ∗ | 0.5269 ∗ | 0.1072 | 0.1187 | 0.3778 ∗ |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/06f77cd97d83a678/block.json) | 1.0000 ∗ | 0.0322 | 0.6133 ∗ | 0.6133 ∗ | 0.0122 | 0.8405 ∗ | 1.0000 ∗ |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/06f77cd97d83a678/block.json) | 0.5550 ∗ | 0.0473 | 0.6092 ∗ | 0.6092 ∗ | 0.0133 | 0.0158 | 1.0000 ∗ |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_0/52f2e6dede71928c/block.json) | 1.0000 ∗ | 0.0899 | 0.0745 | 0.0983 | 0.0868 | 0.0922 | 1.0000 ∗ |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_repair_dev/draw_1/52f2e6dede71928c/block.json) | 1.0000 ∗ | 0.0851 | 0.0724 | 0.0946 | 0.0892 | 0.0884 | 1.0000 ∗ |
