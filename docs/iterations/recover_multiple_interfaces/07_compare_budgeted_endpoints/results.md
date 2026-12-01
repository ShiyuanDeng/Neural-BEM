# Compare last-accepted and completed development fits

Offering valid capped endpoints reduced the mean error of both multi-interface methods. The gain varied by case and each paired budget-policy interval included zero. Raw matching had the lowest mean error in both conditions. Projection did not improve on raw matching. [96 case and arm records, receiver gains and paired intervals](../../../../results/multiple_interfaces/2026-12-01_compare_budgeted_endpoints/scores/development_v2_ablations.json)

## Runs on 1 December 2026

We ran the three planned methods on all 16 development scenes, clean and with the fixed 5% noise, from 04:01 to 04:09 UTC. Each native 32-row observation had one transmitter at 0.4 GHz. Source version was `0d62eb7a2`. Four single-threaded CPU jobs handled the last twelve cases. All 96 invocations returned images. The neutral observations, work caps, fitting rows, two confirmation groups and final refit matched activity 06. The [plan](plan.md) defines the endpoint eligibility rule. The [clean freeze](../../../../results/multiple_interfaces/2026-12-01_compare_budgeted_endpoints/development_v2/frozen.json) and [5% freeze](../../../../results/multiple_interfaces/2026-12-01_compare_budgeted_endpoints/development_noise05_v2/frozen.json) were pushed before image scoring, at `9a99cdab0` and `3134a7ab3`.

| Data | Method | Mean error, v1 | Mean error, v2 | v2 median error | Misses on eight multi-component maps | Accepted capped proposals / offered | Median seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Clean | One interface | 0.597 | 0.628 | 0.587 | 8 | 2/2 | 2.47 |
| Clean | Raw | 0.531 | 0.463 | 0.286 | 4 | 6/16 | 11.18 |
| Clean | Projected | 0.531 | 0.465 | 0.286 | 4 | 6/13 | 10.59 |
| 5% | One interface | 0.626 | 0.624 | 0.601 | 8 | 3/3 | 2.64 |
| 5% | Raw | 0.556 | 0.449 | 0.285 | 3 | 7/16 | 8.04 |
| 5% | Projected | 0.556 | 0.481 | 0.285 | 4 | 5/13 | 7.56 |

The primary error is relative to true contrast. Lower is better. A miss here is an undercount of connected components above half peak contrast. All v2 methods returned positive permittivity maps with a fitted interface in every case. None overcounted support on the eight single-component maps. A nested interface or an extra weak body can escape that count. Geometry checks rejected 3 raw and 7 projected proposals clean, and 4 raw and 5 projected proposals at 5%. Every selected topology completed an eligible refit, including valid capped refits. [Development scoring program](../../../../experiments/reconstruct_single_view/compare_budgeted_development.py)

## Which changes mattered

Case 2 clean gained 0.393 and 0.146 on the two selection groups when its second raw interface was admitted. Its image error fell from 0.570 to 0.048. Its third candidate gained −0.0013 and 0.0002 and was rejected. Case 3 clean fell from 0.773 to 0.113. Conversely, case 887 clean rose from 0.915 to 1.306, worse than a background map. Its final raw fit reached permittivity 5.57. Four clean raw outputs and three noisy raw outputs exceeded the released dataset maximum of 1.5.

![First four development reconstructions](figures/first_four_projected.png)

The panels show relative permittivity minus one. Each row uses a common colour range for that case. The labels give the primary contrast error for each image.

For raw matching the mean v1-minus-v2 difference was 0.068 clean (descriptive 95% interval −0.057 to 0.203) and 0.107 at 5% (−0.017 to 0.253). Projected v2 scored 0.0023 worse than raw clean and 0.0321 worse at 5%. On noisy case 864, the second projected proposal failed the first group's required gain of 0.043 with a gain of 0.009, while raw recovered two support components. All intervals use 10,000 paired resamples of the 16 development cases with seed 20261201.

## Comparison with the October release

The independent checkpoint worker found the cached October model and produced all 32 development maps. On the exact frozen observations the investigator's check gave October mean errors of 0.4882 clean and 0.4945 at 5%. October minus raw v2 was 0.0254 clean (−0.189 to 0.230) and 0.0457 at 5% (−0.141 to 0.222). These selected cases do not establish an image advantage against October. [October results and checkpoint](results_october_development.md)

The independent scorer owns the classical, April, October and common-forward comparisons, including the 15 unseen transmitters. Evaluation and reserve remain sealed. The coordinator authorized a follow-up using the declared dataset material interval inside the fit and a physically bounded finite inclusion proposal, with a bounds-only raw control.

The [independent comparison](results_classical_development.md) reproduced all 192 v1/v2 primary scores. April had the lowest mean image error, 0.3931 clean and 0.3920 at 5%. April minus v2 raw was −0.070 (−0.282 to 0.133) and −0.057 (−0.248 to 0.116), respectively. Its mean unused-view field errors were 0.1742 and 0.1739. The classical Born iteration minus v2 raw image error was 0.208 (−0.015 to 0.408) clean and 0.230 (0.022 to 0.415) at 5%. On unused views the classical-minus-raw intervals were positive in both conditions. Worst agreement between the common truth-forward solver and the release was 2.79e-6 across 256 development case/transmitter pairs. [Paired evidence, timings and failures](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/)
