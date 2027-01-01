# 8 shapes × 1 draws · [State](../../../../results/joint_inversion/2027-01-01_choices2_smoke/state.json)

Wall 14.36 s including setup 1.11 s. Peak worker 774 MiB. Means unless marked. Loss is one minus IoU, lower is better. Invalid or late returns get one. Intervals resample paired shapes 5,000 times after averaging draws. Exploratory, no multiplicity correction. A zero observed difference in failures cannot establish a rare event bound.

| Method | Loss | Median / p90 | Failed / invalid | Material | Boundary p95 mm | Pairs / reads / calls | Mean s | Median / p90 s | Fit / choose s | Nodal factors only / all RHS | Deadline stops / late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 0.03212 | 0.0212 / 0.0644 | 0 / 0 | 0.0054 | 2.66 | 5.00 / 25.00 / 5.00 | 0.2974 | 0.2879 / 0.3410 | 0.2974 / 0.0000 | 123.2 / 2575.6 | 0 / 0 |
| 000 | 0.02190 | 0.0212 / 0.0359 | 0 / 0 | 0.0037 | 1.64 | 5.00 / 25.00 / 9.00 | 0.3136 | 0.3030 / 0.3631 | 0.3136 / 0.0000 | 124.0 / 2482.0 | 0 / 0 |
| 001 | 0.03311 | 0.0212 / 0.0699 | 0 / 0 | 0.0034 | 2.67 | 5.00 / 25.00 / 9.00 | 0.3107 | 0.3195 / 0.3455 | 0.3047 / 0.0061 | 135.9 / 2683.5 | 0 / 0 |
| 010 | 0.02508 | 0.0223 / 0.0433 | 0 / 0 | 0.0037 | 1.85 | 5.00 / 25.00 / 9.00 | 0.3030 | 0.2994 / 0.3305 | 0.2947 / 0.0084 | 124.9 / 2490.5 | 0 / 0 |
| 011 | 0.02514 | 0.0212 / 0.0425 | 0 / 0 | 0.0039 | 1.84 | 5.00 / 25.00 / 9.00 | 0.3125 | 0.3031 / 0.3610 | 0.2977 / 0.0149 | 134.0 / 2637.0 | 0 / 0 |
| 100 | 0.02733 | 0.0244 / 0.0464 | 0 / 0 | 0.0036 | 2.03 | 5.00 / 25.00 / 9.00 | 0.3218 | 0.3190 / 0.3722 | 0.3107 / 0.0111 | 138.1 / 2644.5 | 0 / 0 |
| 101 | 0.03587 | 0.0276 / 0.0766 | 0 / 0 | 0.0037 | 2.86 | 5.00 / 25.00 / 9.00 | 0.3255 | 0.3232 / 0.3861 | 0.3086 / 0.0169 | 152.2 / 2891.0 | 0 / 0 |
| 110 | 0.02285 | 0.0199 / 0.0382 | 0 / 0 | 0.0036 | 1.63 | 5.00 / 25.00 / 9.00 | 0.3203 | 0.3098 / 0.3671 | 0.3003 / 0.0201 | 139.0 / 2653.0 | 0 / 0 |
| 111 | 0.02142 | 0.0185 / 0.0350 | 0 / 0 | 0.0043 | 1.46 | 5.00 / 25.00 / 9.00 | 0.3315 | 0.3116 / 0.3895 | 0.3050 / 0.0265 | 153.6 / 2909.5 | 0 / 0 |
| frozen | 0.02179 | 0.0199 / 0.0342 | 0 / 0 | 0.0039 | 1.59 | 5.00 / 25.00 / 9.00 | 0.3263 | 0.3132 / 0.3766 | 0.3002 / 0.0261 | 148.4 / 2804.5 | 0 / 0 |

Calls count separately requested sweeps. Simulation time is excluded. Gain and seconds saved are reference minus method. Failure change is method minus reference.

| Reference | Method | Loss gain [95%] | Relative | Added failures [95%] | Saved s [95%] | Relative time saved |
|---|---:|---:|---:|---:|---:|---:|
| five | 000 | 0.01022 [-0.00051, 0.02489] | 31.8% | 0.00000 [0.00000, 0.00000] | -0.01612 [-0.04628, 0.01029] | -5.4% |
| five | 001 | -0.00099 [-0.01273, 0.00948] | -3.1% | 0.00000 [0.00000, 0.00000] | -0.01329 [-0.04240, 0.01611] | -4.5% |
| five | 010 | 0.00705 [-0.00136, 0.01725] | 21.9% | 0.00000 [0.00000, 0.00000] | -0.00557 [-0.03266, 0.02173] | -1.9% |
| five | 011 | 0.00699 [-0.00179, 0.01788] | 21.7% | 0.00000 [0.00000, 0.00000] | -0.01509 [-0.04620, 0.01437] | -5.1% |
| five | 100 | 0.00479 [-0.00209, 0.01518] | 14.9% | 0.00000 [0.00000, 0.00000] | -0.02431 [-0.06411, 0.01283] | -8.2% |
| five | 101 | -0.00374 [-0.01938, 0.00772] | -11.7% | 0.00000 [0.00000, 0.00000] | -0.02804 [-0.06234, 0.00591] | -9.4% |
| five | 110 | 0.00928 [-0.00248, 0.02439] | 28.9% | 0.00000 [0.00000, 0.00000] | -0.02290 [-0.05435, 0.00562] | -7.7% |
| five | 111 | 0.01070 [-0.00227, 0.02792] | 33.3% | 0.00000 [0.00000, 0.00000] | -0.03407 [-0.07431, -0.00034] | -11.5% |
| five | frozen | 0.01033 [-0.00244, 0.02714] | 32.2% | 0.00000 [0.00000, 0.00000] | -0.02889 [-0.06199, 0.00024] | -9.7% |
| 000 | 111 | 0.00048 [-0.00260, 0.00334] | 2.2% | 0.00000 [0.00000, 0.00000] | -0.01795 [-0.03547, -0.00139] | -5.7% |
| 001 | 111 | 0.01169 [0.00095, 0.02621] | 35.3% | 0.00000 [0.00000, 0.00000] | -0.02078 [-0.04222, 0.00287] | -6.7% |
| 010 | 111 | 0.00366 [-0.00231, 0.01168] | 14.6% | 0.00000 [0.00000, 0.00000] | -0.02850 [-0.04662, -0.01082] | -9.4% |
| 011 | 111 | 0.00372 [-0.00123, 0.01069] | 14.8% | 0.00000 [0.00000, 0.00000] | -0.01898 [-0.03921, -0.00083] | -6.1% |
| 100 | 111 | 0.00591 [-0.00093, 0.01376] | 21.6% | 0.00000 [0.00000, 0.00000] | -0.00976 [-0.02917, 0.01337] | -3.0% |
| 101 | 111 | 0.01445 [0.00310, 0.02772] | 40.3% | 0.00000 [0.00000, 0.00000] | -0.00603 [-0.03200, 0.02774] | -1.9% |
| 110 | 111 | 0.00143 [-0.00078, 0.00426] | 6.2% | 0.00000 [0.00000, 0.00000] | -0.01118 [-0.02726, 0.00379] | -3.5% |
| frozen | 111 | 0.00037 [-0.00136, 0.00222] | 1.7% | 0.00000 [0.00000, 0.00000] | -0.00518 [-0.01698, 0.00663] | -1.6% |

Position × order gain at frequency switch 0 is 0.00766 [-0.00035, 0.01788].

Position × order gain at frequency switch 1 is 0.00647 [0.00216, 0.01164].

## Work within stages

Counts are totals across paths. Small accepts reduce penalised cost by less than 0.1%. Rejected proposals include infeasible moves. Duplicate entry time is per case. Last gain compares the penultimate accepted shape to the return for final stages with at least two accepts. This is a retrospective comparison only. Decisions are timed separately from the fit.

| Method | Warm ms | Accepted / tried | Small | Duplicate / reused | Duplicate ms | Fine check ms | Last gain / n | First choice ms | Median final residual per real value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| five | 135.1 | 139 / 193 | 8 | 40 / 0 | 12.07 | 36.34 | +0.00014 / 8 | — | 0.662 |
| 000 | 141.4 | 143 / 192 | 5 | 40 / 0 | 12.83 | 38.94 | +0.00374 / 8 | — | 0.653 |
| 001 | 137.9 | 143 / 196 | 6 | 40 / 0 | 12.32 | 36.62 | +0.00142 / 8 | 186.5 | 0.706 |
| 010 | 138.2 | 132 / 171 | 9 | 40 / 0 | 12.61 | 37.92 | -0.00038 / 8 | 158.5 | 0.608 |
| 011 | 137.9 | 131 / 171 | 9 | 40 / 0 | 12.62 | 38.65 | -0.00048 / 8 | 159.0 | 0.608 |
| 100 | 141.1 | 142 / 189 | 9 | 40 / 0 | 12.73 | 39.05 | +0.00128 / 8 | 197.1 | 0.621 |
| 101 | 137.6 | 146 / 205 | 8 | 40 / 0 | 12.35 | 37.61 | +0.00143 / 8 | 186.7 | 0.813 |
| 110 | 139.3 | 136 / 171 | 14 | 40 / 0 | 12.76 | 39.64 | -0.00013 / 8 | 160.2 | 0.554 |
| 111 | 141.6 | 137 / 182 | 12 | 40 / 0 | 12.59 | 39.39 | +0.00011 / 8 | 162.6 | 0.581 |
| frozen | 140.9 | 133 / 170 | 11 | 40 / 0 | 12.7 | 38.11 | -0.00049 / 8 | 162.4 | 0.622 |

| Method | Stage | Accept / tried | Small | No accept with trials | Mean ms | Last accept tiny | Rejected tail trials |
|---|---:|---:|---:|---:|---:|---:|---:|
| five | 1 | 26 / 28 | 3 | 0 | 16.05 | 1 | 0 |
| five | 2 | 24 / 36 | 0 | 0 | 23.8 | 0 | 0 |
| five | 3 | 19 / 27 | 0 | 0 | 25.19 | 0 | 0 |
| five | 4 | 22 / 32 | 0 | 0 | 33.12 | 0 | 0 |
| five | 5 | 48 / 70 | 5 | 0 | 58.17 | 2 | 0 |
| 111 | 1 | 28 / 30 | 4 | 0 | 17.08 | 2 | 0 |
| 111 | 2 | 26 / 37 | 0 | 0 | 24.43 | 0 | 0 |
| 111 | 3 | 19 / 27 | 0 | 0 | 26.92 | 0 | 0 |
| 111 | 4 | 16 / 20 | 0 | 0 | 27.6 | 0 | 0 |
| 111 | 5 | 48 / 68 | 8 | 0 | 60.9 | 3 | 0 |

## Actual choices

Counts include only executed stages. Changes are relative to the five-pair nominal schedule. First choice above means elapsed time through the first adaptive decision, excluding acquisition.

| Method | Changed fifth pair | Changed frequencies | Earlier release | Full stage five | SNR dB | Min gap ° |
|---|---:|---:|---:|---:|---:|---:|
| five | 0 | 0 | 0 | 8 | 34.37 | 120.0 |
| 000 | 0 | 0 | 0 | 8 | 34.37 | 120.0 |
| 001 | 0 | 4 | 0 | 8 | 34.22 | 120.0 |
| 010 | 0 | 0 | 8 | 8 | 34.37 | 120.0 |
| 011 | 0 | 4 | 8 | 8 | 34.23 | 120.0 |
| 100 | 8 | 0 | 0 | 8 | 34.44 | 112.68 |
| 101 | 8 | 4 | 0 | 8 | 34.18 | 112.68 |
| 110 | 8 | 0 | 8 | 8 | 34.4 | 109.09 |
| 111 | 7 | 4 | 8 | 8 | 34.46 | 109.09 |
| frozen | 7 | 3 | 8 | 8 | 34.52 | 114.4 |

## Failures and paired examples

Each row shows the available stage losses, final residual per real value and relative material error. High residual with all stages complete suggests that the fit stalled or the model missed detail. It cannot identify a unique cause.

| Case | Method | Reason to inspect | Stage losses | Residual | Material | Steps / trials | Online s | Interrupted |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/c5d9dbbe5abdb4c1/block.json) | five | win | 0.217 → 0.219 → 0.097 → 0.105 → 0.098 | 2.94 | 0.014 | 25 / 41 | 0.3567 | — |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/c5d9dbbe5abdb4c1/block.json) | 111 | win | 0.218 → 0.216 → 0.115 → 0.063 → 0.033 | 0.62 | 0.0061 | 21 / 31 | 0.3512 | — |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/4b6d32e48a743af7/block.json) | five | typical | 0.088 → 0.057 → 0.037 → 0.021 → 0.017 | 0.64 | 0.0066 | 17 / 21 | 0.2705 | — |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/4b6d32e48a743af7/block.json) | 111 | typical | 0.087 → 0.073 → 0.056 → 0.025 → 0.015 | 0.79 | 0.0087 | 19 / 28 | 0.3666 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/5a5d9749f5bd0763/block.json) | five | worst | 0.212 → 0.211 → 0.107 → 0.087 → 0.026 | 0.56 | 0.0048 | 24 / 33 | 0.2804 | — |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/5a5d9749f5bd0763/block.json) | 111 | worst | 0.213 → 0.139 → 0.097 → 0.047 → 0.034 | 0.48 | 0.0045 | 19 / 24 | 0.2926 | — |

## Paired shape loss

An asterisk marks a failure. Links include all trial traces and measured times.

| Shape / draw | five | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 | frozen |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [smooth 0/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/5fb90cd609908f9c/block.json) | 0.0147 | 0.0145 | 0.0181 | 0.0144 | 0.0181 | 0.0132 | 0.0184 | 0.0155 | 0.0181 | 0.0170 |
| [concave_star 1/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/c5d9dbbe5abdb4c1/block.json) | 0.0975 | 0.0395 | 0.0908 | 0.0620 | 0.0592 | 0.0579 | 0.0756 | 0.0427 | 0.0331 | 0.0337 |
| [narrow_notch 2/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/4b6d32e48a743af7/block.json) | 0.0169 | 0.0183 | 0.0184 | 0.0212 | 0.0191 | 0.0209 | 0.0152 | 0.0208 | 0.0153 | 0.0209 |
| [fine_lobes 3/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/716d0b109a8058cb/block.json) | 0.0345 | 0.0343 | 0.0343 | 0.0353 | 0.0353 | 0.0369 | 0.0369 | 0.0362 | 0.0362 | 0.0353 |
| [smooth 4/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/6f907f11328f383f/block.json) | 0.0083 | 0.0079 | 0.0079 | 0.0080 | 0.0080 | 0.0081 | 0.0081 | 0.0067 | 0.0067 | 0.0065 |
| [concave_star 5/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/5a5d9749f5bd0763/block.json) | 0.0256 | 0.0263 | 0.0610 | 0.0257 | 0.0275 | 0.0279 | 0.0790 | 0.0335 | 0.0345 | 0.0306 |
| [narrow_notch 6/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/2b1c71f00af9c05c/block.json) | 0.0093 | 0.0103 | 0.0103 | 0.0106 | 0.0106 | 0.0124 | 0.0124 | 0.0085 | 0.0085 | 0.0113 |
| [fine_lobes 7/0](../../../../results/joint_inversion/2027-01-01_choices2_smoke/draw_0/ec888ec12a45ca49/block.json) | 0.0502 | 0.0241 | 0.0241 | 0.0233 | 0.0233 | 0.0415 | 0.0415 | 0.0190 | 0.0190 | 0.0190 |
