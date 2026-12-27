# What the shape uncertainty estimates support

**Use the scalar ranges to describe local noise sensitivity in a specified
shape family. Withhold an unconditional 95% claim, a whole-outline
guarantee and probabilities for rival shapes.** Keep the extra refit
experimental. The default solver is unchanged.

These are synthetic E2 line-array checks with known background and noise.
The [original plan](01_weigh_answers_and_measure_local_spread/plan.md#L25)
separates the proposed choices from those made during development.
The [implemented changes](01_weigh_answers_and_measure_local_spread/results.md#L40)
use fixed outline directions and modal resolution checks.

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
Test a predeclared larger family on a new shape with the same omission
before proposing a correction. A larger multiplier alone has no support here.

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
the predicted widths for both scalars fall inside the crossing brackets.
On [FEW 124](04_profile_area_and_permittivity/results.md#L32)
the fit improves at the predicted lower area limit. Withhold both widths there.

The examples were selected after earlier results. The [task count](04_profile_area_and_permittivity/interruption.md#L3)
limited the new profiles to A. The most direct missing comparison is
MIDDLE 163 with the extra order −3 term in D. Report a failed crossing
or a better feasible value as such.

**4. Does one passing group settle ambiguity?** No. The [25 December run](01_weigh_answers_and_measure_local_spread/results.md#L10)
refitted 16,975 passing ends. All 160 pools with a candidate had only
one group. Only 19 of 38 ambiguous pools were complete for the tried ends.
An edge could fit better. The remaining feasible mass is unknown.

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

One small next check would compare a single physically plausible material
fallback after a failed search against the existing procedure. Fix its
value from the measurement context before looking at outcomes. Keep time,
starts and return rules matched. [Rejecting low starts up front](05_test_one_refit_after_a_failed_search/results.md#L79)
would have lost 12 default recoveries.

[searched]: ../../../results/shape_uncertainty/2026-12-27_check_local_coverage/coverage.csv#L2011-L2013

## What is being estimated

The maintained [inverse chain](../../reference/inverse_information_chain.md#L35)
runs A1–A4 forward predictions, B5–B8 residuals and derivatives, then
C9–C12 damped trials and stopping. The [E2 line fit](../../../experiments/tell_missed_from_ambiguous/line_fit.py#L227)
uses this route with a short schedule. The default produces no intervals.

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

The starting point and return rule differ across activities.

| Activity | What was allowed |
|---|---|
| [01, old passing ends](../../../experiments/quantify_shape_uncertainty/refit.py#L286) | Try nearest projection, then the retained Fourier coefficients if needed. Check each group's representative locally. |
| [03, circle search](../../../experiments/check_local_coverage/fit.py#L43) | Project any valid end once, refit A and check the local solution. An interval requires a data pass. Report the additional warnings separately. |
| [05, recovery](../../../experiments/test_one_refit_after_a_failed_search/arms.py#L23) | Keep a passing default. After failure try one projection and refit if possible. Score the returned shape after the two-resolution data check. No interval or full perturbation check is required. |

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

The original 20,000 Gaussian draws per fit, seed 20261225, tested that
linear approximation. The [new geometric check](../../../experiments/check_local_coverage/score.py#L17)
compares the band's width to the true outline at 4,096 points. A pass
cannot certify what happens between the sampled points.

[Relative weights](../../../experiments/quantify_shape_uncertainty/pools.py#L218)
use a local Gaussian integral for each group. They reward fit, local
volume and [prior density](../../../experiments/quantify_shape_uncertainty/pools.py#L69)
in these coordinates. They normalize over supported groups found.

The main density is flat in outline coefficients and log permittivity.
One alternative uses the inverse seventh power of area-equivalent radius.
The other approximates the simulation law, omitting the positive second
harmonic and redraws of invalid shapes. Prior choice matters even at
equal misfit. The code flags nearby support edges without integrating them.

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

The [25 December run](01_weigh_answers_and_measure_local_spread/results.md#L28)
pinned code at `d6a4171c9` after development. It reports no retuning
after the first labelled result. The stored-rival comparison came later.
The [stuck-case run](02_refit_stuck_cases_in_the_fixed_family/results.md#L3)
used `e9f4fe163` and the revised tolerances before its labelled fits.

On 27 December the [coverage test](03_check_local_coverage/plan.md#L24)
fixed the shapes, 10%-of-radius omitted term, draws and primary tests
before fitting. The [rescue comparison](05_test_one_refit_after_a_failed_search/plan.md#L27)
fixed the two cohorts, time limits, paired comparisons and five percentage
point practical thresholds. These were design choices, with no retuning.

The last eight [profile slots](04_profile_area_and_permittivity/results.md#L52)
were allocated after the counting error. The independent band check,
illustrative draw and split by starting permittivity were follow-ups
on saved records. They changed no fitted value or threshold.
