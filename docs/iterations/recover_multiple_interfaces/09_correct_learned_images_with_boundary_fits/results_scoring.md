# Independent scoring of prior-assisted boundary corrections

On the 24 fresh cases, regional correction improved contrast-image error against each standalone endpoint and the fixed blend in both noise conditions. Its paired intervals against endpoint selection and scalar correction included zero. The fresh selector picked the lower-error endpoint on 24/24 clean and 19/24 noisy cases.

Clean regional correction lowered measured-row error by 0.0081 relative to the selector. The corresponding interval on 15 unused views included zero. Mean charged regional time was 8.075 s clean and 9.509 s noisy, including 0.053 s and 0.051 s of correction.

Scored on 1 December 2026, using 32 measurements from transmitter 0. The primary comparison tests whether the regional correction improves contrast-image error over both the endpoint selector and the scalar correction. The secondary scores compare the common forward prediction on the measured TX0 row and the 15 unused clean transmitters. [Study plan](plan.md) · [Scoring plan](plan_scoring.md)

Each cohort and condition uses all its cases in the locked order. Intervals are 95% percentile intervals from 10,000 paired case resamples, seed 20261201. A lower endpoint above zero supports the named development advantage. The same cases supply the two noise conditions. The four-row confirmation groups were available during constituent estimation.

Every fitted combination uses the bounded BEM image and the pretrained April image clipped to [1, 1.5]. The regional control partitions those same two images using April intensity bins. The April model's exact training membership and training cost are unknown. All reported times are CPU inference costs and charge both original constituent times where needed. [April provenance](plan_april.md)

## Previously selected 16

After investigator-codex released this cohort, the scorer verified clean freeze `a71527aae` and noisy freeze `031a8f9eb`. It scored all 256 published case/arm/condition records with 0 frozen failures. [Per-case scores](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/per_case.csv) · [Freeze and truth-forward receipts](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/summary.json)

Mean regional contrast error was 0.2592 clean and 0.2698 noisy. It had positive paired improvements in both conditions against April released, April clipped, Bounded BEM, Half blend. Neither condition established an incremental regional image advantage over the selector or scalar fit.

| Condition | Arm | Mean contrast error | Measured TX0 | Unused 15 | Mean charged seconds | Mean correction seconds |
|---|---|---:|---:|---:|---:|---:|
| Clean | April released | 0.3931 | 0.1260 | 0.1742 | 0.1086 | 2.7e-05 |
| Clean | April clipped | 0.3905 | 0.1243 | 0.1714 | 0.1086 | 4.1e-05 |
| Clean | Bounded BEM | 0.3832 | 0.1253 | 0.2015 | 12.0148 | 9.4e-06 |
| Clean | Half blend | 0.3259 | 0.1015 | 0.1566 | 12.1235 | 5.6e-05 |
| Clean | Endpoint selector | 0.2646 | 0.0627 | 0.0887 | 12.1526 | 0.0292 |
| Clean | Scalar fit | 0.2595 | 0.0582 | 0.0876 | 12.1607 | 0.0373 |
| Clean | BEM regions | 0.2592 | 0.0561 | 0.0876 | 12.1788 | 0.0553 |
| Clean | April bins | 0.2593 | 0.0580 | 0.0872 | 12.1735 | 0.0501 |
| 5% | April released | 0.3920 | 0.1322 | 0.1739 | 0.1079 | 2.7e-05 |
| 5% | April clipped | 0.3891 | 0.1302 | 0.1707 | 0.1079 | 4.2e-05 |
| 5% | Bounded BEM | 0.3608 | 0.1246 | 0.1660 | 11.6040 | 9e-06 |
| 5% | Half blend | 0.3138 | 0.1068 | 0.1403 | 11.7119 | 5.7e-05 |
| 5% | Endpoint selector | 0.2769 | 0.0739 | 0.0883 | 11.7417 | 0.0299 |
| 5% | Scalar fit | 0.2698 | 0.0794 | 0.0910 | 11.7479 | 0.0360 |
| 5% | BEM regions | 0.2698 | 0.0760 | 0.0887 | 11.7665 | 0.0547 |
| 5% | April bins | 0.2705 | 0.0790 | 0.0909 | 11.7588 | 0.0470 |

### Paired comparisons with the proposed regional correction

Positive differences favor the BEM-region correction. Each cell gives the mean difference and its paired 95% interval. The complete table includes all 28 pairs per condition and their time differences. [Per-case differences](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/paired_per_case.csv)

| Condition | Comparator | Contrast error | Measured TX0 | Unused 15 |
|---|---|---:|---:|---:|
| Clean | Endpoint selector | 0.0053 [-0.0043, 0.0146] | 0.0065 [0.0028, 0.0105] | 0.0011 [-0.0046, 0.0071] |
| Clean | Scalar fit | 0.00023 [-0.00019, 0.00074] | 0.0021 [0.00018, 0.0047] | -2.7e-05 [-0.0011, 0.00088] |
| Clean | April bins | 5.7e-05 [-0.00052, 0.00066] | 0.0019 [-6.1e-05, 0.0045] | -0.00037 [-0.0015, 0.00062] |
| Clean | Half blend | 0.0666 [0.0311, 0.1077] | 0.0454 [0.0248, 0.0696] | 0.0690 [0.0288, 0.1193] |
| Clean | Bounded BEM | 0.1240 [0.0395, 0.2334] | 0.0692 [0.0169, 0.1373] | 0.1139 [0.0239, 0.2368] |
| Clean | April clipped | 0.1313 [0.0622, 0.2090] | 0.0682 [0.0390, 0.0998] | 0.0838 [0.0364, 0.1386] |
| Clean | April released | 0.1339 [0.0637, 0.2130] | 0.0698 [0.0402, 0.1018] | 0.0866 [0.0378, 0.1424] |
| 5% | Endpoint selector | 0.0071 [-0.0018, 0.0160] | -0.0020 [-0.0069, 0.0024] | -0.00042 [-0.0075, 0.0056] |
| 5% | Scalar fit | -5.6e-06 [-0.0014, 0.0013] | 0.0034 [0.0000, 0.0088] | 0.0023 [0.0000, 0.0065] |
| 5% | April bins | 0.0007 [-0.0010, 0.0027] | 0.0030 [0.0000, 0.0080] | 0.0022 [-6e-05, 0.0064] |
| 5% | Half blend | 0.0440 [0.0131, 0.0821] | 0.0308 [0.0106, 0.0573] | 0.0515 [0.0156, 0.1010] |
| 5% | Bounded BEM | 0.0910 [0.0246, 0.1907] | 0.0487 [0.0066, 0.1129] | 0.0773 [0.0124, 0.1854] |
| 5% | April clipped | 0.1193 [0.0546, 0.1925] | 0.0543 [0.0246, 0.0885] | 0.0820 [0.0331, 0.1403] |
| 5% | April released | 0.1222 [0.0565, 0.1964] | 0.0563 [0.0266, 0.0904] | 0.0852 [0.0362, 0.1436] |

### Scalar correction against endpoint selection

Here the difference is selector minus scalar. Positive values favor scalar.

| Condition | Contrast error | Measured TX0 | Unused 15 |
|---|---:|---:|---:|
| Clean | 0.0051 [-0.0045, 0.0144] | 0.0044 [0.0012, 0.0082] | 0.0011 [-0.0044, 0.0069] |
| 5% | 0.0071 [-0.0018, 0.0161] | -0.0054 [-0.0110, -0.00061] | -0.0027 [-0.0098, 0.0037] |

### Selection, masks and work

Clean endpoint selection agreed with the independent measured-row choice on 16/16. It selected the lower contrast error on 15/16 non-tied cases. The Spearman correlation of the BEM-minus-April replay and contrast-error gaps was 0.9471.

Clean BEM masks accepted a further weight update on 5/16 cases. April bins did so on 3/16. BEM exterior weights reached zero on 1/16. The April partition contained an empty bin on 0/16.

Clean regional mean charged time was 12.1788 s, including 0.1086 s for April, 12.0148 s for BEM and 0.0553 s for correction. Mean suite elapsed time with both constituents cached was 0.1934 s.

Clean regional correction averaged 4.50 forward and 5.38 tangent solves per successful case. Mean reported peak RSS was 0.6332 GiB.

5% endpoint selection agreed with the independent measured-row choice on 16/16. It selected the lower contrast error on 16/16 non-tied cases. The Spearman correlation of the BEM-minus-April replay and contrast-error gaps was 0.8382.

5% BEM masks accepted a further weight update on 3/16 cases. April bins did so on 1/16. BEM exterior weights reached zero on 1/16. The April partition contained an empty bin on 0/16.

5% regional mean charged time was 11.7665 s, including 0.1078 s for April, 11.6040 s for BEM and 0.0547 s for correction. Mean suite elapsed time with both constituents cached was 0.1943 s.

5% regional correction averaged 4.38 forward and 5.00 tangent solves per successful case. Mean reported peak RSS was 0.6322 GiB.

The largest per-transmitter truth-forward error was 2.79e-06. Recomputed fit, confirmation and all-row errors agreed with the returned records to 9.44e-16 absolute. [Selector choices](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/selector_per_case.csv) · [Weights, fallbacks and masks](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/decisions.json) · [Full work and cost receipts](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/costs.json)

### Support counts of both endpoints

Counts use four-connected support above half of each map’s own peak contrast. The April-clipped and BEM images are the inputs to every blend. [Case counts and outputs on joint errors](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/original16/support_counts.json)

| Condition | April endpoint | Both correct | Only April wrong | Only BEM wrong | Both wrong | Cases both wrong |
|---|---|---:|---:|---:|---:|---|
| Clean | Released | 10 | 3 | 1 | 2 | c0448, c0859 |
| Clean | Clipped | 11 | 2 | 1 | 2 | c0448, c0859 |
| 5% | Released | 11 | 3 | 0 | 2 | c0448, c0859 |
| 5% | Clipped | 12 | 2 | 0 | 2 | c0448, c0859 |

The selector, scalar fit and both regional fits retained a wrong count on every case where both clipped April and BEM had the wrong count.

Across the 96 original standalone scores, the largest difference from the published activity 07/08 contrast, measured-field, unused-field and three release metrics was 0.

## Fresh hash-drawn 24

After investigator-codex released this cohort, the scorer verified clean freeze `f41e7f465` and noisy freeze `34c702f54`. It scored all 384 published case/arm/condition records with 0 frozen failures. [Per-case scores](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/per_case.csv) · [Freeze and truth-forward receipts](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/summary.json)

Mean regional contrast error was 0.2500 clean and 0.2800 noisy. It had positive paired improvements in both conditions against April released, April clipped, Bounded BEM, Half blend. Neither condition established an incremental regional image advantage over the selector or scalar fit.

| Condition | Arm | Mean contrast error | Measured TX0 | Unused 15 | Mean charged seconds | Mean correction seconds |
|---|---|---:|---:|---:|---:|---:|
| Clean | April released | 0.3542 | 0.1283 | 0.1721 | 0.1084 | 3.2e-05 |
| Clean | April clipped | 0.3541 | 0.1282 | 0.1720 | 0.1084 | 4.7e-05 |
| Clean | Bounded BEM | 0.3837 | 0.1465 | 0.2250 | 7.9129 | 9.6e-06 |
| Clean | Half blend | 0.3182 | 0.1123 | 0.1726 | 8.0214 | 6.4e-05 |
| Clean | Endpoint selector | 0.2455 | 0.0643 | 0.1000 | 8.0508 | 0.0295 |
| Clean | Scalar fit | 0.2515 | 0.0579 | 0.1108 | 8.0578 | 0.0365 |
| Clean | BEM regions | 0.2500 | 0.0563 | 0.1089 | 8.0746 | 0.0532 |
| Clean | April bins | 0.2499 | 0.0575 | 0.1093 | 8.0669 | 0.0456 |
| 5% | April released | 0.3570 | 0.1416 | 0.1735 | 0.1077 | 2.8e-05 |
| 5% | April clipped | 0.3568 | 0.1415 | 0.1734 | 0.1077 | 4.2e-05 |
| 5% | Bounded BEM | 0.3987 | 0.1285 | 0.2011 | 9.3503 | 8.9e-06 |
| 5% | Half blend | 0.3286 | 0.1137 | 0.1660 | 9.4579 | 5.7e-05 |
| 5% | Endpoint selector | 0.2829 | 0.0866 | 0.1093 | 9.4865 | 0.0286 |
| 5% | Scalar fit | 0.2811 | 0.0888 | 0.1239 | 9.4939 | 0.0360 |
| 5% | BEM regions | 0.2800 | 0.0877 | 0.1225 | 9.5088 | 0.0509 |
| 5% | April bins | 0.2803 | 0.0881 | 0.1226 | 9.5036 | 0.0457 |

### Paired comparisons with the proposed regional correction

Positive differences favor the BEM-region correction. Each cell gives the mean difference and its paired 95% interval. The complete table includes all 28 pairs per condition and their time differences. [Per-case differences](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/paired_per_case.csv)

| Condition | Comparator | Contrast error | Measured TX0 | Unused 15 |
|---|---|---:|---:|---:|
| Clean | Endpoint selector | -0.0046 [-0.0235, 0.0102] | 0.0081 [0.0027, 0.0142] | -0.0089 [-0.0316, 0.0079] |
| Clean | Scalar fit | 0.0014 [-0.00034, 0.0041] | 0.0017 [0.00047, 0.0031] | 0.0020 [0.00035, 0.0045] |
| Clean | April bins | -0.00012 [-0.0013, 0.00091] | 0.0012 [0.00018, 0.0026] | 0.00043 [-0.00068, 0.0015] |
| Clean | Half blend | 0.0682 [0.0301, 0.1191] | 0.0561 [0.0220, 0.1016] | 0.0637 [0.0268, 0.1112] |
| Clean | Bounded BEM | 0.1337 [0.0599, 0.2216] | 0.0902 [0.0279, 0.1758] | 0.1162 [0.0424, 0.2058] |
| Clean | April clipped | 0.1041 [0.0315, 0.2069] | 0.0720 [0.0268, 0.1491] | 0.0632 [0.0027, 0.1538] |
| Clean | April released | 0.1042 [0.0316, 0.2069] | 0.0720 [0.0269, 0.1492] | 0.0632 [0.0028, 0.1539] |
| 5% | Endpoint selector | 0.0029 [-0.0256, 0.0295] | -0.0011 [-0.0128, 0.0080] | -0.0132 [-0.0414, 0.0087] |
| 5% | Scalar fit | 0.0011 [-4.3e-05, 0.0029] | 0.0011 [8.6e-06, 0.0025] | 0.0013 [-0.00026, 0.0040] |
| 5% | April bins | 0.00026 [-0.00022, 0.00092] | 0.00043 [-0.00019, 0.0013] | 3.8e-05 [-0.00058, 0.00077] |
| 5% | Half blend | 0.0486 [0.0134, 0.0987] | 0.0260 [0.0058, 0.0611] | 0.0435 [0.0123, 0.0886] |
| 5% | Bounded BEM | 0.1187 [0.0534, 0.1968] | 0.0408 [0.0163, 0.0700] | 0.0786 [0.0264, 0.1404] |
| 5% | April clipped | 0.0768 [0.0062, 0.1765] | 0.0538 [0.0080, 0.1296] | 0.0509 [-0.0121, 0.1417] |
| 5% | April released | 0.0770 [0.0064, 0.1765] | 0.0539 [0.0081, 0.1296] | 0.0510 [-0.0119, 0.1419] |

### Scalar correction against endpoint selection

Here the difference is selector minus scalar. Positive values favor scalar.

| Condition | Contrast error | Measured TX0 | Unused 15 |
|---|---:|---:|---:|
| Clean | -0.0060 [-0.0260, 0.0096] | 0.0064 [0.0017, 0.0118] | -0.0109 [-0.0342, 0.0068] |
| 5% | 0.0019 [-0.0273, 0.0287] | -0.0022 [-0.0135, 0.0062] | -0.0146 [-0.0435, 0.0083] |

### Selection, masks and work

Clean endpoint selection agreed with the independent measured-row choice on 24/24. It selected the lower contrast error on 24/24 non-tied cases. The Spearman correlation of the BEM-minus-April replay and contrast-error gaps was 0.9583.

Clean BEM masks accepted a further weight update on 10/24 cases. April bins did so on 2/24. BEM exterior weights reached zero on 2/24. The April partition contained an empty bin on 0/24.

Clean regional mean charged time was 8.0746 s, including 0.1084 s for April, 7.9129 s for BEM and 0.0532 s for correction. Mean suite elapsed time with both constituents cached was 0.1912 s.

Clean regional correction averaged 4.38 forward and 5.00 tangent solves per successful case. Mean reported peak RSS was 0.6314 GiB.

5% endpoint selection agreed with the independent measured-row choice on 24/24. It selected the lower contrast error on 19/24 non-tied cases. The Spearman correlation of the BEM-minus-April replay and contrast-error gaps was 0.8861.

5% BEM masks accepted a further weight update on 4/24 cases. April bins did so on 2/24. BEM exterior weights reached zero on 0/24. The April partition contained an empty bin on 0/24.

5% regional mean charged time was 9.5088 s, including 0.1076 s for April, 9.3503 s for BEM and 0.0509 s for correction. Mean suite elapsed time with both constituents cached was 0.1890 s.

5% regional correction averaged 4.17 forward and 4.38 tangent solves per successful case. Mean reported peak RSS was 0.6309 GiB.

The largest per-transmitter truth-forward error was 2.71e-06. Recomputed fit, confirmation and all-row errors agreed with the returned records to 6.66e-16 absolute. [Selector choices](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/selector_per_case.csv) · [Weights, fallbacks and masks](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/decisions.json) · [Full work and cost receipts](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/costs.json)

### Support counts of both endpoints

Counts use four-connected support above half of each map’s own peak contrast. The April-clipped and BEM images are the inputs to every blend. [Case counts and outputs on joint errors](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/scores/fresh24/support_counts.json)

| Condition | April endpoint | Both correct | Only April wrong | Only BEM wrong | Both wrong | Cases both wrong |
|---|---|---:|---:|---:|---:|---|
| Clean | Released | 16 | 4 | 2 | 2 | c0431, c0432 |
| Clean | Clipped | 17 | 3 | 2 | 2 | c0431, c0432 |
| 5% | Released | 17 | 5 | 1 | 1 | c0432 |
| 5% | Clipped | 18 | 4 | 0 | 2 | c0729, c0432 |

The selector, scalar fit and both regional fits retained a wrong count on every case where both clipped April and BEM had the wrong count.

