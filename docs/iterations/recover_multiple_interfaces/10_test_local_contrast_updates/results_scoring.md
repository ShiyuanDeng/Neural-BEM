# Independent scores for local contrast updates

Scored on 1 December 2026. Each cohort retains its ordered development cases and its two paired conditions. The 24 were already inspected in activity 09. [Decision rule](plan.md) · [Scoring protocol](plan_scoring.md)

The final-source manufactured gain trials passed at target gains 0.82 and 1.22. At the exact public cap a decreasing gain shrank the pixel and a growing gain left it capped. [Final source and numerical checks](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/manufactured_gain_final.json)

The first original16 scoring pass verified the freezes and stopped while writing the first decision record. The corrected pass used the same freezes. [Failed scoring attempt](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16_scoring_attempt1.json)

## Reused development 24

**Use selector in both conditions.** 5 of the ten required lower interval endpoints exceeded zero. The decision requires all five paired contrast-error comparisons to pass in each condition.

Each cell gives comparator minus projected local mean contrast error and its paired 95% interval. A positive value favors projected local. [Per-case differences](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/paired_per_case.csv)

| Comparator | Clean | 5% |
|---|---|---|
| Raw local | +0.00048 [-0.00012, +0.00117] | +0.00023 [-0.00097, +0.00188] |
| Selector | -0.00283 [-0.02399, +0.01374] | +0.00315 [-0.02632, +0.03042] |
| Scalar | +0.00317 [+0.00063, +0.00559] | +0.00127 [-0.00021, +0.00298] |
| April local | +0.10761 [+0.03654, +0.20434] | +0.07563 [+0.00771, +0.16974] |
| April gain + local | +0.10589 [+0.03487, +0.20256] | +0.07493 [+0.00772, +0.16916] |

### Image and field error

Values are clean / 5% means. The measured TX0 denominator uses the stored observation for that condition. The unused 15 transmitters use the clean reference. [All case scores](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/per_case.csv)

| Arm | Contrast | Measured TX0 | Unused 15 | Support IoU | Failures |
|---|---|---|---|---|---|
| Released April | 0.3542 / 0.3570 | 0.1283 / 0.1416 | 0.1721 / 0.1735 | 0.7804 / 0.7808 | 0 / 0 |
| Clipped April | 0.3541 / 0.3568 | 0.1282 / 0.1415 | 0.1720 / 0.1734 | 0.7828 / 0.7843 | 0 / 0 |
| Bounded BEM | 0.3837 / 0.3987 | 0.1465 / 0.1285 | 0.2250 / 0.2011 | 0.7790 / 0.7534 | 0 / 0 |
| Selector | 0.2455 / 0.2829 | 0.0643 / 0.0866 | 0.1000 / 0.1093 | 0.8527 / 0.8161 | 0 / 0 |
| Scalar | 0.2515 / 0.2811 | 0.0579 / 0.0888 | 0.1108 / 0.1239 | 0.8423 / 0.7889 | 0 / 0 |
| April local | 0.3559 / 0.3554 | 0.0997 / 0.1168 | 0.1579 / 0.1584 | 0.7786 / 0.7811 | 0 / 0 |
| April gain + local | 0.3542 / 0.3547 | 0.0963 / 0.1134 | 0.1569 / 0.1586 | 0.7801 / 0.7814 | 0 / 0 |
| Raw local | 0.2488 / 0.2800 | 0.0493 / 0.0833 | 0.1069 / 0.1211 | 0.8414 / 0.7550 | 0 / 0 |
| Projected local | 0.2483 / 0.2798 | 0.0498 / 0.0836 | 0.1065 / 0.1219 | 0.8414 / 0.7866 | 0 / 0 |

The worst relative truth-map replay error over cases and transmitters was 2.71e-06. [Truth checks, medians, release metrics and signed pair statistics](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/summary.json)

Clean selector minus projected field error was +0.01456 [+0.00918, +0.02062] on the measured row and -0.00652 [-0.02962, +0.01116] on the unused 15.

5% selector minus projected field error was +0.00299 [-0.00964, +0.01366] on the measured row and -0.01264 [-0.04144, +0.01005] on the unused 15.

### Charged time and work

Times are mean seconds per prediction. Base includes April and any BEM reconstruction and scalar fit. Full correction includes inherited correction, April gain when used, and local work. [Case costs, memory, device and stage counts](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/costs.json)

| Condition | Arm | April | BEM | Base correction | New work | Full correction | Total |
|---|---|---|---|---|---|---|---|
| Clean | Released April | 0.108 | 0.000 | — | — | 0.000 | 0.108 |
| Clean | Clipped April | 0.108 | 0.000 | — | — | 0.000 | 0.108 |
| Clean | Bounded BEM | 0.000 | 7.913 | — | — | 0.000 | 7.913 |
| Clean | Selector | 0.108 | 7.913 | — | — | 0.029 | 8.051 |
| Clean | Scalar | 0.108 | 7.913 | — | — | 0.036 | 8.058 |
| Clean | April local | 0.108 | 0.000 | 0.000 | 0.100 | 0.100 | 0.209 |
| Clean | April gain + local | 0.108 | 0.000 | 0.000 | 0.111 | 0.111 | 0.220 |
| Clean | Raw local | 0.108 | 7.913 | 0.036 | 0.105 | 0.141 | 8.162 |
| Clean | Projected local | 0.108 | 7.913 | 0.036 | 0.105 | 0.141 | 8.163 |
| 5% | Released April | 0.108 | 0.000 | — | — | 0.000 | 0.108 |
| 5% | Clipped April | 0.108 | 0.000 | — | — | 0.000 | 0.108 |
| 5% | Bounded BEM | 0.000 | 9.350 | — | — | 0.000 | 9.350 |
| 5% | Selector | 0.108 | 9.350 | — | — | 0.029 | 9.486 |
| 5% | Scalar | 0.108 | 9.350 | — | — | 0.036 | 9.494 |
| 5% | April local | 0.108 | 0.000 | 0.000 | 0.099 | 0.100 | 0.207 |
| 5% | April gain + local | 0.108 | 0.000 | 0.000 | 0.109 | 0.109 | 0.217 |
| 5% | Raw local | 0.108 | 9.350 | 0.036 | 0.103 | 0.139 | 9.597 |
| 5% | Projected local | 0.108 | 9.350 | 0.036 | 0.103 | 0.139 | 9.597 |

Counts below sum actual native solves across cases. The gain stage includes its first base replay. The local base column charges the additional base replay when required.

| Condition | Arm | Inherited F/T | Gain F/T | Local base F | Local trials F / adjoint RHS | Full correction F/T/adjoint RHS | Reused gain base |
|---|---|---|---|---|---|---|---|
| Clean | April local | 0/0 | 0/0 | 24 | 24/576 | 48/0/576 | 0 |
| Clean | April gain + local | 0/0 | 66/40 | 0 | 24/576 | 90/40/576 | 24 |
| Clean | Raw local | 67/44 | 0/0 | 24 | 24/576 | 115/44/576 | 0 |
| Clean | Projected local | 67/44 | 0/0 | 24 | 24/576 | 115/44/576 | 0 |
| 5% | April local | 0/0 | 0/0 | 24 | 24/576 | 48/0/576 | 0 |
| 5% | April gain + local | 0/0 | 58/37 | 0 | 24/576 | 82/37/576 | 24 |
| 5% | Raw local | 72/41 | 0/0 | 24 | 24/576 | 120/41/576 | 0 |
| 5% | Projected local | 72/41 | 0/0 | 24 | 24/576 | 120/41/576 | 0 |

F and T denote forward and tangent solves. Each receiver adjoint is one right-hand side. The April network pass, Phi multiplication and BEM work retain their own units in the case receipts. An arm pays each required shared phase once.

Clean April gain fitting and its base replay averaged 0.0126 s. The remaining local and setup work averaged 0.0987 s. Retained gains ranged from 0.9333 to 1.0901.

Clean two-source arms also charged 6897 BEM work units over the cohort (0 lower-bound case receipts), 24 April network passes and 24 Phi multiplications. The April-only arms charged the same April work. All prediction receipts specify one CPU thread.

5% April gain fitting and its base replay averaged 0.0119 s. The remaining local and setup work averaged 0.0973 s. Retained gains ranged from 0.9369 to 1.0353.

5% two-source arms also charged 8053 BEM work units over the cohort (0 lower-bound case receipts), 24 April network passes and 24 Phi multiplications. The April-only arms charged the same April work. All prediction receipts specify one CPU thread.

### Support, accepted changes and departure from the blend


| Condition | Arm | Accepted local | Restored count | Lost count | Correct on both-wrong | Median off chord | Median outside interval |
|---|---|---|---|---|---|---|---|
| Clean | April local | 18 | 1 | 1 | 0/2 | — | — |
| Clean | April gain + local | 17 | 1 | 2 | 0/2 | — | — |
| Clean | Raw local | 20 | 0 | 0 | 0/2 | 0.9979 | 0.5390 |
| Clean | Projected local | 19 | 0 | 0 | 0/2 | 0.9981 | 0.7917 |
| 5% | April local | 15 | 1 | 1 | 0/2 | — | — |
| 5% | April gain + local | 16 | 1 | 2 | 0/2 | — | — |
| 5% | Raw local | 7 | 0 | 0 | 0/2 | 0.9989 | 0.7873 |
| 5% | Projected local | 7 | 0 | 0 | 0/2 | 0.9988 | 0.8126 |

Count changes are relative to the scalar or clipped-April input. Both-wrong cases are those where clipped April and BEM each missed the truth count. Fractions use nonzero retained local changes from the scalar base. [Support by case](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/support_per_case.csv) · [Gains, ranks and trials](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/fresh24/decisions.json)

Clean raw and projected rankings chose different centre/sign pairs in 11/24 cases. Projected stops were 19 accepted, 5 failed confirmation.

5% raw and projected rankings chose different centre/sign pairs in 14/24 cases. Projected stops were 7 accepted, 17 failed confirmation.

Clean freeze `026e1f785`, SHA-256 `f486aa93adcde90c7b91a1232a4359307ead56f71cd8559aff96e0497c82318b`.

5% freeze `d6020db43`, SHA-256 `b632ca4934e5b2006cb6e31946a5d5b28279e132f3d66c19c3962fa25191f466`.

## Original development 16

Each cell gives comparator minus projected local mean contrast error and its paired 95% interval. A positive value favors projected local. [Per-case differences](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/paired_per_case.csv)

| Comparator | Clean | 5% |
|---|---|---|
| Raw local | +0.00120 [+0.00004, +0.00269] | +0.00036 [-0.00051, +0.00161] |
| Selector | +0.00987 [-0.00021, +0.01892] | +0.00736 [-0.00183, +0.01662] |
| Scalar | +0.00476 [+0.00161, +0.00867] | +0.00028 [-0.00042, +0.00125] |
| April local | +0.13434 [+0.06634, +0.21053] | +0.11961 [+0.05607, +0.19284] |
| April gain + local | +0.13355 [+0.06571, +0.21048] | +0.11909 [+0.05601, +0.19224] |

### Image and field error

Values are clean / 5% means. The measured TX0 denominator uses the stored observation for that condition. The unused 15 transmitters use the clean reference. [All case scores](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/per_case.csv)

| Arm | Contrast | Measured TX0 | Unused 15 | Support IoU | Failures |
|---|---|---|---|---|---|
| Released April | 0.3931 / 0.3920 | 0.1260 / 0.1322 | 0.1742 / 0.1739 | 0.7436 / 0.7464 | 0 / 0 |
| Clipped April | 0.3905 / 0.3891 | 0.1243 / 0.1302 | 0.1714 / 0.1707 | 0.7477 / 0.7519 | 0 / 0 |
| Bounded BEM | 0.3832 / 0.3608 | 0.1253 / 0.1246 | 0.2015 / 0.1660 | 0.7622 / 0.7911 | 0 / 0 |
| Selector | 0.2646 / 0.2769 | 0.0627 / 0.0739 | 0.0887 / 0.0883 | 0.8521 / 0.8498 | 0 / 0 |
| Scalar | 0.2595 / 0.2698 | 0.0582 / 0.0794 | 0.0876 / 0.0910 | 0.8156 / 0.8170 | 0 / 0 |
| April local | 0.3890 / 0.3891 | 0.0970 / 0.1198 | 0.1587 / 0.1656 | 0.6687 / 0.7113 | 0 / 0 |
| April gain + local | 0.3882 / 0.3886 | 0.0975 / 0.1187 | 0.1579 / 0.1648 | 0.6726 / 0.7113 | 0 / 0 |
| Raw local | 0.2559 / 0.2699 | 0.0465 / 0.0765 | 0.0831 / 0.0901 | 0.7982 / 0.8207 | 0 / 0 |
| Projected local | 0.2547 / 0.2695 | 0.0466 / 0.0785 | 0.0815 / 0.0912 | 0.7989 / 0.8173 | 0 / 0 |

The worst relative truth-map replay error over cases and transmitters was 2.79e-06. [Truth checks, medians, release metrics and signed pair statistics](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/summary.json)

Clean selector minus projected field error was +0.01606 [+0.00872, +0.02478] on the measured row and +0.00714 [+0.00128, +0.01391] on the unused 15.

5% selector minus projected field error was -0.00452 [-0.01059, +0.00096] on the measured row and -0.00290 [-0.01006, +0.00364] on the unused 15.

### Charged time and work

Times are mean seconds per prediction. Base includes April and any BEM reconstruction and scalar fit. Full correction includes inherited correction, April gain when used, and local work. [Case costs, memory, device and stage counts](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/costs.json)

| Condition | Arm | April | BEM | Base correction | New work | Full correction | Total |
|---|---|---|---|---|---|---|---|
| Clean | Released April | 0.109 | 0.000 | — | — | 0.000 | 0.109 |
| Clean | Clipped April | 0.109 | 0.000 | — | — | 0.000 | 0.109 |
| Clean | Bounded BEM | 0.000 | 12.015 | — | — | 0.000 | 12.015 |
| Clean | Selector | 0.109 | 12.015 | — | — | 0.029 | 12.153 |
| Clean | Scalar | 0.109 | 12.015 | — | — | 0.037 | 12.161 |
| Clean | April local | 0.109 | 0.000 | 0.000 | 0.101 | 0.101 | 0.210 |
| Clean | April gain + local | 0.109 | 0.000 | 0.000 | 0.111 | 0.111 | 0.220 |
| Clean | Raw local | 0.109 | 12.015 | 0.037 | 0.105 | 0.142 | 12.266 |
| Clean | Projected local | 0.109 | 12.015 | 0.037 | 0.105 | 0.142 | 12.266 |
| 5% | Released April | 0.108 | 0.000 | — | — | 0.000 | 0.108 |
| 5% | Clipped April | 0.108 | 0.000 | — | — | 0.000 | 0.108 |
| 5% | Bounded BEM | 0.000 | 11.604 | — | — | 0.000 | 11.604 |
| 5% | Selector | 0.108 | 11.604 | — | — | 0.030 | 11.742 |
| 5% | Scalar | 0.108 | 11.604 | — | — | 0.036 | 11.748 |
| 5% | April local | 0.108 | 0.000 | 0.000 | 0.102 | 0.102 | 0.209 |
| 5% | April gain + local | 0.108 | 0.000 | 0.000 | 0.111 | 0.111 | 0.219 |
| 5% | Raw local | 0.108 | 11.604 | 0.036 | 0.106 | 0.142 | 11.854 |
| 5% | Projected local | 0.108 | 11.604 | 0.036 | 0.106 | 0.142 | 11.854 |

Counts below sum actual native solves across cases. The gain stage includes its first base replay. The local base column charges the additional base replay when required.

| Condition | Arm | Inherited F/T | Gain F/T | Local base F | Local trials F / adjoint RHS | Full correction F/T/adjoint RHS | Reused gain base |
|---|---|---|---|---|---|---|---|
| Clean | April local | 0/0 | 0/0 | 16 | 16/384 | 32/0/384 | 0 |
| Clean | April gain + local | 0/0 | 42/22 | 0 | 16/384 | 58/22/384 | 16 |
| Clean | Raw local | 48/30 | 0/0 | 16 | 16/384 | 80/30/384 | 0 |
| Clean | Projected local | 48/30 | 0/0 | 16 | 16/384 | 80/30/384 | 0 |
| 5% | April local | 0/0 | 0/0 | 16 | 16/384 | 32/0/384 | 0 |
| 5% | April gain + local | 0/0 | 44/22 | 0 | 16/384 | 60/22/384 | 16 |
| 5% | Raw local | 47/27 | 0/0 | 16 | 16/384 | 79/27/384 | 0 |
| 5% | Projected local | 47/27 | 0/0 | 16 | 16/384 | 79/27/384 | 0 |

F and T denote forward and tangent solves. Each receiver adjoint is one right-hand side. The April network pass, Phi multiplication and BEM work retain their own units in the case receipts. An arm pays each required shared phase once.

Clean April gain fitting and its base replay averaged 0.0123 s. The remaining local and setup work averaged 0.0990 s. Retained gains ranged from 0.9401 to 1.0454.

Clean two-source arms also charged 6336 BEM work units over the cohort (0 lower-bound case receipts), 16 April network passes and 16 Phi multiplications. The April-only arms charged the same April work. All prediction receipts specify one CPU thread.

5% April gain fitting and its base replay averaged 0.0117 s. The remaining local and setup work averaged 0.0996 s. Retained gains ranged from 0.9872 to 1.0630.

5% two-source arms also charged 6270 BEM work units over the cohort (0 lower-bound case receipts), 16 April network passes and 16 Phi multiplications. The April-only arms charged the same April work. All prediction receipts specify one CPU thread.

### Support, accepted changes and departure from the blend


| Condition | Arm | Accepted local | Restored count | Lost count | Correct on both-wrong | Median off chord | Median outside interval |
|---|---|---|---|---|---|---|---|
| Clean | April local | 14 | 0 | 2 | 0/2 | — | — |
| Clean | April gain + local | 12 | 0 | 2 | 0/2 | — | — |
| Clean | Raw local | 11 | 0 | 1 | 0/2 | 0.9995 | 0.9449 |
| Clean | Projected local | 13 | 0 | 1 | 0/2 | 0.9987 | 0.8766 |
| 5% | April local | 6 | 1 | 1 | 0/2 | — | — |
| 5% | April gain + local | 6 | 1 | 1 | 0/2 | — | — |
| 5% | Raw local | 4 | 0 | 0 | 0/2 | 0.9994 | 0.9568 |
| 5% | Projected local | 2 | 0 | 0 | 0/2 | 0.9817 | 0.8101 |

Count changes are relative to the scalar or clipped-April input. Both-wrong cases are those where clipped April and BEM each missed the truth count. Fractions use nonzero retained local changes from the scalar base. [Support by case](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/support_per_case.csv) · [Gains, ranks and trials](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16/decisions.json)

Clean raw and projected rankings chose different centre/sign pairs in 9/16 cases. Projected stops were 13 accepted, 3 failed confirmation.

5% raw and projected rankings chose different centre/sign pairs in 11/16 cases. Projected stops were 2 accepted, 14 failed confirmation.

Clean freeze `44613a22a`, SHA-256 `347c3173a322ade42b1b998f090465a1269e9eaf5d113057dc61a619b6fabe85`.

5% freeze `06659bda7`, SHA-256 `b8a013799af83cceaf5079cb1fd22be4a19fce9d0c4f584220f5909a1c53a520`.

