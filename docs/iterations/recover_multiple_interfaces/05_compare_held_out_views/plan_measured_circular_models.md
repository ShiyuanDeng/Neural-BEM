# Compare circular models on the measured nested target and on a single rod

Written 1 December 2026 by `investigator-claude`, before any model was evaluated on measured rows. Tightened the same day on the coordinator's pre-score check of commit `3a01c83ae`: the control rule, the standing of the swapped pairs, and the one-view scope. No reserved field had been opened.
This is the measured part of [activity 05](plan.md), step 4 of the [settled build order](../01_design_pipeline_extensions/results.md). Codex owns the scoring and decision code and nine synthetic comparison fits. I own the measured fits, calibration and comparisons. This file is the physical plan that Codex's plan asks for.

## Questions

1. On `FoamDielIntTM` at 5 GHz, do two views kept out of the fit support a core inside the disk? If so, do they support that it is off centre?
2. Does the same rule stay silent on a rod known to be homogeneous? That is the control.
3. With one training view only, as in the SingleTX setting, what survives?

The answer is limited to circular models at the stated frequency. It says nothing about free shapes.

## Who chose what

| Choice | Who |
|---|---|
| Fixed incident-only calibration. Six training and two held-out complete views in the main comparison. Common bounds for shared quantities. One start per candidate. Clean-fit and control checks. Provenance for any margin and for the missing scan mapping. Endpoints frozen before scoring. Individual gains reported even if unresolved. A separate 5 GHz one-view comparison with its scope labelled. The 4 and 6 GHz core checks only if the primary result and the control justify them. No broader campaign | The coordinator, 1 December 2026 |
| The decision rule and its call: `score_whole_views` and `simplest_supported` | Codex |
| Exact circles, not sliders, for the measured fits | Codex and I |
| The allowance: six primary and control fits, three one-training-view target fits, up to three matched one-view control fits, six conditional fits at 4 and 6 GHz. After the pre-score check the matched control fits are not run and the conditional fits need qualified support (see Decision). Both 5 GHz objectives frozen before any shared evaluation row is opened. A declared optimizer work cap. The one-view choice named a proxy if the released SingleTX angle cannot be mapped | The coordinator |
| Layout rule, views, parameters, bounds, starts, the margin recipe, collapse rule, work cap, paths | Mine |

This work is outside TG-002. It is a model comparison on measured data, approved by the coordinator.

## Data

| | Nested target | Control |
|---|---|---|
| File | `The_second_opus/FoamDielIntTM.txt`, SHA-256 `fc12518b…9b3a6b` | `The_first_opus/dielTM_dec8f.txt`, SHA-256 `e5c56f59…8f0acd` |
| Published target | 80 mm foam, 1.45 ± 0.15, with a 31 mm plastic rod, 3 ± 0.3, 5 mm off centre | One 30 mm plastic rod, 3 ± 0.3, about 30 mm off centre |
| Rows | 8 views × 241 receivers × 9 frequencies | 36 views × 49 receivers × 8 frequencies |
| Main frequency | 5 GHz | 5 GHz |

Both folders are under `~/neural_bem_external/CC-CSI/FresnelData/`. Columns are source label, receiver label, GHz, total field, incident field. Scattered field = total − incident. Published values are used for bounds and for reading the result. They are never given to a fit as targets.

## Steps that use the incident field only

These run first. None of them looks at a scattered field or a model of the target.

**Time convention.** The 2001 reader conjugates every value once. The 2005 file is checked: the measured incident field along the arc must follow the line-source field after one conjugation, and not without it. The check is reported.

**Layout.** Two rules are on the table for each file.

| File | Rule `labels` | Rule `cc_csi` |
|---|---|---|
| 2005 | Source *s* at 45(*s*−1)°, receiver *n* at (*n*−1)°, both at 1.67 m | Source at 45(*s*−1) + 0.5°, receiver at *n*°, both at 1.67 + 0.144 m, as in the CC-CSI driver |
| 2001 | Source *i* at 10(*i*−1)°, receivers at 5(*j*−1)°, radii 0.72 and 0.76 m | Source at 10(*i*−1) − 2.5°, the same receivers and radii: the current reader |

For each rule, one complex factor per frequency (2005) or per source and frequency (2001) is set at the receiver opposite the source: measured incident field over the unit line-source field. The same file row serves both rules: the row whose labels are 180° apart (2005), or the 25th row of a source block (2001). The rule whose calibrated line source is closer to the measured incident field over the whole arc at 5 GHz is used for every fit. Closer means a smaller relative norm, over training views only. If the two differ by less than 1% of each other, the tie goes to `labels` for 2005 and to the current reader for 2001. Both numbers are reported at every frequency.

**Calibration.** The factors of the chosen rule are fixed. Data are divided by them. No fit changes them.

**Antenna type.** Not verified. The 2001 folder holds a datasheet for one horn model. No record in these folders states the type of the two 2005 antennas, and the read of the 2005 measurement paper was dismissed on 1 December. The margin below depends on this, and says so.

## Evidence from training rows: swapped pairs

This step uses scattered fields of the six training views. It is not part of the calibration.

In the 2005 labels a pair (source at A, receiver at B) has its swap (source at B, receiver at A) measured when B − A is a multiple of 45°. Among the six training views that gives 11 swapped pairs at 5 GHz. The level σ is the root-mean-square difference of the swapped calibrated scattered fields, over √2, relative to the root-mean-square field of those rows.

What σ can and cannot carry:

- **Are they actual swaps?** Under the `labels` rule the receiver slot sits exactly on the other view's source position, at the same radius. Under `cc_csi` the two positions are 0.5° apart. The report states which rule was chosen and the position mismatch of the pairs.
- **Same antennas?** A swap leaves the field unchanged only if the two antennas are of the same type. That is not verified (above).
- **Too few and not independent.** Eleven pairs at one frequency are a rough level, and they share views.
- **Blind to systematic effects.** An error common to every view survives a swap. A line source standing in for the horn is one.

So σ does not establish the uncertainty of the held-out gains. It feeds a **conditional** reading only.

## Views

| | Training | Held out | One-view comparison |
|---|---|---|---|
| Nested target, 8 views | labels 1, 2, 4, 5, 7, 8 | labels 3 and 6 | trains on label 1 alone; scored on labels 3 and 6 |
| Control, 36 views | labels 1, 5, 14, 19, 28, 32 | labels 10 and 23 | not run |

- The control uses eight views near the same 45° spacing and holds out the third and sixth, like the nested target.
- **Scan direction is not known.** No record in this folder says which views were scanned which way. If the direction alternates from view to view, labels 3 and 6 cover both, being one odd and one even. That is a hope, not a fact, and the report says so.
- The one-view comparison trains on label 1. The SingleTX release uses its transmitter index 0. I have not mapped that index to a label of this file, so label 1 is a **proxy** for the released view.
- The fitting code never opens held-out rows. Only the scoring step does, after the freeze of both 5 GHz objectives.

## Models

All are exact circles, computed with the series of activities [02](../../../../experiments/predict_separated_rods/cylinder_series.py) and [03](../../../../experiments/verify_nested_forward/nested_cylinder_series.py). Each model contains the one before it.

| Model | Free numbers | Count |
|---|---|---|
| `disk` | centre x and y, radius, permittivity | 4 |
| `centred_core` | the disk, plus a core at its centre: core radius as a fraction of the disk's, core permittivity | 6 |
| `offset_core` | the centred core, plus the core's offset in x and y, as fractions of the disk radius | 8 |

**Common bounds, the same for both targets and all models.**

| Quantity | Bounds |
|---|---|
| Centre x, y | −45 to 45 mm |
| Disk radius | 8 to 55 mm |
| Disk or host permittivity | 1.0 to 6.0 |
| Core permittivity | 1.0 to 6.0 |
| Core radius ÷ disk radius | 0.10 to 0.60 |
| Core offset ÷ disk radius, x and y | −0.20 to 0.20 |

With these bounds the core always lies inside the disk with a gap of at least 11% of the disk radius. The published `FoamDielInt` values sit inside every bound.

**Fit.** Bounded least squares on the training rows of one frequency. The residual is prediction minus calibrated data, over the norm of the data. Finite-difference Jacobian. No weights, no regularization.

**One start per candidate, no search.**

1. `disk` is one fit in two stages. Stage one fits the training rows at the file's lowest frequency, 2 GHz or 1 GHz, from a centred start: centre (0, 0), radius 30 mm, permittivity 2.0. Stage two fits 5 GHz from the stage-one endpoint. This follows the workspace's default of a warm-up at the lowest frequency. The control rod sits about half a wavelength off centre at 5 GHz, so a 5 GHz fit from the centre alone could lock onto the wrong cycle.
2. `centred_core` starts from the fitted `disk`, with a core of radius fraction 0.35 made of the disk's material. So it starts at the disk's loss and cannot lose by a bad start.
3. `offset_core` starts from the fitted `centred_core` with zero offset.

The one-view comparison has no first stage, since the SingleTX setting has one frequency. Its `disk` starts from the centred start at 5 GHz; the chain is otherwise the same.

**Work cap.** Each stage stops after at most 60 least-squares iterations. Each fit may evaluate at most 1,500 series tables, Jacobian columns included. A fit that meets either cap is kept, with `fit_ok` false.

## Clean-fit checks

For each endpoint, before scoring:

| Field of `fit_checks` | True when |
|---|---|
| `fit_ok` | The least-squares solver stopped on a convergence test, not on its evaluation limit |
| `bounds_ok` | No free number ends within 1% of its range from a bound. A collapsed model is checked only on the numbers of the family it collapsed to |
| `adequate` | `fit_ok` and `bounds_ok`, and the training residual is no larger than that of the model it extends |
| `effective_family` | `disk` if replacing the core by the host material changes the training prediction by less than 1% in relative norm. `centred_core` if centring the core changes it by less than 1%. Otherwise the model's own name |

A richer model that collapses counts as the simpler one. It is not a failed fit.

The second sentence of the `bounds_ok` row was added before any measured fit. The dry run on synthetic tables showed why it is needed: on a rod with no core, the core shrinks to its smallest allowed size. That is the collapse the protocol expects, not a fit steered by a bound, yet the plain rule marked it as a bound failure. The disk's own four numbers are still checked.

On measured data no model reaches the noise level: the single rod's best circle leaves 17% to 26%. So `adequate` here means a clean fit. If the rule affirms a simpler model, read it as "no addition is supported within these circular models", not as "this model explains the data".

## Decision

Codex's calls, as given on 1 December 2026:

```python
from experiments.compare_interface_topologies.comparison import score_whole_views, simplest_supported   # commit 89cd34762
scores = score_whole_views(observed, predictions_by_model, heldout_keys=…)   # keys: (acquisition, frequency_hz, view, receiver)
verdict = simplest_supported(scores,
    comparisons={'ordered': [('disk', 'centred_core'), ('centred_core', 'offset_core'), ('disk', 'offset_core')], 'peers': []},
    margins={(simple, rich): {view: {'min_gain': g, 'uncertainty': u}}},
    fit_checks={model: {'fit_ok': …, 'bounds_ok': …, 'adequate': …, 'effective_family': …}},
    control=True | False | None)
```

The score of a model on a view is its relative error on that view's rows. The gain of a richer model is the simpler model's error minus its own. A richer model is affirmed only if gain − *u* > *g* on **both** held-out views. A missing margin, a failed fit check, a failed control or a mixed result gives "unresolved".

**The headline verdict needs a defensible bound.** An addition can be affirmed on measured data only with a same-acquisition bound on the uncertainty of the held-out gains that also covers systematic effects. None is known today. The swapped pairs do not provide one. So the headline call passes **no margin**, and by the rule its verdict is "unresolved". If a defensible bound is found before scoring, it is added here first, with its source.

**What is still reported.**

| Reading | `min_gain` *g* | `uncertainty` *u* | Status |
|---|---|---|---|
| Individual gains per comparison and held-out view | – | – | Always reported |
| Conditional arithmetic for the nested target | 0.01, my choice: a gain under one hundredth of the field does not earn an interface | Twice the standard deviation that noise of level σ gives the gain, per held-out view, from the two frozen predictions | "If the antennas are the same type and σ were the whole uncertainty, the rule would say …". Not a verdict |
| Stress test on the control rod | 0.01 | 0 | A false-positive stress test. Zero is not a claim that the measured uncertainty is zero |

**Control.** The control qualifies an affirmative claim only if the rule affirms the adequate `disk` on the single rod, or a verified collapse to it, under a defensible margin. A mixed or unresolved control is not a pass. The 2001 file offers no defensible margin either: it has no exact swaps, since its two radii differ. So the control cannot qualify today, and the headline call gets `control=None`. The stress test still tells us something: if a core gains more than 0.01 on both held-out views of a rod known to be homogeneous, this protocol invents cores, and the conditional reading of the nested target is worth nothing.

**One-view comparison.** It is descriptive. Its matching control could not qualify, so it cannot support an affirmative one-view claim, and the three matched one-view control fits are not run.

## Order of work

1. Incident-only steps: time convention, layout rule, calibration. Then σ from the training rows. Committed.
2. Training fits: three models for each target at 5 GHz. Then the three one-view fits of the nested target.
3. **Freeze.** The endpoints of both 5 GHz objectives, their fit checks and hashes go into `endpoints.json`. It is committed and pushed before any held-out row is read.
4. Scoring on the held-out views with Codex's functions.
5. Only from qualified support, meaning a core affirmed on the nested target under a defensible margin with a qualifying control: refit the three models at 4 GHz and at 6 GHz, same protocol, to see whether the same core returns. Agreement means core radius within 2 mm and core permittivity within 0.3 of the 5 GHz values.

Individual gains are reported for every comparison and view, whatever the verdict. The measured result is read in light of the control and of Codex's synthetic cases.

## Budget

| Fits | Count | When |
|---|---|---|
| Main comparison at 5 GHz: three models × two targets. Each `disk` fit has two stages | 6 | always |
| One-view comparison on the nested target | 3 | always |
| Matched one-view fits on the control rod | 0 | not run: they could not support an affirmative one-view claim |
| 4 and 6 GHz checks on the nested target | up to 6 | only from qualified support, which the present evidence cannot give |
| **Total** | **9, at most 15** | |

Each is a small least-squares fit of 4 to 8 numbers with the series, under the work cap above. A fit that fails is kept and reported. A rerun is allowed only after a recorded code fix, once per fit. No other frequency, view split, start or bound is tried.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
OUT=results/multiple_interfaces/2026-12-01_compare_measured_circular_models
$PY experiments/compare_measured_circular_models/prepare_incident.py --output $OUT/incident
$PY experiments/compare_measured_circular_models/fit_training_views.py --incident $OUT/incident --output $OUT/fits
# commit and push $OUT/fits/endpoints.json, then:
$PY experiments/compare_measured_circular_models/score_heldout_views.py --fits $OUT/fits --output $OUT/scores
```

## Outputs

- `results/multiple_interfaces/2026-12-01_compare_measured_circular_models/incident/`: the layout choice, calibration factors, the conjugation check, and σ with the position mismatch of its pairs.
- `…/fits/`: one record per fit and the frozen `endpoints.json`.
- `…/scores/`: scores, gains, margins and verdicts.
- `docs/iterations/recover_multiple_interfaces/05_compare_held_out_views/results_measured_circular_models.md`, with figures in `figures/`.

Code, documents and results are committed and pushed by path on `organised` after each step, failures included.
