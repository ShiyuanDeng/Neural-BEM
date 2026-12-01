# Original16 replay-selection arithmetic

On 1 December 2026 both controls ran once on every original16 clean and stored 5% observation. All 64 outputs matched the independently selected float64 candidate byte for byte. All 32 separately returned clipped October maps also matched. Every attempted replay succeeded. Every comparison had a unique minimum. This check used saved source predictions and measured TX0 residuals only. [Protocol](../../../../docs/iterations/recover_multiple_interfaces/11_prepare_final_replay_controls/plan.md) · [Machine-readable totals](summary.json)

| Inputs | Pool | April selected | BIM selected | October selected | Matching selected maps | Largest absolute residual difference |
|---|---|---:|---:|---:|---:|---:|
| Clean | April + BIM | 11 | 5 | — | 16/16 | 1.39e−16 |
| Clean | April + BIM + October | 10 | 5 | 1 | 16/16 | 4.72e−16 |
| 5% | April + BIM | 13 | 3 | — | 16/16 | 1.11e−16 |
| 5% | April + BIM + October | 13 | 3 | 0 | 16/16 | 2.22e−16 |

The additional candidate changed the selection only on clean `c0925`. Its all-32-row relative residuals were 0.172816 for clipped April, 0.273306 for BIM and 0.163661 for clipped October. These values compare agreement with the measured field. [Per-selection residuals, individual byte checks and costs](checks.json)

## What was checked

Both controls used the identical frozen input and endpoint files. The checker compared each of 160 all-receiver residuals with the independently saved activity 08 measured-field score for the same input and map. The worst differences over the 32 distinct observations were 9.71e−17 for clipped April, 1.39e−16 for BIM and 4.72e−16 for clipped October. All 64 common residuals were exactly equal between the pair and triple. Every required historical comparison was available. [Saved field scores](../../2026-12-01_single_view_development_baselines/scores/activity08/paired/per_case.csv) · [Saved clipped-map hashes](../../2026-12-01_single_view_development_baselines/scores/activity08/clipping_per_case.csv)

For each selection the checker converted the source arrays to float64, clipped April and October to [1, 1.5], and computed the first minimum in April, BIM, October order. It checked the complete returned 64 × 64 map against the winner's C-order bytes. The minimum from the earlier field scores also produced the same winner in all 64 calls. P6 reported 18 passing manufactured tests on the pinned source, including exact ties, partial failure and all-replays-failed fallback. [Manufactured checks](../../../../experiments/reconstruct_single_view/test_candidate_selector.py) · [Provenance and manifest hashes](provenance.json)

## Compute

All entries below are seconds summed over 16 cases. Source times are the original NPZ costs for every eligible predictor, including losing candidates. Selector time includes map verification and preparation, operator setup, both or all three replay attempts and selection. The replay column is included in selector time. Charged time is the sum of source and selector times.

| Inputs | Pool | Original April | Original BIM | Original October | Operator setup | Replay | Selector | Charged |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Clean | April + BIM | 1.73724 | 1.84605 | — | 0.35697 | 0.09676 | 0.77045 | 4.35374 |
| Clean | April + BIM + October | 1.73724 | 1.84605 | 1.87576 | 0.36371 | 0.14480 | 0.82366 | 6.28270 |
| 5% | April + BIM | 1.72533 | 1.86434 | — | 0.36442 | 0.09770 | 0.77752 | 4.36718 |
| 5% | April + BIM + October | 1.72533 | 1.86434 | 1.89088 | 0.35517 | 0.14418 | 0.82413 | 6.30467 |

The verification launched zero predictors. The 64 independent CLI calls took 55.98 s end to end, including process startup and writing files. Their selector functions took 3.196 s, including 0.483 s for 160 forward replays and 1,681 GMRES inner iterations. Peak recorded RSS was 0.6343 GiB. Independent arithmetic verification took 0.096 s. [Call ledger](calls.json)

April's original case time included model and operator setup. BIM's included input checks, operator construction and solving. October's original case time included input checks, coordinate features and prediction. Its separately recorded shared setup was 0.09084 s for clean and 0.05980 s for 5%. The standalone clipped October files charged original October plus actual conversion and clipping, totaling 1.87589 s and 1.89101 s respectively.

## Reproduce the checks

Each `{clean,noise05}/<case_id>/{april_bim,april_bim_october}/` directory contains `result.json` and `prediction.npz`. The three-candidate directories also contain `october_clipped.npz`. Run the following from the repository root to verify the frozen files. The `check` stage reads the existing outputs. The `generate` stage requires a new output directory and runs the 64 CLI selections. [Verification script](../../../../experiments/reconstruct_single_view/verify_original16_pool.py)

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
/home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.reconstruct_single_view.verify_original16_pool \
    check --selector-commit d371b997f93fb781000232c682927ddcc600ee1f
```
