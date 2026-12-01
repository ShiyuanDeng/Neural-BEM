# Implement the supplied-topology fit

On 1 December 2026 the coordinator approved implementation after activity 03 passed. Codex implemented the real-frequency CPU fit and sent Claude the tested public derivative in [commit 04b3b57fe](https://github.com/ShiyuanDeng/Neural-BEM/commit/04b3b57fe). Claude owns the independent series comparisons and fit runs. [Fit plan](plan.md) · [Independent check plan](plan_independent_checks.md)

## Public entry

`fit_regions` runs a band-1 warm-up on the lowest frequency and fits the specified bands on the full catalog. It uses one slider per active interface, one joint reciprocal batch per frequency, and one one-sided log-permittivity shift of `1e-6` per free material ID. The trial is accepted as a whole at lower working loss. [API and examples](../../../../solvers/bem_inverse/README.md#fit-a-supplied-topology) · [Fit loop](../../../../solvers/bem_inverse/region_fit.py)

## Maintained checks

The focused suite used EMNerf Python with one BLAS thread. The fit fixtures used masked CPU measurements with 48 nodes per interface. These tests used small generated fields and make no independent recovery claim.

| Tests | Passed | What they check |
|---|---:|---|
| [Region derivatives](../../../../pytest/bem_inverse/test_region_derivative.py) | 2 | Complete Fourier and log-material directions, the cavity jump, shared material and zero-jump limits, mask and residual row order |
| [Fit and restore](../../../../pytest/bem_inverse/test_region_fit.py) | 8 | Whole-scene trials and measured residuals, material-first shape activation, resume within and between stages, rejected inputs and changed checkpoints, charged work at quota and numerical failure |
| [Refused geometry](../../../../pytest/bem_inverse/test_region_trial.py) | 5 | Joint crossing, unresolved gap, escaped core, self-crossing core and enclosed source. The shortened retry starts from the same geometry and materials. |
| [Region forward](../../../../pytest/bem_inverse/test_region_scene.py) and [separated-scene regressions](../../../../pytest/bem_inverse/test_nodal_scene.py) | 31 | Step 2 fields, existing separated-rod calls and their shape derivative |

One receipt assertion initially expected `not_evaluated` for an injected forward failure. The solve had started and was charged. Its residual status is `incomplete`; a pre-solve geometry refusal records `not_evaluated`. The corrected test passed.

Reloading the accepted scene reproduced its predictions at 48 and 64 nodes. Resuming from a saved optimizer checkpoint reproduced the uninterrupted trials, damping, accepted scenes and work counts. A work stop after acceptance preserved the new scene and identified the last complete optimizer checkpoint. [Restore checks](../../../../pytest/bem_inverse/test_region_fit.py)
