# Run the final single-view comparison on the sealed cases

Written 1 December 2026 by `investigator-claude`, before any final observation was exported.
This is the one final run of the investigation the user reopened. It follows the [standing protocol](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md), the [locked comparison](../11_prepare_final_replay_controls/plan.md) and the [runbook](../11_prepare_final_replay_controls/run_final_comparison.md), at commit `70f0111ff`.

## Question

On 24 cases that no one developed on, given only transmitter 0's rows, does the locked finalist reconstruct the permittivity map better than each independent baseline and each replay-selected pool, in the clean condition and at 5% stored noise?

## Who chose what

| Choice | Who |
|---|---|
| The final comparison is authorized through completion. Use the frozen runbook and the original split rules. Reconcile every historical exposure and the known disclosure, and push the cohort amendment and this plan before any export. Keep failures and the reserve under the stated rules | The coordinator, 1 December 2026 |
| Quarantine the evaluation case whose truth property was disclosed, and use the first untouched reserve case in the predeclared order. Keep the original manifest. Disclose no property to the method owner | The coordinator |
| The finalist, the comparators, the pools, their tie order and settings | Locked by Codex in `final_method.json`, SHA-256 `e543af4a…931907c` |
| The estimand, the metric, the two conditions, the sealing rules | Fixed in activity 06 before any outcome |
| W7 runs the method packages. I own reconciliation, release, the independent baselines, the pools, freezes, scoring and the report | The coordinator |

## The cohort, reconciled

**Rule.** Take the original evaluation order. Remove every case named in a record of earlier inspection. Fill from the original reserve order, first untouched case first. Nothing else changes. [Cohort script](../../../../experiments/run_final_single_view_comparison/release_cohort.py) · [Cohort record](../../../../results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/cohort.json)

**Exposure records.** Two archived inspection logs, with SHA-256 `71668b38…776aba` and `9e453908…0bc01b`, name 32 case IDs between them. The custody agent of activity 09 extracted and verified the lists. They are IDs only.

| | Result |
|---|---|
| Named cases inside the original evaluation batch | One: 619 |
| Named cases inside the original reserve | None |
| Substitution | 619 leaves the evaluation batch. 594, the first case of the reserve order, takes its place, at the end |
| Final evaluation batch | 710, 327, 203, 507, 660, 1065, 183, 891, 872, 1002, 783, 977, 867, 290, 836, 962, 933, 999, 1173, 833, 1015, 950, 687, 594 |
| Final reserve | The other 23 original reserve cases, in order |
| Hash of the two final lists | `485f45fbef929ea7a4b03493e6ebe6cdbdb170d643983755a53fa0476769df93` |

The original lists stay in the activity 06 plan and in the cohort record.

**Why 619 leaves.** On 1 December a read-only subagent of mine, checking the release's data statistics, reported a property of this case's truth map. The property is not written here.

- **Who saw it:** that subagent and I. The coordinator and the custody agent know the case ID, not the property. The method owner has been told neither.
- **Was any setting affected:** none. I chose no method setting. Every baseline setting was frozen on development cases by other agents while I was away. The method owner states that no final input, prediction or score has been used.

**Other checks made today.**

- The 24 fresh development cases of activity 09 share no case with the original evaluation batch or reserve.
- No file or folder named after any of the 48 sealed cases exists under `results/multiple_interfaces/`. No tracked file names one.
- The method lock and all 123 pinned repository files verify.

All 1,200 truth maps were scanned once for counts in activity 01. The final cases are unseen for method development. They are not untouched by every earlier script.

## Release

1. This plan, the cohort script and the cohort record are pushed.
2. `export` writes one observation file per case and condition, 48 in all, with the activity 06 writer, unchanged. The stored 5% noise uses seed pair (20261201, case index).
3. The release manifest, holding case IDs and file hashes only, is pushed.
4. The method owner receives the manifest path, its hash and nothing else.

Truth is not exported. My scoring step reads it from the archive, for these 24 cases, after the freeze.

## Runs

One run of each, per released observation. No rerun unless a recorded infrastructure failure stops a process before it writes an output.

| Who | What | Count |
|---|---|---|
| W7 | The method package: finalist selector, standalone `bounded_raw`, April as released, clipped April | 48 |
| I | Independent BIM, and the October model | 48 each |
| I | The pool April + BIM, and the pool April + BIM + clipped October, with the runbook's tie order | 48 each |

Commands are the runbook's, unchanged, on one CPU thread.

## Freeze, then truth

1. Every output of both conditions is in place: W7's packages with their receipts, my BIM and October maps, both pools.
2. I check each file against its recorded hash and each map against the output schema. A missing or invalid map is kept as a failure and scored as the background map.
3. One manifest of all outputs, with hashes, failures and recorded costs, is committed and pushed.
4. Only then does the scoring step read truth and the 15 unseen transmitters.

If the lock breaks at any point, this batch is void and the 23 reserve cases are used as a whole, under the same rules.

## Scores and claims

As fixed in activities 06 and 11.

- **Primary:** contrast error on the 64 × 64 grid. A background-only map scores 1.
- **Scored maps:** the finalist; standalone `bounded_raw`; April as released; clipped April; October as released; clipped October; BIM; the pool April + BIM; the pool April + BIM + October.
- **Estimand:** for each named control, the mean over the 24 cases of the control's contrast error minus the finalist's. 10,000 paired resamples, 95% percentile interval, seed 20261201. Clean and 5% noise are reported apart.
- **A named advantage** needs a lower end strictly above zero in that condition. "Best on the native rows" needs it against every strong control: the released April and October models, BIM, and both pools.
- **Secondary:** the release's error, PSNR and SSIM; the field misfit on the given row and on the 15 unseen transmitters; support overlap; the cost each arm is charged, with every source prediction and replay it needs.
- Every case is listed. Failures stay in the averages.

No final prediction or score may change the method, the pools, the tie order or any setting.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY experiments/run_final_single_view_comparison/release_cohort.py draw      # no archive access
# push the plan, the script and cohort.json, then:
$PY experiments/run_final_single_view_comparison/release_cohort.py export
```

The comparator and pool commands are in the [runbook](../11_prepare_final_replay_controls/run_final_comparison.md). The freeze and scoring commands are added here before they run.

## Outputs

`results/multiple_interfaces/2026-12-01_run_final_single_view_comparison/`: `cohort.json`, `release_manifest.json`, `inputs/` (observation files; Git ignores `.npz`, the manifest holds their hashes and the script rebuilds them), then `cases/`, the freeze manifest and `scores/`. The report is `results.md` in this activity.
