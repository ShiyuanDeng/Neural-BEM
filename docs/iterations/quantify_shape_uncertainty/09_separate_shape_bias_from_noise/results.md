# Where the outline error repeats

**The noise estimate tracked the scatter even when the band missed every
outline.** On the −4 control a point of the true outline lay at least
2.64 mm outside both bands on each of 90 paired returns. Combining the
two bands still misses that point. The location can vary by draw.

On the +2 case, allowing +2 cut the root mean square (RMS) of the mean
signed error from 0.452 to 0.058 mm. The wider family also had more
scatter. Its wider bands accounted for part of the improvement.

![Mean signed offsets by position, with mean widths on either side of zero](figures/offsets.png)

## How much error persists as the noise changes?

The [plan](plan.md) uses 100 archived local minima per entry, including
those above the data limit. Each version has the same base object and
standard noise draws. A omits +2, C allows it. Both omit −4.
Distances are in mm, weighted by true arc length.

| True extra term | Fit | RMS error | RMS of mean offset | Scatter | Predicted spread | Repeatable share of squared error |
|---|---|---:|---:|---:|---:|---:|
| None | A | 0.291 | 0.025 | 0.291 | 0.303 | Unresolved near zero |
| None | C | 0.406 | 0.057 | 0.404 | 0.424 | 1.0% |
| +2 | A | 0.538 | 0.452 | 0.292 | 0.303 | 70.4% |
| +2 | C | 0.409 | 0.058 | 0.407 | 0.416 | 1.0% |
| −4 | A | 1.863 | 1.841 | 0.288 | 0.299 | 97.6% |
| −4 | C | 1.895 | 1.838 | 0.466 | 0.435 | 94.0% |

The [pointwise readings][curves] compare the fit with a fixed true point
along the fitted normal. The mean offset is the average over draws.
Scatter uses the sample variance. Predicted spread uses the mean of
the squared local standard deviations. Each is averaged over the true
arc before taking the square root.

The share subtracts the variance of the mean from the squared mean
offset. The base A estimate is −0.00023 mm² after this correction.
A slightly negative estimate is possible with finite samples. It
does not establish zero bias.

Separately, multiplying the mean offsets from draws 0–49 and 50–99
gave 0.204 mm² for +2 A and 0.002 mm² for +2 C. On −4 the values were
3.387 and 3.376 mm². Both checks identify the same three cases where
repeatable error exceeds scatter in squared units.

Restricting to candidates or shared candidates leaves those three
decisions unchanged. The centred search on +2 gives 70.3% and 1.0%
on 99 checked minima each. It shares measurements with the local fits.
The [interrupted search](../08_check_a_wider_shape_family/interruption.md)
remains a missing return. [Full breakdown][summary]

## Did the shape improve, or did the band get wider?

Use only draws with both candidates. At each true point, cross the
distance to one fit with the other fit's local half-width. Each uses
its own nearest point. This diagnostic requires truth. The two mixed
columns cannot serve as confidence bands on an unknown object.

| Truth and start | Shared | A | A with C widths | C with A widths | C | Either original band, all 100 attempts |
|---|---:|---:|---:|---:|---:|---:|
| Base, local | 99 | 95 | 99 | 63 | 94 | 97 |
| +2, local | 96 | 3 | 84 | 52 | 91 | 94 |
| −4, local | 90 | 0 | 0 | 0 | 0 | 0 |
| +2, centred search | 95 | 3 | 83 | 52 | 90 | 93 |

Of the 88 shared +2 draws where C gained a hit, changing just the width
would suffice in 31, just the centre in two, either change in 47 and
both changes were needed in eight. Three additional hits came from C
returning when A did not. The [per-draw table][pairs] gives centre first
and width second in the two-letter columns.

## Can the two bands together protect against −4?

All 90 paired returns missed at least one common sampled point. The
[disk check][disk] bounds the distance from that point to **every**
interpolated segment, including between fitted nodes. It accounts for
the largest speed and half-width slope over half a mesh step.

The smallest lower bound across pairs was 2.6409 mm at 8,192 nodes.
A [second calculation][verify] solved directly for each covariance
action and doubled the mesh. Its smallest bound was 2.6515 mm rounded
down. [Verification record][checks]

An extra check replacing every local width by the widest one on that
fit only established 88 of 90 shared misses. Draws 15 and 64 had wide
C bands elsewhere. That looser bound was inconclusive there. Both pass
the planned local bound. There were no unresolved projections or changes
in the 512 versus 4,096 sample hit decisions across the 798 checked fits.

## Implication for choosing the family

The [simulation design][generator] allows +2, so C is a defensible
sensitivity check for that population. A physical bound on unmodelled
outline detail would be needed to carry that assumption to measured
objects. These observations alone cannot justify excluding −4.

Keep noise spread conditional on the declared family. A large shift
between fits is evidence of sensitivity. Agreement still leaves shape
terms missing from both. Avoid treating the union as a 95% guarantee.
Repeated errors here can include nonlinear fitting bias as well as
omitted terms. This comparison does not identify a population rate.

## Reproduction

28 December 2026, 00:55 UTC, one CPU thread for [analysis][code] of
[27 December records][source]. Zero new observations, fits, forward
calls or reciprocal solves. All archived status counts, errors, width
multipliers and hit checks used in the comparison matched. Three
[small tests][tests] passed. The largest change in the three RMS
summaries on the coarser mesh was under 0.000016 mm.

Use the [planned commands](plan.md#budget-outputs-and-commands), then
run `"$py" -B -m experiments.separate_shape_bias_from_noise.verify`
for the additional denser check. No solver settings changed.

[code]: ../../../../experiments/separate_shape_bias_from_noise/analysis.py
[disk]: ../../../../experiments/separate_shape_bias_from_noise/geometry.py#L78
[verify]: ../../../../experiments/separate_shape_bias_from_noise/verify.py
[tests]: ../../../../experiments/separate_shape_bias_from_noise/test_analysis.py
[generator]: ../../../../experiments/tell_missed_from_ambiguous/line_scene.py#L110
[source]: ../08_check_a_wider_shape_family/results.md
[summary]: ../../../../results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise/summary.json
[pairs]: ../../../../results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise/pairs.csv
[curves]: ../../../../results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise/curves.csv
[checks]: ../../../../results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise/verification.json
