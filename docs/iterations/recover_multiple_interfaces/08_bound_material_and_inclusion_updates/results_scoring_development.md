# Independent development scores for the bounded comparison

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
