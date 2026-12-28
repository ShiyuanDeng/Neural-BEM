# Explaining the warning does not certify a band

**Keep the joint warning.** Replacing only the predicted rise with
the geometric calculation would admit 99 bands on the fresh +2 case,
with 94 hits. It would also admit 94 on −4, with **zero** hits.
The second-order calculation can help explain a warning. It cannot
protect against a shape term that both families omit.

![Outline hits, misses and missing answers per 100 attempts under the original and hypothetical warnings](figures/warning_decisions.png)

## What would change for a user?

The [replay][rule] changes only the predicted rises on the joint axes.
It keeps the original candidates, thresholds, feasibility checks,
scalar probes and widths. No warning or return was changed in the
archive. Each row has 100 attempts. Counts below are **additional**
accepted family C returns under the hypothetical rule.

| Setting | Added hits | Added misses | Already accepted |
|---|---:|---:|---:|
| Fresh base | 93 | 5 | 0 |
| Fresh +2 | 94 | 5 | 0 |
| Fresh −4 | 0 | 94 | 0 |
| Fresh +2 from a circle | 93 | 5 | 0 |
| Body 1, base, MANY | 0 | 0 | 0 |
| Body 1, +2, MANY | 0 | 1 | 0 |
| Body 2, +2, MIDDLE | 64 | 3 | 33 |
| Body 2, +2, MANY | 18 | 0 | 81 |

No original acceptance was lost, and no A decision changed. The search
reuses the local +2 data. The rows cannot be pooled as independent
objects. [All 1,600 decisions][decisions]

On body 1, 88 of 91 base candidates and 84 of 86 +2 candidates also
failed the scalar rise check. The only new +2 return, draw 35, missed
with a worst normal distance of 3.52 mm. On body 2, MANY, the second
weakest direction caused all 18 original warnings. Focusing only on
the weakest direction would miss those.

## Where the geometric explanation works

Use [the same prediction](../10_explain_straight_probe_warnings/results.md)
on the earlier objects. Each count requires both signed rises within
a factor of two. Missing probes count against success. Error factors
are medians over positive recorded rises, both signs included.

| Family C, weakest axis | Candidates | Both probes available | Original passed | Geometry passed | Original factor | Geometry factor |
|---|---:|---:|---:|---:|---:|---:|
| Body 1, base | 91 | 54 | 0 | 52 | 787.33 | 1.12 |
| Body 1, +2 | 86 | 55 | 0 | 55 | 670.66 | 1.13 |
| Body 2, +2, MIDDLE | 100 | 100 | 41 | 100 | 2.08 | 1.13 |
| Body 2, +2, MANY | 99 | 99 | 99 | 99 | 1.27 | 1.04 |

All four rows met the [descriptive test](plan.md). On body 1, the
obstacle was often geometry itself. A straight step crossed the curve
in 37 base and 31 +2 trials. Even among allowed signs, the local
normal intersection check was unresolved on 73 of 145 and 59 of 141.
These are failures of that geometric comparison, separate from the
recorded misfits. [Probe records][probes]

Predicting a score rise on selected axes does not ensure a usable
joint region. On body 1 with +2 the true coefficients were inside the
linear region 14 times in 86 checked minima. The geometric adjustment
raised this to 49, far below the 84 inside by actual misfit rise.
The corresponding counts were 13, 47 and 88 of 91 on the base.

For body 2 the counts were 74, 89 and 94 of 100 on MIDDLE and 95,
97 and 99 of 100 on MANY. The two resolutions agreed on all these
joint decisions. [Joint readings][joint]

## Why more hits can come with worse shapes

Use the [signed errors](../09_separate_shape_bias_from_noise/results.md)
at corresponding true points. Each entry shows A then C in mm. Each
comparison uses both candidates and two resolved projections.

| Setting | Pairs | RMS of mean offset | Scatter | RMS error |
|---|---:|---:|---:|---:|
| Body 1, base | 88 | 0.026 → 0.157 | 0.340 → 0.718 | 0.339 → 0.731 |
| Body 1, +2 | 85 | 0.364 → 0.211 | 0.338 → 0.714 | 0.495 → 0.740 |
| Body 2, +2, MIDDLE | 72 | 0.717 → 0.141 | 0.546 → 0.625 | 0.899 → 0.636 |
| Body 2, +2, MANY | 42 | 0.757 → 0.124 | 0.292 → 0.344 | 0.810 → 0.362 |

On body 1 with +2, C reduced the average displacement but more than
doubled the scatter. With A widths the C fit would cover only 11
of 85 outlines. With C widths the A fit would cover 79. The original
counts on those pairs were 25 for A and 67 for C.

On body 2, MANY, changing only the width helped none of 42 pairs.
Moving just the centre gave 28 hits. Moving both gave 41. Matching
widths across fits uses true points and is diagnostic only.
[Paired counts][pairs]

## Checks and scope

28 December 2026. One CPU thread read 400 earlier A and C pairs and
400 pairs from [the previous analysis][analysis]. Two substitution
tests passed. Every original candidate, warning decision and hit
count matched. The four unresolved body 1 projections remain missing
from paired geometry and count as no covering answer.

These are selected examples examined after the original results.
No new data, physics calls, fits or changes to the solver.
[Summary and hashes][summary] · [Plan and commands](plan.md)

For the chart, run `"$py" -B -m experiments.check_archived_shape_warnings.plot`
in the same environment.

[rule]: ../../../../experiments/check_archived_shape_warnings/report.py#L24
[analysis]: ../10_explain_straight_probe_warnings/results.md
[decisions]: ../../../../results/shape_uncertainty/2026-12-28_check_warnings_on_earlier_shapes/decisions.csv
[probes]: ../../../../results/shape_uncertainty/2026-12-28_check_warnings_on_earlier_shapes/probes.jsonl.gz
[joint]: ../../../../results/shape_uncertainty/2026-12-28_check_warnings_on_earlier_shapes/joint.csv
[pairs]: ../../../../results/shape_uncertainty/2026-12-28_check_warnings_on_earlier_shapes/pairs.csv
[summary]: ../../../../results/shape_uncertainty/2026-12-28_check_warnings_on_earlier_shapes/summary.json
