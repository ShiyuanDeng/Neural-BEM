# Diagnose failed fits and where time went

1 January 2027 · investigator-placement · [18](../18_screen_new_shapes/results.md), [20](../20_repair_crossed_fits/results.md), [21](../21_recheck_crossed_fits/results.md) · source 8fe9e0d10

The user asks “why is this shape failing? are there redundant iterations
within a stage? can we improve runtime?” The coordinator assigned 22
only. Use saved checkpoints and work counters. No new fits, simulations,
measurements, parameter searches or changes to drivers. Recommend one
development test. Do not select any policy using regression or validation.

**Prediction.** The joint policy may exhaust the clock on the three
initial links. Five may instead finish its schedule with poor overlap.
Check whether either account is contradicted by actual exposure, work,
stage exits, material, residuals and geometry. Distinguish a missing
return from a bad timely fit. A small residual change across different
data prefixes cannot establish that a particular iteration was wasted.

Use both paired development draws on the 32 shapes in 18 and 20, the
joint arm 111 and fixed crossed five. Check the other development arms
only to separate possible causes. Inspect both original star 29 draws
from 21 as a separate regression description only. Leave new validation
and test untouched. Use the registered noise, split, limits and errors
of those activities. No population claims.

For each failure tabulate the saved end of warm-up and each available
checkpoint, including partial stages. Recompute overlap and material
error offline in the same frame. Require the returned checkpoint to
match the original scores. Reconcile phase counts with total factors
and right-hand sides. Show recorded time only. Stop on discrepancies.
Report all known trials, flag missing counts and distinguish changes in
the observations from changes in the estimate. Do not infer a successful
early stop from a retrospective best checkpoint.

One offline pass, under a minute expected. Outputs [cases](cases.md)
and [summary](results.md) here. Raw evidence stays in the original
results folders. From the checkout root run

```sh
PYTHONPATH=solvers:.:experiments/joint-inversion/local OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES="" NEXT_PAIR_DEVICE=cpu taskset -c 6 ~/miniconda3/envs/gf5/bin/python docs/iterations/test_joint_inversion/22_diagnose_joint_failures/diagnose.py
```
