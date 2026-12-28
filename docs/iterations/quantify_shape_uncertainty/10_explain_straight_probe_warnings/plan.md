# Explain the warnings on straight probes

28 December 2026. The user said “go” on the two follow-ups. The
[shape comparison](../09_separate_shape_bias_from_noise/results.md)
used archived noisy fits. Here I chose a second reading of those
records to isolate geometry in the curvature warnings. All earlier
outcomes are known. Keep the original fits and decisions.

## Questions

Does moving the coefficients along the weakest direction mostly slide
points around the curve? Can its finite geometry explain the large score
rise? Is the warning also evident when comparing the full coefficient
uncertainty with the saved misfit at the true state?

## Inputs and budget

Use the 100 saved local trials of each of base, +2 and −4 in A and C,
plus the corresponding +2 single-search trials. Retain missing fits.
Use [the original checks](../../../../experiments/quantify_shape_uncertainty/local.py)
as stored. Check the activity 08 file hashes and identify every signed
probe by its saved area and permittivity, allowing the arbitrary sign
of a principal axis to flip. No new field evaluations, noise draws,
model fits, profile fits or grid search. One CPU thread, 800 family
records at most.

## Comparisons fixed before the calculation

For every checked minimum, reconstruct the axes from the information
matrix after normalizing its diagonal. Axis 0 is the weakest. Confirm
the two-standard-deviation steps reproduce the predicted rise of four.
Include the 1.96 standard deviation log-area and log-material endpoints.
Use the saved observed rises at the original working resolution. The
archive contains no fine-resolution straight probes.

1. Resolve each coefficient step into tangential and normal motion at
   the centre. Compute RMS length and the tangential fraction of squared
   length, weighting 512 points by arc length. The exact quadratic area
   term equals the mean of the two signed trial areas minus the fitted
   area. Express it also in units of the local area standard deviation.
2. Compare three predictions for the same stored score rise. The first
   is the original linearized prediction. The second replaces the
   predicted area change by the exact change, expressed as a shift in
   the radius column with other coordinates held fixed. The third
   accounts for how the curve bends when point labels slide. Use the
   second-order normal offset derived below, projected onto the fitted
   normal motions by arc-weighted least squares. Keep the original
   log-material step and use the same information matrix throughout.
   No observed rise enters either adjustment.
3. Check the normal expansion against the actual geometric displacement
   for both signs of axis 0. Intersect the displaced curve with the
   original normals locally. Require positive orientation, small
   tangential remainder and a single ordered circuit. Report failures
   separately. Compare the RMS error of the first- and second-order
   displacements. This check uses no scattering calculation.
4. Where the truth has coordinates in the fitted family, compare the
   joint quadratic distance with the saved misfit rise at truth. Use
   the 95% chi-square reference with eight or ten coordinates at both
   resolutions. Compare with the physical band hits. Also report the
   two geometric adjustments to that distance as exploratory readings.
   No joint score for a truth outside its family.

The second-order correction follows by expanding the moved curve near
each original point. The first change in angle is the negative tangential
step divided by the speed. Multiply it by the normal part of the step's
angle derivative, then add half its square times the normal part of the
original curve's second derivative. The next change in angle would
multiply a tangent and drops out. Report the residual of projecting this
correction onto the available normal directions.

## Reading the results

Primary comparison is axis 0 in C on the +2 local candidates. Keep
both signs together for counts. Count both signs within the old factor
of two of each prediction. Missing and nonpositive rises cannot pass.
For positive rises give median and 90th percentile absolute log error,
expressed as a factor. A useful geometric explanation should reduce
median error relative to the straight prediction and bring both signs
inside that factor for a majority of candidates. Check −4 and base as
controls. Show the next axis, remaining axes and scalar endpoints.
Retain all checked minima separately from candidates.

Keep counts of invalid and failed trials, and compare decisions with
the recorded warnings. Include the original thresholds throughout.
Agreement would describe these score rises locally. It would give
neither a new warning threshold nor a test for a missing shape term.
A constrained refit would answer a separate question about compensation.

## Records and commands

Save the summary, pair diagnostics and input identity in
[`results/shape_uncertainty/2026-12-28_explain_straight_probe_warnings/`](../../../../results/shape_uncertainty/2026-12-28_explain_straight_probe_warnings/).
Keep figures here. Check the area identity, circular tangential limit,
normal expansion and sign handling without physics.

```bash
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 PYTHONPATH=solvers:.
py=/home/drdeng/miniconda3/envs/EMNerf/bin/python
"$py" -B -m unittest experiments.explain_straight_probe_warnings.test_geometry
"$py" -B -m experiments.explain_straight_probe_warnings.analysis
"$py" -B -m experiments.explain_straight_probe_warnings.plot
```
