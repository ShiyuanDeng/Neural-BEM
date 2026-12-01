# Score the bounded arms and same-prior learned controls

Written on 1 December 2026 after closing activity 07, before postprocessing or scoring activity 08. The investigator authorized the two clipped network controls and will release both v3 development freezes. The dataset bounds, [activity plan](plan.md), cases, stored observations and image/field metrics were already fixed.

## Settings and comparisons

For each frozen April and October native map apply NumPy clip to [1, 1.5] in float64, on CPU, once. Retain each original NPZ digest and score. Record the number of changed pixels, the result's float64 byte hash, original reconstruction seconds, time for the clip itself and their sum. Timing excludes previous scoring I/O and the forward score. All other primary and secondary metrics use the activity 07 definitions.

Score each of the 96 bounded_raw, feasible_point and feasible_disk endpoints only after both v3 manifests are published and investigator-codex releases them. Compare all three arms with raw v2, original and clipped April and October, and classical BIM. Compare point with bounded_raw and disk with point. Within networks also pair original and clipped. Keep clean and stored 5% separate and use 10,000 paired draws, seed 20261201. Include image, measured-field and unused-field errors, time, failures and per-case support counts.

## Budget, commands and output

Two postprocessing/score runs across the 32 frozen images of each network; one independent score pass over 96 v3 endpoints. The same 16 development truth exports are available only to scoring. Original release models are never rerun. A missing or unreadable map with a frozen failure receipt receives the homogeneous background score. A freeze inconsistency must be resolved before scoring.

Run EMNerf Python from the repository root. After each score run publish its receipt under the shared lock. The commands use the existing independent scorer.

```bash
D=experiments/single_view_development_baselines
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY "$D/scoring.py" april --clip-to-public-range --freeze-commit 017813565
$PY "$D/scoring.py" october --clip-to-public-range --freeze-commit 30f3909ca
$PY "$D/scoring.py" v3 --freeze-commit BOTH_COHORTS_COMMIT
$PY "$D/scoring_activity08.py"
```

Outputs go to the assigned baseline scores/activity08/ folder under results/multiple_interfaces/2026-12-01_single_view_development_baselines/. The report is results_scoring_development.md. Completion requires 16 same-input pairs per comparison and retention of the original activity 07 scores.
