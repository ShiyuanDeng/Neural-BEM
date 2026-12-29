# The search left the sharp-corner limit

29 December 2026 · [Plan](plan.md) · [Frozen decisions][decisions] · [Scores][scores]

**The range held all 4,096 sampled points on all four true outlines.**
The previous search covered two whole outlines. The new ranges averaged
6.00 to 8.84 mm wide. All exceed the earlier 4 mm reference. The kite
ranges stabilised under the planned check. The circle ranges still grew.

![Earlier range in teal, additions in gold, saved fit and truth at the same scale](figures/range.png)

These are the [four selected paired fits][inputs] with zero gap, three
pairs, recovered material and two noise draws per TG-002 shape. All
four truths pass the absolute check. The other eight fits in that
source failed the check and are outside this comparison.

| Case | True points inside before → after | Worst miss before → after, mm | Mean width before → after, mm | Stable |
|---|---:|---:|---:|---|
| Circle 2 | 4,096 → 4,096 | 0 → 0 | 3.72 → 8.84 | No |
| Circle 3 | 2,605 → 4,096 | 0.74 → 0 | 2.76 → 7.24 | No |
| Kite 2 | 3,888 → 4,096 | 0.50 → 0 | 4.88 → 6.09 | Yes |
| Kite 3 | 4,096 → 4,096 | 0 → 0 | 4.88 → 6.00 | Yes |

The [earlier range][old] remains part of every comparison. Width is
disagreement area divided by saved fitted perimeter. The old 12-bracket
rule is inapplicable here because we sought feasible shapes directly.
A passing shape supports the range found. It does not establish the
furthest possible outline or give the shading a confidence percentage.

## What escaped and what still stopped

On circle 3 the old fit sat at the speed floor. Ten of its 16 sides
could not take a settled step. The new first start had minimum speed
88% of mean speed, compared with 10% at the old fit. It came from the
[earlier passing endpoints][circle], selected without looking at truth.

**Zero of the original 16 sides and zero of all 64 stuck in each case**
under the planned motion check. Across starts, every side reached at
least 1.37 mm beyond the saved fit, well past the 0.03125 mm threshold.
No direction ended at the speed floor on all four starts. These results
show movement. They do not show convergence.

| Case | Endpoints at speed edge / 256 | Evaluation limit / 256 | Sides at limit on all starts / 64 | Of original 16 |
|---|---:|---:|---:|---:|
| Circle 2 | 14 | 138 | 18 | 7 |
| Circle 3 | 32 | 144 | 17 | 6 |
| Kite 2 | 0 | 11 | 1 | 1 |
| Kite 3 | 0 | 10 | 0 | 0 |

The edge count uses speed ratio at most 0.101. It can overlap with the
evaluation limit. Each other stop followed a gain below 0.0001 mm.
A budget stop can still return a checked passing shape.

## How complete was the search?

Before scoring truth we checked how much each start added. Both final
starts had to add at most 0.10 mm in mean width and 0.25 mm at any of
256 probes on either side. Both circles failed the local check. Circle 2
also failed the mean-width check. The table gives starts three and four.

| Case | Added mean width, mm | Greatest local addition, mm |
|---|---:|---:|
| Circle 2 | 0.046 / 0.113 | 0.686 / 1.585 |
| Circle 3 | 0.016 / 0.099 | 0.736 / 1.485 |
| Kite 2 | 0.002 / 0.003 | 0.030 / 0.007 |
| Kite 3 | 0.014 / 0.006 | 0.109 / 0.030 |

**Follow-up on saved endpoints only.** Keeping all four starts but only
the original eight positions left circle 3 at 4,025 points and kite 2
at 3,919. Both other outlines were inside. Keeping only the first start
at all 32 positions covered all four. Both comparisons retain the old
range. For the first, select position numbers divisible by four in each
seed file. For the second, select all of seed 1.

This check used truth after classification. Denser positions mattered
in these examples. The search changed both how it moves and where it
starts, so we cannot assign the improvement solely to the new seeds.
Even a stable sampled range can miss a region no start has explored.

## Work and cost of testing fresh noise

Run at bf8de3888 from 18:55:42 to 18:56:43 UTC. Four detached case
workers used one numerical thread each. The [launcher][run] wrote
classification.json before scoring any outline. No case failed.
The run took 60.4 seconds elapsed and 174.4 CPU seconds across workers
through classification. It used 26,110 of 52,256 evaluation slots,
including geometry refusals. No wall-clock cutoff was used.

The [search][search] selected four passing seeds by speed, coefficient
distance and misfit from activity 13. It kept the original eight probes
and added three within each arc. It sought signed distance gains on
both sides, with free material and damping only on the proposed step.
Every retained result passed the absolute 30-component limit at 48
and 96 nodes and the dense speed floor. Recomputing the signed motions
from all 1,024 saved endpoints agreed within 0.0000001 mm. Scoring
rebuilt the regions and confirmed the frozen widths.

**Estimate only.** For 100 fresh noise draws per shape, budget about
**4.1 CPU hours**, roughly an hour on four cores with good load balance,
plus data preparation, scoring and storage. The estimate uses 174.4 CPU
seconds here, 120.3 for [activity 13 profiles][prior] and about 1.4 for
the four original fits. Scale those four cases to 200 attempts. The
new search alone accounts for about 2.4 CPU hours. Harder draws and
missing fits could change the cost.

Such a check should retain all draws, including failed searches. Report
how often truth passes, how often the search covers it when it passes,
and how often an attempt returns a covering range. The full acceptance
set has a nominal 95% inclusion rate under the exact Gaussian model.
The search approximates it. **No fresh draws were run.**

[Figure script](../../../../experiments/expand_the_passing_range/plot.py) · [Run state][state] · [All receipts][raw]

[decisions]: ../../../../results/shape_uncertainty/2026-12-29_expand_the_passing_range/classification.json
[scores]: ../../../../results/shape_uncertainty/2026-12-29_expand_the_passing_range/scores.json
[inputs]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/zero/inputs.json
[old]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/zero/scores.json
[circle]: ../../../../results/shape_uncertainty/2026-12-29_profile_the_outline/zero/circle-3/
[run]: ../../../../experiments/expand_the_passing_range/run.py
[search]: ../../../../experiments/expand_the_passing_range/search.py
[prior]: ../13_profile_the_outline/results.md#run-and-checks
[state]: ../../../../results/shape_uncertainty/2026-12-29_expand_the_passing_range/state.json
[raw]: ../../../../results/shape_uncertainty/2026-12-29_expand_the_passing_range/
