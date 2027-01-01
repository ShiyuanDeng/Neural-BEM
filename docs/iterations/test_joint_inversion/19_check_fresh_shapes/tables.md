# Validation comparison

32 shapes, 2 draws each. Wall 46.94 s. Peak worker 912.4 MiB.
Simulation during acquisition 14.40 worker s, scoring 14.35 worker s. Forward preparation is separate.

Exceptions counted as failures {'warm-up timeout': 133, 'ValueError: Cannot continue from a state outside the ring limits.': 6} 

Mean loss is one minus IoU. Lower is better. Failure includes no answer, loss of at least 25% or material error over 20%. Missing or late returns score one. Other errors use valid returns. Times in seconds.

| Method | Mean loss | Median / p90 | Fail / invalid | Material | Boundary p95 mm | Area | Pairs / reads | Median / p90 s | Fit / choose s | Factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.57089 | 0.9713 / 1.0000 | 37 / 18 | 0.3191 | 62.267 | 0.4936 | 5.00 / 25.00 | 0.881 / 0.889 | 0.860 / 0.000 | 255.8 / 4643.6 | 57 |
| fixed_quarter | 0.56395 | 0.9635 / 1.0000 | 37 / 24 | 0.2404 | 42.663 | 0.3727 | 5.00 / 25.00 | 0.880 / 0.888 | 0.860 / 0.000 | 230.2 / 4048.4 | 55 |
| fixed_quarter_freq | 0.56563 | 0.9635 / 1.0000 | 39 / 24 | 0.1782 | 44.151 | 0.3820 | 5.00 / 15.62 | 0.880 / 0.888 | 0.860 / 0.005 | 233.3 / 4114.0 | 58 |
| 000 | 0.67268 | 1.0000 / 1.0000 | 45 / 32 | 0.3766 | 48.082 | 0.5407 | 3.08 / 15.39 | 0.881 / 0.889 | 0.875 / 0.000 | 220.9 / 2337.8 | 62 |
| adaptive | 0.26279 | 0.0894 / 1.0000 | 20 / 10 | 0.0741 | 9.616 | 0.1339 | 3.05 / 15.23 | 0.880 / 0.885 | 0.858 / 0.022 | 310.3 / 3427.4 | 63 |
| 111 | 0.67553 | 1.0000 / 1.0000 | 43 / 32 | 0.4015 | 49.301 | 0.5463 | 3.19 / 8.62 | 0.881 / 0.887 | 0.869 / 0.011 | 219.7 / 2378.2 | 63 |

Paired 95% intervals resample whole shapes after averaging draws. Positive gain favours the candidate. These intervals cannot rule out rare failures.

| Reference | Candidate | Gain [95%] | Relative | Extra failures [95%] | Time ratio |
|---|---|---:|---:|---:|---:|
| fixed_quarter | 111 | -0.11158 [-0.20943, -0.03342] | -19.8% | 0.09375 [0.01562, 0.18750] | 1.024 |
| fixed_quarter_freq | 111 | -0.10990 [-0.20753, -0.03239] | -19.4% | 0.06250 [-0.01562, 0.17188] | 1.017 |
| adaptive | 111 | -0.41274 [-0.55839, -0.25934] | -157.1% | 0.35938 [0.20312, 0.51562] | 1.000 |
| fixed | adaptive | 0.30810 [0.16303, 0.45564] | 54.0% | -0.26562 [-0.42188, -0.10938] | 1.024 |
| fixed_quarter | adaptive | 0.30116 [0.16084, 0.44752] | 53.4% | -0.26562 [-0.42188, -0.12500] | 1.024 |
| 000 | adaptive | 0.40989 [0.25690, 0.55826] | 60.9% | -0.39062 [-0.54688, -0.23438] | 1.007 |
| fixed | fixed_quarter | 0.00694 [-0.01513, 0.04138] | 1.2% | 0.00000 [-0.04688, 0.04688] | 1.000 |
| adaptive | fixed_quarter | -0.30116 [-0.44752, -0.16084] | -114.6% | 0.26562 [0.12500, 0.42188] | 0.977 |
| fixed | 000 | -0.10179 [-0.19763, -0.02225] | -17.8% | 0.12500 [0.03125, 0.23438] | 1.017 |

| Mean loss | fixed | fixed_quarter | fixed_quarter_freq | 000 | adaptive | 111 |
|---|---:|---:|---:|---:|---:|---:|
| concave_star | 0.3887 | 0.4204 | 0.4269 | 0.5489 | 0.1938 | 0.5560 |
| fine_lobes | 0.8774 | 0.8751 | 0.8762 | 0.8890 | 0.2606 | 0.8874 |
| narrow_notch | 0.6311 | 0.5786 | 0.5777 | 0.7368 | 0.3226 | 0.7490 |
| smooth | 0.3864 | 0.3816 | 0.3817 | 0.5161 | 0.2741 | 0.5097 |

| Case by draw | fixed | fixed_quarter | fixed_quarter_freq | 000 | adaptive | 111 |
|---|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/3ba603f89c91b566/block.json) | 0.0196 | 0.0195 | 0.0195 | 0.0259 | 0.0273 | 0.0185 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/3ba603f89c91b566/block.json) | 0.0147 | 0.0123 | 0.0123 | 0.0219 | 0.0245 | 0.0175 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/57f299f5fac8695f/block.json) | 0.1865 | 0.2780 | 0.2800 | 1.0000 | 0.5717 | 1.0000 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/57f299f5fac8695f/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.5831 | 1.0000 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/47d2ab5c25bc6e5b/block.json) | 0.0175 | 0.0313 | 0.0313 | 0.0269 | 0.0152 | 0.0801 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/47d2ab5c25bc6e5b/block.json) | 0.0171 | 0.0235 | 0.0235 | 0.0467 | 0.0410 | 0.0718 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/ac921fd15ec66920/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.5305 | 1.0000 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/ac921fd15ec66920/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.4658 | 1.0000 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/966b10cb24a6d7ea/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/966b10cb24a6d7ea/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0394 | 1.0000 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/646782d28cec505d/block.json) | 0.0281 | 0.1269 | 0.1269 | 0.0405 | 0.0402 | 0.1221 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/646782d28cec505d/block.json) | 0.0339 | 0.1271 | 0.1271 | 0.0415 | 0.0527 | 0.1289 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/9b1dc34acc6acc9b/block.json) | 0.0075 | 0.0148 | 0.0148 | 0.0187 | 0.0373 | 0.0146 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/9b1dc34acc6acc9b/block.json) | 0.0165 | 0.0252 | 0.0252 | 0.0254 | 0.0233 | 0.0125 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/b2be69b296ed9f8e/block.json) | 0.9786 | 1.0000 | 1.0000 | 1.0000 | 0.0967 | 1.0000 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/b2be69b296ed9f8e/block.json) | 0.9418 | 1.0000 | 1.0000 | 1.0000 | 0.0939 | 1.0000 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/61a90418551fe2ce/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0327 | 1.0000 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/61a90418551fe2ce/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0262 | 1.0000 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/ad64d7cba597a4df/block.json) | 0.0309 | 0.0238 | 0.0238 | 0.0309 | 0.0627 | 0.0196 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/ad64d7cba597a4df/block.json) | 0.0219 | 0.0221 | 0.0221 | 0.0219 | 0.0274 | 0.0148 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/bc7fae9957a67685/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/bc7fae9957a67685/block.json) | 1.0000 | 1.0000 | 1.0000 | 0.9982 | 1.0000 | 0.9984 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/e821dbaebd94d785/block.json) | 0.0998 | 0.0828 | 0.0855 | 0.1159 | 0.1130 | 0.1059 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/e821dbaebd94d785/block.json) | 0.0897 | 0.0973 | 0.0976 | 0.1127 | 0.1205 | 0.1077 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/51f22dde69b63605/block.json) | 1.0000 | 0.9730 | 0.9729 | 1.0000 | 1.0000 | 1.0000 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/51f22dde69b63605/block.json) | 1.0000 | 0.9723 | 0.9724 | 1.0000 | 1.0000 | 1.0000 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/22d7088016890fc0/block.json) | 0.2588 | 0.3723 | 0.3379 | 0.2942 | 0.3338 | 0.5966 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/22d7088016890fc0/block.json) | 0.2502 | 0.3161 | 0.3387 | 0.3158 | 0.4109 | 0.5153 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/f26c4a75d4c6e1fa/block.json) | 0.0120 | 0.0214 | 0.0281 | 1.0000 | 0.0399 | 1.0000 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/f26c4a75d4c6e1fa/block.json) | 0.0271 | 0.0762 | 0.0372 | 1.0000 | 0.0328 | 1.0000 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/6568ea12e580a41e/block.json) | 1.0000 | 1.0000 | 1.0000 | 0.9953 | 0.0921 | 0.9919 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/6568ea12e580a41e/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0822 | 1.0000 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/8733e52fd031ba3e/block.json) | 0.0282 | 0.0246 | 0.0249 | 0.0532 | 0.0266 | 0.0145 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/8733e52fd031ba3e/block.json) | 0.0139 | 0.0122 | 0.0122 | 0.0264 | 0.0514 | 0.0133 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/4a7714d36a85b522/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0339 | 1.0000 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/4a7714d36a85b522/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0348 | 1.0000 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/3d8e5c3b0bec0647/block.json) | 1.0000 | 1.0000 | 1.0000 | 0.8658 | 1.0000 | 1.0000 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/3d8e5c3b0bec0647/block.json) | 1.0000 | 1.0000 | 1.0000 | 0.8068 | 1.0000 | 0.8072 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/c29cc13c265955a4/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.1081 | 1.0000 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/c29cc13c265955a4/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.1062 | 1.0000 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/2eb225fdf1e0bebf/block.json) | 0.0107 | 0.0148 | 0.0148 | 0.0422 | 0.0370 | 0.0157 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/2eb225fdf1e0bebf/block.json) | 0.0202 | 0.0172 | 0.0168 | 0.0265 | 0.0332 | 0.0149 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/a46a4dd7805d5f47/block.json) | 0.1994 | 0.2120 | 0.2578 | 0.1809 | 0.1513 | 0.2196 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/a46a4dd7805d5f47/block.json) | 0.1730 | 0.1853 | 0.2580 | 1.0000 | 0.1246 | 1.0000 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/ddf06df79efd698d/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.4595 | 1.0000 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/ddf06df79efd698d/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.1326 | 1.0000 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/e5744964c9409f37/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0870 | 1.0000 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/e5744964c9409f37/block.json) | 1.0000 | 1.0000 | 1.0000 | 0.9996 | 0.0969 | 0.9927 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/3c6dccc6b6ef00cc/block.json) | 0.0181 | 0.0188 | 0.0221 | 1.0000 | 0.0280 | 1.0000 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/3c6dccc6b6ef00cc/block.json) | 0.0132 | 0.0139 | 0.0120 | 1.0000 | 0.0279 | 1.0000 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/4a3cf08a87c465f5/block.json) | 0.0216 | 0.0335 | 0.0291 | 0.3077 | 0.0289 | 0.1473 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/4a3cf08a87c465f5/block.json) | 0.0156 | 0.0296 | 0.0294 | 0.5491 | 0.0276 | 0.1310 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/57495b537ae12b66/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0298 | 1.0000 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/57495b537ae12b66/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0318 | 1.0000 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/7e81cd420136c96f/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/7e81cd420136c96f/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/fe321e0d17254fdd/block.json) | 0.0223 | 0.0138 | 0.0113 | 0.0451 | 0.0319 | 0.0450 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/fe321e0d17254fdd/block.json) | 0.0209 | 0.0137 | 0.0155 | 0.0161 | 1.0000 | 0.0163 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/80f14f551bac78c5/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.3387 | 1.0000 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/80f14f551bac78c5/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.2789 | 1.0000 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/860ead1c0215db53/block.json) | 1.0000 | 0.0654 | 0.0837 | 1.0000 | 0.3066 | 1.0000 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/860ead1c0215db53/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0116 | 1.0000 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_0/02cefd4d0adf9a7a/block.json) | 0.9640 | 0.9547 | 0.9547 | 1.0000 | 0.0918 | 1.0000 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_fresh_validation/draw_1/02cefd4d0adf9a7a/block.json) | 0.9637 | 0.8674 | 0.8811 | 1.0000 | 0.0852 | 1.0000 |
