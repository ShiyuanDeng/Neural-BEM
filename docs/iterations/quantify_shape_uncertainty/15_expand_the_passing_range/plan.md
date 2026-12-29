# Expand the passing range away from sharp corners

29 December 2026 · investigator-confidence · before running

The coordinator requested the same four zero-gap cases and absolute
data check, multiple passing starts independent of truth, an evaluation
budget, a completeness check before scoring, and a cost estimate only
if all four whole outlines are inside. I chose the details below.
[Review R1 and R5](../13_profile_the_outline/review.md#findings)
shows that two of the original searches missed compatible shapes.

## Questions and fixed comparison

Can searches from other passing outlines escape the sharp-corner
limit? When additional starts stop widening the range, is the whole
sampled outline inside? Keep the [activity 13 zero-gap shapes][old]
as the baseline. Add results cumulatively. No new observations or
reconstruction starts. Use the [paired three-pair fits][source] of
TG-002 circle and kite, draws 2 and 3. The original centred fit,
material recovery, noise, five real frequencies and family C stand.
Check every new retained shape at 48 and 96 nodes, both misfits at
most 43.773 unrounded by the existing 30-component rule. Keep the
dense 10% speed floor. No truth, truth error, or coverage score is
an input to selection, movement, stopping or classification.

## Search and budget

Choose four starts from settled passing profile endpoints with speed
ratio at least half the largest available and at least 0.2. First take
the largest ratio, then the most distant from it, then the lowest
misfit remaining, then the most distant from the selected three.
Use minimum Euclidean distance in the nine outline coefficients. Ties
follow file order. Ignore near duplicates within 0.1 mm if possible.
The original saved fit defines the probes, including on circle draw 3.

Keep the original eight positions. Add three equally spaced points by
arc length along each of the eight arcs. From each start push both ways
at each position. Maximise signed distance from the fixed point to the
nearest curve, positive inside for the outward search and negative
inside for the inward search. This lets the point of contact slide.
Use the local linearised data and normal movement to propose a step,
with damping on the step only. Require an actual gain and a working
data pass. Shorten rejected steps and stop on tiny gains or the budget.
Keep the best endpoint passing the fine check, backing up if necessary.
These are examples of feasible motions. No claim of a global maximum.

Four parallel cases, one CPU thread each, four starts, 64 sides per
start. At most 48 working evaluations per side plus three fine checks,
and two checks per seed. At most 52,256 evaluations total. A refusal
before a field solve also consumes a slot. No clock limit. Aim for a
few minutes. Keep the detached job state, seeds, targets, endpoints and
diagnostics. No extra starts after looking at truth.

## Decisions before reading truth

Freeze the following for every case and round in classification.json
before reading the true outlines. Use the union of filled shapes less
their common interior, with the original 8,192-vertex polygons.
Measure area divided by saved fitted perimeter as mean width in mm. Count final speed ratios up to 0.101 as edge contacts.

- Compare each addition with the preceding range. Call the range stable
  only if **each of the last two starts** adds at most 0.10 mm mean
  width and at most 0.25 mm on any side of 256 fixed probes around
  the original fit. Measure the latter by signed distances to passing
  outlines. Stability is a check for diminishing gains in this search.
  It cannot prove completeness or establish 95% coverage.
- Report how many of the original 16 sides, and all 64, still stick.
  A side sticks if no retained result from its searches reaches more
  than 0.03125 mm beyond the saved fit in that direction, the smallest
  original retreat. Count contacts with the speed limit and budget
  stops separately. This measures escape, not a settled crossing.
- Then check all 4,096 true samples per case, with boundaries included.
  Report whole hits, fraction inside, largest miss and mean width, with
  the old 4 mm width reference separately. Success on containment means
  four whole hits. Compare with the previous two. No new noise test.

## Commands and locations

From the repository root in EMNerf, launch once.

```bash
export PATH="$HOME/miniconda3/envs/EMNerf/bin:$PATH" PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
out=results/shape_uncertainty/2026-12-29_expand_the_passing_range
mkdir -p "$out"
nohup setsid nice -n 10 python -m experiments.expand_the_passing_range.run > "$out/run.log" 2>&1 </dev/null &
```

Record the findings in results.md here. Raw results stay under the path
above. The coordinator did not request any new noise draws.

[old]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/zero/
[source]: ../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/
