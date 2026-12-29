# Profile the outline with three measured pairs

29 December 2026 · investigator-confidence · **Approved after review.**

The user asked how to visualise the range of true shapes when information
is inadequate. The coordinator chose the four passing three-pair cases,
eight positions in both directions, free material, absolute checks at both
resolutions and whole-outline scoring. The original [one-position timing](timing.md) is preserved at fee1f97ad
with its receipt at af550b337. Reviewer-fable replayed that position.
Raising the budget alone still left both sides unfinished. The coordinator
accepted all 15 review points on 29 December and authorised both sets.
The rules below supersede the timing settings. Other details are mine.

## Questions and comparison

Can we find genuinely different shapes that explain the same readings?
Does the region where they disagree contain the whole sampled truth?
Compare the saved checked shapes alone with those same shapes plus all
new passing profile endpoints. Draw individual examples and their
disagreement region. Do not fill gaps between isolated outlines by
interpolating their coefficients. This tests examples we can find.
It cannot assign a probability to the true outline.

Label the original set **10 degree starts**. Use the [29 December ring records](../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl)
and [settings](../../choose_measurements_actively/11_rerun_without_the_material_limit/plan.md).
TG-002 circle and kite, repeats 2 and 3, one centred start already fitted.
Read the shared three-pair row and the checked grid choice **before**
pair four. The free choice has the same checked states. Use no fourth
reading, new start or new noise. Each pair supplies five complex readings
at real frequencies. Known noise SD per real component is 0.0004445.
The absolute limit for 30 components is 43.773 rounded, from the existing
95% noise rule. Use its unrounded value. This is a check on a specified
shape and material, not a 95% band after searching.

Label the second set **zero-gap starts**. Use [placement activity 14](../../choose_measurements_actively/14_start_with_coincident_sensors/plan.md)
at b497480f7. Select every passing three-pair paired A fit, excluding the
cross-connected observations. Both sources contain the same four passing
cases out of twelve. Recreate the checked neighbours on the zero-gap
readings with the same direction, steps and two checks as checked_rule.
The source is now a parameter as reviewer-fable requested. Keep the sets
separate. The changed fitted centre can move the widths independently
of the change in sensor gap.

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

## Changes after review

Keep [06's receipts](../06_finish_the_local_profiles/plan.md) and all
failures. The previous timing used different rules, so include position
zero afresh in the full test. No timed result enters the scores.

Reviewer-fable proposed the following changes and the coordinator agreed.

- Replace 24 steps, 80 working evaluations and a 3-second cutoff by 120
  accepted steps and 400 working evaluations per target. No time cutoff.
  On an unresolved target move halfway back to the last settled pass.
  Allow four such retreats and 16 targets per side. After a successful
  retreat resume toward the next grid distance at most 50% farther
  (at least 0.125 mm increment available), or bisect the bracket.
- After the first settled failure, take three settled midpoint refinements.
  Retain the two settled bounds even if further refinement stalls.
  Call a side bracketed only after all three. A still-passing 8 mm
  endpoint is open. Call a final unresolved endpoint a **geometry edge
  while passing** only if it passes both checks, has speed ratio at most
  0.101 and met a geometry or speed refusal. Otherwise record a solver
  stop. The 0.001 margin and target cap are my implementation choices.
- Also bracket the first rise of 3.84 over the saved centre on both
  resolutions among settled samples. Refine it with three bisections
  using the same retreat rule, at most eight extra targets. Report any
  partial bracket. This is a local one-direction comparison. It does
  not change the primary side outcome. Include its absolute passes as
  examples too. A failed target alone never sets a crossing.
- Freeze all side outcomes for a set before scoring against truth.
  All 16 bracketed means data-limited on these paths. Geometry edges
  or open sides give lower bounds. A solver stop leaves the extent
  unresolved. Apply the coordinator's separate scoring decisions below.

Keep the original safeguards against sharp corners.

- Apply the ring checks before solving and require speed at 4,096 samples
  to stay at least 10% of mean speed. Keep the sliding parameter within
  45 degrees of its anchor and require the new normal to point within
  60 degrees of the original. These local limits can hide other shapes.
- Check 04's jump rule from the previous passing shape. Require predicted
  further drop at most 0.000001 and weakest scaled singular value above
  0.0001 at both resolutions for a settled endpoint.
## Decisions before the full run

**Primary check.** At 4,096 points of the frozen TG-002 truth count a hit
only if every point lies in the union of the filled shapes and outside
their common interior. Use 8,192-vertex polygons. Include boundaries.
Read truth only for scoring after finding the shapes. Report hits per
four attempts, missing sets, fraction of points covered, largest distance
to the region in mm, region area divided by fitted perimeter in mm
(an average width), side outcomes and work. Report both versions per
case. The original saved examples had zero whole hits in four.
Adding examples can only increase coverage. Following reviewer-fable,
the coordinator chose these rules in place of a simple improvement test.

- Count a whole hit only with mean width at most 4 mm and at least 12
  of 16 absolute brackets. Report wider hits as “too few readings for
  2 mm” under this width rule. A narrower hit with too few brackets has
  no verdict.
- Count a miss against the method only if all 16 sides are bracketed or
  geometry edges while passing. Other misses have no verdict. Report
  raw hits, misses, widths and side counts regardless. These selective
  case decisions do not give a confidence level.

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

Four detached case workers, each with one numerical thread, one set at a
time. At most 32 positions and 1,536 targets per set, including 3.84
comparisons. No wall cutoff. Record progress by case and position.
The reviewer measured 6.7 seconds at the first position with retreats
before the extra rise checks. Time varies with the number of stops.
Keep committed data below 5 MB. Run from the root with EMNerf.

```bash
export PATH="$HOME/miniconda3/envs/EMNerf/bin:$PATH" PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
out=results/shape_uncertainty/2026-12-29_profile_the_outline
ten=results/active_sensing/2026-12-29_ring_pairs_no_material_limit
zero=results/active_sensing/2026-12-29_zero_gap_start
nohup nice -n 10 python -m experiments.profile_the_outline.run --source "$ten" --out "$out/ten" > "$out/ten.log" 2>&1 </dev/null &
# Once ten is complete and pushed
nohup nice -n 10 python -m experiments.profile_the_outline.run --source "$zero" --out "$out/zero" > "$out/zero.log" 2>&1 </dev/null &
python -m experiments.profile_the_outline.plot
```

Each output folder holds state.json, case progress and position receipts,
classification.json and scores.json. Report findings in results.md and
plot fit, disagreement and truth at equal physical scales in figures/.
Keep the first timing record and its state at the parent path.

## Amendment before continuing the first set

On 29 December, after starting the 10 degree set, I found the saved
circle draw 3 centre passed the ring's 128-point speed check but had
a minimum-to-mean speed ratio of 0.099356 at 4,096 points. The saved
zero-gap centre likewise has 0.099477. Both are below 0.1. The first
launch therefore refused the former before any target was run on it.

I retain the original ring checks for archived states and their replay.
For a profile starting from a saved curve below the dense speed limit,
shrink only its non-circular shape coefficients in steps of 0.1% until
the dense check passes, at most 10 steps. Restore the prescribed contact
exactly as before. Keep the original normal, centre score, material,
comparison outlines and limits. Every new endpoint must still pass the
dense check. This is a starting adjustment inside the same constrained
search. The angle and target stay fixed. No truth scores had been read.

Keep the failed state and log. For the first set only, add `--continue-set`
to the launch command with output redirected to `ten-continued.log`.
Verify the inputs and reuse the three completed cases unchanged.
