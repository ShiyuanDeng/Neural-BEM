# Independent classical baseline and paired development scores

On the stored 5% rows, v2 raw reduced mean contrast error versus the classical Born iterative method by 0.230, with a paired 95% interval of [0.022, 0.415]. The clean difference was 0.208 [−0.015, 0.408]. The image-error intervals against both learned baselines spanned zero.

April had the lowest mean contrast error, 0.393 clean and 0.392 noisy, and the lowest mean unused-view error, 0.174 in each condition. V2 raw had slightly lower measured-row errors than April in both conditions.

The unseen-transmitter field errors favored v2 raw over classical in both conditions. The measured-row and image comparisons had different outcomes. These 16 development cases include deliberately chosen structures. [Paired case differences](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/paired_per_case.csv)

## Reconstruction and costs

On 1 December 2026, all 32 fresh CPU processes completed ten updates of the installed 2025 eispy2d BornIterativeMethod using its LeastSquares solver. I fixed its cutoff at 0.05 and used real contrast bounded to [0, 0.5] during each update. The source pins, settings and both input manifests were published before the first reconstruction. [Settings](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/classical/settings.json)

Every inversion started in homogeneous background with one source and all 32 stored receiver values. The native FFT forward used 60–164 GMRES inner iterations across ten solves per case. Times ranged from 0.103 to 0.133 s including observation checks, geometry construction and inversion. Peak process RSS was 0.222–0.223 GiB. No classical run failed.

The pixel comparator uses the generator's 64 × 64 discretization and the public material range. The v1 and v2 boundary reconstructions allowed material above 1.5. The networks use weights trained on the cylinder generator with 5% noise. Times reflect each runner's recorded CPU work. April rebuilt the model and operators per case. October shared setup across each 16-case cohort.

## Scores on the same observations

Each entry gives the mean of 16 cases. Image error is relative to the norm of the true contrast. Measured-row error compares the common forward prediction with the stored clean or noisy observation. Unused-view error compares all 15 other clean transmitter columns jointly by their Frobenius norm. Seconds are mean reconstruction times. [Per-case scores and timings](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/per_case.csv)

| Condition | Method | Contrast error | Measured row | Unused 15 | Seconds |
|---|---|---:|---:|---:|---:|
| Clean | Classical BIM | 0.6703 | 0.1935 | 0.4734 | 0.1154 |
| Clean | April | 0.3931 | 0.1260 | 0.1742 | 0.1086 |
| Clean | October | 0.4882 | 0.2229 | 0.2918 | 0.1172 |
| Clean | v1 one | 0.5965 | 0.2969 | 0.4010 | 2.1640 |
| Clean | v1 raw | 0.5305 | 0.2469 | 0.3458 | 8.5001 |
| Clean | v1 projected | 0.5305 | 0.2469 | 0.3458 | 8.2558 |
| Clean | v2 one | 0.6279 | 0.2206 | 0.3860 | 2.3716 |
| Clean | v2 raw | 0.4627 | 0.1253 | 0.2261 | 11.8522 |
| Clean | v2 projected | 0.4650 | 0.1246 | 0.2272 | 11.8676 |
| 5% | Classical BIM | 0.6791 | 0.2080 | 0.4819 | 0.1165 |
| 5% | April | 0.3920 | 0.1322 | 0.1739 | 0.1078 |
| 5% | October | 0.4945 | 0.2314 | 0.2986 | 0.1182 |
| 5% | v1 one | 0.6258 | 0.3594 | 0.4505 | 2.2097 |
| 5% | v1 raw | 0.5557 | 0.3088 | 0.3845 | 8.0766 |
| 5% | v1 projected | 0.5557 | 0.3088 | 0.3845 | 8.0789 |
| 5% | v2 one | 0.6236 | 0.2330 | 0.3901 | 2.4060 |
| 5% | v2 raw | 0.4488 | 0.1273 | 0.2223 | 11.6472 |
| 5% | v2 projected | 0.4809 | 0.1491 | 0.2604 | 10.6023 |

## Paired development differences

Values are mean comparator error minus v2 raw error, with the percentile 95% interval from 10,000 paired draws at seed 20261201. Positive differences favor v2 raw. Both conditions use the same case ordering. [All arms, medians, win counts and paired intervals](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/summary.json)

| Condition | Comparator | Contrast error | Measured row | Unused 15 |
|---|---|---:|---:|---:|
| Clean | Classical BIM | 0.208 [-0.015, 0.408] | 0.068 [-0.035, 0.161] | 0.247 [0.077, 0.395] |
| Clean | April | -0.070 [-0.282, 0.133] | 0.001 [-0.088, 0.079] | -0.052 [-0.214, 0.091] |
| Clean | October | 0.025 [-0.189, 0.230] | 0.098 [-0.002, 0.193] | 0.066 [-0.099, 0.219] |
| Clean | v1 raw | 0.068 [-0.057, 0.203] | 0.122 [0.026, 0.250] | 0.120 [0.030, 0.222] |
| 5% | Classical BIM | 0.230 [0.022, 0.415] | 0.081 [-0.008, 0.159] | 0.260 [0.084, 0.407] |
| 5% | April | -0.057 [-0.248, 0.116] | 0.005 [-0.074, 0.071] | -0.048 [-0.206, 0.086] |
| 5% | October | 0.046 [-0.141, 0.222] | 0.104 [0.023, 0.181] | 0.076 [-0.082, 0.222] |
| 5% | v1 raw | 0.107 [-0.017, 0.253] | 0.181 [0.058, 0.339] | 0.162 [0.039, 0.312] |

## Independent checks and limits

The four designated clean cases matched the preliminary scores exactly on all 12 images for contrast error, release RRMSE, PSNR and SSIM. Across both conditions all 96 v1 and all 96 v2 primary scores matched their owners' separate calculations exactly. [Parity receipts](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/paired/parity.json)

The scorer alone opened the development truth exports. The common forward model reproduced the released clean TX0 row to at most 1.93e−6 relative error, the joint unused 15 to 2.01e−6, and each individual source to 2.79e−6. The measured noisy row includes the stored noise realization. The machine-readable records also score TX0 against its clean reference in both conditions.

The complex field convention uses the first-kind outgoing Hankel function and exp(−iωt). Physical y decreases down the map. Release vectors advance in y first, then x. The separate fabricated two-inclusion check agreed with a dense direct solve to 9.82e−8 on the receiver row. No sign, scale or axis correction was needed on published predictions. [Geometry samples and indexing](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/classical/operator_check.json)

The scorer checked each input SHA-256 and frozen prediction digest before using the image. Every expected prediction was available. Support counts use four-connected pixels strictly above half of each map's peak contrast. All release metrics, counts, support IoU and reconstruction work are retained per case. [Scorer](../../../../experiments/single_view_development_baselines/scoring.py) · [Plan](plan_classical_development.md)
