# Keep the displacement attached to the physical point

30 December 2026 · [Plan](plan.md) · [Comparison in pictures](figures/outlines.png) · [A crossing up close](figures/crossing.png) · [All measurements](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/boundaries.csv)

**The existing addition is exact in the coordinates where the step was computed.**
When we changed point spacing and kept the same numerical step, all 144
comparisons changed by more than 0.01 mm. Carrying the full displacement
with each physical point reproduced every original candidate to rounding
precision. Converting those carried arrows back to Fourier coefficients
and adding them worked just as well.

## What delta c means here

The placement [direction](../../../../experiments/choose_next_pair/rules.py#L210)
is scaled and sometimes halved to get the actual step. We used the resulting
two ends. The nine shape entries give the real and imaginary parts of
Fourier coefficient changes in metres. The last entry changes log-permittivity
and is separate from the outline.

For each original parameter value, evaluate the Fourier series of the
coefficient change. Its real and imaginary parts give the horizontal and
vertical move. Add that arrow to the original point to get the plus
candidate, or subtract it to get the minus candidate.

The dot product with the outward unit normal gives the signed normal
component. The [placement Jacobian](../../../../experiments/choose_next_pair/model.py#L269)
and [map change](../../../../experiments/choose_next_pair/rules.py#L201)
use this first-order quantity. Dropping the tangential part changes a finite step.

[Conversion checks](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/checks.json)
found at most 8.3 × 10⁻¹⁴ mm error against the actual nearby outlines
and 2.7 × 10⁻¹⁴ mm against the code's normal projection. All 36 next-pair
scores replayed within 2.3 × 10⁻¹¹ and every halving count matched.

## Changing only the point spacing

We replayed the [29 December free-angle histories](../../../../results/active_sensing/2026-12-29_ring_pairs_no_material_limit/steps.jsonl)
for six TG-002 scenes, both draws, before choosing pairs four, five and six.
These are 36 fits, including poor fits, with 72 signed candidates.
Two changes of spacing per candidate gave 144 comparisons per method.

We used the known relabellings in the [plan](plan.md), with rates from
0.4 to 1.6. They keep the start point and orientation. Each method is
compared with itself at the original spacing. The gap is the largest
distance from either sampled boundary to the other, in mm.

| How the step was applied | Median gap | Largest gap | Over 0.01 mm | Crossings after respacing |
| --- | ---: | ---: | ---: | ---: |
| Same coefficients at new indices | 0.739 | 12.963 | 144 | 4 |
| Same indices, project to normals, then slider | 0.870 | 12.577 | 144 | 0 |
| Match points, add full x/y | <10⁻¹² | <10⁻¹² | 0 | 0 |
| Match points, move along normals only | <10⁻¹² | <10⁻¹² | 0 | 16 |
| Match points, project to normals, then slider | 0.023 | 7.013 | 84 | 0 |

[Summary](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/summary.csv) · [Distribution of gaps](figures/spread.png)

The four plain crossings occurred only after changing spacing and
reusing the raw coefficient entries. None of the original 72 crossed.
For normal-only moves, eight of the 72 already crossed at native spacing.
The same eight crossed under both relabellings, giving 16 in the table.

![Effect of changing spacing on the fit to the circle](figures/outlines.png)

### Median gap by fitted scene, in mm

| Scene | Same coefficients | Project then slider | Match then slider |
| --- | ---: | ---: | ---: |
| Circle | 3.716 | 3.476 | 0.004 |
| Kite | 0.635 | 0.736 | 0.050 |
| Peanut | 1.068 | 1.018 | 0.137 |
| Star | 1.146 | 1.048 | 0.093 |
| Asymmetric | 0.098 | 0.099 | 0.0004 |
| C shape | 0.333 | 0.581 | 0.037 |

Each cell covers 24 comparisons. Matched x/y and matched normal-only
gaps were below 10⁻¹² mm on every scene. The largest plain change
was the [circle fit at five pairs](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/boundaries.csv#L102).
There the two candidate regions differed by 23.82% of the fitted area.
Across valid plain comparisons the median was 1.28%.

### Does the method preserve the original candidate?

At the original spacing, slider changed the plain candidate by a median
0.457 mm and at most 5.863 mm. Normal-only addition changed it by a median
0.395 mm and at most 6.425 mm. Full x/y reproduced the original.

![Normal-only self-crossing and the largest matched slider spacing effect](figures/crossing.png)

The placement experiment uses direct coefficient steps. Here we also
tested the maintained inverse's default [B6 slider](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92)
and [geometry update](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L195)
in isolation. We projected normal distances in metres onto 32 arclength
harmonics and used CPU slider with weight 10 and storage band 64.

Slider reduced uneven stretching on the original fits. The median
length-weighted variation of local stretch about its mean fell from
3.22% to 0.30%. This measures changes in spacing. Existing unevenness
can remain. Slider refused none of these trials.

## Numerical checks and limits

- We checked crossings at 16,384 points. The 4,096-point gap uses
  nearest segments in both directions. [Checking the maxima at 16,384](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/resolution.csv)
  changed them by less than 0.00006 mm. Below 10⁻⁹ mm the reported gap
  is an upper bound from corresponding marks and area drift is rounded to zero.
- On the planned six three-pair fits, doubling slider storage from 64 to 128
  reduced the matched median from 0.0274 to 0.0147 mm. The maximum stayed
  near 0.242 mm. A [separate check of the worst star case](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/largest_slider.csv)
  reduced 7.013 to 0.0206 mm. The large slider outlier depends strongly
  on resolution. Only this case and the planned subset were rechecked.
- We also applied one common two-mode step to the six actual TG-002
  reference shapes. Over 24 comparisons the median gaps were 1.105 mm
  for plain, 1.365 for indexed slider and 0.078 for matched slider.
  Both matched point moves agreed to rounding precision. No loops occurred.
- The original ten-number family cannot generally store a relabelled
  curve. We used extra Fourier modes for this controlled test. Initial
  shapes agreed within 1.4 × 10⁻¹³ mm. No alternative candidate was
  shortened, fitted or scored. The measured gaps concern applying a
  given step. They do not tell us how the chosen direction or next
  antenna pair changes if we recompute the step in another representation.

## Recommendation

Keep direct addition when the step and fit share a parameterisation.
If points need redistributing, form the finite candidate first and
resample it afterwards. Equivalently, apply the same point mapping to
the full x/y displacement and the base. Keep the crossing check.
Using slider on an already mismatched displacement cannot recover which
point each arrow belongs to.

[Driver](../../../../experiments/choose_next_pair/compare_boundaries.py#L63) · [Input rows and actual steps](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/steps.jsonl) · [Run folder](../../../../results/active_sensing/2026-12-30_compare_candidate_boundaries/)

The main comparison took 43.3 seconds before plotting on one CPU thread.
All checks completed. No solver or placement code changed.
