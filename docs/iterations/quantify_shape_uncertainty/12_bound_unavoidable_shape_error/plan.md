# Bound unavoidable shape error

28 December 2026. The user asked to continue work on shape-model error
and curvature warnings. I chose this geometric follow-up because the
[repeated misses](../09_separate_shape_bias_from_noise/results.md) do
not distinguish an optimizer's error from a limit of the family itself.

## Question and criterion

Can *any* A or C outline trace the archived −4 body arbitrarily
closely if points correspond in order? Seek a positive lower bound in
mm independent of the fit, noise, search and parametrization. Use the
same ordered traversal as the [outline score][score]. State explicitly
where an ordered argument does not imply an unordered distance bound.

For a fixed ellipse, substituting sines and cosines through order two
in its quadratic equation gives a trigonometric polynomial of degree
at most four. Unless identically zero it has at most eight distinct
zeros on one circuit. Ten true points alternating strictly inside and
outside would require at least ten zeros for any ordered approximation
which keeps the signs. Positive distances to the ellipse give a margin.

## Construction and limits

Use only the [existing three shapes][prior], with positions expressed
in mm. Use the centre and the order +1 and −1 terms to define a base
ellipse. The radial contribution of order −4 relative to the +1 term
oscillates five times. Use those ten sectors and the saved 4,096-node
sampling for witnesses. The lower orders can distort the extrema.
An ellipse or a set of witness points may be adjusted algebraically to
prove a stronger inequality. Record the resulting constants, so the
proof requires no optimization or numerical root finder.

Require a directly checkable lower bound on the sign margin throughout
each spatial disk around a witness. Round down and account for numerical
error. Check the base and +2 controls. A failed construction proves
nothing about representability. Do not infer a population statement,
a bound on the misfit or a calibrated band from a spatial bound.

## Budget and outputs

Read-only geometry from the archived coefficients, no generated
observations, fitted models, search starts, solver calls or GPU. Use
one CPU thread. Store the finite witnesses under
[`results/shape_uncertainty/2026-12-28_bound_unavoidable_shape_error/`](../../../../results/shape_uncertainty/2026-12-28_bound_unavoidable_shape_error/).
Report the argument and a diagram here. Explain any unsuccessful
bounds along with the useful one.

```bash
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=solvers:.
py=/home/drdeng/miniconda3/envs/EMNerf/bin/python
"$py" -B -m experiments.bound_shape_model_error.verify
"$py" -B -m experiments.bound_shape_model_error.plot
```

[score]: ../../../../experiments/check_local_coverage/score.py#L17
[prior]: ../08_check_a_wider_shape_family/plan.md#paired-comparisons
