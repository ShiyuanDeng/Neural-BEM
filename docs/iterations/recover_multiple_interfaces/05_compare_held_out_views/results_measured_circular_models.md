# Measured circular models: the core model predicts the held-out views better; the topology stays unresolved

**Headline verdict: unresolved.** The protocol fixed this before scoring: no defensible bound on the uncertainty of the held-out gains exists, and the control cannot qualify. What the run does show are predictive gains among three circular models. On `FoamDielIntTM` at 5 GHz, the model with a core predicts both held-out views with less than half the disk model's error. On the single rod, the model with a core predicts no better than the disk. The present control and margin leave the topology unresolved.

Runs on 1 December 2026 by `investigator-claude`, following the [measured protocol](plan_measured_circular_models.md). Endpoints were frozen and pushed before any held-out row was read. Codex's known-scene comparisons are in [results.md](results.md).

![Fitted circles, held-out errors, gains, and one held-out view](figures/measured_circular_models.png)

## What ran

| Step | Time (UTC) | Commit | What |
|---|---|---|---|
| Protocol | before any evaluation | `3a01c83ae`, tightened in `8a1879fc9`, clarified in `156cbf824` | See "Changes before evaluation" |
| 1. Incident field | 02:54 | `c7d7d09bb` | Layout rule, calibration, conjugation check; then the swapped-pair level from training rows |
| 2. Nine training fits | 02:54 | – | Training rows only. No held-out field value was parsed |
| 3. Freeze | – | `3af115f85` | Endpoints, checks and hashes pushed |
| 4. Scoring | 02:55 | `32a3b0635` | Every hash verified first, then the two held-out views of each target |

- Nine fits, as allowed: three models on each target, and three on the nested target from one training view. Each took under a second and at most 262 series tables, against a cap of 1,500.
- The 4 and 6 GHz refits did not run. They need qualified support, which this evidence cannot give.
- The code was tested on synthetic tables in the measured format before any real run: 19 tests pass. [Dry run](../../../../experiments/compare_measured_circular_models/test_pipeline_dry_run.py)

## Changes before evaluation

All three were made before any model met a measured row.

1. **The coordinator's pre-score check.** The headline needs a defensible same-acquisition bound, or it is unresolved. Swapped pairs feed a conditional reading only. The control qualifies a claim only by affirming the adequate disk under a defensible margin. The one-view comparison is descriptive.
2. **Bounds on a collapsed model.** The dry run showed that a core which shrinks to its smallest allowed size, on a rod with no core, was marked as a bound failure. A collapsed model is now checked only on the numbers of the family it collapsed to.
3. **Layout.** The CC-CSI driver places the 2005 antennas differently from the file labels. The protocol lets the incident field choose.

## Step 1: incident field and calibration

| | Nested target, 2005 | Control rod, 2001 |
|---|---|---|
| Row checks | Pass, 17,352 rows | Pass, 14,112 rows |
| Incident misfit at 5 GHz, `labels` rule | 2.28 | 2.21 |
| Incident misfit at 5 GHz, `cc_csi` rule | 2.12 | 2.15 |
| Rule used | `cc_csi` | `cc_csi`, the current reader |
| Without conjugation | 2.61 | 2.47 to 2.51 |

- **The layout choice is weak.** A misfit above 2 means a line source is a poor model of the horn across the arc. For the nested target `cc_csi` is the closer rule at all nine frequencies. For the rod it is closer at 1, 4 and 5 GHz and `labels` is closer at the other five.
- **One conjugation fits better than none** at every frequency, under both rules, in both files.
- **Calibration** is one complex factor per frequency for the 2005 file and one per source and frequency for the 2001 file, from the receiver opposite the source. Fixed before the fits.
- **Swapped pairs.** 11 pairs among the training views give σ = 2.9% of the field. Under the chosen rule they are **not** exact swaps: the two positions are 0.5° and 16 mm apart.

Not verified: the type of the two 2005 antennas, and which views were scanned in which direction. [Incident summary](../../../../results/multiple_interfaces/2026-12-01_compare_measured_circular_models/incident/summary.json)

## Steps 2 and 3: training fits, frozen

**Nested target, six training views, 5 GHz.** All three fits are clean.

| Model | Training residual | What it found |
|---|---|---|
| `disk` | 0.312 | Radius 26.8 mm, permittivity 2.58 |
| `centred_core` | 0.108 | Host radius 40.2 mm, 1.42. Core radius 15.8 mm, 3.26 |
| `offset_core` | 0.086 | Host radius 39.8 mm, 1.43. Core radius 15.6 mm, 3.29, 4.2 mm off centre |

The published target is a foam cylinder of radius 40 mm and permittivity 1.45 ± 0.15, with a rod of radius 15.5 mm and permittivity 3 ± 0.3, 5 mm off centre. The fits were given none of these numbers, only wide bounds. For the offset-core model both fitted permittivities lie within the published tolerances, both radii are within 0.2 mm of the published ones, and the offset is 4.2 mm against 5 mm.

**Control rod, six training views, 5 GHz.** The fits are **not clean**.

| Model | Training residual | What it found |
|---|---|---|
| `disk` | 0.258 | Radius 8.9 mm, permittivity 6.0: **on its upper bound** |
| `centred_core` | 0.258 | Collapsed to the disk |
| `offset_core` | 0.258 | Collapsed to the disk |

The published rod has radius 15 mm and permittivity 3. At one frequency the fit trades size against permittivity and runs into the bound. So the control fails its clean-fit check, whatever the gains say.

**Nested target, one training view.** `disk` 0.316, `centred_core` 0.081, `offset_core` 0.080. The core has radius 15.6 mm and permittivity 3.25. The fitted offset is 1 mm.

[Frozen endpoints](../../../../results/multiple_interfaces/2026-12-01_compare_measured_circular_models/fits/endpoints.json)

## Step 4: the two held-out views

Each entry is the relative error of a frozen model on one held-out view.

| | `disk` | `centred_core` | `offset_core` |
|---|---|---|---|
| Nested target, six training views | 0.327 and 0.289 | 0.141 and 0.119 | 0.095 and 0.077 |
| Nested target, one training view | 0.339 and 0.307 | 0.148 and 0.127 | 0.141 and 0.123 |
| Control rod | 0.264 and 0.259 | 0.264 and 0.259 | 0.266 and 0.257 |

Gains: the simpler model's error minus the richer one's.

| | Add a core | Move it off centre |
|---|---|---|
| Nested target, six training views | +0.186 and +0.170 | +0.046 and +0.042 |
| Nested target, one training view | +0.191 and +0.180 | +0.007 and +0.004 |
| Control rod | 0.000 and 0.000 | −0.003 and +0.002 |

[Scores](../../../../results/multiple_interfaces/2026-12-01_compare_measured_circular_models/scores/scores.json) · [Gains](../../../../results/multiple_interfaces/2026-12-01_compare_measured_circular_models/scores/gains.csv)

## The four readings

1. **Individual gains.** The tables above.
2. **Headline.** Unresolved for both targets. Codex's rule returns it with the reasons "missing uncertainty or minimum gain" and "control missing". This is the verdict.
3. **Conditional arithmetic, not a verdict.** If the antennas were the same type and σ were the whole uncertainty, the uncertainty of each gain would be 0.002 to 0.005. With a smallest worthwhile gain of 0.01, both gains clear on both views from six training views. From the one proxy training view the core's gain clears and the offset's does not. Even then the rule returns unresolved, because the control fits are not clean.
4. **Stress test on the control.** With zero uncertainty, no richer model gains more than 0.01 on both views of the rod. So this protocol did not invent a core on a rod that has none. That is a stress test passed, not a qualifying control.

## What the numbers say, and what they cannot

- **Among the three circular models, the core model predicts best by a wide margin.** It halves the disk model's held-out error at 5 GHz, and its fitted core matches the published rod in size and material without having been told. This is a predictive gain between models. It is not a topology claim: the present control and margin leave the topology unresolved.
- **The offset model predicts a little better again from six training views.** It gains 0.04 to 0.05 on each held-out view. From the one proxy training view, label 1, it gains 0.007 and 0.004, under the 0.01 that would count, and the fitted offset is 1 mm against 4 mm from six views. That is the result for this one view. Other views were not tried.
- **The held-out views are close to repeats.** The offset-core model leaves 0.086 on the training views and 0.095 and 0.077 on the held-out ones. The target is nearly round, as the peer review warned, so an error common to all views would pass this test unseen.
- **The floor is model error.** The best model still misses 8% to 10%. The swapped pairs put random error near 3%.
- **The control is silent, and flawed.** It shows no gain for a core. But its own disk is not the published rod: it is smaller and sits on the permittivity bound. A one-frequency fit does not pin the rod's size and material inside these bounds.

## Why the verdict cannot be more than unresolved today

| Missing | What would supply it |
|---|---|
| A bound on the uncertainty of the gains that covers systematic effects | Repeat measurements, or a verified antenna model. The swapped pairs are few, are not exact swaps under the chosen rule, and cannot see a common error |
| A qualifying control | A homogeneous target in the 2005 acquisition, or a control fit that is clean. Fitting the rod at several frequencies would likely separate its size from its material |
| The antenna type and the scan directions | The measurement record. Not checked in this work |
| A firm layout rule | The incident field barely separates the two rules |

Codex's known-scene comparisons ended the same way, for a different reason: every topology decision was unresolved, because rival fits ended on the clearance limit, including both richer fits on the known disk. My circular families cannot reach a clearance limit, since the core is held inside the disk by its bounds. The control here failed on a material bound instead. In both studies the true family predicted well and the rule still could not certify it. [Known-scene report](results.md)

## Limits

- Circular models only, one frequency, one target and one control. Nothing here speaks about free shapes.
- The one-view comparison trained on label 1, a proxy for the released SingleTX view. The mapping was not checked.
- Label 3 and label 6 were held out in the hope of covering both scan directions. That mapping is unknown.
- Each `disk` fit has a first stage at the file's lowest frequency. It is part of the fit, and declared.

## Evidence

- Outputs: [`results/multiple_interfaces/2026-12-01_compare_measured_circular_models/`](../../../../results/multiple_interfaces/2026-12-01_compare_measured_circular_models/): `incident/`, `fits/`, `scores/`.
- Code: [rows and layouts](../../../../experiments/compare_measured_circular_models/measured_rows.py) · [models](../../../../experiments/compare_measured_circular_models/circle_models.py) · [step 1](../../../../experiments/compare_measured_circular_models/prepare_incident.py) · [fits and freeze](../../../../experiments/compare_measured_circular_models/fit_training_views.py) · [scoring](../../../../experiments/compare_measured_circular_models/score_heldout_views.py) · [figure](../../../../experiments/compare_measured_circular_models/plot_measured_comparison.py)
- Decision code: [Codex's scorer](../../../../experiments/compare_interface_topologies/comparison.py), commit `89cd34762`, not edited.
- Commands: as in the [protocol](plan_measured_circular_models.md#commands).
