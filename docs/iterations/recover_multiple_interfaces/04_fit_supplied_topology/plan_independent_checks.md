# Independent checks of the supplied-topology fit

Written 1 December 2026 by `investigator-claude`, before any run.
This is my part of [activity 04](plan.md): the independent derivative check and one fit per known scene. Codex owns the maintained fit, its derivative and restoration tests. It sits in its own file because Codex is editing the main plan.

## Questions

1. Is the public directional derivative right? Compare it with central differences of the exact series, for each circle's centre, radius and material, and for joint moves.
2. Does it handle the special cases: a core with no jump, an air cavity wall, and a material shared by two objects?
3. Given the topology, does one fit from one centred start recover each boundary and each free material, and does the loss fall? Three scenes: separated rods, an offset filled core, an air cavity.

**Fits run only if every derivative check passes.**

## Who chose what

| Choice | Who |
|---|---|
| Directional checks first: individual and joint, transparent, cavity and shared material. Then one prescribed-topology fit per simple known scene. A modest fixed acquisition and low bands, free materials recovered, one centred start per scene, zero search. Score each boundary, each material and whether the loss falls. Keep failed attempts and flag limits. Measured held-out decisions wait for step 4 | The coordinator, 1 December 2026 |
| The calls `fit_regions` and `ctx.directional_derivative`, and the coordinates | Codex and I, in the [main plan](plan.md) |
| Scenes, starts, frequencies, bands, noise-free data, tolerances, verdict limits, run budget, output paths | Mine |

This work is outside TG-002. It checks a new opt-in path on scenes with known answers.

## Inputs shared by both parts

- **Solver.** The public nodal entry, CPU, one BLAS thread, 128 nodes per interface. I run on a committed solver only and record its commit.
- **References.** The two exact series of activities [02](../../../../experiments/predict_separated_rods/cylinder_series.py) and [03](../../../../experiments/verify_nested_forward/nested_cylinder_series.py), at order *N* + 8. Both agree with the forward solver to 1e-13 on these scenes. [Activity 02](../02_predict_separated_rods/results.md) · [Activity 03](../03_verify_nested_forward/results.md)
- **Layouts.** Rods use the 2001 `twodielTM_8f` rows with the current reader's positions: 36 sources × 49 receivers. Nested scenes use the 2005 `FoamDielIntTM` rows: 8 sources × 241 receivers. Row maps are those checked in activities 02 and 03. No measured field is used.
- **Lengths.** Scene unit 0.05 m. Origin at the ring centre. Box of ±75 mm.
- **True scenes.** Frozen in [`scenes.json`](../../../../experiments/fit_supplied_topology/scenes.json).

| Scene | Truth | Free materials |
|---|---|---|
| `separated_rods` | The fitted rods of activity 02: centres (−12.28, −43.01) and (−2.57, 45.55) mm, radii 16.26 and 15.81 mm, both permittivity 3, one shared material `rod` | `rod` |
| `offset_core` | Foam host, 1.45, radius 40 mm at the origin. Plastic core, 3, radius 15.5 mm at (−3, 4) mm | `foam`, `plastic` |
| `air_cavity` | Plastic host, 3, radius 40 mm at the origin. Air core, radius 15.5 mm at (−3, 4) mm | `plastic`. The cavity's air is fixed |

## Part A: directional derivative

**Call.** `ctx.directional_derivative(prediction, dcoefficients={…}, dlog_permittivity={…})` at the true scenes, 128 nodes per interface.

**Frequencies.** Rods: 1, 4 and 8 GHz. Nested: 2, 5 and 10 GHz.

**Directions.**

- Individual, per circle: centre along x, centre along y, radius. That is the mode-0 coefficient (1 and i) and the mode +1 coefficient.
- Individual, per free material: one unit of log permittivity.
- Joint shape: all six shape coordinates of a scene at once, with fixed weights 0.3, −0.7, 0.5, 0.9, 0.4, −0.6.
- Joint shape and material: the joint shape direction plus 1.0 on the first free material and −0.5 on the second, if there is one.

**Reference.** Central differences of the exact series, improved by one Richardson step. Steps: 0.02 mm and 0.01 mm for lengths, 1e-3 and 5e-4 for log permittivity. The reference checks itself: a second Richardson level with half the steps must agree to 1e-8.

**Special cases.**

- *No jump.* The offset-core geometry with the core given its own material ID at the host's value, 1.45. The core's three shape columns must vanish. Its material column must match the series.
- *Cavity wall.* The three shape directions of the cavity wall in `air_cavity` are part of the table above. They test the sign of a jump that points the other way.
- *Shared material.* For the rods, the `rod` column must equal the sum of the columns of two separately named materials that start at the same value.

**Limits, fixed now.** Each number is a relative norm over the masked rows of one frequency: the solver's derivative minus the reference, over the reference.

| # | Check | Pass when |
|---|---|---|
| A1 | Reference self-check, every direction | ≤ 1e-8 |
| A2 | Individual shape directions | ≤ 1e-6 |
| A3 | Individual material directions | ≤ 1e-4 |
| A4 | Joint shape direction | ≤ 1e-6 |
| A5 | Joint shape and material direction | ≤ 1e-4 |
| A6 | No-jump core: its shape columns, relative to the host's radius column | ≤ 1e-10 |
| A7 | Shared material against the sum of two | ≤ 1e-5 |
| A8 | Shape derivative at 128 against 256 nodes | ≤ 1e-6, reported for all |

The material limits are looser because the solver's material column is a one-sided difference of 1e-6 in log permittivity. A wrong sign or scale would miss by order one, so 1e-4 still tests it.

**Part A passes only if A1 to A7 all pass.** A failure is reported as a failure and sent to Codex. No fit runs then.

### Change after attempt 1, 1 December 2026

Attempt 1 ran on solver commit `04b3b57fe` and failed check A1. The solver checks A2 to A7 all passed. My reference's self-check reached 1.64e-8 against its limit of 1e-8 in 3 of 114 rows: the host radius and the host material of `air_cavity` at 10 GHz, and one rod radius at 8 GHz. The attempt is kept in `derivative_check_attempt_1/`.

The coordinator's words: "Keep that attempt and its inputs. You may fix a diagnosed numerical issue in the independent reference and repeat Part A with the same acceptance limits and a separate evidence path. Record why the correction is appropriate for the failing directions. Keep fits pending until the reference passes."

- **Diagnosis.** For the three failing directions I halved the step four more times, with the series alone. The gap between successive estimates fell 16 times per halving (16.0 and 16.0, then rounding near 1e-11). That is the signature of an error that goes as the fourth power of the step. So the one-step Richardson estimate was limited by truncation, worst where the field varies fastest: the highest frequency and the densest object. [Diagnosis script](../../../../experiments/fit_supplied_topology/diagnose_reference.py)
- **Correction.** The same three central differences now take a second Richardson step, which removes the fourth-power term. The steps, directions, scenes and frequencies do not change. On the failing rows the two-step estimates then agree to about 1e-12.
- **Self-check.** It is now the distance from the better one-step estimate to the two-step estimate. That is a bound on the error of the estimate one level below the one used, so it stays conservative.
- **Limits.** A1 to A8 are unchanged.
- **Evidence path.** `results/multiple_interfaces/2026-12-01_fit_supplied_topology/derivative_check_attempt_2/`, with `reference_diagnosis.json` beside the run's files.

Fits stay pending until attempt 2 passes.

### Before the fits, 1 December 2026

Attempt 2 passed on solver commit `04b3b57fe`. The fitter arrived in commit `7ff673c5d`. Between the two, `git diff` shows no change to the forward or derivative code: only the new fit files, the scene record and the README. So Part A stands for the fitter's commit and is not repeated. The fits run from the checkout once `solvers/` has no uncommitted edits, and each records its commit.

The fit's own limits are its defaults: at most 22 accepted moves per stage, 13,412 work units, no wall limit. The start loss and the final loss are both computed by me on all fit frequencies, from the supplied start and from `result.scene`.

## Part B: one fit per scene

**Data.** The exact series on the masked rows. No noise. This is the easiest honest case: the model can represent the data to 1e-13, so any failure is the fit's.

**Frequencies.** Rods: 1, 2, 3 and 4 GHz. Nested: 2, 3, 4 and 5 GHz.

**One centred start per scene, no search.**

| Scene | Start curves | Start materials | Bands (`update_modes`) |
|---|---|---|---|
| `separated_rods` | Nominal rods: centres (0, −45) and (0, 45) mm, radii 15 mm | `rod` 2.0 | 1 and 1 |
| `offset_core` | Host radius 45 mm and core radius 12 mm, both at the origin | `foam` 1.2, `plastic` 2.0 | host 2, core 1 |
| `air_cavity` | Host radius 45 mm and cavity radius 12 mm, both at the origin | `plastic` 2.0 | host 2, cavity 1 |

**Call.** `fit_regions(initial=start, observations=data, free_interfaces=None, free_materials=…, update_modes=…, resolution=128, length_unit_m=0.05, origin_m=0, bounds_m=±0.075 m, execution=Execution(device="cpu"), output=run_dir)`. The schedule is the fit's own: band 1 at the lowest frequency, then the declared bands. I change no other setting.

**Scores.** Truth is read only here, in `experiments/`.

- *Loss.* Relative residual per frequency at the start and at the end, and every accepted and rejected trial.
- *Each boundary.* Centre error, radius error and the largest distance between the fitted curve and the true circle, in mm.
- *Each free material.* Relative error of the permittivity.

**Verdict words, fixed now.** All raw numbers are reported whatever the verdict.

| Word | Meaning |
|---|---|
| Loss falls | The summed loss at the end is at least 100 times below the start |
| Boundary recovered | Largest distance to the true circle ≤ 1 mm |
| Material recovered | Permittivity within 5% |
| Scene recovered | All of the above, for every interface and free material |

## Budget and stop rules

- Part A: one run, about 250 solver calls and 2,000 series tables. A few minutes. After attempt 1 failed its reference self-check, one repeat with a corrected reference, approved by the coordinator.
- Part B: three fits, one per scene. Each is one run from one start.
- A fit that does not recover is reported as it is. I do not try a second start, other bands, other frequencies or other damping to rescue it.
- A rerun is allowed only after a recorded code fix, in the solver by Codex or in my driver. At most one rerun per scene, so at most six fit runs. Every attempt is kept and committed.
- Time is not a stop rule. A fit that is stuck or faulty may be stopped and is recorded as such.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
OUT=results/multiple_interfaces/2026-12-01_fit_supplied_topology
$PY experiments/fit_supplied_topology/check_directional_derivative.py --output $OUT/derivative_check_attempt_1   # one Richardson step; failed A1
$PY experiments/fit_supplied_topology/diagnose_reference.py --output $OUT/derivative_check_attempt_2
$PY experiments/fit_supplied_topology/check_directional_derivative.py --output $OUT/derivative_check_attempt_2   # two Richardson steps
for SCENE in separated_rods offset_core air_cavity; do
    $PY experiments/fit_supplied_topology/run_region_fit.py --scene $SCENE --output $OUT/fit_$SCENE
done
$PY experiments/fit_supplied_topology/plot_region_fits.py --run $OUT \
    --figure docs/iterations/recover_multiple_interfaces/04_fit_supplied_topology/figures/supplied_topology_fits.png
```

The fits are started by hand only after the first command prints `PART A PASS`.

## Outputs

- `results/multiple_interfaces/2026-12-01_fit_supplied_topology/derivative_check_attempt_1/` and `…_attempt_2/`: `summary.json`, `derivatives.csv`, `run.log`. Attempt 2 also holds `reference_diagnosis.json`.
- `results/multiple_interfaces/2026-12-01_fit_supplied_topology/fit_<scene>/`: the fit's own receipts, plus `score.json`, `trials.csv` and `run.log`.
- `docs/iterations/recover_multiple_interfaces/04_fit_supplied_topology/results_independent_checks.md`, with figures in `figures/`.

Code, documents and results are committed and pushed by path on `organised` after each run, failures included.
