# What three pairs leave uncertain about the outline

29 December 2026 · [Reviewed plan and decisions](plan.md) · [First timing](timing.md)

**Corrected after [review](review.md) on 29 December.** The counts stand.
The corrections explain the search misses, distinguish two kinds of
passing pairs, clarify the failed launch and round the zero-gap circle 3
lower bound of 4.637 mm down to 4.63 mm. No fits changed.

**Show where the passing shapes disagree. Leave the confidence level
unspecified.** Both starting gaps covered the whole sampled outline
on circle draw 2 and kite draw 3. Neither gap produced a hit meeting
both the width and search requirements.

| Starts | Raw hits / 4 | Raw misses / 4 | Counted hits | Too few readings for 2 mm by width | Counted misses | No verdict |
|---|---:|---:|---:|---:|---:|---:|
| 10 degree | 2 | 2 | 0 | 2 | 1 | 1 |
| Zero-gap | 2 | 2 | 0 | 1 | 1 | 2 |

Each set had four passing paired fits out of twelve. The other eight
had no range to score. The draws are paired across gaps. These are
two shapes with two draws each, selected for passing the data check.

![Three-pair fit, range found and true outline at equal scale for all eight cases](figures/profiles.png)

[Open the full figure](figures/profiles.png). Each panel spans 120 mm
in both directions. The two thin example curves are the pair with
the largest separation found by our check. No width has been enlarged.
Shading shows places inside some passing shapes and outside others.
An unshaded place could still be disputed by an undiscovered shape.

## Why the shaded region misses

The [independent check](review_check.txt) found true misfits of 28.8,
35.5, 33.2 and 25.4 for circle 2, circle 3, kite 2 and kite 3 at both
gaps. All four true shapes pass the limit of 43.77. **Every missed point
here is a search miss.**

On circle 3 the saved fit sat at the sharp-corner limit. At zero gap,
10 of 16 sides stalled there on all five tries down to 0.03125 mm.
At 10 degrees 11 sides did. The 64% inside at zero gap shows how much
the search found. The readings still admit the whole true circle.

With the exact forward model, a truth in the allowed family and known
independent Gaussian errors, the full set passing the absolute check
would include the true state on 95% of fresh draws before selection.
This follows from the distribution of the noise score at truth. The
drawn region uses only the shapes we found and has no such guarantee.

## How much of the truth was inside?

“Before” uses the fit and its checked neighbours. “After” adds every
profile endpoint that passed both absolute checks, including unsettled
ones. Counts are out of 4,096 true samples. Width is shaded area divided
by fitted perimeter. Miss is the largest distance to the shaded region.

| Starts | Shape, draw | Inside before → after | Width before → after, mm | Miss before → after, mm | Decision |
|---|---|---:|---:|---:|---|
| 10 degree | Circle 2 | 404 → 4,096 | 0.44 → 4.20 | 1.47 → 0 | Too few by width |
| 10 degree | Circle 3 | 66 → 2,747 | 0.07 → 2.61 | 1.67 → 0.62 | Miss |
| 10 degree | Kite 2 | 1,643 → 4,003 | 1.11 → 4.82 | 1.36 → 0.18 | No verdict |
| 10 degree | Kite 3 | 3,271 → 4,096 | 1.11 → 4.93 | 0.73 → 0 | Too few by width |
| Zero-gap | Circle 2 | 556 → 4,096 | 0.45 → 3.72 | 1.49 → 0 | No verdict |
| Zero-gap | Circle 3 | 56 → 2,605 | 0.06 → 2.76 | 1.78 → 0.74 | Miss |
| Zero-gap | Kite 2 | 1,576 → 3,888 | 1.16 → 4.88 | 1.72 → 0.50 | No verdict |
| Zero-gap | Kite 3 | 2,801 → 4,096 | 1.14 → 4.88 | 0.78 → 0 | Too few by width |

The coordinator required a whole hit, mean width at most 4 mm and
at least 12 of 16 sides bracketed. Zero-gap circle 2 met the first
two conditions but had **no absolute brackets**. A miss counts only
if every side bracketed or reached the geometry edge while passing.
Circle 3 met that rule at both gaps. Kite 2 did not.

[10 degree scores][ten] · [Zero-gap scores][zero] · [Scoring code][score]

## Which limits were found?

We froze the following side outcomes before scoring truth in each set.
Each row has 16 sides. A bracket has settled points below and above
the absolute limit after three refinements. An edge reached the speed
limit while still passing. Open means still passing at 8 mm. The last
column counts separate crossings at a rise of 3.84 from that case's fit.

| Starts | Shape, draw | Absolute brackets | Geometry edges | Open | Solver stops | Rise brackets |
|---|---|---:|---:|---:|---:|---:|
| 10 degree | Circle 2 | 3 | 11 | 0 | 2 | 8 |
| 10 degree | Circle 3 | 2 | 14 | 0 | 0 | 3 |
| 10 degree | Kite 2 | 14 | 0 | 1 | 1 | 16 |
| 10 degree | Kite 3 | 13 | 0 | 0 | 3 | 16 |
| Zero-gap | Circle 2 | 0 | 14 | 0 | 2 | 7 |
| Zero-gap | Circle 3 | 3 | 13 | 0 | 0 | 4 |
| Zero-gap | Kite 2 | 14 | 0 | 1 | 1 | 16 |
| Zero-gap | Kite 3 | 13 | 0 | 0 | 3 | 16 |

No case had all 16 sides limited by the readings. Circle 3 gives a
lower bound on the range. Solver stops leave the extent unresolved on
the other three cases at both gaps. The stops included stalls, step
limits, unsettled finer checks and one possible jump.

On the 32 and 30 sides with both crossings, the median distance to
the absolute crossing was 2.625 mm at each gap. For the rise of 3.84
it was 0.969 mm. These are bracket midpoints. The rise answers a
local one-direction question. It does not give a whole-outline band.

[10 degree classifications][ct] · [Zero-gap classifications][cz] · [Profile code][profile]

## Are three pairs enough?

Each pair supplies five complex readings. In **every selected case** two
shapes passed the same 30-component check and were more than 4 mm apart.
No single outline can be within 2 mm of both. This shows ambiguity under
the chosen acceptance rule even where the search stopped early.

| Shape, draw | Separation found, 10 degree / zero-gap, mm | Closest predictions among separated pairs, 10 degree / zero-gap, noise units |
|---|---:|---:|
| Circle 2 | 7.76 / 7.70 | 2.49 / 2.18 |
| Circle 3 | 4.30 / 4.63 | 4.94 / 4.01 |
| Kite 2 | 12.52 / 12.65 | 2.75 / 2.74 |
| Kite 3 | 12.87 / 12.68 | 2.14 / 2.03 |

The first column rounds lower bounds down. The two columns describe
**different pairs**. The largest separations on circle 2 and the kites
were about 7.7 to 12.9 mm. Their predicted readings differ by 5.3 to
9.9 noise units. An optimal direct choice between two such fixed
alternatives with equal prior chances errs less than 0.5% of the time.
Both can pass because the acceptance radius is about 6.6 noise units.

The harder comparisons in the second column are about 4 to 5 mm apart.
None met the planned two-unit limit. The closest was 2.027 on zero-gap
kite 3. The [review's two-shape calculation](review.md#findings) gives
the following rounded upper limits on success with equal prior chances.

| Fixed alternatives found on | 10 degree | Zero-gap |
|---|---:|---:|
| Circle 2 | 89% | 86% |
| Circle 3 | 99% | 98% |
| Kite 2 | 92% | 91% |
| Kite 3 | 86% | 84% |

A procedure within 2 mm of truth could identify which of the two shapes
generated the data. Thus **95% reliability within 2 mm for both shapes
is impossible for the alternatives found on circle 2 and both kites**
under this Gaussian model. Circle 3 gives no such evidence. Its search
stalled. These comparisons concern fixed alternatives in family C at
the three chosen pairs. They do not estimate success on new objects.

## Run and checks

The [10 degree source][src10] and [zero-gap source][src0] used the same
TG-002 contrast 4, one centred start, real frequencies and recovered
material. We reused the fitted centres and three paired readings only.
The zero-gap baseline neighbours were reconstructed with the same
checked rule. No cross-connected or later readings entered the fit.

The experimental ring fit used family C, free material without an upper
limit, 48 and 96 nodes, known component noise 0.0004445 and absolute
limit 43.773 rounded. Each of eight normal lines was probed both ways.
The physical contact could slide in parameter. Trials used the reviewed
120-step and 400-evaluation limits with halfway retreats and no timer.

- **10 degree starts.** The first launch at 18:34 UTC with 5a9719862
  completed three cases in 53.2 seconds. [The fourth failed][failure]
  before any target because its saved speed passed the original check
  but fell below the denser limit. The log says “saved score mismatch”
  because the original speed refusal returned an infinite misfit.
  The [amendment](plan.md#amendment-before-continuing-the-first-set)
  at 1a4531776 kept those cases. The continuation finished at 18:35:59
  in 32.8 seconds. Total 602 targets and 107.3 CPU seconds on profiles.
- **Zero-gap starts.** The complete [committed placement records][src0]
  at b497480f7 supplied the four passing cases. The run at c7c09a991
  finished at 18:37:18 in 66.5 seconds. Total 600 targets and 120.3 CPU
  seconds on profiles. Each set used at most four single-thread workers.

For circle 3 at both gaps, the affected constrained starts needed a
0.1% reduction of non-circular coefficients to enter the dense speed
limit. The archived centres stayed unchanged. Every new passing endpoint
met the dense speed limit. Rechecking the recorded contacts gave errors
below 0.000000000001 m. Recomputed classifications matched the saved
ones. The plot reproduced all widths and largest misses.

[Run code][run] · [Plot code][plot] · [10 degree receipts][rt] · [Zero-gap receipts][rz]

[ten]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/ten/scores.json
[zero]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/zero/scores.json
[ct]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/ten/classification.json
[cz]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/zero/classification.json
[rt]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/ten/
[rz]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/zero/
[failure]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/ten.log#L25
[src10]: ../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl
[src0]: ../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/
[profile]: ../../../../experiments/profile_the_outline/profile.py
[score]: ../../../../experiments/profile_the_outline/score.py
[run]: ../../../../experiments/profile_the_outline/run.py
[plot]: ../../../../experiments/profile_the_outline/plot.py
