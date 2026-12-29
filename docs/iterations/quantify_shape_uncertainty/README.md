# What the shape uncertainty estimates support

## Whole outlines on the TG-002 ring

**Use the [band from the fit](17_test_bands_from_the_fit/results.md)
to show uncertainty on the kite. On circles, flag the speed floor.**
The band held all 4,096 outline samples on 100 of 100 fresh kite draws
at 5.145 mm mean width and 98 of 100 circle draws at 7.148 mm. Each
test separately supports at least 90% coverage under its own conditions.
The ideal model's 95% bound is not a measured guarantee.

Use this result only for fits passing their data check, at the tested
contrast, three coincident pairs and known noise level. The band shows
how well these measurements locate the outline. Neither mean width nor
residual reliably identifies a bad draw. The [review](17_test_bands_from_the_fit/review.md)
explains why two spare numbers on circles can let the fit develop a
kink. At a speed ratio of 0.101 or below, mark the affected stretch.
The extreme local width there can mislead as a distance.

Keep the [range from the search](16_test_kite_coverage/results.md)
as a second view of how much passing shapes can differ. It held 97 of
100 kites at 5.697 mm mean width on different draws. It narrowed in
the noisiest quarter, where the fits needed the most room.

## Earlier E2 line-array studies

**Use the scalar ranges to describe local noise sensitivity in a specified
shape family. Withhold an unconditional 95% claim, a whole-outline
guarantee and probabilities for rival shapes.** Keep the extra refit
experimental. The default solver is unchanged.

These are synthetic E2 line-array checks with known background and noise.
The [original plan](01_weigh_answers_and_measure_local_spread/plan.md#L25)
separates the proposed choices from those made during development.
The [implemented changes](01_weigh_answers_and_measure_local_spread/results.md#L40)
use fixed outline directions and modal resolution checks.

U1 asks how much weight to give different solutions. U2 asks how far
noise can move a single solution. The code implements both. Only U2
has been tested directly with repeated noisy measurements.

The [stuck-case study](02_refit_stuck_cases_in_the_fixed_family/plan.md#L6)
addresses part of U4 with a different search. [Repeated noise](03_check_local_coverage/plan.md#L17)
addresses part of U5. These studies give no evidence of coverage on
measured data, with an estimated noise scale or with background error.

A fits seven outline numbers and the material. C and D each free a
different extra pair of outline numbers. A candidate passes the local
minimum and data checks. A trusted candidate also passes the warnings.
Here “trusted” names the code's test. It gives no coverage guarantee.

## Reviewer questions in order of consequence

**1. Can every warning pass while the band misses the shape?** Yes.
With one omitted harmonic and a local start, object 1 on MANY passed
all checks 100 times. Area covered 96 times, permittivity 99 and the
[whole outline only 29](03_check_local_coverage/results.md#L90).

From a circle on those same data, [85 of 100 produced a trusted answer][searched].
Area covered 82, permittivity 84 and the outline 26. On object 2, an
[independent geometric bound](03_check_local_coverage/results.md#L122)
confirmed all 200 local misses on MIDDLE and MANY.

The warning checks curvature and feasibility inside the family.
An omitted shape term can shift the centre by more than the noise spread.
On a fresh object with a known +2 omission, [freeing that term](08_check_a_wider_shape_family/results.md#L10)
raised covering answers from 3 to 94 per 100 attempts. On 96 shared
returns the median worst error fell from 1.14 to 0.81 mm and the
median band half-width increased by 43%.

Every C candidate on the new object [raised a warning](08_check_a_wider_shape_family/results.md#L84).
With an omitted −4 term [neither family covered once](08_check_a_wider_shape_family/results.md#L41).
All 90 A candidates passed the warnings there. Use C to show sensitivity
to the shape model. Neither the residual nor the warnings can select
a reliable band in these examples.

On the fresh +2 case [repeatable error](09_separate_shape_bias_from_noise/results.md)
accounted for 70% of A's squared outline error and 1% of C's over
100 local minima each. On −4 the shares were 98% and 94%. Each of the
90 paired −4 returns missed a common true point by at least 2.64 mm
even after allowing both bands' local widths.

On that −4 object, [a geometric bound](12_bound_unavoidable_shape_error/results.md)
puts **every** A or C outline more than 1.33 mm away in symmetric
Hausdorff distance, regardless of the search. The same bound holds
for an ordered match to the true samples. All 90 returned A bands had
half-width below 1.27 mm everywhere. Even the best possible A centre
could not cover those samples at those widths.

The [curvature warning](10_explain_straight_probe_warnings/results.md)
does flag a real problem with the joint coefficient region. On the
100 local +2 minima in C, it contained the true coefficients only 64
times. The physical outline band covered 94 times. These are distinct
questions. A step that mostly slides labels along the outline can
still bend it enough to change the measured response substantially.

Accounting for that slide explained both signed score rises on the
weakest axis within a factor of two for all 99 +2 candidates. Using
that calculation to [replace the joint rise check](11_check_warnings_on_earlier_shapes/results.md)
would also accept 94 of 95 candidates on −4. All 94 missed.
**Keep the joint warning. Report shape-model sensitivity separately.**

**2. Will a user actually get a covering interval?** The local test
starts at the right shape for exact data. On three fixed objects the
[12 primary scalar counts](03_check_local_coverage/results.md#L31)
were 94 to 99 hits per 100. These were one-sided checks for undercoverage
with known noise and 100 draws per cell. A modest error could go undetected.

With the circle search and an extra A refit, [445 of 900 exact trials](03_check_local_coverage/results.md#L132)
returned a candidate interval. Area covered on 434 of those 445.
That is a covering answer on 434 of 900 attempts. Keep availability,
coverage among returns and success per attempt separate.

**3. Does a quadratic interval follow the refitted misfit?** Sometimes.
On [MIDDLE 163](04_profile_area_and_permittivity/results.md#L10)
the two predicted widths for A fall inside the crossing brackets.
These examples were selected after earlier results. The [follow-up](06_finish_the_local_profiles/results.md#L40)
kept the 156 original attempts and added 92. Five timed out.

| MIDDLE 163 | A centre | A local range, outer bounds | D centre |
|---|---:|---:|---:|
| Area in cm² | 18.581 | 17.8674–19.2543 | 16.212 |
| Permittivity | 9.0365 | 8.8844–9.2097 | 9.7090 |

Freeing order −3 in D moved **both estimates outside the A ranges**.
The [D centre][d-centre] fits the data better and has two more free
numbers. These are two model choices. The misfit difference cannot
assign probabilities to them.

D has [crossings](06_finish_the_local_profiles/results.md#L19) for larger
areas and lower permittivities. The other sides encounter nearly cusped
shapes or time limits. Withhold both D widths.

On [FEW 124](06_finish_the_local_profiles/results.md#L35) the fit improves
at the predicted lower area and upper permittivity limits at both
resolutions. Withhold both A widths there too.

**4. Does one passing group settle ambiguity?** No. The [25 December run](01_weigh_answers_and_measure_local_spread/results.md#L10)
refitted 16,975 passing ends. All 160 pools with a candidate had only
one group. Only 19 of 38 ambiguous pools were complete for the tried ends.
An edge could fit better. The remaining feasible mass is unknown.

For a single supported group the normalized weight is one by construction.
The [813 budget decisions](01_weigh_answers_and_measure_local_spread/results.md#L139)
could all be reproduced without a numerical weight. This tests the
handling of missing pairs and fallbacks. It leaves U1 unvalidated.

Suspend rival weights. First establish two separated stationary solutions
in the same family, verify the local minima and specify the physical prior.
Then compare the proposed weights to integration around each solution,
including any boundary truncation. This still leaves undiscovered solutions open.

**5. Should the failed-search refit be automatic?** No.
In [103 previously stuck cases](02_refit_stuck_cases_in_the_fixed_family/results.md#L10),
74 met both tolerances by 20 starts. The first start accounted for 62.
Those cases were selected by failure and used a different search budget.

On [200 new objects](05_test_one_refit_after_a_failed_search/results.md#L11)
the hybrid gained 10 recoveries within A and 13 outside A. Of 19 new
answers outside A, [six missed the shape tolerance](05_test_one_refit_after_a_failed_search/results.md#L38)
despite scalar area errors below 2.3%. Neither cohort passed the planned rule.

In the [independent repeat](07_test_a_material_fallback/results.md#L11)
the ordinary refit added 15 recoveries within A and two outside A.
Across both runs, all 25 new returns within A met both tolerances.
Outside A, [eight of 23 were wrong](07_test_a_material_fallback/results.md#L62).
These counts require knowledge of the simulated population.

[Rejecting low starts up front](05_test_one_refit_after_a_failed_search/results.md#L79)
would have lost 12 default recoveries. The alternative [material reset](07_test_a_material_fallback/results.md#L49)
used 8, twice the known background, after a failed search with an
out-of-range projection. It added one recovery in 55 triggers at a cost
of 1,113 CPU seconds. I would leave it off.

[searched]: ../../../results/shape_uncertainty/2026-12-27_check_local_coverage/coverage.csv#L2011-L2013
[d-centre]: ../../../results/shape_uncertainty/2026-12-27_finish_the_local_profiles/tasks/middle163-D-fit-centre/attempt-1/receipt.json

## What is being estimated

The maintained [inverse chain](../../reference/inverse_information_chain.md#L35)
runs A1–A4 forward predictions, B5–B8 residuals and derivatives, then
C9–C12 damped trials and stopping. The [E2 line fit](../../../experiments/tell_missed_from_ambiguous/line_fit.py#L227)
uses this route with a short schedule. The default produces no intervals.

The proposal assumed the stored fits could be rescored without new
solves. [Inspection of their records](01_weigh_answers_and_measure_local_spread/plan.md#L38)
found no saved derivatives. Of 16,975 labelled passing ends, 15,496
stopped at a discrepancy threshold. Passing it does not imply stationarity.

The [experimental refit](../../../experiments/quantify_shape_uncertainty/refit.py#L152)
uses the same forward physics, divides the residual and derivatives by
the supplied noise scale and changes the B6 directions and C9–C12 loop.
It uses reciprocal geometry derivatives and a central material difference.

[Family A](../../../experiments/quantify_shape_uncertainty/family.py#L16)
has seven outline numbers and log permittivity. A positive real first
coefficient fixes the starting angle. The centre supplies two numbers,
radius one, and two complex shape coefficients supply four.

The fixed directions span the same normal motions as the seven slider
harmonics on a circle. Away from a circle the spans can differ. A stopped
slider fit need not be stationary in this family. The refit changes
the statistical model as well as the optimizer.

These [two changes](01_weigh_answers_and_measure_local_spread/plan.md#L11)
were explicit. The implementation fixes shape coordinates and uses two
modal resolutions. The proposed 64 and 128 solver nodes do not apply to
modal cutoffs. The nodal reference generates separate synthetic data.

The starting point and return rule differ across activities.

| Activity | What was allowed |
|---|---|
| [01, old passing ends](../../../experiments/quantify_shape_uncertainty/refit.py#L286) | Try nearest projection, then the retained Fourier coefficients if needed. Check each group's representative locally. |
| [03, circle search](../../../experiments/check_local_coverage/fit.py#L43) | Project any valid end once, refit A and check the local solution. An interval requires a data pass. Report the additional warnings separately. |
| [04 and 06, local profiles](04_profile_area_and_permittivity/plan.md#L11) | Fix log area or log permittivity in turn and refit the remaining coordinates. Check both sides of each centre at both resolutions. |
| [05, recovery](../../../experiments/test_one_refit_after_a_failed_search/arms.py#L23) | Keep a passing default. After failure try one projection and refit if possible. Score the returned shape after the two-resolution data check. No interval or full perturbation check is required. |
| [07, material fallback](../../../experiments/test_a_material_fallback/arms.py#L14) | Change only the projected starting permittivity if outside 4.2–60. Use 8 once and fit it freely. All earlier returns stand. |
| [08, shape sensitivity](../../../experiments/check_a_wider_shape_family/fit.py#L79) | Give A and C the same curve and material at the start. Use either a supplied local start or a common projected circle-search result. Keep nonreturns in the comparison. |

With independent Gaussian real and imaginary errors at known common
scale, the squared length of the normalized residual is twice the negative
log likelihood up to a constant. The local information matrix is the
Gram matrix of the normalized derivatives.

Its [inverse](../../../experiments/quantify_shape_uncertainty/local.py#L28)
gives the linearized covariance. It excludes optimizer damping and
has no prior. This approximation neglects residual-weighted second
derivatives, boundary truncation, model error and other solutions.
Small remaining descent and a few probes cannot exclude a saddle.

[Log area and log permittivity](../../../experiments/quantify_shape_uncertainty/spread.py#L43)
use the full covariance. Each scalar is free to vary as the other adjusts.
Exponentiating the endpoints gives asymmetric ranges in physical units.
The two intervals are separate marginal statements.

The area and material compensate. The [complete pools](01_weigh_answers_and_measure_local_spread/results.md#L218)
had median correlations of −0.961, −0.888 and −0.857 from FEW to MANY.
Freeing the other scalar increased the median spread by factors of
3.66, 2.17 and 1.94. Treating material as known would understate it.

The [width decision](../../../experiments/quantify_shape_uncertainty/pools.py#L286)
compares the **full** log-area width with the log of 1.3, about 0.262.
This asks whether the two endpoints can be that far apart. It differs
from comparing the reported half-width with a shift from the centre.

Three uses of 95% answer different questions.

| Reference | Question and limit |
|---|---|
| [Absolute misfit](../../../experiments/tell_missed_from_ambiguous/checks.py#L17) | Is a given state compatible with the specified noise? Use the number of real components, 20, 40 or 80. After selecting a fit this is a filter. It gives no probability that the fit is correct. |
| [One scalar](04_profile_area_and_permittivity/plan.md#L15) | A half-width of 1.96 standard deviations predicts a rise near 3.841 when other coordinates adjust. This needs local regularity. |
| [Eight unknowns](03_check_local_coverage/results.md#L67) | The joint chi-square reference is about 15.51. On exact FEW the linear ellipsoid covered 249 of 299 checked local fits, while the misfit rise covered 291. Neither comparison is defined at a truth outside A. |

[Normal displacement](../../../experiments/quantify_shape_uncertainty/family.py#L120)
keeps motion perpendicular to the curve. The [band multiplier](../../../experiments/quantify_shape_uncertainty/spread.py#L24)
uses the length of the closed curve of standardized response directions
at 512 nodes to approximate a simultaneous threshold.

The [20,000 Gaussian draws per fit](../../../experiments/quantify_shape_uncertainty/spread.py#L11),
seed 20261225, tested that linear approximation. On the six development
cases [increasing the
number of outline nodes to 2,048](01_weigh_answers_and_measure_local_spread/review_plan_codex.md#L220)
changed each multiplier by less than 0.00001. All 160 candidate pools
passed the [94.5% simulation check](01_weigh_answers_and_measure_local_spread/results.md#L221).

The [geometric check](../../../experiments/check_local_coverage/score.py#L17)
compares the band's width to the true outline at 4,096 points. A pass
cannot certify what happens between the sampled points. A [second
projection method](08_check_a_wider_shape_family/results.md#L131)
reproduced all 200 decisions in the primary family comparison.

[Relative weights](../../../experiments/quantify_shape_uncertainty/pools.py#L218)
use a Laplace approximation for each group. The likelihood at the fit
is multiplied by the [prior density](../../../experiments/quantify_shape_uncertainty/pools.py#L69)
and divided by the square root of the information determinant.
This assumes an interior, isolated peak and a slowly varying prior.
The common factors cancel within one family and observation.

The main density is flat in outline coefficients and log permittivity.
The [size-sensitive alternative](01_weigh_answers_and_measure_local_spread/decision_plan_coordinator.md#L26)
uses the inverse seventh power of area-equivalent radius. At an area
ratio of 1.3 this alone favours the smaller body by about 2.5 to one.
That preference motivated the choice of the flat density.

The simulation density uses permittivity times the inverse fourth power
of the first coefficient inside the generator limits. It omits +2 and
redraws of invalid shapes. The code flags support edges within two
standard deviations without integrating the truncated density.

With this density [32 of 160 pools lose all support](01_weigh_answers_and_measure_local_spread/results.md#L102).
Among the other 128 the row stays the same under all three densities.
None of them contains a pair on which to test relative weights.

## How the consequential settings were chosen

| Choice | Evidence and limit |
|---|---|
| Fixed outline family | [Six development cases](01_weigh_answers_and_measure_local_spread/plan.md#L51) used FEW 0 and 1, MIDDLE 0 and 1, MANY 1 and 2. Moving harmonics led to different endpoints. A gave reproducible refits and better conditioning than the generator family. [The choice](01_weigh_answers_and_measure_local_spread/decision_plan_coordinator.md#L7) followed those results. |
| Added shape terms | C adds order +2 and contains the E2 generator. D adds −3 to A. In [103 C candidates](01_weigh_answers_and_measure_local_spread/results.md#L185) the area width ranged from 0.98 to 4.1 times A's. In MIDDLE 163, D took the quadratic width from 0.07447 to 0.38420 and failed the warnings. |
| Noise and resolution | [E2](../../../experiments/tell_missed_from_ambiguous/line_data.py#L58) supplies 5% of the clean field's RMS over both real components as known noise. The [modal fit](../../../experiments/tell_missed_from_ambiguous/line_fit.py#L53) uses cutoff and workspace 24 and 48, the check 48 and 96. [Nodal data](03_check_local_coverage/results.md#L165) use 128 and 256 nodes. Correlated errors, background error and estimated noise remain untested here. |
| Circle search | [Initial radius 65 mm at depth 120 mm](../../../experiments/tell_missed_from_ambiguous/many_starts.py#L37), weak contrast increment 0.001, contrast floor 0.05. The [E2 schedule](03_check_local_coverage/plan.md#L62) uses band 1 at 0.4 GHz, then 3, discrepancy factor 1.1. In [480 development fits](../choose_measurements_actively/02_tell_a_missed_fit_from_ambiguous_data/plan.md#L74) keeping discrepancy stopping helped avoid fitting early noise. There is no test here of the optimal factor. |
| Work cap | [Four million series terms](../choose_measurements_actively/02_tell_a_missed_fit_from_ambiguous_data/decision_plan_coordinator.md#L173) exceeded every passing development fit's usage. [Repeating 22 cut label fits at 16 million](../choose_measurements_actively/02_tell_a_missed_fit_from_ambiguous_data/results.md#L153) changed no label. This check does not cover separate CPU timeouts. |
| Numerical checks | [Refit](../../../experiments/quantify_shape_uncertainty/refit.py#L36) uses log-material step 1e−6, initial damping 0.001, at most 200 steps and predicted drop 1e−8. Accept at 1e−6 with weakest column-normalized singular value above 1e−4. Near-cusp speed threshold is 5% of the mean. [Doubling and finite differences](01_weigh_answers_and_measure_local_spread/results.md#L245) gave one derivative warning on FEW 123. |
| Grouping and small steps | [Group](../../../experiments/quantify_shape_uncertainty/pools.py#L100) within 0.1 local standard deviations of the first member. Small probes at 0.1 check for drops over 1e−6. This [separates numerical error from descent](01_weigh_answers_and_measure_local_spread/decision_plan_coordinator.md#L79). In 891 matched pairs the [largest distance](03_check_local_coverage/results.md#L145) was under 0.00026. |
| Warnings | [Probes at 2 and scalar endpoints at 1.96](../../../experiments/quantify_shape_uncertainty/pools.py#L195) check feasibility and a rise ratio of 0.5 to 2. Limit 1.96 normal deviations to 30% of equivalent radius and material endpoints to 4.2–60. [FEW 1](01_weigh_answers_and_measure_local_spread/plan.md#L80) had a rise ratio up to 27.9 in development. No optimal cutoff or warning sensitivity is established. |
| Rival decisions | The [source choices](01_weigh_answers_and_measure_local_spread/plan.md#L27) define a differing area ratio of 1.3 and weaker-weight cutoffs 0.05 and 0.01. The [second side](../../../experiments/quantify_shape_uncertainty/pools.py#L252) is the largest smaller weight over differing pairs. Neither decision was exercised on a real pair of refitted solutions. |
| Recovery | [Review](02_refit_stuck_cases_in_the_fixed_family/review_plan_codex.md#L64) and [decision](02_refit_stuck_cases_in_the_fixed_family/decision_plan_coordinator.md#L15) replaced 0.23 with symmetric difference below 10% of true area and relative contrast-image error below 0.35. All 30 best development fits met both. The [new sensitivity check](05_test_one_refit_after_a_failed_search/results.md#L54) accepted 0, 13 or 19 extra outside-A returns on shape alone at 5%, 10% or 23%. |

## What changed after seeing results

The [initial review](01_weigh_answers_and_measure_local_spread/review_plan_codex.md#L206)
records that the choice of family, probe limits, width rule and edge
flag followed development results. Some labelled E2 examples and the
distribution of stored misfits were already known. These choices were
informed by the problem. Their optimal values remain unknown.

The [25 December run](01_weigh_answers_and_measure_local_spread/results.md#L28)
pinned code at `d6a4171c9` after development. It reports no retuning
after the first labelled result. The stored-rival comparison came later.
The [stuck-case run](02_refit_stuck_cases_in_the_fixed_family/results.md#L3)
used `e9f4fe163` and the revised tolerances before its labelled fits.

On 27 December the [coverage test](03_check_local_coverage/plan.md#L24)
fixed the shapes, 10%-of-radius omitted term, draws and primary tests
before fitting. The [12 undercoverage tests](03_check_local_coverage/plan.md#L115)
use a one-sided exact test with Holm correction at 5%.

The [rescue comparison](05_test_one_refit_after_a_failed_search/plan.md#L27)
fixed the two cohorts, time limits, paired comparisons and five percentage
point practical thresholds. These were design choices, with no retuning.
The [independent repeat](07_test_a_material_fallback/plan.md#L23)
kept those limits and the minimum of ten pairs with different recovery
outcomes. The time limit was 120 CPU seconds per procedure, including
the cost of the shared search. Its effect beyond that limit is unknown.

The last eight [profile slots](04_profile_area_and_permittivity/results.md#L52)
were allocated after the counting error. The independent band check,
illustrative draw and split by starting permittivity were follow-ups
on saved records. They changed no fitted value or threshold.

The [profile continuation](06_finish_the_local_profiles/plan.md#L5)
kept the original targets and read all earlier fits in place under
the corrected 288-slot limit. The [material reset](07_test_a_material_fallback/plan.md#L5)
responded to the low starting values in the first studies. We fixed
one value before generating the next 200 objects and did no sweep.

The [wider family](08_check_a_wider_shape_family/plan.md#L7)
was chosen because we knew which harmonic was missing. The old failures
are selected examples. The fresh controls and primary comparison were
fixed before fitting. The [launcher correction](08_check_a_wider_shape_family/interruption.md)
kept the original records and one interrupted search.

The [split of warnings by direction](08_check_a_wider_shape_family/results.md#L84)
followed scoring. For the new +2 case the largest straight-probe rise
was typically 19 times its prediction. The scalar directions stayed
close to their predictions. No warning limit was adjusted.

On 28 December we used the same records to [separate bias and scatter](09_separate_shape_bias_from_noise/plan.md),
[explain the score rises](10_explain_straight_probe_warnings/plan.md)
and [check the earlier shapes](11_check_warnings_on_earlier_shapes/plan.md).
The geometric calculation and width swaps are retrospective diagnostics.
No observation, fit or original decision changed.

## Smallest checks that would change this reading

1. **Family choice.** Give a physical reason for admitting or excluding
   the missing terms before looking at another object. Test the fixed
   rule on fresh objects, reporting both missing and covering answers.
2. **Warnings.** Compare a straight probe with a constrained refit along
   the weakest direction on a warned +2 fit and a −4 miss. The straight
   step's geometry now explains much of its score. The open question is
   how much rise remains after other directions adjust. Two examples
   cannot set a new threshold.
3. **Instrument error.** Before transferring the intervals, check the
   noise scale and component correlations on independent repeats. A
   check on one repeated measurement cannot test shape bias.
4. **Rival weights.** The first missing observation is still a pair of
   valid, separate minima for the same data in the same coordinates.
   Until then there is no empirical comparison for the weight cutoffs.
