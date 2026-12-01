# Independent checks of the supplied-topology fit: derivative right, three scenes recovered

**Both parts pass.** The public directional derivative matches central differences of the exact series. Given the topology, one fit from one centred start recovers each boundary and each free material for two separated rods, an offset filled core and an air cavity.

Runs on 1 December 2026 by `investigator-claude`, following the [plan of the independent checks](plan_independent_checks.md). Part A took two attempts; the first is kept as a failure. Codex's implementation record is in [results.md](results.md).

![Truth, start and fitted curves, and the residual at each accepted move, for the three scenes](figures/supplied_topology_fits.png)

## What ran

| Run | Time (UTC) | Solver | Outcome |
|---|---|---|---|
| Part A, attempt 1 | 02:15 | commit `04b3b57fe`, clean snapshot | **Fail**: my reference missed its own self-check |
| Part A, attempt 2 | 02:18 | the same | **Pass** |
| Fit `separated_rods` | 02:20 | commit `7ff673c5d`, clean checkout | Scene recovered |
| Fit `offset_core` | 02:20 | the same | Scene recovered |
| Fit `air_cavity` | 02:20 | the same | Scene recovered |

- Part A ran from a `git archive` snapshot, because the checkout then held Codex's uncommitted fitter files.
- Between `04b3b57fe` and `7ff673c5d` the forward and derivative code did not change, so Part A stands for the fitter's commit.
- Every call went through the public entry, on the CPU, at 128 nodes per interface.
- Codex reports 46 focused and regression cases passing at `7ff673c5d`. I reuse that report.

## Part A: the directional derivative

Each number is the solver's derivative minus the reference, over the reference, on the masked rows of one frequency. The worst case is shown.

| # | Check | Cases | Limit | Attempt 1 | Attempt 2 |
|---|---|---|---|---|---|
| A1 | Reference self-check | 105 | ≤ 1e-8 | **1.6e-8, fail** | 1.1e-9 |
| A2 | One circle's centre or radius | 63 | ≤ 1e-6 | 1.1e-9 | 2.1e-10 |
| A3 | One material | 24 | ≤ 1e-4 | 1.3e-5 | 1.3e-5 |
| A4 | Both interfaces move together | 9 | ≤ 1e-6 | 1.3e-10 | 5.6e-11 |
| A5 | Shapes and materials together | 9 | ≤ 1e-4 | 5.0e-6 | 5.0e-6 |
| A6 | Core with no jump: its shape columns | 9 | ≤ 1e-10 | exactly 0 | exactly 0 |
| A7 | Shared material against the sum of two | 3 | ≤ 1e-5 | 1.7e-6 | 1.7e-6 |
| A8 | Shape derivative, 128 against 256 nodes | 81 | ≤ 1e-6 | 1.1e-9 | 1.1e-9 |

- **Shape columns are right to about 1e-10.** That holds for every circle's centre and radius, including the cavity wall, whose jump points the other way. There the error is 4e-12 at worst.
- **Material columns are right to about 1e-5.** That is the size expected from the solver's one-sided difference of 1e-6 in log permittivity. A wrong sign or scale would miss by order one.
- **A core with no jump is invisible in shape and visible in material.** Its three shape columns are exactly zero. Its material column matches the series to 2e-6. So a core that starts at its host's value can gain contrast first.
- **A shared material is the sum of its parts**, to 1.7e-6.

[Attempt 2 numbers](../../../../results/multiple_interfaces/2026-12-01_fit_supplied_topology/derivative_check_attempt_2/derivatives.csv) · [Attempt 1 numbers](../../../../results/multiple_interfaces/2026-12-01_fit_supplied_topology/derivative_check_attempt_1/derivatives.csv)

### Why attempt 1 failed, and the correction

The solver passed every check in attempt 1. My reference did not pass its own: in 3 of 114 rows its two estimates differed by up to 1.6e-8, against a limit of 1e-8. The rows were the host radius and host material of the air cavity at 10 GHz, and one rod radius at 8 GHz. By the rule set before the run, that is a fail, and no fit ran.

The coordinator allowed a fix of a diagnosed numerical issue in the reference, with the same limits and a separate evidence path.

- **Diagnosis.** For the three failing directions I halved the step four more times, using the series alone. The gap between estimates fell 16.0 times per halving, then met rounding near 1e-11. That is an error growing as the fourth power of the step: truncation, not rounding. It is largest where the field varies fastest, at the top frequency on the densest object.
- **Correction.** The same three central differences now take a second Richardson step, which removes that term. Steps, directions, scenes, frequencies and limits did not change.
- **Effect.** The self-check fell to 1.1e-9. The measured shape errors fell too, from 1.1e-9 to 2.1e-10, because they had been limited by the reference.

[Diagnosis](../../../../results/multiple_interfaces/2026-12-01_fit_supplied_topology/derivative_check_attempt_2/reference_diagnosis.json) · [Script](../../../../experiments/fit_supplied_topology/diagnose_reference.py)

## Part B: one fit per scene

Data are the exact series on the masked rows, without noise. Each fit had one centred start, the fit's default limits and no search.

| | `separated_rods` | `offset_core` | `air_cavity` |
|---|---|---|---|
| Rows and frequencies | 36 × 49; 1, 2, 3, 4 GHz | 8 × 241; 2, 3, 4, 5 GHz | 8 × 241; 2, 3, 4, 5 GHz |
| Start: largest centre error | 12.4 mm | 5.0 mm | 5.0 mm |
| Start: largest radius error | 1.3 mm | 5.0 mm | 5.0 mm |
| Start residual | 0.59 to 0.68 | 0.57 to 0.73 | 0.39 to 0.83 |
| Accepted moves | 8 | 12 | 7 |
| Rejected trials | 0 | 14 | 22 |
| Final residual | 1e-9 to 1.5e-8 | 6e-10 to 4e-8 | 2e-9 to 4e-9 |
| Loss reduction | 5e15 | 6e14 | 3e16 |
| Largest distance to the true circles | 3e-7 mm | 1.5e-6 mm | 9e-8 mm |
| Free materials | `rod` 2.0 → 3.000000 | `foam` 1.2 → 1.450000; `plastic` 2.0 → 3.000000 | `plastic` 2.0 → 3.000000 |
| Largest material error | 2e-8 | 6e-8 | 4e-9 |
| Work units; time | 38; 2 s | 67; 7 s | 54; 5 s |
| Verdict | **Recovered** | **Recovered** | **Recovered** |

- **Every boundary is scored on its own.** Both rods, the host wall, the core wall and the cavity wall each end within 2e-6 mm of their true circle.
- **The loss falls in every fit**, by more than 14 orders of magnitude. All fits stopped as `completed`.
- **Rejections are handled.** The rejected trials of `offset_core` and 19 of those of `air_cavity` raised the loss and were retried with more damping. Three trials of `air_cavity` were refused before any solve because the walls would touch. Each has its reason on record, and the fit went on.
- **The unneeded freedom stays at zero.** Modes beyond centre and radius end below 2e-9 mm.
- **The model can represent the data.** The solver at the true scene misses the data by 4e-14 at most. So the final residuals near 1e-8 are the fit's stopping tolerance.

[Scores](../../../../results/multiple_interfaces/2026-12-01_fit_supplied_topology/) · each `fit_<scene>/` holds `score.json`, `trials.csv`, `run.log` and the fit's own receipts in `fit/`.

## Limits

- **This is the easiest honest case.** The data have no noise, and the true circles lie inside the fitted bands. A pass here shows the joint step works. It says nothing yet about measured data.
- **The warm-up did the work.** In each fit, band 1 at the single lowest frequency already reached the loss tolerance. The stage with all four frequencies made one accepted move, or none. So the frequency ladder and the higher bands were barely exercised.
- **The starts are mild.** Radii were off by up to 5 mm, centres by up to 12 mm and materials by a third. A core starting at its host's material was checked in Part A only, not fitted.
- **Circles only.** Truth and scoring need the exact series.
- **One start each, as planned.** Nothing here measures how far a start may be before the fit fails.
- **Topology was given.** Choosing between one body, separate bodies and a nested core is step 4.

## Conclusion

Step 3 of the [build order](../01_design_pipeline_extensions/results.md) is verified on known scenes: the derivative is right, and the supplied-topology fit recovers boundaries and materials together. The next evidence has to come from noisy or measured data and from a choice between topologies.

## Evidence

- Outputs: [`results/multiple_interfaces/2026-12-01_fit_supplied_topology/`](../../../../results/multiple_interfaces/2026-12-01_fit_supplied_topology/)
- Code: [shared pieces](../../../../experiments/fit_supplied_topology/region_cases.py) · [derivative check](../../../../experiments/fit_supplied_topology/check_directional_derivative.py) · [fit and score](../../../../experiments/fit_supplied_topology/run_region_fit.py) · [figure](../../../../experiments/fit_supplied_topology/plot_region_fits.py) · [frozen scenes](../../../../experiments/fit_supplied_topology/scenes.json)
- Commands: as in the [plan](plan_independent_checks.md#commands).
