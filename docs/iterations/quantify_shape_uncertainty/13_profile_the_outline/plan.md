# Profile the outline with three measured pairs

29 December 2026 · investigator-confidence · **Review before the full run.**

The user asked how to visualise the range of true shapes when information
is inadequate. The coordinator chose the four passing three-pair cases,
eight positions in both directions, free material, absolute checks at both
resolutions and whole-outline scoring. Only one position on one case is
approved for timing. The other numerical choices below are mine.

## Questions and comparison

Can we find genuinely different shapes that explain the same readings?
Does the region where they disagree contain the whole sampled truth?
Compare the saved checked shapes alone with those same shapes plus all
new passing profile endpoints. Draw individual examples and their
disagreement region. Do not fill gaps between isolated outlines by
interpolating their coefficients. This tests examples we can find.
It cannot assign a probability to the true outline.

Use the [29 December ring records](../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl)
and [settings](../../choose_measurements_actively/11_rerun_without_the_material_limit/plan.md).
TG-002 circle and kite, repeats 2 and 3, one centred start already fitted.
Read the shared three-pair row and the checked grid choice **before**
pair four. The free choice has the same checked states. Use no fourth
reading, new start or new noise. Each pair supplies five complex readings
at real frequencies. Known noise SD per real component is 0.0004445.
The absolute limit for 30 components is 43.773 rounded, from the existing
95% noise rule. Use its unrounded value. This is a check on a specified
shape and material, not a 95% band after searching.

Use the experimental [ring model](../../../../experiments/choose_next_pair/model.py#L15)
from 5bafd63d6 for consistency with these fits. It supplies A1–A4 and B7
outside the default inverse. Keep family C, nine outline numbers and log
permittivity, minimum 4.2, no upper limit. Use 48 nodes to fit and 96
to check the same endpoint. No prior or penalty in the score. Check the
saved centre and alternatives against the original scores before use.

## How to move a point

Take eight equally spaced parameter values on the saved fit starting
at zero. Freeze the outward normal at each. Put a point on that line at
a prescribed signed distance. Force the new curve through that point.
Let its parameter slide, solving for both centre coordinates exactly
each time. This leaves nine free numbers, including material. Check the
map derivative by finite differences without any field solves.

Use [04's reduced fit](../../../../experiments/profile_area_and_permittivity/profile.py#L81)
with the ring residual and derivatives. Carry the last passing solution
and contact angle forward. Try 0.5, 1, 2, 4 and 8 mm on each side.
At the first settled failure of the absolute check at both resolutions,
bisect three times from the passing side. A crossing only concerns the
branch followed here. Keep passing endpoints even when unsettled, but
only continue from a settled one. Internal trial steps are not endpoints.

Follow [06's receipt rule](../06_finish_the_local_profiles/plan.md).
Keep each position once. Reuse the timed position unchanged if the code
and inputs match. Preserve failures. Never count a time limit, a geometry
refusal, a possible jump or disagreement between resolutions as a crossing.

- Apply the ring checks before solving and require speed at 4,096 samples
  to stay at least 10% of mean speed. Keep the sliding parameter within
  45 degrees of its anchor and require the new normal to point within
  60 degrees of the original. These local limits can hide other shapes.
- Check 04's jump rule from the previous passing shape. Require predicted
  further drop at most 0.000001 and weakest scaled singular value above
  0.0001 at both resolutions for a settled endpoint.
- Stop a side on an unresolved target. Limit each target to 24 accepted
  steps, 80 working evaluations and 3 wall seconds, checked between calls.
  This avoids pursuing the [near cusps and long solves of 06](../06_finish_the_local_profiles/results.md#L35).
  Reaching 8 mm still passing leaves that side open.

## Decisions fixed before timing

**Primary check.** At 4,096 points of the frozen TG-002 truth count a hit
only if every point lies in the union of the filled shapes and outside
their common interior. Use 8,192-vertex polygons. Include boundaries.
Read truth only for scoring after finding the shapes. Report hits per
four attempts, missing sets, fraction of points covered, largest distance
to the region in mm, region area divided by fitted perimeter in mm
(an average width), side outcomes and work. Report both versions per
case. Success on this small test requires four whole hits and improvement
over the saved examples. The earlier read-only check found zero of four.
Even four hits cannot establish a general confidence level.

**Too few readings for what precision?** Use the benchmark's [2 mm
outline target](../../../../experiments/benchmark/README.md#L20).
Two passing shapes more than 4 mm apart in symmetric Hausdorff distance
cannot both be within 2 mm of a single answer. Look for a point on one
curve farther than 4 mm from the other in either direction, allowing
for polygon error. A pair like this demonstrates ambiguity under the
chosen data check. Also require their predicted readings to differ by
at most two noise units in total Euclidean length at both resolutions
for strong evidence of poor discrimination. For two fixed equal-prior
Gaussian alternatives this gives at least about 16% optimal error,
by projecting onto the line between their means. This describes the
pair under the assumed noise and model. It is not a population error
rate or a proof about every set of three sensors.

A missed truth, a narrow region or no separated pair cannot establish
uniqueness. The eight other attempts found no passing fit even though
the generated truths passed the noise check. That is a failure to find
a compatible shape in the chosen search or family. It supplies no
evidence by itself that the readings cannot distinguish two shapes.
Keep these eight outside the selected four and visible in the report.

## Budget and commands

One CPU thread. Timing only on circle repeat 2, position zero, both
sides, at most 16 targets. Record wall and CPU time including the checks
but excluding Python imports. No scoring of the other positions now.
After review only, 32 positions including the timed one, at most 512
targets total, one serial process under a 30 minute wall limit.
No retries. Keep receipts, scores and state under 5 MB.

From the repository root in the EMNerf environment, run the timing command.

```bash
export PATH="$HOME/miniconda3/envs/EMNerf/bin:$PATH" PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -m experiments.profile_the_outline.run time
```

Only after review, start the remaining work detached.

```bash
out=results/shape_uncertainty/2026-12-29_profile_the_outline
nohup timeout 1800 nice -n 10 python -m experiments.profile_the_outline.run full > "$out/full.log" 2>&1 </dev/null &
```

Raw output under `results/shape_uncertainty/2026-12-29_profile_the_outline/`
includes `state.json`, one JSON receipt per position and later
`scores.json`. Keep timing findings here in `timing.md`. After the
full run write `results.md` and put report plots in `figures/`.
