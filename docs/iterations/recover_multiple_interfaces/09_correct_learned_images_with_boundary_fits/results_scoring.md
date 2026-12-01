# Independent scoring of prior-assisted boundary corrections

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

