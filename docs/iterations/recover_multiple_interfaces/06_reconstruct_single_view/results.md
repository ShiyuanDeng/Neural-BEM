# Single-transmitter development reconstructions

The method returned a positive permittivity image for every case. Allowing additional interfaces reduced mean contrast error from 0.597 to 0.531 on clean data and from 0.626 to 0.556 at 5% noise. Projecting off the fitted shape and material tangent gave essentially the same errors as raw matching. This development test did not establish an advantage for projection or superiority over an external baseline. [Per-case ablations](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/scores/development_v1_codex_ablations.json)

## Data and settings

We ran all three arms on the 16 fixed development cases in both conditions on 1 December 2026, 03:48–03:56 UTC. The method used transmitter 0 at (3, 0) m, 32 native receivers and 0.4 GHz. The clean arm used the released scattered fields. Claude generated the paired 5% arrays once using the release-style power convention. Inference used no other transmitter, truth, class label or noise-power metadata. [Inputs, split, noise and metrics](plan_inputs_baselines_scoring.md)

Every trajectory started with a homogeneous centred box. It used 24 receivers to fit and propose, two interleaved groups of four receivers to confirm additions, and all 32 rows for the final refit. Each candidate used 64-node nodal BEM, a band-1 warm-up, band-2 shape updates and positive free materials. All three arms used the settings in the [frozen method plan](plan.md). The two multi-interface arms could propose up to three interfaces. A failed candidate retained the last eligible scene.

The 96 runs used CPU with one BLAS thread per process. The remaining cases after the first four clean scenes ran in up to five concurrent processes. Wall times below describe this run. The [clean](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/development_v1/frozen.json) and [noisy](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/development_noise05_v1/frozen.json) manifests pin every input, method version, image and receipt. Their pushes were `ce0bc153c` and `7e7a7be98`. The method reference was `1cce6b8af`.

## Development results

Contrast error measures image error relative to the norm of the true contrast. Returning homogeneous background gives 1. Scores below use all cases, including background returns. Each cell was reconstructed once. The four preliminary clean cases (12 arm scores) exactly reproduce Claude's independent calculation. [First-four records](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/scores/development_v1_first_four_preliminary.json)

| Input | Method | Mean error | Median error | Background returns | Capped proposals | Capped final refits | Median time (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| Clean | One interface | 0.596524 | 0.587014 | 2 | 2 | 0 | 2.37 |
| Clean | Raw matching | 0.530548 | 0.549763 | 2 | 14 | 1 | 7.28 |
| Clean | Projected matching | 0.530520 | 0.549763 | 2 | 12 | 1 | 7.37 |
| 5% | One interface | 0.625838 | 0.652431 | 3 | 3 | 0 | 2.24 |
| 5% | Raw matching | 0.555735 | 0.555531 | 3 | 14 | 1 | 7.03 |
| 5% | Projected matching | 0.555735 | 0.555531 | 3 | 10 | 1 | 6.90 |

Mean paired error reduction for projected versus raw was 0.0000283 clean and 0.000000031 at 5%. Both descriptive paired intervals included zero. These 16 cases include deliberately selected structures. Independent sample claims require the sealed evaluation cohort and named external comparators.

At the prespecified half-peak contrast threshold, eight truth images had one connected support component and eight had multiple. Neither multi-interface arm added a spurious separate component to any of those eight single-component cases. Both arms undercounted 7/8 multi-component cases clean and 6/8 noisy. These pixel counts use edge-connected support and can hide weak objects or internal material boundaries. [Per-case counts](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/scores/development_v1_codex_ablations.json)

## Where progress stopped

In the first four clean cases, all eight multi-interface trajectories reached the work cap on an addition despite passing its endpoint geometry checks. Case 2's second projected fit reached 0.00448 relative training error at a valid two-interface endpoint. The completed-only rule returned one interface and a contrast error of 0.570. In case 3, the third projected candidate reduced relative training error from 0.09313 to 0.08553 on its final accepted move. The cap prevented its receiver confirmation. [Case 2 trials](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/development_v1/c0002/projected/trajectory/update_2/result.json) · [Case 3 trials](../../../../results/multiple_interfaces/2026-12-01_reconstruct_single_view/development_v1/c0003/projected/trajectory/update_3/result.json)

[Activity 07](../07_compare_budgeted_endpoints/plan.md) tests whether offering valid capped endpoints to the same receiver checks improves the images. The method, classical baseline and learned model still require a matched independent comparison. The 24 evaluation and 24 reserve cases remain sealed.
