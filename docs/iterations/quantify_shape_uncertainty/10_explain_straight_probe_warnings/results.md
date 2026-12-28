# Why straight probes warn on useful fits

**The warning identifies a bad approximation for joint coefficient
changes. It cannot tell whether the fitted family describes the true
outline.** On 100 local +2 fits the linear joint region contained the
true coefficients 64 times. The sampled outline band covered 94 times.

A geometric calculation predicted the large score rises within a factor
of two in both directions for **99 of 99** +2 candidates. It also did so
for **94 of 95** candidates on −4, where every outline band missed.
Keep the warning. Report its direction separately from shape-model error.

![The slide on one fitted outline and predicted versus archived rises on the +2 and −4 cases](figures/warning.png)

## What happens to the curve

Family C adds two numbers for the +2 term. On a circle a combination
of this term and a centre shift can move every label tangentially.
Its first-order normal effect vanishes, even though a finite straight
step in those numbers changes the outline. The [circle check][tests]
reproduces this limit. The fitted curves are only approximately like it.

For each of the 99 local +2 candidates the weakest scaled direction
was probed two standard deviations each way. Median RMS movement was
4.12 mm along the boundary and 0.47 mm normal to it. The median
tangential share of squared movement was **98.7%**. In A it was 24.8%.

The linear area change has opposite signs at the two steps. Their
mean area still exceeded the centre's by a median 58.65 mm², about
2.19 local standard deviations. The area is quadratic in the outline
coefficients, so this part of the change is exact.

[Matching the original normals][expansion] also captures where the
boundary changes. Over 198 signed +2 steps the median RMS error in
physical displacement fell from 0.370 to 0.060 mm with the second-order
term. The median part of that term outside the available normal
directions was 0.120 mm RMS. The projection loses some information.

## How much of the warning does geometry explain?

Each step originally predicted a score rise of four. The observed
rise on +2 was a median 18.31 times that value across both signs.
The [earlier 19.24](../08_check_a_wider_shape_family/results.md#why-the-warnings-matter)
used the largest ratio per fit over all axes.

One calculation accounts only for the exact extra area in the radius
direction. The other converts the second-order normal displacement
into the closest available normal motions. Each uses the saved local
information and the same material step. Neither uses the measured rise
to predict it. [Calculation][prediction] · [Per-probe readings][probes]

| Family C, weakest axis | Candidates | Linear | Area adjustment | Geometric adjustment | Sampled band hits |
|---|---:|---:|---:|---:|---:|
| Base, local | 99 | 0 | 98 | 98 | 94 |
| +2, local | 99 | 0 | 99 | 99 | 94 |
| −4, local | 95 | 0 | 94 | 94 | 0 |
| +2, centred search | 98 | 0 | 98 | 98 | 93 |

Counts require both signed predictions within a factor of two of
the archived rises. The last column uses truth to check the original
band. The centred search reuses the +2 measurements. The missing first
search stays missing. Each row started from 100 attempts.

On +2 the median error factor fell from 18.31 to 1.50 for area alone
and 1.09 with geometry. The corresponding 90th percentiles were 25.60,
1.63 and 1.20. These are 198 signed readings from 99 paired trials.
The [planned comparison](plan.md#reading-the-results) passed on this body.

On the second weakest axis the original prediction passed in 21 of
99 +2 pairs. Both adjustments passed all 99. The other eight axes
passed all 792 pairs under the original rule. All 99 area pairs and
99 permittivity pairs passed unchanged. In family A the original weakest
axis passed on all 96 +2 and 90 −4 candidates.

## Does this matter at the true state?

Use every checked local minimum, including fits above the data limit.
Where the truth has coordinates, compare each joint reading with the
same 95% chi-square reference for eight or ten numbers. The [actual
rise][joint] uses saved predictions at truth. The two adjusted distances
are exploratory and use the true step. They provide no new interval.

| Local fits, 100 each | Linear joint | Area adjustment | Geometric adjustment | Actual rise | Sampled outline |
|---|---:|---:|---:|---:|---:|
| Base A | 96 | 96 | 96 | 96 | 95 |
| Base C | 49 | 74 | 91 | 96 | 94 |
| +2 C | 64 | 84 | 91 | 94 | 94 |

The two resolutions gave the same joint decisions. On +2 C the last
two columns differed on four draws despite having equal totals. The
linear joint region missed the true coefficients on 30 draws where
the sampled band hit. No joint score at truth exists for −4 in A or C.

## Limits and checks

Two archived probes crossed themselves, the weakest axis on base draw
23 and the second on −4 draw 64. The first-axis geometric prediction
on −4 draw 64 missed the factor limit on one side. The local intersection
check could not confirm two allowed base steps and three allowed −4
steps. These remain absent from displacement errors. They retain their
archived scores. No allowed score evaluation failed.

The [plan](plan.md) was written before computing these diagnostics.
On 28 December 2026 one CPU thread read [the previous records][archive].
All 798 minima reproduced the original warnings. Four tests passed.
A separate geometric difference at 1/1,024 of each original step changed
none of the 781 available candidate C weakest-axis comparisons.

The experimental [local check][local] follows the fixed B6 directions
and B7–B8 derivatives and curvature of the [refit][refit]. It sits
outside the default [A1–C12 chain][chain]. No new forward evaluations,
refits, data or solver changes. The [summary][summary] includes all
candidate and minimum counts and input hashes.

This calculation describes the particular straight step. It does not
measure the rise after the other coefficients adjust. That requires a
constrained profile. The [repeatable −4 error][bias] remains even where
the straight score rise is predictable.

[tests]: ../../../../experiments/explain_straight_probe_warnings/test_geometry.py
[expansion]: ../../../../experiments/explain_straight_probe_warnings/geometry.py#L59
[prediction]: ../../../../experiments/explain_straight_probe_warnings/analysis.py#L27
[local]: ../../../../experiments/quantify_shape_uncertainty/local.py#L91
[refit]: ../../../../experiments/quantify_shape_uncertainty/refit.py#L152
[chain]: ../../../reference/inverse_information_chain.md#reading-the-canonical-implementation
[archive]: ../08_check_a_wider_shape_family/results.md
[bias]: ../09_separate_shape_bias_from_noise/results.md
[summary]: ../../../../results/shape_uncertainty/2026-12-28_explain_straight_probe_warnings/summary.json
[joint]: ../../../../results/shape_uncertainty/2026-12-28_explain_straight_probe_warnings/joint.csv
[probes]: ../../../../results/shape_uncertainty/2026-12-28_explain_straight_probe_warnings/probes.jsonl.gz
