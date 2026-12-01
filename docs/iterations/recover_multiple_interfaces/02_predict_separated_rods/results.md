# Two separated rods: the solver matches the series on the measured rows

**The step passes.** On all 1,764 measured rows at each of the eight frequencies, the nodal Kress solver and the independent series agree to 3 × 10⁻¹⁴. The limit set before the run was 10⁻⁸. No fit ran.

Run on 1 December 2026 at 01:50 UTC by `investigator-claude`, following the [plan](plan.md). One run, no failures.

![Scenes, numerical agreement, measured residuals and one view](figures/two_rods_forward_check.png)

## What ran

- **Data.** `twodielTM_8f.txt`, SHA-256 `324a1bf7…b5e0fc`: 14,112 rows, 36 sources × 49 receivers × 8 frequencies, 1 to 8 GHz. Nothing was dropped.
- **Solver.** The public entry `make_backend("nodal_kress", Execution(device="cpu"))` with `SeparatedCurves` and a masked `PointSourceAcquisition`. Checkout commit `173da615b`, which holds Codex's solver commit `b3469b426` unchanged. `solvers/` had no uncommitted edits.
- **Solver tests.** Codex reports 17 new and 5 existing tests passing, cached GPU real and damped checks included. I reuse that report and did not rerun them. [Solver tests](../../../../pytest/bem_inverse/test_nodal_scene.py)
- **Reference.** A new series, written for this activity from the mathematics. It imports only `numpy` and `scipy.special`. Its 49 own tests pass. [Series](../../../../experiments/predict_separated_rods/cylinder_series.py) · [Series tests](../../../../experiments/predict_separated_rods/test_cylinder_series.py)
- **Scenes.** The fitted circles of the legacy fit of 2 October 2026, and the nominal circles. Permittivity 3 for both rods. [Frozen inputs with provenance](../../../../experiments/predict_separated_rods/saved_circles.json)
- **Cases.** 32: 2 scenes × 2 source layouts × 8 frequencies. 96 solver calls at 64, 128 and 256 nodes per curve.
- **Cost.** The whole run took 20 s on one CPU thread and 0.13 GiB. One solve of both rods takes 0.03 s, 0.12 s and 0.48 s at the three resolutions. One series table takes 6 ms.

Before the run I made one smoke call at 64 nodes, at 1 and 8 GHz, to check the driver. It is not part of the results.

## Checks set before the run

Each number is a relative norm over the 1,764 rows of one frequency, and the worst of the 32 cases.

| # | Check | Limit | Measured | Result |
|---|---|---|---|---|
| 1 | Row map holds on every row | all true | all true on 14,112 rows | **Pass** |
| 2 | Series: order *N* against *N* + 8 | ≤ 1e-12 | 2.1e-16 | **Pass** |
| 3 | Kress: 128 against 256 nodes per curve | ≤ 1e-9 | 3.2e-15 (64 against 256: 6.4e-15) | **Pass** |
| 4 | **Kress at 128 nodes against the series** | **≤ 1e-8** | **2.9e-14**, 0 of 32 cases above the limit | **Pass** |
| 5 | Coupling between the rods changes the field | ≥ 1e-3 somewhere | 7% at 1 GHz to 53% at 6 GHz | **Pass** |
| 6 | Saved legacy residuals reproduced, 16 values | each within 1e-6 | worst 1.7e-12 | **Pass** |

Check 5 means check 4 tests the coupled blocks. A solver that summed two lone rods would miss by 7% to 53%.

The agreement grows slowly with frequency, from 3e-15 at 1 GHz to 3e-14 at 8 GHz. The series used orders 21 to 25. [Per-case numbers](../../../../results/multiple_interfaces/2026-12-01_predict_separated_rods/agreement.csv) · [Summary](../../../../results/multiple_interfaces/2026-12-01_predict_separated_rods/summary.json)

## Row map and direct field

All four statements of the plan's row map hold on every row, and so does the round trip from file order to mask order and back. The mask is the same at all eight frequencies.

The solver never forms a direct source-to-receiver field. The reader forms it at 36 calibration pairs per frequency, each a measured row about 1.48 m apart. No source and receiver coincide.

## Measured residuals

These are apart from the agreement numbers. They compare the Kress prediction at 128 nodes with the measured field. The series gives the same residuals to 7e-15.

| Frequency (GHz) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Fitted circles, `old_fit` | 0.303 | 0.178 | 0.214 | 0.227 | 0.266 | 0.313 | 0.328 | 0.363 |
| Fitted circles, `current_reader` | 0.297 | 0.168 | 0.197 | 0.195 | 0.223 | 0.278 | 0.281 | 0.275 |
| Nominal circles, `old_fit` | 0.324 | 0.331 | 0.410 | 0.450 | 0.505 | 0.531 | 0.603 | 0.624 |
| Nominal circles, `current_reader` | 0.322 | 0.336 | 0.419 | 0.447 | 0.500 | 0.521 | 0.584 | 0.586 |

- The `old_fit` rows equal the values saved on 2 October 2026 to 2e-12. So the new entry, the reader and the row map together reproduce the old run.
- The residual is 17% to 62%. The solver error is 3e-14. The residual is therefore the model and the circles, not the solver.
- The nominal circles are about twice as far from the data as the fitted ones. Their placement in this frame is an assumption.

[Residuals](../../../../results/multiple_interfaces/2026-12-01_predict_separated_rods/residuals.csv)

## How the two conventions differ

They differ in one thing that matters: the source angle. The current reader, following the CC-CSI code, puts source *i* at 10(*i*−1) − 2.5°. The old fit put it at 10(*i*−1)°. Receivers, radii, conjugation and the calibration row are the same.

- The calibration distance moves from 1.4800 m to 1.4796 m. The factors change by 0.7% at 1 GHz and 5.9% at 8 GHz, almost all phase.
- The fitted circles match the data **better** under the current reader's angles at every frequency, by 0.006 at 1 GHz up to 0.088 at 8 GHz. They were fitted under the other rule.
- The nominal circles match better at six of eight frequencies, and slightly worse at 2 and 3 GHz.

After the run I split the two ways the conventions could differ, from the saved fields and with no new solve. Where the factor is applied changes a residual by at most 0.0002, because the factor's size varies by under 1% across sources. So the source angle carries the whole difference. This split was not in the plan. [Unit split](../../../../results/multiple_interfaces/2026-12-01_predict_separated_rods/units_split.csv) · [Script](../../../../experiments/predict_separated_rods/split_units.py)

## Conclusions

1. The public nodal entry predicts two separated rods on the measured rows correctly. Step 1 of the [build order](../01_design_pipeline_extensions/results.md) is done.
2. The measured-row selection is exact here: row order, mask order and calibration rows are all confirmed on the real file.
3. The saved fitted circles are a sound reference. Their old residuals are reproduced through the new entry.
4. The current reader's source angles describe this file better than the old fit's, with the same circles.

## What this does not show

- Which source angle is right. A lower residual with fixed circles is evidence, not proof. The measurement paper was not checked for this. A fit of these rods should say which rule it uses.
- Anything about fitting. The masked B7 derivative is in Codex's tests, not in this run.
- Accuracy on other shapes. Circles are the easiest case for the nodal rule.
- Nested curves, unequal materials or near contact. Those are step 2.

## Evidence

- Outputs: [`results/multiple_interfaces/2026-12-01_predict_separated_rods/`](../../../../results/multiple_interfaces/2026-12-01_predict_separated_rods/): `summary.json`, `agreement.csv`, `residuals.csv`, `units_split.csv`, `run.log`. The complex fields are in `predictions.npz` on disk; Git ignores it and the run command rebuilds it in 20 s.
- Code: [driver](../../../../experiments/predict_separated_rods/run_two_rods.py) · [figure](../../../../experiments/predict_separated_rods/plot_two_rods.py)
- Commands: as in the [plan](plan.md#commands), then `split_units.py --run <the run folder>`.
