# Validation · 32 shapes, two draws each

Wall 29.64 s. Peak worker 916 MiB. Mean loss is one minus IoU. Lower is better. Invalid or late answers score one. Material and boundary errors use valid returns. Paired 95% intervals resample shapes 5,000 times.

| Method | Mean | Median / p90 | Fail / missing | Material | Boundary p95 mm | Pairs / reads | Seconds p50 / p90 | Fit / choose | Factors / RHS | Overruns |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 0.26689 | 0.0883 / 1.0000 | 21 / 10 | 0.0843 | 9.90 | 3.03 / 15.16 | 0.881 / 0.889 | 0.861 / 0.021 | 268 / 2911 | 0 |
| five | 0.05595 | 0.0295 / 0.1102 | 2 / 0 | 0.0073 | 4.18 | 5.00 / 25.00 | 0.429 / 0.760 | 0.505 / 0.000 | 136 / 2486 | 0 |
| original | 0.26279 | 0.0894 / 1.0000 | 20 / 10 | 0.0741 | 9.62 | 3.05 / 15.23 | 0.880 / 0.885 | 0.858 / 0.022 | 310 / 3427 | 0 |

| Reference | Method | Fixed | Newly failed | Loss gain [95%] | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| adaptive | five | 19 | 0 | 0.2109 [0.1042, 0.3316] | -0.2969 [-0.4375, -0.1562] |
| original | adaptive | 1 | 2 | -0.0041 [-0.0298, 0.0161] | 0.0156 [-0.0469, 0.0938] |
| original | five | 18 | 0 | 0.2068 [0.0995, 0.3273] | -0.2812 [-0.4375, -0.1406] |

Failures marked with an asterisk.

| Shape / draw | adaptive | five | original |
|---|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/3ba603f89c91b566/block.json) | 0.0273 | 0.0153 | 0.0273 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/3ba603f89c91b566/block.json) | 0.0271 | 0.0127 | 0.0245 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/57f299f5fac8695f/block.json) | 0.5938 ∗ | 0.0142 | 0.5717 ∗ |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/57f299f5fac8695f/block.json) | 0.6197 ∗ | 0.0216 | 0.5831 ∗ |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/47d2ab5c25bc6e5b/block.json) | 0.0159 | 0.0296 | 0.0152 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/47d2ab5c25bc6e5b/block.json) | 0.0392 | 0.0329 | 0.0410 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/ac921fd15ec66920/block.json) | 0.5284 ∗ | 0.0886 | 0.5305 ∗ |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/ac921fd15ec66920/block.json) | 0.0912 | 0.0756 | 0.4658 ∗ |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/966b10cb24a6d7ea/block.json) | 1.0000 ∗ | 0.0101 | 1.0000 ∗ |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/966b10cb24a6d7ea/block.json) | 0.0387 | 0.0180 | 0.0394 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/646782d28cec505d/block.json) | 0.0402 | 0.0367 | 0.0402 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/646782d28cec505d/block.json) | 0.0527 | 0.0315 | 0.0527 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/9b1dc34acc6acc9b/block.json) | 0.0377 | 0.0409 | 0.0373 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/9b1dc34acc6acc9b/block.json) | 0.0233 | 0.0259 | 0.0233 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/b2be69b296ed9f8e/block.json) | 0.0948 | 0.0895 | 0.0967 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/b2be69b296ed9f8e/block.json) | 0.0963 | 0.0781 | 0.0939 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/61a90418551fe2ce/block.json) | 0.0317 | 0.0162 | 0.0327 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/61a90418551fe2ce/block.json) | 0.0261 | 0.0155 | 0.0262 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/ad64d7cba597a4df/block.json) | 0.0627 | 0.0323 | 0.0627 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/ad64d7cba597a4df/block.json) | 0.0271 | 0.0409 | 0.0274 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/bc7fae9957a67685/block.json) | 1.0000 ∗ | 0.0158 | 1.0000 ∗ |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/bc7fae9957a67685/block.json) | 1.0000 ∗ | 0.0294 | 1.0000 ∗ |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/e821dbaebd94d785/block.json) | 0.1130 | 0.0961 | 0.1130 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/e821dbaebd94d785/block.json) | 0.1200 | 0.0947 | 0.1205 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/51f22dde69b63605/block.json) | 1.0000 ∗ | 0.0115 | 1.0000 ∗ |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/51f22dde69b63605/block.json) | 1.0000 ∗ | 0.0109 | 1.0000 ∗ |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/22d7088016890fc0/block.json) | 0.3338 ∗ | 0.2315 | 0.3338 ∗ |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/22d7088016890fc0/block.json) | 0.4109 ∗ | 0.1658 | 0.4109 ∗ |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/f26c4a75d4c6e1fa/block.json) | 0.0419 | 0.0142 | 0.0399 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/f26c4a75d4c6e1fa/block.json) | 0.0328 | 0.0300 | 0.0328 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/6568ea12e580a41e/block.json) | 0.0921 | 0.0893 | 0.0921 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/6568ea12e580a41e/block.json) | 0.0817 | 0.0877 | 0.0822 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/8733e52fd031ba3e/block.json) | 0.0261 | 0.0253 | 0.0266 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/8733e52fd031ba3e/block.json) | 0.0514 | 0.0235 | 0.0514 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/4a7714d36a85b522/block.json) | 0.0645 | 0.0247 | 0.0339 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/4a7714d36a85b522/block.json) | 0.0351 | 0.0196 | 0.0348 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/3d8e5c3b0bec0647/block.json) | 1.0000 ∗ | 0.0129 | 1.0000 ∗ |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/3d8e5c3b0bec0647/block.json) | 1.0000 ∗ | 0.0181 | 1.0000 ∗ |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/c29cc13c265955a4/block.json) | 0.4071 ∗ | 0.1054 | 0.1081 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/c29cc13c265955a4/block.json) | 0.4383 ∗ | 0.1049 | 0.1062 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/2eb225fdf1e0bebf/block.json) | 0.0368 | 0.0109 | 0.0370 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/2eb225fdf1e0bebf/block.json) | 0.0332 | 0.0227 | 0.0332 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/a46a4dd7805d5f47/block.json) | 0.1435 | 0.1455 | 0.1513 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/a46a4dd7805d5f47/block.json) | 0.1382 | 0.1148 | 0.1246 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/ddf06df79efd698d/block.json) | 0.4736 ∗ | 0.0093 | 0.4595 ∗ |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/ddf06df79efd698d/block.json) | 0.1421 | 0.0119 | 0.1326 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/e5744964c9409f37/block.json) | 0.0854 | 0.0869 | 0.0870 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/e5744964c9409f37/block.json) | 0.0975 | 0.0906 | 0.0969 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/3c6dccc6b6ef00cc/block.json) | 0.0280 | 0.0156 | 0.0280 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/3c6dccc6b6ef00cc/block.json) | 0.0279 | 0.0204 | 0.0279 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/4a3cf08a87c465f5/block.json) | 0.0289 | 0.0703 | 0.0289 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/4a3cf08a87c465f5/block.json) | 0.0276 | 0.0325 | 0.0276 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/57495b537ae12b66/block.json) | 0.0349 | 0.0155 | 0.0298 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/57495b537ae12b66/block.json) | 0.0353 | 0.0123 | 0.0318 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/7e81cd420136c96f/block.json) | 1.0000 ∗ | 0.1116 | 1.0000 ∗ |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/7e81cd420136c96f/block.json) | 1.0000 ∗ | 0.1069 | 1.0000 ∗ |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/fe321e0d17254fdd/block.json) | 0.0319 | 0.0164 | 0.0319 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/fe321e0d17254fdd/block.json) | 1.0000 ∗ | 0.0215 | 1.0000 ∗ |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/80f14f551bac78c5/block.json) | 0.2802 ∗ | 0.2593 ∗ | 0.3387 ∗ |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/80f14f551bac78c5/block.json) | 0.2777 ∗ | 0.2677 ∗ | 0.2789 ∗ |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/860ead1c0215db53/block.json) | 0.2460 ∗ | 0.0133 | 0.3066 ∗ |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/860ead1c0215db53/block.json) | 0.0109 | 0.0117 | 0.0116 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_0/02cefd4d0adf9a7a/block.json) | 0.0936 | 0.0885 | 0.0918 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_repair_validation/draw_1/02cefd4d0adf9a7a/block.json) | 0.0852 | 0.0874 | 0.0852 |
