# New · 32 shapes, two draws each

Wall 29.26 s. Peak worker 915 MiB. Mean loss is one minus IoU. Lower is better. Invalid or late answers score one. Material and boundary errors use valid returns. Paired 95% intervals resample shapes 5,000 times.

| Method | Mean | Median / p90 | Fail / missing | Material | Boundary p95 mm | Pairs / reads | Seconds p50 / p90 | Fit / choose | Factors / RHS | Overruns |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adaptive | 0.25048 | 0.0659 / 1.0000 | 18 / 11 | 0.0268 | 7.09 | 3.00 / 15.00 | 0.880 / 0.890 | 0.873 / 0.010 | 283 / 3101 | 0 |
| five | 0.04960 | 0.0251 / 0.1441 | 0 / 0 | 0.0092 | 4.04 | 5.00 / 25.00 | 0.435 / 0.875 | 0.522 / 0.000 | 141 / 2591 | 0 |

| Reference | Method | Fixed | Newly failed | Loss gain [95%] | Added failure rate [95%] |
|---|---|---:|---:|---:|---:|
| adaptive | five | 18 | 0 | 0.2009 [0.0951, 0.3240] | -0.2812 [-0.4375, -0.1562] |

Failures marked with an asterisk.

| Shape / draw | adaptive | five |
|---|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/49108072b24ac157/block.json) | 0.0228 | 0.0172 |
| [smooth 0/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/49108072b24ac157/block.json) | 0.0360 | 0.0144 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/27cb4cffab18122d/block.json) | 0.2726 ∗ | 0.1525 |
| [concave_star 1/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/27cb4cffab18122d/block.json) | 0.3041 ∗ | 0.1524 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/53e921fd95004bc2/block.json) | 0.0227 | 0.0254 |
| [narrow_notch 2/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/53e921fd95004bc2/block.json) | 0.0361 | 0.0160 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/b1cec07ca9304e4c/block.json) | 0.0916 | 0.0919 |
| [fine_lobes 3/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/b1cec07ca9304e4c/block.json) | 0.0908 | 0.0916 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/8eb52c262820bb86/block.json) | 0.0129 | 0.0160 |
| [smooth 4/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/8eb52c262820bb86/block.json) | 0.0201 | 0.0134 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/832d84c9ad7fcd54/block.json) | 0.2615 ∗ | 0.1478 |
| [concave_star 5/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/832d84c9ad7fcd54/block.json) | 1.0000 ∗ | 0.1355 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/4269ed295f0fd10a/block.json) | 0.0245 | 0.0269 |
| [narrow_notch 6/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/4269ed295f0fd10a/block.json) | 0.0310 | 0.0275 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/e360301c72cc75fc/block.json) | 1.0000 ∗ | 0.1208 |
| [fine_lobes 7/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/e360301c72cc75fc/block.json) | 0.5081 ∗ | 0.0540 |
| [smooth 8/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/40687df341d01bca/block.json) | 0.0273 | 0.0053 |
| [smooth 8/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/40687df341d01bca/block.json) | 0.0148 | 0.0074 |
| [concave_star 9/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/2f61006afc4ff028/block.json) | 0.3522 ∗ | 0.0451 |
| [concave_star 9/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/2f61006afc4ff028/block.json) | 0.1344 | 0.0195 |
| [narrow_notch 10/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/30e2e3b6bca2ecd1/block.json) | 0.0656 | 0.0173 |
| [narrow_notch 10/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/30e2e3b6bca2ecd1/block.json) | 0.0284 | 0.0123 |
| [fine_lobes 11/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/84d886708b58faef/block.json) | 0.0601 | 0.0595 |
| [fine_lobes 11/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/84d886708b58faef/block.json) | 0.0532 | 0.0632 |
| [smooth 12/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/4bb230453c662433/block.json) | 0.0291 | 0.0137 |
| [smooth 12/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/4bb230453c662433/block.json) | 0.0255 | 0.0162 |
| [concave_star 13/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/0f6b9608f3d08a7f/block.json) | 1.0000 ∗ | 0.0217 |
| [concave_star 13/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/0f6b9608f3d08a7f/block.json) | 0.1587 | 0.0398 |
| [narrow_notch 14/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/90ddb6d241a34b65/block.json) | 1.0000 ∗ | 0.0110 |
| [narrow_notch 14/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/90ddb6d241a34b65/block.json) | 1.0000 ∗ | 0.0114 |
| [fine_lobes 15/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/81022e50f29bf5f2/block.json) | 0.0560 | 0.0587 |
| [fine_lobes 15/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/81022e50f29bf5f2/block.json) | 0.0528 | 0.0649 |
| [smooth 16/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/e1d0ded7692840ce/block.json) | 1.0000 ∗ | 0.0213 |
| [smooth 16/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/e1d0ded7692840ce/block.json) | 1.0000 ∗ | 0.0099 |
| [concave_star 17/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/ad449198c12127ba/block.json) | 0.2538 ∗ | 0.1974 |
| [concave_star 17/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/ad449198c12127ba/block.json) | 0.2393 | 0.1524 |
| [narrow_notch 18/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/271a2a206bb48a8f/block.json) | 0.1471 | 0.0173 |
| [narrow_notch 18/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/271a2a206bb48a8f/block.json) | 0.0337 | 0.0108 |
| [fine_lobes 19/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/6da74d4fd2ee50ef/block.json) | 0.0962 | 0.0707 |
| [fine_lobes 19/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/6da74d4fd2ee50ef/block.json) | 0.0737 | 0.0735 |
| [smooth 20/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/f64ea8ffcdc325f7/block.json) | 0.0151 | 0.0046 |
| [smooth 20/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/f64ea8ffcdc325f7/block.json) | 0.0154 | 0.0097 |
| [concave_star 21/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/e2459454308e06cd/block.json) | 0.1291 | 0.0247 |
| [concave_star 21/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/e2459454308e06cd/block.json) | 0.1265 | 0.0401 |
| [narrow_notch 22/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/f1c920f52cd57399/block.json) | 0.0206 | 0.0229 |
| [narrow_notch 22/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/f1c920f52cd57399/block.json) | 0.0651 | 0.0165 |
| [fine_lobes 23/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/166ca9b77ad4f11a/block.json) | 0.0651 | 0.0297 |
| [fine_lobes 23/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/166ca9b77ad4f11a/block.json) | 0.0662 | 0.0364 |
| [smooth 24/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/827f1b405aa76872/block.json) | 0.0190 | 0.0105 |
| [smooth 24/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/827f1b405aa76872/block.json) | 0.0200 | 0.0070 |
| [concave_star 25/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/26ea61fb01b34e4c/block.json) | 1.0000 ∗ | 0.0350 |
| [concave_star 25/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/26ea61fb01b34e4c/block.json) | 1.0000 ∗ | 0.0208 |
| [narrow_notch 26/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/9235d079dfc3f1aa/block.json) | 0.0609 | 0.0478 |
| [narrow_notch 26/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/9235d079dfc3f1aa/block.json) | 0.0333 | 0.0177 |
| [fine_lobes 27/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/df99b5d9cfbc8662/block.json) | 1.0000 ∗ | 0.0562 |
| [fine_lobes 27/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/df99b5d9cfbc8662/block.json) | 1.0000 ∗ | 0.0613 |
| [smooth 28/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/de863087074c31b0/block.json) | 0.0569 | 0.0212 |
| [smooth 28/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/de863087074c31b0/block.json) | 0.0318 | 0.0169 |
| [concave_star 29/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/d58a3e4a100e9f74/block.json) | 0.2571 ∗ | 0.1641 |
| [concave_star 29/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/d58a3e4a100e9f74/block.json) | 0.1354 | 0.1963 |
| [narrow_notch 30/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/2756d04e8f108d32/block.json) | 0.0314 | 0.0061 |
| [narrow_notch 30/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/2756d04e8f108d32/block.json) | 0.0260 | 0.0147 |
| [fine_lobes 31/0](../../../../results/joint_inversion/2027-01-01_repair_new/draw_0/187b92a4f9107f88/block.json) | 0.1054 | 0.0950 |
| [fine_lobes 31/1](../../../../results/joint_inversion/2027-01-01_repair_new/draw_1/187b92a4f9107f88/block.json) | 0.1141 | 0.0955 |
