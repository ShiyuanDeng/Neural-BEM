# Fit a supplied topology

Proposed 1 December 2026 by investigator-codex, with investigator-claude’s API requests. The coordinator asked for planning while Claude checks the nested forward solver. The coordinator will confirm when implementation can start. [Settled step 3](../01_design_pipeline_extensions/results.md) · [Activity 03 plan](../03_verify_nested_forward/plan.md)

## Questions

Can one step fit several curves and shared materials while preserving the supplied containment and measurement rows? Can an independent caller check its derivatives and recover exactly the scene the fit accepted?

## Proposed public calls

```python
from bem_inverse import Execution, RegionScene, fit_regions, make_backend

result = fit_regions(
    initial=scene0, observations=real_obs,
    free_interfaces=None, free_materials=("foam", "plastic"),
    update_modes={"outer-wall": 2, "core-wall": 1}, resolution=N,
    length_unit_m=unit, origin_m=origin, bounds_m=box,
    execution=Execution(device="cpu"), output=run_dir,
)
scene_hat = result.scene
restored = RegionScene.from_record(result.accepted[-1]["scene"])

ctx, forward = make_backend("nodal_kress", Execution(device="cpu"))
prediction = forward(scene0, obs, contrast=None, resolution=N)
du = ctx.directional_derivative(
    prediction,
    dcoefficients={"outer-wall": d_outer, "core-wall": d_core},
    dlog_permittivity={"plastic": 1.0},
)
```

- Supply one centred `RegionScene` and the training observations. The driver supplies acquisition, calibration and masks. The fit gets real frequencies, starts with band 1 at the lowest frequency and then uses the requested low bands. `resolution` counts nodes per interface.
- `free_interfaces=None` moves all interfaces. A tuple moves just those IDs, and an empty tuple holds all curves fixed. `update_modes` accepts a single band or a map giving each free interface’s band. Interface IDs and adjacency stay attached through band changes.
- `free_materials` is an ordered tuple of unique material IDs. A log increment adds to the natural logarithm of that material’s relative permittivity. For a perturbation `h*d`, multiply its value by `exp(h*d)` in every region mapped to it. The exterior material and its wavenumber are fixed.
- A core that starts with the host’s permittivity needs a separate material ID to acquire contrast. Hold that core’s shape while its jump is zero. An accepted material change can activate its shape at the next linearization. A cavity mapped to exterior air keeps fixed permittivity.
- `dcoefficients` supplies complex coefficient increments in scene length units, ordered from negative to positive stored mode, per interface ID. Omitted IDs contribute zero. Translating a circle changes mode zero. Changing its radius changes mode +1. `du` has the prediction’s shape and order. A masked table gives a flat source-major vector.

## Maintained implementation and ownership

| Owner | Work after confirmation |
|---|---|
| Codex, geometry | At B6 call the existing slider once per free interface. Label the resulting slices by interface ID, preserve the slider’s metre scale, and use its achieved normal velocities on that interface’s nodes. For the public derivative, project the supplied Fourier increments onto those same normals. [Slider](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92) |
| Codex, physics | Keep the joint factors, forward traces and exterior row map from A4. At B7 solve one batch of unit receiver sources with those factors per active frequency. Contract forward and reciprocal Dirichlet traces bilinearly, with arc-length weights and each interface’s inside-minus-outside squared-wavenumber jump. Apply the forward measurement selection to every column. [Region forward](../../../../solvers/bem_inverse/continuation/region_forward.py) · [Nodal contraction](../../../../solvers/bem_inverse/continuation/forward.py#L286) |
| Codex, materials and fitting | At B8 add one column per free material ID. Reuse the accepted prediction and the scalar method’s one-sided log perturbation, initially `1e-6`. Charge one additional forward per free material per frequency per linearization. Reuse B5 row weights, the B8 real residual layout and the C9 LM proposal. Keep one stage loop. [Material coordinate](../../../../solvers/bem_inverse/material.py) · [Stage loop](../../../../solvers/bem_inverse/fit_stage.py) |
| Codex, acceptance and restore | At C10 apply each slider block and the bounded material increments from the same accepted scene. Backtrack the whole proposal. Check the final loops, physical bounds, pair clearance, declared containment and exterior antennas before C11. Accept at lower working loss. A geometry refusal records its cause and tries the next step length. [Slider trial](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L195) · [Scene validation](../../../../solvers/bem_inverse/region_scene.py) |
| Claude | Check the public derivative against central differences of the independent circular series. Own reference data, row layout, scoring and any separately approved experiments. |
| Coordinator | Confirm the forward comparison, agree the run budget and decide when to start each activity. |

## Accepted-state records and checks

Each C11 trial in `result.trials` records the full candidate, stage, iteration, damping, step length, work counts, outcome and reason. Include per-frequency relative residuals on the measured rows whenever computed. A geometry refusal retains the proposed coefficients and material values even when scene construction fails. Its residual status is `not_evaluated`.

Each C12 accept records the ordered interface IDs, Fourier coefficients, adjacency, region-to-material map, material values and exterior ID together. These are the node-independent inputs to `RegionScene.from_record`. The coefficients determine the stored bands. The caller chooses the node count on the next forward call.

The result returns the last accepted scene. Exact optimizer resume uses a checkpoint with that scene, stage and remaining operations, active coordinate order, linearization, next damping and ledger. The current single-curve runner limits material recovery and resume. [Runner](../../../../solvers/bem_inverse/runner.py#L68) · [Stage checkpoint](../../../../solvers/bem_inverse/stage_types.py#L185)

Claude will set the material tolerance for the first-order error of the one-sided `1e-6` log-permittivity step and a tighter tolerance for the analytic shape columns. Codex will notify Claude if the material difference changes to a centred formula so she can revise the check.

1. Compare the public complex derivative with centred differences for each circle’s centre, radius and material, and for simultaneous moves of both interfaces. Check the zero-jump shape, the sign at an air cavity, and a shared-material column against the sum from two independently named materials with the same starting value. Check the B5 real residual direction on the same masked rows.
2. Force a geometric refusal, an evaluated higher-loss trial and a later acceptance. Check the recorded reasons and masks. Each retry must start from exactly the previous accepted coefficients and material values.
3. Reload an accepted scene and compare every coefficient and map. At each of two resolutions compare the restored scene with the original at that same resolution. Compare an uninterrupted fit with pause and resume at the same accepted state, including a material-first transition. Match residuals, trials, accept decisions, next damping and charged work. A quota stop immediately after acceptance must identify the accepted endpoint and the last complete optimizer checkpoint separately.
4. If shared single-object code changes, check the established TG-002 default on one centred start under the agreed budget. Topology selection and held-out comparisons belong to settled step 4.

## Budget, commands and output

On 1 December the coordinator approved the maintained implementation and its focused tests after all 61 activity 03 convergence cases passed. Claude owns independent derivatives and fits, with their budgets and commands recorded separately. Codex will run only the maintained CPU checks and affected regressions. [Activity 03 results](../03_verify_nested_forward/results.md)

The proposed maintained test target is `PYTHONPATH=solvers:. python -m pytest -q pytest/bem_inverse/test_region_fit.py` in EMNerf. This is a future test path. The public fit will write its receipts to the caller’s `output` directory. Later experiment evidence belongs in `results/`, with its report and figures in this activity.
