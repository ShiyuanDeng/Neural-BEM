# Independent scores for local contrast updates

Scored on 1 December 2026. Each cohort retains its ordered development cases and its two paired conditions. The 24 were already inspected in activity 09. [Decision rule](plan.md) · [Scoring protocol](plan_scoring.md)

The final-source manufactured gain trials passed at target gains 0.82 and 1.22. At the exact public cap a decreasing gain shrank the pixel and a growing gain left it capped. [Final source and numerical checks](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/manufactured_gain_final.json)

The first original16 scoring pass verified the freezes and stopped while writing the first decision record. The corrected pass used the same freezes. [Failed scoring attempt](../../../../results/multiple_interfaces/2026-12-01_test_local_contrast_updates/scores/original16_scoring_attempt1.json)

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

