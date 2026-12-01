# Independent development scores for the bounded comparison

All three v3 arms reduced mean contrast error against classical Born iteration in both conditions, with positive paired 95% intervals. Every primary interval against the original or clipped April and October networks included zero. These conclusions apply to the 16 fixed development cases.

At 5% noise, bounding the raw material fit reduced mean contrast error from 0.4488 to 0.3608 and unused-view field error from 0.2223 to 0.1660. The measured-row difference was 0.0027 and its interval included zero. Clean improvements had intervals spanning zero.

The feasible point and bounded raw arms agreed to less than 6e−8 in mean contrast error. Using the finite disk in place of the point raised noisy image error by 0.0731 [0.00069, 0.18583] and noisy unused-view error by 0.0577 [0.00031, 0.14872]. Their measured-row difference had an interval spanning zero.

## Public-range controls

On 1 December 2026 the scorer applied one deterministic NumPy clip to each frozen April and October image using [1, 1.5]. All 64 images scored successfully. Each method used the exact input and prediction digests from activity 07. [Original results](../07_compare_budgeted_endpoints/results_classical_development.md) · [Scoring plan](plan_scoring_development.md)

Each error below is a mean over 16 cases. The measured target is the actual observation, including its stored noise. The unused-view target is the clean field from the 15 other transmitters. The clip time is the median of one timed float64 array clip per case on CPU. [Per-case changed pixels, costs and differences](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/clipping_per_case.csv)

| Condition | Frozen network | Images changed | Contrast error after clip | Measured field | Unused 15 | Clip time (µs) |
|---|---|---:|---:|---:|---:|---:|
| Clean | April | 2/16 | 0.39053 | 0.12430 | 0.17141 | 9.27 |
| 5% | April | 2/16 | 0.38910 | 0.13024 | 0.17072 | 8.80 |
| Clean | October | 4/16 | 0.48813 | 0.22289 | 0.29184 | 9.72 |
| 5% | October | 3/16 | 0.49447 | 0.23139 | 0.29860 | 9.19 |

April's mean contrast error fell by 0.002585 clean and 0.002856 noisy. Across the 16 maps, clipping changed 346 and 364 above-bound pixels respectively. For October it changed 20 pixels clean and 14 noisy. Its mean contrast-error reductions were 0.0000245 and 0.000000272. [Paired clipping intervals](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/clipping_summary.json)

The per-case total combines recorded reconstruction time with the measured clip time. The scorer applied the existing common forward to the resulting permittivity map. Model setup and inference were reused from the original runs. [April receipts](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/april_clipped.json) · [October receipts](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/october_clipped.json)

## Frozen bounded reconstructions

On 1 December 2026 the independent scorer checked both published v3 manifests against the development input hashes. The clean freeze was `dd13f5e53` and the noisy freeze was `2f59e73e2`. All 96 independent primary errors matched the method owner’s scores exactly. Times below are median reconstruction seconds. Errors are means over 16 cases. [All case scores and costs](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/paired/per_case.csv)

| Condition | Method | Contrast error | Measured field | Unused 15 | Median seconds |
|---|---|---:|---:|---:|---:|
| Clean | Raw v2 | 0.4627 | 0.1253 | 0.2261 | 11.1813 |
| Clean | Bounded raw v3 | 0.3832 | 0.1253 | 0.2015 | 10.4186 |
| Clean | Feasible point v3 | 0.3832 | 0.1253 | 0.2015 | 10.4564 |
| Clean | Feasible disk v3 | 0.3745 | 0.1233 | 0.1965 | 11.2138 |
| Clean | April original | 0.3931 | 0.1260 | 0.1742 | 0.1066 |
| Clean | April clipped | 0.3905 | 0.1243 | 0.1714 | 0.1066 |
| Clean | October original | 0.4882 | 0.2229 | 0.2918 | 0.1119 |
| Clean | October clipped | 0.4881 | 0.2229 | 0.2918 | 0.1119 |
| Clean | Classical BIM | 0.6703 | 0.1935 | 0.4734 | 0.1132 |
| 5% | Raw v2 | 0.4488 | 0.1273 | 0.2223 | 8.0370 |
| 5% | Bounded raw v3 | 0.3608 | 0.1246 | 0.1660 | 11.4256 |
| 5% | Feasible point v3 | 0.3608 | 0.1246 | 0.1660 | 10.8358 |
| 5% | Feasible disk v3 | 0.4339 | 0.1262 | 0.2237 | 10.8932 |
| 5% | April original | 0.3920 | 0.1322 | 0.1739 | 0.1072 |
| 5% | April clipped | 0.3891 | 0.1302 | 0.1707 | 0.1072 |
| 5% | October original | 0.4945 | 0.2314 | 0.2986 | 0.1109 |
| 5% | October clipped | 0.4945 | 0.2314 | 0.2986 | 0.1109 |
| 5% | Classical BIM | 0.6791 | 0.2080 | 0.4819 | 0.1165 |

## Differences on the same cases

Positive differences favor the candidate. Brackets give the 95% percentile interval from 10,000 resamples of the 16 paired cases. Intervals describe this development cohort. [Full paired results](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/paired/summary.json) · [Per-case differences](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/paired/paired_per_case.csv)

| Condition | Comparator | Candidate | Contrast | Measured field | Unused 15 |
|---|---|---|---:|---:|---:|
| Clean | Raw v2 | Bounded raw v3 | 0.079 [-0.015, 0.191] | -2.9e-05 [-0.013, 0.013] | 0.025 [-0.012, 0.069] |
| Clean | Bounded raw v3 | Feasible point v3 | 5.3e-08 [-1.1e-07, 2.7e-07] | 3.7e-07 [-2e-10, 1.1e-06] | 3.6e-07 [-1.2e-08, 1.1e-06] |
| Clean | Feasible point v3 | Feasible disk v3 | 0.009 [-0.001, 0.028] | 0.002 [-0.00015, 0.006] | 0.005 [-0.001, 0.016] |
| Clean | April clipped | Feasible disk v3 | 0.016 [-0.139, 0.157] | 0.001 [-0.085, 0.074] | -0.025 [-0.178, 0.100] |
| Clean | October clipped | Feasible disk v3 | 0.114 [-0.037, 0.263] | 0.100 [0.002, 0.193] | 0.095 [-0.057, 0.236] |
| Clean | Classical BIM | Feasible disk v3 | 0.296 [0.138, 0.439] | 0.070 [-0.031, 0.161] | 0.277 [0.120, 0.408] |
| 5% | Raw v2 | Bounded raw v3 | 0.088 [0.015, 0.189] | 0.003 [-0.00018, 0.006] | 0.056 [0.007, 0.119] |
| 5% | Bounded raw v3 | Feasible point v3 | 2.2e-08 [-2.1e-09, 6.1e-08] | 2.3e-09 [-9e-10, 7.1e-09] | 1.3e-08 [-3.1e-09, 3.9e-08] |
| 5% | Feasible point v3 | Feasible disk v3 | -0.073 [-0.186, -0.001] | -0.002 [-0.018, 0.013] | -0.058 [-0.149, -0.00031] |
| 5% | April clipped | Feasible disk v3 | -0.045 [-0.225, 0.118] | 0.004 [-0.074, 0.068] | -0.053 [-0.208, 0.082] |
| 5% | October clipped | Feasible disk v3 | 0.061 [-0.120, 0.230] | 0.105 [0.023, 0.182] | 0.075 [-0.083, 0.222] |
| 5% | Classical BIM | Feasible disk v3 | 0.245 [0.066, 0.409] | 0.082 [-0.008, 0.161] | 0.258 [0.098, 0.397] |


## Every external comparator against each v3 arm

Cells give mean paired contrast-error difference with its 95% interval. A positive difference favors the column's v3 arm. The corresponding measured-row, unused-view and wall-time differences for each of these same pairs are in the linked paired tables.

| Condition | Comparator | Bounded raw | Feasible point | Feasible disk |
|---|---|---:|---:|---:|
| Clean | Classical BIM | 0.287 [0.128, 0.435] | 0.287 [0.128, 0.435] | 0.296 [0.138, 0.439] |
| Clean | April original | 0.010 [-0.149, 0.155] | 0.010 [-0.149, 0.155] | 0.019 [-0.137, 0.160] |
| Clean | April clipped | 0.007 [-0.150, 0.151] | 0.007 [-0.150, 0.151] | 0.016 [-0.139, 0.157] |
| Clean | October original | 0.105 [-0.050, 0.259] | 0.105 [-0.050, 0.259] | 0.114 [-0.037, 0.263] |
| Clean | October clipped | 0.105 [-0.050, 0.259] | 0.105 [-0.050, 0.259] | 0.114 [-0.037, 0.263] |
| 5% | Classical BIM | 0.318 [0.168, 0.451] | 0.318 [0.168, 0.451] | 0.245 [0.066, 0.409] |
| 5% | April original | 0.031 [-0.109, 0.155] | 0.031 [-0.109, 0.155] | -0.042 [-0.223, 0.123] |
| 5% | April clipped | 0.028 [-0.112, 0.151] | 0.028 [-0.112, 0.151] | -0.045 [-0.225, 0.118] |
| 5% | October original | 0.134 [-0.003, 0.262] | 0.134 [-0.003, 0.262] | 0.061 [-0.120, 0.230] |
| 5% | October clipped | 0.134 [-0.003, 0.262] | 0.134 [-0.003, 0.262] | 0.061 [-0.120, 0.230] |

At the half-peak support threshold, bounded raw and feasible point undercounted three clean and two noisy cases each. Neither overcounted. Feasible disk undercounted three and overcounted one in each condition. Mean charged work was 396 / 392 units for bounded raw, 393 / 388 for point, and 400 / 379 for disk (clean / noisy).

Across all 96 v3 runs the failure count was 0. There were 0 background-only outputs. Returned permittivities ranged from 1.000000 to 1.500000. The maximum truth-forward error over the 16 sources of every case was 2.79e-06. [V3 per-case work, support counts and field checks](../../../../results/multiple_interfaces/2026-12-01_single_view_development_baselines/scores/activity08/v3.json)
