# Test whole-outline bands from the fit alone

29 December 2026 · investigator-confidence · before the separate test draw

The user wrote “anything that can keep running without my input”.
The coordinator opened this follow-up under the Iterations rule in
AGENTS.md. The user's “go” covered activity 16 only. The coordinator
chose the [review's next step](../16_test_kite_coverage/review.md#4-one-next-step),
the shapes and draw counts, multiplier, pass mark, rival and CPU limit.
I chose the numerical checks, geometry, seeds and failure rules below.

## Question and pass mark

Can the fit's own local spread cover the **whole sampled outline**
without a search for other passing shapes? Does the band still narrow
as the noise gets larger, as in [activity 16](../16_test_kite_coverage/results.md)?
Compare against the earlier fixed 5.660 mm mean width. One search
on activity 16's timing kite set that width. Use it on both shapes.

Use **91 or more hits out of 100 for each shape separately**. Never
pool draws. A hit needs all 4,096 true outline samples inside or on
the band. Give two-sided 95% Wilson intervals. As [reviewed in activity
16](../16_test_kite_coverage/review_plan.md), exact one-sided 5% tests
per shape support below 95% at 90 or fewer, neither below 95% nor at
least 90% at 91–95, and at least 90% at 96 or more. These are separate
claims. No joint two-shape guarantee or confirmation of 95%.

Keep every failure as a miss for the affected method. No replacement,
fallback, retry or adjustment after any draw. No pooling the test draw
with either set. Report mean width and its available count beside
every hit rate, plus range, median, paired wins and losses, and the
number of misses beyond 0.25 mm. A missing band has no width or
measurable miss distance. Give the smallest constant half-width each
truth needed as the largest distance to the fitted boundary. This
is for scoring only. Within each shape sort by generated noise sum
of squares in noise units, ties by draw number. Show four groups of
25, their widths, needed half-widths and whole hits for both methods.

## Fit and band fixed before drawing noise

Use TG-002 kite and circle, contrast 4, with [activity 16's acquisition
and centred fit](../16_test_kite_coverage/plan.md#fixed-method-and-budget).
Three coincident pairs at 0, 120, 240 degrees on the 0.30 m ring. Five
real frequencies 0.4 to 1.2 GHz, clean modal cutoff 64. Independent
Gaussian noise SD 0.0004445 per real or imaginary component. One centred
65 mm start, no grid or localization, modal_muller and slider band-1
warm-up on the lowest frequency, then family C with recovered material
and the existing conditional continuation. No alternative shape search.

Require a valid fit stationary at 48 and 96 nodes. Record the absolute
misfit check but use all such fits even above that limit. A failed,
invalid or nonstationary fit gives two misses. Where a valid outline
exists still measure its needed half-width. Use only the fitted state,
measurement layout and noise scale to build the bands.

- Take the 30 by 10 real residual Jacobian at 48 nodes, divided by
  known noise SD. This is the experimental ring equivalent of
  [B7–B8](../../../reference/inverse_information_chain.md#b7-geometry-derivatives--forwardreciprocal-traces--complex-data-jacobian),
  outside the default path. Use its full singular value decomposition
  with 1 mm scales for the nine geometry numbers and 0.02 for log
  permittivity. Undo scaling in the covariance factor. No damping,
  prior, residual variance estimate or truncation.
- At each of 8,192 equally spaced fitted parameter values project
  the Cartesian shape derivatives onto the outward unit normal.
  A sideways slide has zero projection. Material has zero direct
  displacement but is free in the joint covariance. Multiply the
  normal row by the covariance factor. Its Euclidean length is one
  local SD. Use exactly **4.28 times this SD** on each side.
- Join adjacent normal segments on each side with straight edges.
  Split crossed quadrilaterals into their valid pieces and take the
  union of the strips, counting overlap once. Report mean width as
  area divided by fitted perimeter. Also save arc-weighted mean and
  maximum nominal full width to expose folds. For the rival use the
  earlier constant-distance band with offset solved from fitted area
  and perimeter alone to within 0.000001 mm of 5.660 mm mean width.
- Flag a near-blind model at smallest/largest scaled singular value
  at most 0.01. Retain all directions without any width cap. At or
  below 1e-10, or with a nonfinite or undefined covariance or normal,
  count a local-band failure. Never turn an unmeasured direction into
  zero spread. Flag a speed ratio at or below 0.101 on 4,096 points
  (fit floor 0.1 on its own grid). Keep the fit and use the same
  unconstrained spread on both sides, with no clipping or refit.
  Report both flags and their outcomes. The fixed band remains
  eligible independently of the local calculation.

## What 4.28 guarantees in the ideal model

For a correct linear model with ten identifiable unconstrained numbers
and known independent Gaussian noise, the fitted error in joint
standard units has ten independent standard normal coordinates.
Its squared length has a chi-square distribution with ten degrees
of freedom. I checked its 95th percentile with SciPy, 18.307038,
whose square root is 4.278672. The probability inside radius 4.28
is 0.950176. Every standardized normal displacement is a projection
of that same error onto a unit vector. None can exceed its length.

Thus the linearized whole outline should be held **at least 95%**
of the time under those assumptions. This is a conservative bound
for all normal displacements together. It is not an exact coverage
rate for a nonlinear fit. Curvature, weak identification, contact
with a constraint and a different fit minimum can break the argument.
The sampled geometry checks no points between the truth samples.

## Seeds, budget and records

A fresh UUID supplies entropy 183424527503876574416317348062442536933.
Use NumPy default_rng with [entropy, shape index, draw], kite index 0
and circle index 1. Noise order is pair, real then imaginary, frequency.
Use **circle draw 0 alone** to test the harder geometry. Then use draws
1–100 of each shape with the same code. No time stop. One CPU worker
for the check and twelve independent one-thread CPU workers for the
200. One fit per draw and one local sensitivity evaluation per eligible
fit. No retuning or extra solves after the check.

Commit and push before circle 0. Keep its result separately, then
run without a further decision. Freeze all band decisions and widths
before scoring the test truths. Save the clean signals, noisy readings,
fits, covariance factors, diagnostics, failures, scores, CSV and counts.
Only simulation and scoring use the true shape. Use fresh output paths.

```bash
export PATH="$HOME/miniconda3/envs/EMNerf/bin:$PATH" PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -m pytest -q experiments/test_bands_from_the_fit/test_band.py
out=results/shape_uncertainty/2026-12-29_test_bands_from_the_fit
nice -n 10 python -m experiments.test_bands_from_the_fit.run check "$out/check"
nice -n 10 python -m experiments.test_bands_from_the_fit.run coverage "$out/coverage"
```

Report the check and the 200 draws in results.md here.
