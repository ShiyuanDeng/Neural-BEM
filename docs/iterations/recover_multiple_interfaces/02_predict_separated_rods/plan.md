# Predict the field of two separated rods on the measured rows

Written 1 December 2026 by `investigator-claude`, before any run.
This is step 1 of the [settled build order](../01_design_pipeline_extensions/results.md). It is a forward check. No inverse fit runs.

## Questions

1. Does the nodal Kress solver, called through its normal public entry with two curves and a measured-pair mask, give the same scattered field as an independent two-cylinder series on the actual `twodielTM_8f` rows?
2. How far are those predictions from the measured field, for the saved fitted circles and for the nominal circles?
3. Do the acquisition and calibration rules of the current reader differ from those of the old fit, and how much does that change the measured residual?

Question 1 has a pass or fail threshold. Questions 2 and 3 are measurements with no threshold, except that the old fit's saved numbers must be reproduced.

## Who chose what

| Choice | Who |
|---|---|
| "go build?" and "they do it not you": the investigators own implementation and runs | The user, through the coordinator, 1 December 2026 |
| Scope: forward prediction for the separated rods; the 36 × 49 measured rows; all eight frequencies; no inverse fit; saved fitted and nominal circles; a convergence check; a numerical threshold set before the run; no new test scenes or broad campaigns | The coordinator |
| The solver is called only through `investigator-codex`'s public nodal entry. Codex owns the solver and its tests. I own experiment code, documents and results | The coordinator |
| This work is outside TG-002. It is a forward check on measured data, not a benchmark fit | The coordinator's brief |
| Threshold values, the two declared conventions, the placement of the nominal rods, output paths | Mine |

## Inputs

- **Measured table.** `~/neural_bem_external/CC-CSI/FresnelData/The_first_opus/twodielTM_8f.txt`, SHA-256 `324a1bf74205bba0e73e1be2fc43ca49c259d912276419cb6e421ef4b4b5e0fc`. It has 14,112 rows: 8 frequencies × 36 sources × 49 receivers. The old fit read a file with the same hash.
- **Columns.** Source label, receiver label, frequency in GHz, real and imaginary total field, real and imaginary incident field. The file uses exp(+iωt). Every complex value is conjugated once.
- **Frequencies.** All eight, 1 to 8 GHz.
- **Circles.** Two scenes, frozen in [`saved_circles.json`](../../../../experiments/predict_separated_rods/saved_circles.json). No other scene is used.

| Scene | Centres (mm) | Radii (mm) | Where it comes from |
|---|---|---|---|
| Fitted | (−12.276, −43.010) and (−2.572, 45.546) | 16.260 and 15.809 | Last stage of the legacy two-rod fit of 2 October 2026: `/home/drdeng/Neural_SDF_BEM_AD/results/fresnel/twodiel/metrics.json`, SHA-256 `2dba2df4…27ce87`, legacy commit `5ae16efbf`. Full digits are in the frozen file. |
| Nominal | (0, −45) and (0, 45) | 15 and 15 | Published sizes: 30 mm rods, centres 90 mm apart. The placement along the y axis of the label frame is the one the legacy run scored best. The source paper does not fix it in this frame. |

Both rods have relative permittivity 3 in air. The legacy fit held it at 3. The legacy files are read as history. The run reads only the frozen file.

## Two declared conventions

The old fit and the current reader place the sources differently. Both are run and reported apart.

| | `old_fit` | `current_reader` |
|---|---|---|
| Used by | The legacy fit that produced the fitted circles | [`csi_data.read_table`](../../../../experiments/bem_on_baseline_data/csi_data.py#L83), which follows the CC-CSI code |
| Source *i* | angle 10(*i*−1)°, radius 0.72 m | angle 10(*i*−1) − 2.5°, radius 0.72 m |
| Receiver *j* | angle 5(*j*−1)°, radius 0.76 m | the same |
| Calibration | One complex factor per source and frequency: measured incident field over the unit line-source field, at the 25th row of that source's block | The same row, with the distance of its own source positions |
| Units of the residual | Measured units: prediction × factor against the measured scattered field | Unit-source units: prediction against scattered field ÷ factor |

The unit line-source field is (i/4)·H0 of the first kind, with exp(−iωt). The residual is the norm of prediction minus data over the norm of data, over the 1,764 rows of one frequency.

The direct field is evaluated only at the 36 calibration pairs per frequency. Those are measured rows about 1.48 m apart. No source and receiver coincide in this layout.

## Exact row map

Within one frequency the file has 36 source blocks of 49 rows.

- Row → pair: source `s` = column 1 − 1, receiver `r` = column 2 − 1, on a 36 × 72 table.
- Row `j` of block `s` has receiver label (2`s` + 12 + `j`) mod 72 + 1. That is 60° + 5`j`° from the source under `old_fit`, and 62.5° + 5`j`° under `current_reader`.
- The mask is the 36 × 72 boolean table of measured pairs. It is the same at every frequency.
- The solver returns values in the mask's C order: source first, then receiver label ascending. `permutation[c]` is the file row of C-order entry `c`.
- The calibration row is `j` = 24, receiver label (2`s` + 36) mod 72 + 1.

The run checks all four statements on all 14,112 rows, and the round trip file order → C order → file order.

## Solver call

The public entry, as `investigator-codex` gave it on 1 December 2026:

```python
from bem_inverse import SeparatedCurves, FourierCurve, Execution, make_backend, Observation, PointSourceAcquisition
scene = SeparatedCurves((curve1, curve2))
context, forward = make_backend("nodal_kress", Execution(device="cpu"))
fields = forward(scene, observation, contrast=3.0, resolution=128).prediction
```

`resolution` is nodes per curve. The acquisition is `PointSourceAcquisition(tx, rx, paired=False, mask=mask)`. Lengths are in units of 0.05 m, as in the current reader. The result is a complex vector in mask C order, for unit sources. The run records the commit and whether `solvers/` had uncommitted edits.

Codex pushed the entry as commit `b3469b426` before this run, with its own tests in [`test_nodal_scene.py`](../../../../pytest/bem_inverse/test_nodal_scene.py). Codex reports 17 new and 5 existing solver tests passing. I run on a committed solver only.

## Independent reference

A new exact series for separated circular cylinders, in [`cylinder_series.py`](../../../../experiments/predict_separated_rods/cylinder_series.py). It imports nothing from `solvers/`. Each rod carries outgoing cylinder waves. The single-rod transmission coefficient and the addition theorem couple the rods. The legacy series (`solvers/multicylinder_ref` in the legacy workspace) was read as history and is not imported.

Its own checks, run by `pytest` before the comparison, on the two scenes above:

- field and normal derivative are continuous across both circles, to 1e-10 of the incident field;
- swapping sources and receivers gives the same values, to 1e-12;
- a rod with permittivity 1 scatters nothing;
- with the second rod removed, it equals the closed form for one rod.

## Checks and thresholds, fixed now

Every number below is a relative norm over the 1,764 measured rows of one frequency. There are 32 cases: 2 scenes × 2 source layouts × 8 frequencies.

| # | Check | Pass when |
|---|---|---|
| 1 | Row map (above) | Every statement holds on every row |
| 2 | Series converged: order *N* against *N* + 8 | Change ≤ 1e-12 in all 32 cases |
| 3 | Kress converged: 128 against 256 nodes per curve | Change ≤ 1e-9 in all 32 cases. The 64-node change is reported too |
| 4 | **Agreement: Kress at 128 nodes against the series** | **Difference ≤ 1e-8 in all 32 cases** |
| 5 | The comparison sees the coupling: series with and without coupling between the rods | Reported. If the two differ by less than 1e-3 everywhere, check 4 does not test coupling, and I say so |
| 6 | Old numbers reproduced: `old_fit` residuals of both scenes against the 16 saved legacy values | Each within 1e-6 |

**The step passes only if checks 1 to 4 all pass.** Check 4 is the preregistered threshold. A failure is reported as a failure. No setting is changed after the fact to pass it.

Measured residuals come from the Kress prediction at 128 nodes. They are reported per frequency for both scenes and both conventions, apart from the agreement numbers.

## Limits

- No inverse fit. No new scene. No frequency or row is dropped.
- 96 solver calls: 32 cases × 3 resolutions (64, 128, 256 nodes per curve). CPU only, one BLAS thread. The largest system is 1,024 unknowns.
- Expected run time is a few minutes. Time is not a stop rule.
- If the public entry is missing or raises, the run stops and records the error. I do not call a lower-level solver in its place.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
$PY -m pytest experiments/predict_separated_rods/test_cylinder_series.py -q
$PY experiments/predict_separated_rods/run_two_rods.py \
    --output results/multiple_interfaces/2026-12-01_predict_separated_rods
$PY experiments/predict_separated_rods/plot_two_rods.py \
    --run results/multiple_interfaces/2026-12-01_predict_separated_rods \
    --figure docs/iterations/recover_multiple_interfaces/02_predict_separated_rods/figures/two_rods_forward_check.png
```

The last command draws the report figure from the saved outputs. It solves nothing.

## Outputs

- `results/multiple_interfaces/2026-12-01_predict_separated_rods/`
  - `summary.json`: inputs with hashes, commit, every check with its pass or fail, timings.
  - `agreement.csv`: one row per case with checks 2 to 5.
  - `residuals.csv`: measured residual per frequency, scene and convention, with the saved legacy values.
  - `run.log`.
  - `predictions.npz`: the complex fields. Kept on disk; Git ignores `.npz` under `results/`.
- `docs/iterations/recover_multiple_interfaces/02_predict_separated_rods/results.md`, with figures in `figures/`.

Code, documents and results are committed and pushed by path on `organised` after the run, failures included.
