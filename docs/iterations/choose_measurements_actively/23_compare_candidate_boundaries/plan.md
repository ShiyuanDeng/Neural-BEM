# Does changing point spacing change the candidate boundary?

30 December 2026. The user asked to test several shapes and parameterisations
with the same delta c, using plain coefficient addition, projection onto the
normal followed by slider, and physical point addition. They also asked to
check how the placement code means delta c to be used.

## What stays fixed

Use [the filmed placement records](../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl).
Take the shared three-pair fit and the four- and five-pair free-angle fits
on each of the six TG-002 scenes, draws 2 and 3. These are 36 base
outlines with 72 signed displacements. Keep even poorly fitting outlines.
The original fit used a centred start and estimated material. No new fits.

Rebuild the actual two nearby states with `continuous.Gain`. Check the
saved next-pair gain and halving count. Freeze that step including its
log-permittivity entry, even if a different construction would reject it.
This isolates application of the step. Do not recalculate its direction,
shorten it again, or claim that placement chose these alternative shapes.

As a separate geometry control, use the six TG-002 outlines themselves.
Apply the same small two-mode displacement to all six (1.5 mm in order
−1 and 1 mm in the imaginary part of order +2). No scoring on truths.

## Comparison

Use the original parameter t and two smooth relabellings, t + 0.6 sin(t)
and t − 0.3 sin(2t). Both keep the starting point, direction and physical
curve. Their rates range from 0.4 to 1.6. The maps are known, so matching
points requires no nearest-point guess. Use extra storage for relabelled
curves. Cropping them back to the placement band would change the input.

1. Add the same Fourier coefficients to each representation. Verify the
   equivalent x/y addition by sample index.
2. Project those same indexed arrows onto each base's outward normals.
   Fit the signed distances in the arclength basis by length-weighted
   least squares. Apply the maintained CPU slider with weight 10, update
   band 32, storage band 64. Keep refused geometries for diagnosis.
3. Evaluate the original x/y displacement at each corresponding physical
   point and add it there. Also transform these arrows to Fourier
   coefficients and check that addition in that basis agrees.
4. Keep just the normal component of the matched arrows and move points
   directly. Separately feed those matched distances through slider.
   This separates the effect of matching from the effect of slider.

I chose the inputs, maps, controls, resolutions and thresholds. Check
slider sensitivity by doubling the storage band on the three-pair fits
from draw 2 and the six fixture controls, keeping the update band fixed.

## What counts as a difference

Compare each signed result with the same method and sign at the original
spacing. Also measure its change from the actual coefficient candidate.
Use symmetric maximum point-to-segment distance in mm on 4,096 original
marks, using the inverse relabelling to place the same marks on each curve.
Report area difference over base area for valid polygons, point spacing,
uneven stretching and self-crossing on a separate 16,384-point grid.
Keep failures in the counts. Check distance resolution on the largest cases.

Require gain replay within 1e-6 and the native x/y and signed normal
conversions within 1e-8 mm of the placement code. Check input and transported
coefficient errors below 1e-6 mm. Treat 0.01 mm as the practical boundary
difference threshold for this comparison. Report maxima as well as medians.
A construction can agree across parameterisations and still change the
original candidate or produce a loop.

## Budget and reproduction

One CPU thread, one geometry comparison, up to ten minutes. No changes
to the placement rule or maintained inverse. Keep raw steps, comparison
rows and checks in the run folder and graphics in [figures](figures/).

```bash
export PYTHONPATH=solvers:. NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES="" MPLBACKEND=Agg
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
out=results/active_sensing/2026-12-30_compare_candidate_boundaries
doc=docs/iterations/choose_measurements_actively/23_compare_candidate_boundaries
~/miniconda3/envs/gf5/bin/python -m experiments.choose_next_pair.compare_boundaries --out "$out" --figures "$doc/figures"
```

### Follow-up check after the main comparison

The matched slider result on star, draw 3, before pair four was unusually
large. In addition to the planned subset, check just that case at storage
band 128 before interpreting the maximum. Record it separately, outside
the comparison counts. Redraw the plots from the saved steps and rows.
