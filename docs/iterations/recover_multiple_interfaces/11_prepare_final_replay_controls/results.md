# Verify the two BEM-free replay controls

Both controls selected the map with the smallest independently recorded TX0 residual on every original16 observation. All 64 output maps matched the chosen candidate byte for byte. This checks the selector arithmetic before W6 opens an independent comparison. [Per-selection checks](../../../../results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/original16/checks.json)

On 1 December 2026 we reused the saved April, independent BIM and October predictions for the original 16 scenes under clean and stored 5% noise. Each call used one CPU thread and all 32 TX0 rows. The pair used two replays and the pool three. The source predictors ran zero times during this check.

| Condition | Control | April choices | BIM choices | October choices | Mean charged seconds | Mean selector seconds | Forward solves over 16 |
|---|---|---:|---:|---:|---:|---:|---:|
| Clean | April + BIM | 11 | 5 | — | 0.272 | 0.048 | 32 |
| Clean | April + BIM + October | 10 | 5 | 1 | 0.393 | 0.051 | 48 |
| Stored 5% | April + BIM | 13 | 3 | — | 0.273 | 0.049 | 32 |
| Stored 5% | April + BIM + October | 13 | 3 | 0 | 0.394 | 0.052 | 48 |

October replaced April once, on clean c0925. Its inclusion left all 16 noisy choices unchanged. None of the 160 candidate replays failed or produced a tied minimum. On 96 distinct candidate maps, the largest absolute difference from the independently saved measured-row residual was 4.72e−16. The 64 repeated residuals for April and BIM matched exactly across the two pool calls. [Group totals and failures](../../../../results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/original16/summary.json)

Charged seconds include each required source prediction's original clock plus measured selection time. The 64 CLI calls themselves took 55.95 s in total, including fresh process startup. The original October cohort had separate one-time setup of 0.091 s clean and 0.060 s noisy. Final runs report the new single-input source clocks, including their setup. [Source timing scopes](../../../../results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/original16/provenance.json) · [CLI calls](../../../../results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/original16/calls.json)

## Reproducibility

The protocol was published at `429813179` before original16 replay. The selector source is `d371b997f`. Eighteen manufactured checks covered exact ties, failed replays, invalid inputs, clipping and a distinct October winner. In the triple pool the separately saved clipped October map retains its native-grid bytes and its original prediction plus preparation cost. [Control code](../../../../experiments/reconstruct_single_view/candidate_selector.py) · [Manufactured checks](../../../../experiments/reconstruct_single_view/test_candidate_selector.py)

The direct packaging CLI at `1f287fc6f` produced four outputs from one April inference and one bounded fit on the manufactured observation. Its recorded package time was 18.332 s, including the two forward replays for the finalist. The raw float32 April file passed both independent-candidate and historical cache checks. Its clipped map matched exactly and the selected image reproduced the frozen reference. [Published package check](../../../../results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/validation/package_direct_selector.json) · [Packaging CLI](../../../../experiments/reconstruct_single_view/package_direct_selector.py)

For clean and noisy cases W6 will compare the April–bounded_raw selector with each individual endpoint and both BEM-free controls under the same scoring rule. Original16 supplied the arithmetic check only. W6 retains independent case custody and final scoring. [Method lock and commands](run_final_comparison.md) · [Protocol](plan.md) · [Activity 10 decision](../10_test_local_contrast_updates/results.md)
