# A geometric limit on fitting the −4 outline

**Every A or C outline is more than 1.33 mm from this −4 target in
symmetric Hausdorff distance.** The same lower bound holds for matching
the 4,096 true samples to a single ordered traversal of a fitted curve.
It applies even with exact measurements and an ideal search.

All 90 A candidates had maximum band half-widths below 1.27 mm. No
A outline with those widths could cover the ordered true samples.
All 95 C candidates had maxima above 1.77 mm, so the bound alone is
inconclusive for C's bands. The [actual C bands](../09_separate_shape_bias_from_noise/results.md)
all missed. [Widths by draw][widths]

![Ten points alternating across the test ellipse, and the lower distance bound at each point](figures/witness.png)

## Why eight crossings are the limit

At [A1][chain], a [stored outline][curve] specifies the two Cartesian
coordinates around the boundary. The [experimental families][families]
A and C use orders up to two. This restriction is outside the default
path. The stored slots for order three in these fits are zero.

An ellipse has a quadratic equation. Substituting the fitted coordinates
gives a trigonometric polynomial of degree at most four. Multiplying by
the fourth power of the unit complex parameter gives an ordinary
polynomial of degree at most eight, without changing its unit-circle
zeros. It has at most eight distinct such zeros unless identically zero.

The [ten marked points][witness] alternate strictly outside and inside
one ellipse. The entire disk of radius 1.33 mm about each point stays
on that same side. Visiting the disks in cyclic order requires a zero
between every successive pair, including the last and first. That
requires at least ten distinct zeros. A curve lying on the ellipse
cannot visit any of the disks.

The [ordered argument][disk] is enough for the geometric interpretation
of the [sampled outline check][score]. No assumption about correspondence
of equal Fourier angles was made.

## Why changing the order cannot evade the distance bound

Symmetric Hausdorff distance at most 1.33 mm would require every true
point to be within 1.33 mm of the fitted curve and vice versa.

1. Five exterior disks occupy five distinct angular sectors. Their
   separating rays start at the nominal centre. A close fit must
   enter each exterior disk.
2. On each ray mark an interior point of the ellipse. The segment
   from the centre to that mark is strictly inside by convexity.
   The rest of the ray stays more than 1.33 mm from the entire true
   curve, as checked below. A close fit cannot reach that part.
3. Choose a fitted point in each exterior disk and traverse these
   five points in **fitted** order. Between any consecutive two,
   a continuous path must meet a separating ray or the centre. The
   fit must therefore go strictly inside the ellipse and come back
   out. Five such arcs still require at least ten zeros.

This second proof uses both directions of distance. It gives no bound
for an unordered one-way comparison alone. The lower bound need not
be sharp. Dropping the −4 term gives the base curve in both families
with displacement 2.56 mm at each equal angle, to the precision shown.

## Checking the constants

The [ellipse][ellipse] uses mm relative to (−28, 128). The zero-based
indices are 32, 529, 1024, 1388, 1721, 2074, 2580, 3085, 3442 and 3776.
The proof uses fixed constants. It needs no search or numerical
intersection solver.

- [Rounding][round] the archived coefficients to integer micrometres
  shifts the outline by less than 0.001 micrometre. The sum of absolute
  component errors bounds the shift everywhere.
- The [disk check][disk] uses interval arithmetic with 30 decimal digits
  on these ten angles. It allows a radius of 1.331 mm, including the
  rounding allowance. It bounds the change in the ellipse polynomial by
  the gradient norm times the radius plus 1,414 times the squared radius
  in the integer scaling of the code. That last constant bounds the
  largest eigenvalue of its quadratic part. Every sign margin is positive.
- The [ray check][rays] uses integer arithmetic. A rational parameter
  traces a semicircle and its opposite. Its angle changes at most twice
  as fast as the parameter. A spacing of 1/4,096 therefore leaves at
  most 1/4,096 radian to a sample. The sum of absolute order times
  coefficient magnitude bounds the speed by 54 mm per radian.
- Rounded down, the five smallest sample distances to the outer parts
  of the rays are 6,393, 1,348, 1,345, 2,750 and 1,347 micrometres.
  Distance to a fixed ray can fall by at most the distance moved.
  Allowing 13.185 micrometres for sampling and rounding still leaves
  more than 1.331 mm. A separate 65,536-angle check also cleared all
  five rays.

## How the example was found and what it implies

On 28 December 2026 I started with the base ellipse from orders +1
and −1. It already gave ten sign changes but a smaller margin. I
adjusted the quadratic using alternating extrema and a linear program
for the signed margins scaled by the gradient. I rounded its coefficients
and kept the ten indices. Only the direct inequalities above establish
the result. The choice used the known truth.

The first check stopped while formatting intervals as JSON. The
finished check uses interval comparisons and exports midpoints for
display. The [initial rays][initial] established 1.30 mm. Moving two
marks outward while still inside the ellipse tightened that bound.
The base and +2 controls gave six and four changes at the same indices.
No optimizer or solver setting changed.

The conclusion concerns this body. A physical prior allowing such
five-lobed departures cannot support uniformly narrow A or C bands.
More flexible outlines would need their own checks for resolution,
noise sensitivity and coverage. The result sets no universal width
and says nothing about how detectable the missing term is in the data.

Use the [planned commands](plan.md#budget-and-outputs) and
`"$py" -B -m experiments.bound_shape_model_error.widths` for the added
width comparison. No fields, fits or new observations were needed.

[chain]: ../../../reference/inverse_information_chain.md#a1-stored-cartesian-fourierlaurent-geometry
[curve]: ../../../../solvers/bem_inverse/continuation/geometry.py#L57
[families]: ../../../../experiments/quantify_shape_uncertainty/family.py#L16
[round]: ../../../../experiments/bound_shape_model_error/verify.py#L32
[ellipse]: ../../../../experiments/bound_shape_model_error/verify.py#L49
[disk]: ../../../../experiments/bound_shape_model_error/verify.py#L64
[rays]: ../../../../experiments/bound_shape_model_error/verify.py#L120
[score]: ../../../../experiments/check_local_coverage/score.py#L17
[witness]: ../../../../results/shape_uncertainty/2026-12-28_bound_unavoidable_shape_error/witness.json
[initial]: ../../../../results/shape_uncertainty/2026-12-28_bound_unavoidable_shape_error/initial_witness.json
[widths]: ../../../../results/shape_uncertainty/2026-12-28_bound_unavoidable_shape_error/widths.csv
