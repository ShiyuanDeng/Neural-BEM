# Smoke comparison

8 shapes, 1 draws each. Wall 13.03 s. Peak worker 763.1 MiB.
Simulation during acquisition 1.04 worker s, scoring 2.05 worker s. Forward preparation is separate.

Exceptions counted as failures {'warm-up timeout': 6, 'ValueError: Cannot continue from a state outside the ring limits.': 2} 

Mean loss is one minus IoU. Lower is better. Failure includes no answer, loss of at least 25% or material error over 20%. Missing or late returns score one. Other errors use valid returns. Times in seconds.

| Method | Mean loss | Median / p90 | Fail / invalid | Material | Boundary p95 mm | Area | Pairs / reads | Median / p90 s | Fit / choose s | Factors / RHS | Stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fixed | 0.87501 | 1.0000 / 1.0000 | 7 / 1 | 0.5331 | 133.263 | 1.2547 | 5.00 / 25.00 | 0.878 / 0.879 | 0.832 / 0.000 | 247.5 / 4295.6 | 7 |
| fixed_quarter | 0.87894 | 1.0000 / 1.0000 | 7 / 2 | 1.4491 | 148.972 | 0.9175 | 5.00 / 25.00 | 0.878 / 0.881 | 0.780 / 0.000 | 219.5 / 3731.2 | 6 |
| fixed_quarter_freq | 0.87894 | 1.0000 / 1.0000 | 7 / 2 | 1.2963 | 151.700 | 0.9505 | 5.00 / 20.00 | 0.878 / 0.881 | 0.778 / 0.005 | 224.4 / 3838.8 | 6 |
| 000 | 0.75324 | 1.0000 / 1.0000 | 6 / 2 | 0.8712 | 106.711 | 0.9230 | 3.38 / 16.88 | 0.879 / 0.886 | 0.881 / 0.000 | 317.8 / 3715.5 | 8 |
| adaptive | 0.03420 | 0.0254 / 0.0640 | 0 / 0 | 0.0060 | 2.500 | 0.0350 | 3.12 / 15.62 | 0.878 / 0.880 | 0.861 / 0.018 | 506.2 / 5847.4 | 8 |
| 111 | 0.79162 | 0.9978 / 1.0000 | 7 / 2 | 0.8907 | 103.415 | 0.9763 | 3.12 / 11.12 | 0.880 / 0.885 | 0.872 / 0.008 | 310.9 / 3466.1 | 8 |

Paired 95% intervals resample whole shapes after averaging draws. Positive gain favours the candidate. These intervals cannot rule out rare failures.

| Reference | Candidate | Gain [95%] | Relative | Extra failures [95%] | Time ratio |
|---|---|---:|---:|---:|---:|
| fixed_quarter | 111 | 0.08732 [-0.00508, 0.26206] | 9.9% | 0.00000 [0.00000, 0.00000] | 1.129 |
| fixed_quarter_freq | 111 | 0.08732 [-0.00508, 0.26206] | 9.9% | 0.00000 [0.00000, 0.00000] | 1.125 |
| adaptive | 111 | -0.75742 [-0.97571, -0.45933] | -2214.4% | 0.87500 [0.62500, 1.00000] | 1.002 |
| fixed | adaptive | 0.84081 [0.58387, 0.97500] | 96.1% | -0.87500 [-1.00000, -0.62500] | 1.056 |
| fixed_quarter | adaptive | 0.84474 [0.58835, 0.97846] | 96.1% | -0.87500 [-1.00000, -0.62500] | 1.126 |
| 000 | adaptive | 0.71904 [0.34634, 0.97575] | 95.5% | -0.75000 [-1.00000, -0.37500] | 0.998 |
| fixed | fixed_quarter | -0.00393 [-0.00842, -0.00071] | -0.4% | 0.00000 [0.00000, 0.00000] | 0.938 |
| adaptive | fixed_quarter | -0.84474 [-0.97846, -0.58835] | -2469.7% | 0.87500 [0.62500, 1.00000] | 0.888 |
| fixed | 000 | 0.12177 [-0.00686, 0.36729] | 13.9% | -0.12500 [-0.37500, 0.00000] | 1.058 |

| Mean loss | fixed | fixed_quarter | fixed_quarter_freq | 000 | adaptive | 111 |
|---|---:|---:|---:|---:|---:|---:|
| concave_star | 1.0000 | 1.0000 | 1.0000 | 0.4982 | 0.0478 | 0.6416 |
| fine_lobes | 0.5069 | 0.5176 | 0.5176 | 0.5148 | 0.0537 | 0.5270 |
| narrow_notch | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0169 | 0.9978 |
| smooth | 0.9931 | 0.9982 | 0.9982 | 1.0000 | 0.0184 | 1.0000 |

| Case by draw | fixed | fixed_quarter | fixed_quarter_freq | 000 | adaptive | 111 |
|---|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/5fb90cd609908f9c/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0226 | 1.0000 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/c5d9dbbe5abdb4c1/block.json) | 1.0000 | 1.0000 | 1.0000 | 0.0326 | 0.0575 | 0.3105 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/4b6d32e48a743af7/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0154 | 0.9956 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/716d0b109a8058cb/block.json) | 0.0295 | 0.0352 | 0.0352 | 0.0295 | 0.0793 | 0.0541 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/6f907f11328f383f/block.json) | 0.9863 | 0.9964 | 0.9964 | 1.0000 | 0.0141 | 1.0000 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/5a5d9749f5bd0763/block.json) | 1.0000 | 1.0000 | 1.0000 | 0.9638 | 0.0381 | 0.9728 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/2b1c71f00af9c05c/block.json) | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.0185 | 1.0000 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_fresh_smoke_checked/draw_0/ec888ec12a45ca49/block.json) | 0.9843 | 1.0000 | 1.0000 | 1.0000 | 0.0281 | 1.0000 |
