# Test whether the expanded range holds the whole kite

29 December 2026 · investigator-confidence · rules fixed before timing

The user wrote “anything that can keep running without my input”.
The coordinator opened this follow-up under AGENTS.md, Iterations.
At that point the user had not answered the two questions separately
or approved this plan.
The coordinator chose 100 fresh kite draws, one separate timing draw,
CPU only, about 12 single-thread workers and review before the 100.
I chose the numerical decision rules and seeds below.

After [timing](timing.md), the coordinator told the user that both
runs would follow the reviewer's plan check. The user replied **“go”**.
This approves the 100-draw kite run with that check included. Once the
coordinator sends reviewer-fable's verdict, apply and commit any required
changes, push, then run without another approval.

## Questions and decisions fixed before timing

How often does the [expanded range](../15_expand_the_passing_range/results.md)
hold **all 4,096** fixed samples of the TG-002 kite outline, boundaries
included? How much does it miss when the true kite passes the data
check? Does it beat a constant band with the same mean width on each fit?
Follow [the review](../15_expand_the_passing_range/review.md). Circles
wait until their ranges settle. No pooling, replacement or extra draws.

- **Pass at 91 or more whole hits in 100 attempts.** This is a screen
  for poor coverage. If the actual rate is 95%, the chance of 90 or
  fewer is 2.82%. At 85% it is 94.49%. Use a two-sided 95% Wilson
  interval. Even 95 hits would give 88.8–97.8%. A pass cannot certify
  95% within a point or two, continuous containment between samples,
  or performance on other truths, materials or sensor layouts.
- Report separately how often the true state passes both resolutions,
  how often each band holds it among those passes and among rejections,
  and how often a range was returned and stable. Count a missing band
  as a miss for both methods. Keep unstable ranges in the main count.
  Break down missing fits, rejected fits, search failures and scoring
  failures. Do not claim a pass with incomplete scoring or diagnostics.
- Show **mean width in mm and number with widths beside every rate**,
  with median, range and count at or below 4 mm. Missing widths stay
  missing. Width is disagreement area divided by fitted perimeter.
  For each returned range, solve for one constant distance either side
  of that fit giving equal area per perimeter to within 0.000001 mm.
  Freeze both widths without truth. Use the same samples and boundary
  convention. Report paired wins and losses. Claim an advantage only
  with more expanded wins and a two-sided exact paired sign test below
  0.05. A tie gives no evidence that this search earns its cost.
- Trace each miss using the true state's two misfits, fit and search
  status, stability, worst distance outside and the stand-ins below.
  A passing truth outside a returned range proves a search miss. A
  rejected truth can still lie in the range. A miss there alone cannot
  establish a search failure. Record the ideal noise sum of squares too.

## Fixed method and budget

Use only TG-002 kite, contrast 4, the [zero-gap paired design][design]
at 0, 120 and 240 degrees on the 0.30 m ring, five real frequencies
0.4–1.2 GHz. Generate the clean scattered field once with the same
modal solver (cutoff 64). Add independent Gaussian noise of standard
deviation 0.0004445 per real or imaginary component. NumPy default_rng
seed lists are [20261229, 16, draw, stream]. Use draw 0 for timing only,
1–100 for the test, stream 0 for noise in pair, component, frequency
order and stream 1 for the stand-ins. No selection on draw quality.

Only noisy readings and the common centred 65 mm start enter the fit.
Keep the same lowest-frequency band-1 modal_muller and slider warm-up,
no localization or grid search, then the same family C ring fit with
unknown material and conditional continuation. Require a valid stationary
fit passing the unrounded 95th percentile of chi-square with 30 degrees
of freedom (43.773 rounded) at both 48 and 96 nodes. No rescue start.

Reuse [activity 13](../13_profile_the_outline/plan.md) for neighbours
and eight two-sided profiles, at most 16 primary and eight rise targets
per side, 120 steps and 400 working evaluations per target. Keep its
passing states and add [activity 15](../15_expand_the_passing_range/plan.md)
unchanged. Four starts from passing endpoints, 32 positions, two sides,
48 working plus three fine evaluations per side, two checks per start.
No clock cutoff. A stopped side may contribute checked passing shapes.
Freeze stability using both last starts, each adding at most 0.10 mm
mean and 0.25 mm locally at 256 probes. Use 8,192-vertex polygons,
their union less common interior. No extra seeds after a failure.

For every valid fit run [review R2, part C][check] separately. Scatter
150 Gaussian states using the scaled local Jacobian. Push the first
100 directions towards the limit with eight trials each. Require allowed
geometry, dense speed floor and both misfits for each kept shape.
Check 1,024 samples per shape against the actual expanded band. Save
counts, misses and distances for both groups. Never add the stand-ins
to the range. They can reveal nearby omissions but cannot exclude
distant ones. With no usable fit record why scattering is impossible.
With no band retain passing counts and mark containment unavailable.

Save a roster and readings, fit, profiles, endpoints, stand-ins and
classification per draw. Freeze all classifications before scoring any
truth. Only simulation and scoring use the true state. Retain every
failure and partial record. Commit and push the plan and code before
timing. Save the timing result separately. Follow the review sequence
above before launching the 100.

## Commands and evidence

From the repository root in EMNerf, use fresh output directories.
The [runner][runner] records elapsed and worker CPU seconds, revision
and status. Timing gets one worker. The test gets twelve.

```bash
export PATH="$HOME/miniconda3/envs/EMNerf/bin:$PATH" PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -m pytest -q experiments/test_kite_coverage/test_run.py
out=results/shape_uncertainty/2026-12-29_test_kite_coverage
nice -n 10 python -m experiments.test_kite_coverage.run timing "$out/timing"
# After the coordinator sends the verdict and required changes are pushed
nice -n 10 python -m experiments.test_kite_coverage.run coverage "$out/coverage"
```

Keep raw files under that output path, timing in timing.md here and
the eventual test report in results.md. No figures needed for timing.

[design]: ../../choose_measurements_actively/14_start_with_coincident_sensors/plan.md
[check]: ../15_expand_the_passing_range/review_check.py
[runner]: ../../../../experiments/test_kite_coverage/run.py
