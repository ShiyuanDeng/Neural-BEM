# Check local coverage on three fixed shapes

Written 27 December 2026, before data generation or fitting. The user approved
the proposed synthetic line-array checks and CPU fits outside TG-002. No GPU,
newly opened data, random search, solver edits or new branches. I chose the
settings below. Activities 04 and 05 have their own plans and data.

## Questions

- How often do local intervals contain the truth across independent repetitions
  at the same object and layout? What fraction of draws yield an interval?
- What changes if the fit omits a harmonic? What changes if we must find the
  object from a circle? Do the existing trust checks warn about failures?
- Do the linear ellipsoid, the misfit difference and the simultaneous band
  behave alike? Which changes come from search, bias, or width?

This is the coverage part of U5 for exact and omitted-harmonic shapes plus
a paired search check. Background error and a deliberately coarse forward
model are outside this run. The questions concern the fixed family of
[activity 01](../01_weigh_answers_and_measure_local_spread/plan.md).
Its seven outline numbers and log permittivity give eight unknowns. The
maintained solver supplies no such intervals by default.

## Frozen objects, data and search

I chose a near-circle, a moderately distorted shallow body and a larger,
off-centre deeper body. They span the E2 range without selecting by fit.
The two signed negative-order amplitudes in this table are fractions of
radius. The final column is the extra positive-order coefficient in the
omitted model, also a fraction of radius. There is no redraw.

| Object | Centre in mm | Radius in mm | Permittivity | Order −1 | Order −2 | Added order +2 |
|---|---|---:|---:|---|---|---|
| 0 | (0, 120) | 30 | 6.5 | .05 + .025i | −.03 + .02i | .10 |
| 1 | (45, 100) | 27 | 10 | .18 − .12i | .05 + .06i | .06 + .08i |
| 2 | (−75, 146) | 37 | 14 | −.23 + .15i | −.08 − .06i | −.08 + .06i |

The added amplitude is two thirds of the E2 generator's allowed maximum.
It stays fixed for all draws. This tests one type and size of mismatch.

Use [E2 layouts](../../../../experiments/tell_missed_from_ambiguous/line_scene.py)
FEW, MIDDLE and MANY in that order, 20, 40 and 80 real components across
five frequencies. Use its independent nodal reference at 128 and 256 nodes,
requiring the same doubling agreement of 1e−8. Keep the finer data.
Save the modal predictions at truth at cutoffs 24 and 48 with workspaces
48 and 96. Record the differences in noise units. A mismatch above 0.01
in total whitened norm at truth stops setup for review.

For each object and layout use draws 0 through 99 from independent NumPy
default generators seeded with [20261227, 3, object, layout index, draw].
One standard normal per real and imaginary component. Multiply by 5% of
the RMS of the real components of that object's clean field. Supply that
known standard deviation to both fits. Reuse the *standard* draws between
models and starts. Comparisons are paired, with 100 independent repetitions
per cell. No E2 record is loaded.

Each draw has two data models and two ways to reach the same family A.

1. **Local.** Start at truth for exact A. For the extra harmonic use the
   same base A coordinates with the extra term removed. This is an oracle
   diagnostic, not a method for finding an unknown object.
2. **Search.** Run E2 start zero once. Use the 65 mm circle at 120 mm depth
   and its estimated contrast. Use modal Müller, slider, real frequencies,
   no localization and the recovered contrast. Keep the band-1 warm-up at
   0.4 GHz, E2's subsequent band 3 ladder, discrepancy factor 1.1 and
   4 million log-series terms. Record its own validity and data pass at
   both resolutions. From any valid end, regardless of pass, project once
   by the existing nearest-outline rule and refit A. No retries or cut start.
   Report default search separately. Intervals belong to this extended
   procedure only. No truth enters the search.

Both use the [unchanged refit](../../../../experiments/quantify_shape_uncertainty/refit.py)
and [local checks](../../../../experiments/quantify_shape_uncertainty/local.py)
of activity 01, off the default path at B6 and C9–C12. Keep 200 steps,
damping starting at .001, predicted-drop stop 1e−8, check at 1e−6 and
scaled weakest singular value above 1e−4. Check 512-point validity.
Retain small-step and derivative checks, and record minima even above the
data limit. Candidates must also pass E2's 95% chi-square data check with
N degrees of freedom at both resolutions. Trust uses the pre-existing
probe range 0.5 to 2, maximum 1.96 normal deviations at most 30% of
equivalent radius, and the permittivity limits 4.2 to 60. No retuning,
prior, added variance or correction to the widths.

## Readings and decision rules

For each cell keep all 100 draws. Report checked minima, candidates and
trusted candidates separately. For each selection show hits over those
reported, the number of missing intervals, and hits over all draws. The
last is the chance of getting a covering answer. Abstention is distinct
from an interval missing truth. Use Wilson 95% ranges for binomial rates.
Repeated noise on three objects measures no population rate over shapes.

- Use undamped inverse information in noise units and the exact log-area
  gradient. For both log quantities record signed error, predicted standard
  deviation, bias in those units, empirical spread versus predicted RMS
  deviation, median widths and hits at 50, 80, 90, 95 and 99%. Use 1.96
  for the 95% half-width to match activity 01. With 100 draws, expect
  about one miss at 99%. That level is descriptive.
- For exact A, compare the squared error in the fitted information metric
  and the rise in misfit to truth against chi-square thresholds for eight
  unknowns. Report both resolutions. A fit worse than truth by more than
  1e−6 is flagged and excluded from valid likelihood hits. Report the raw
  signed comparison as well. No eight-coordinate truth or such comparison
  is assigned to the omitted model.
- Check the 95% whole-outline multiplier of U2 and 1.96 against the actual
  outline. Project 4096 true points onto the fitted curve by nearest point
  with continuous local refinement. Interpolate the 512 normal standard
  deviations periodically. Require the projections to make a single
  ordered circuit. Count projection failures separately and as no band
  success. Also compare 512 true points. This sampled geometric check
  cannot certify a continuous envelope.
- Compare paired fits by the existing 0.1 information-distance grouping
  rule in the local minimum's metric, the misfit gap, and hits on matching
  minima. Do not discard other draws. Report trust failures and misses.
- The main test is undercoverage of either nominal 95% scalar interval
  at exact-model **local checked minima**, before the data or trust cuts,
  on MIDDLE and MANY. Use one-sided exact binomial tests and Holm correction
  at 5% for these 12 checks. A rejection rules out a general calibration
  claim. Lack of rejection does not establish calibration. Show every cell,
  including FEW and missing outputs, even if a test has no denominator.
  Other comparisons are diagnostic. No selection of new parameters here.

## Budget, commands and outputs

18 clean fields, 1800 default searches at most and 3600 single A attempts
including local checks, with 120 seconds of process CPU per arm per draw.
Up to 12 one-thread workers at low priority. Timeouts are failures and
retain completed work, with incomplete counts marked as lower bounds.
Store inputs, work, stops, scores and failures under
`results/shape_uncertainty/2026-12-27_check_local_coverage/`. Continue
only missing tasks with the same code and settings. No rerun for a poor
answer. Any interruption or change will be recorded in the results.

```bash
export CUDA_VISIBLE_DEVICES="" PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python_exe=/home/drdeng/miniconda3/envs/EMNerf/bin/python
"$python_exe" -B -m pytest -q -p no:cacheprovider experiments/check_local_coverage
nice -n 10 "$python_exe" -B -m experiments.check_local_coverage.run --workers 12
"$python_exe" -B -m experiments.check_local_coverage.report
```

The launch handles setup and each arm separately. Analysis reads saved
records only. Report the actual run, limitations and file links in
`results.md` here. Figures, if used, go in `figures/` here.
