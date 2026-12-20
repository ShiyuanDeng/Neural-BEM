# Can frequent measurements predict a moving boundary?

20 December 2026 · investigator-codex · [Plan](plan.md) · Independent reading and CPU checks. The requested Claude readings are pending access to w7.

**For turning targets, estimate the last turn from two fitted outlines and
repeat it. For deformation, estimate how fast the boundary moves in its
normal direction.** Keep the fitted contrast and correct the forecast with
the next measured field. Measure the cost of correction separately. A cheap
forecast alone does little for latency if we still run the entire schedule.

On two saved clean sequences, repeating the estimated turn gave **0.004–0.111%
starting area error** on the four repeated turns. On the two jumps from
15° to 45° it left **38.8% and 43.2%**. These are one-frame predictions
from existing fits. No new inverse fit ran. No required frame interval,
sensor acquisition time or sustained tracking speed is known.

## What is already established

- [Dynamic EIT](sources/dynamic_boundaries.md) directly answers the precedent
  question. Khambampati used Fourier series for both Cartesian coordinates
  of a moving void, with the coefficients as state. His simulated inverse
  uses a random walk with fixed conductivities. The case with expansion
  illustrates lag. Ijaz et al. report an online unscented boundary filter.
  The 1998 Vauhkonen study tracks distributed impedance. These are different
  unknowns.
- [Scattering](sources/scattering.md) offers a rigid-pose method using
  precomputed far fields, a radar tracker that filters positions after
  inversion, and microwave methods that detect small objects or reconstruct
  a change in permittivity. Centre tracking alone misses a turn about a
  stationary centre. I found no verified example in this reading of our
  full combination of deforming Cartesian outline, rates, fitted contrast
  and paired wave measurements. This search cannot establish novelty.
- [Prediction and contour tracking](sources/prediction.md) give separate
  precedents for predicting Fourier descriptors, evolving positions with
  velocities, estimating a time derivative at fixed geometry, and limiting
  corrections per sample. They also explain why a past window or a
  population of possible shapes costs more. Each source note gives the
  primary text, short quotations, page or equation locations and limits.

## Ranked choices for these data

Rank reflects expected usefulness for accurate outlines under a time limit.
It is a judgement about what to test. Of the ranked tracking choices, only carry has been
fitted here. The rows can be combined after separate comparisons.

A **scan** below is the same 24 paired channels at 19 real frequencies,
both quadratures, or 456 complex readings. **F** means a full A1–A4
prediction, 19 forward solves. **J** means one B6–B8 build including
19 reciprocal derivatives **and another 19 forward solves** for fitted
contrast. **C** is the chosen correction budget, costed below. Counts
describe a port to our solver unless the row explicitly concerns another
instrument.

| Rank and method | State and needs | Cadence and work per new estimate | Place, fit and main risk |
|---|---|---|---|
| 1. Repeat estimated rigid motion | Last two valid outlines, elapsed times, stable pivot and identifiable orientation. Carry material | One new scan per correction. Two old endpoints for rate. Registration costs no F or J, then C | Between C12 and A1. Simple for 07. Symmetry, changing angular speed or deformation can invalidate the turn |
| 2. Limit Gauss–Newton corrections | Previous outline and contrast, small displacement, regularised local derivative. No rate model | One scan while motion stays in local range. For two accepted steps with no retries, 3F + 3J on today's single-stage loop | B5–C12. Immediate route to a work budget. A small accepted count alone leaves retries and later stages unbounded by that count |
| 3. Predict from recent field changes | Last two matched scans, common weights, current J, smooth data trend and elapsed times. Estimate normal increments with log contrast as a nuisance | One fresh scan per interval. Prepare before arrival using up to F + J extra, then C. A valid saved tangent could remove that preparation | B7–C9, then slider before next A1. No boundary matching for the first difference. Small signals, phase curvature and noise can reverse the gain |
| 4. Repeat registered shape change | Two outlines in a common lab frame. Match labels, retain normal rate and carry contrast | One scan per correction, two old fits for a rate. No wave solves for a forecast, then C | C12 to A1, with optional B6 projection. Useful for 09. Raw coefficient differences can measure point sliding. Straight extrapolation distorts a turn |
| 5. Extended Kalman filter (EKF) | Shape, normal rates and log contrast, initial covariance, motion law and process and sensor noise | One time-stamped scan per update. F + J for a single linearised update, plus covariance work and F per checked trial | Predict before A1, use B5–B8, replace C9 prior handling and carry covariance at C12. Requires transport between bases. Lag and overconfidence under model error |
| 6. Moving horizon | A short history of shapes, rate or motion constraints, shared material, noise weights and prior at window entry | One new scan, retain W scans. Rebuilding one full window costs about W lots of F + J plus tested trials and a coupled solve | New outer loop around A1–B8. Can revisit weak frames. Counts depend on reuse. Backward smoothing delays older estimates |
| 7. Unscented or particle filter | As for EKF with sigma points, or a sample population and likelihood for competing poses | One scan each update. Standard unscented transform on d variables uses 2d+1 F. N distinct particles use N F. Neither needs J | Many A1–B5 predictions replace the derivative. For 23 moves, 23 rates and one material, a direct 47-state transform visits 95 points. Position-only marginalisation could reduce this |
| 8. Detect change or fit pose only | Reference field and noise model, or known rigid object and appropriate scattering geometry | One scan against a reference. A fixed linear difference map needs no new F or J after calibration. Pose libraries need offline simulation and online search | Separate detector before A1. No reliable full outline from a change alarm. The published antenna matrix and far-field identities do not transfer directly |
| Baseline. Carry and refit | One valid last outline and material. No velocity or dynamic prior | One complete scan. All stages, trials and derivatives. See measured work below | Current tracking driver. Misses can propagate. Frame 0 quality matters |

A linear Kalman filter works directly on a linear observation such as
already matched points. Our observations are nonlinear fields. A
constant-rate EKF would advance the position part by rate times elapsed
time, leave the rate uncertain under acceleration noise and use the field
innovation to correct both via their cross-covariance. Instantaneous fields
observe shape and material directly, rates only through motion history.
Calibrate the process noise for elapsed time. A high acquisition rate alone
does not identify a weak or symmetric motion.

## How to use the existing solver

The [information chain](../../../reference/inverse_information_chain.md)
describes several paths. The current TG-002 method uses the following one.

- **C12 to A1.** The [tracking driver](../../../../experiments/comparison/track_turning_target_c4.py#L304)
  uses the [previous answer](../../../../experiments/comparison/track_turning_target.py#L90).
  It passes curve and contrast, with no persisted time derivative, J or
  uncertainty. [Full entry](../../../../experiments/comparison/check_truth_band_starts.py#L62)
  starts at update band 11 and storage band 192. This tracking choice skips
  the default cold [warm-up and ladder](../../../../solvers/bem_inverse/real_only_policy.py#L87).
  The [runner](../../../../solvers/bem_inverse/runner.py#L98) can reuse
  matching forward state inside a fit. That is different from a cross-frame cache.
- **A1–A4 and B5.** [Modal Müller](../../../../solvers/bem_inverse/forward_solvers/modal_muller.py#L112)
  predicts complex fields. [B5](../../../../solvers/bem_inverse/b5_residual.py#L8)
  uses prediction minus observation, scaled by observation norms and weights.
  Match channels and calibration before differencing. Motion during the
  sweep violates the single-shape model. A sequential partial-scan filter
  needs timestamps and a measurement operator for each block.
- **B6–B8.** The default [slider](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92)
  maps 23 real normal moves at band 11 into 385 complex stored coefficients.
  [B7](../../../../solvers/bem_inverse/b7_data_jacobian.py#L13) uses normal
  motion and shares reciprocal traces across directions. The
  [material column](../../../../solvers/bem_inverse/fit_stage.py#L164)
  supplies the 24th unknown. [B8](../../../../solvers/bem_inverse/b8_gauss_newton.py#L11)
  uses the same scales as B5. Its loss gradient is not a time rate.
- **C9 through C12.** [Damped proposal](../../../../solvers/bem_inverse/c9_lm.py#L42),
  [validity](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L195),
  [C11 loss and C12 rebuild](../../../../solvers/bem_inverse/fit_stage.py#L396)
  are on the default path. Preserve validity and compare trial loss on the
  **same new data**. The [one-step equivalence](../01_assess_what_to_borrow_from_fourier_shape_tracking/assessment.md)
  assumes whitened unit noise and prior precision equal to damping times
  the metric. It covers the unconstrained proposal. Clipping, retries and
  rebuilding around a new point do not propagate a posterior. A true prior
  stays anchored to the forecast. The [penalty hook](../../../../solvers/bem_inverse/fit_stage.py#L68)
  currently refuses fitted material. None of the ranked predictors or
  filters is enabled by default.

### Before versus after a scan

**Before the next scan**, evaluate the last two observations at the *same*
latest accepted outline and contrast. With one common B5 scale, take the
latest minus earlier measured field, scale it once, and apply the transpose
of the matching J. Solve with the same damped curvature as C9 and a positive
right-hand side. Divide by the elapsed time for a local rate and multiply
by the next interval for a proposed displacement. Use the slider to map
that move into stored coefficients. Keep material in the linear solve to
reduce confusion with shape. For a fixed material carry its last fitted value
into correction. This is our approximation to [Simonetto et al. (10)–(11)](sources/prediction.md).

**After a scan**, the difference from the previous measurement estimates
the move that just happened. If the last prediction matched that measurement
exactly, the result equals the first ordinary damped proposal on the new
data with the same weights, metric and damping. Otherwise ordinary correction
also repairs the earlier residual. Do not fuse the same scan twice as
independent evidence. Repeated optimisation of one loss is legitimate.

Independent equal-variance noise doubles its variance on differencing.
A rate divides that variance by the squared interval, and consecutive
differences share one noise term with opposite signs. Thus faster scans
can make individual rate estimates worse. Estimate rates over a longer
time span if noise dominates. A movement alarm also needs a stationary
control and false-alarm criterion. The turn sequences contain no such control.

### What the coefficient comparison measures

[Check 4](../01_assess_what_to_borrow_from_fourier_shape_tracking/checks_output.txt)
found a 14% gap even after the best cyclic shift. The slider penalises
uneven **changes** of speed along the curve, preserving existing uneven
spacing. A cyclic shift alone cannot repair that spacing.

On the same kite pair, I sampled both curves by equal arclength, matched
only the cyclic start by minimum point RMS and compared the resulting
Fourier series. **The largest gap fell from 51.39655% to 0.02130% of the
equal-area radius.** Point RMS was 0.04708%. Doubling the samples from
16,384 gave the same printed result. No pose, scale or translation was
removed. This check used the truth to diagnose labels only.

For live use, compare two estimates. Fix traversal direction, resample
copies, and choose a continuous start by matching to the previous curve.
Keep the actual pose for scoring. For a rigid turn jointly estimate cyclic
offset and rotation after centring, then apply only the rotation to the
stored curve. For deformation project matched displacement onto the latest
normals and express it in the current arclength basis. Transport rate and
covariance with the basis change, allowing uncertainty for newly admitted
modes. Reject ambiguous matches or invalid proposals and record a fallback
to carry. Under noise apply [band-64 cleanup](../../../../solvers/bem_inverse/real_only_policy.py#L65)
consistently. Equal spacing does not identify material points, resolve a
circle's rotation, or guarantee that a truncated forecast stays simple.

## What the saved frames say

[03](../03_test_tracking_a_turning_target_from_a_known_first_frame/results.md)
gave the exact first frame at contrast 13.3. Carrying the last answer
corrected eight 5° or 15° moves and lost both 45° moves. One ending was
unusable. [06](../06_test_tracking_under_measurement_noise/results.md)
corrected all 16 moves in two 1% noise draws after allowing the prescribed
crop at entry. **No noisy 45° move was tested.** These results do not show
how to initialise a difficult target or how drift accumulates over many frames.

### Can we forecast from two older answers?

I treated consecutive frames as equally spaced. These are **start errors**
in percent of true area, scored in the lab frame. Each row uses the two
preceding saved 03 endpoints, including the given frame 0 when needed.
No true angle, pivot or future measurement enters a prediction.
The first move has no estimated rate.

| Target frame and actual step | Carry | Repeat raw coefficient difference | Repeat difference after equal-arc matching | Repeat estimated turn |
|---|---:|---:|---:|---:|
| Asymmetric 2 · 5° | 8.22 | 2.08 | 2.19 | **0.019** |
| Asymmetric 3 · 15° | 23.29 | 17.60 | 17.70 | 16.08 |
| Asymmetric 4 · 15° | 23.29 | 12.63 | 17.77 | **0.111** |
| Asymmetric 5 · 45° | 46.75 | 48.05 | 50.74 | 38.81 |
| Hook 2 · 5° | 7.63 | 2.25 | 2.26 | **0.004** |
| Hook 3 · 15° | 22.57 | 15.54 | 15.52 | 15.18 |
| Hook 4 · 15° | 22.57 | 19.79 | 20.18 | **0.017** |
| Hook 5 · 45° | 61.43 | 50.50 | 52.31 | 43.22 |

The turn column uses complex cross-correlation of centred equal-arc samples
to estimate the last angle and turns the latest curve about its own area
centroid. The equal-arc difference column matches cyclic labels in lab
coordinates and extrapolates points without projecting back to band 192.
It can absorb part of a rotation into a label shift. Even perfect matching
would extrapolate a straight displacement along a chord. The table shows
why fixing labels and choosing motion are separate decisions.

**How smooth were the fields?** I predicted the next measured field by
repeating the previous difference. Relative to holding the last field, the
weighted error ratios across both cases and clean and noisy versions were
0.62–0.71 on the second 5° step, 0.92–0.95 at the jump to 15°, and
**1.40–1.50 on the second 15° step**. Each frequency uses the previous
scan's norm for both errors. Even constant angular speed can give a curved
field trajectory. This comparison has no J or fitted shape correction.
It cannot decide whether the damped inverse of that difference will help.

### Cost and data rate

| Saved TG-002 fits | Count | Median s | Mean s | Range s |
|---|---:|---:|---:|---:|
| [03 moved starts at 13.3](../../../../results/bem/turning_target/2026-12-20/moves/) | 63 | 29.22 | **44.87** | 5.53–140.68 |
| [03 carried sequence at 13.3](../../../../results/bem/turning_target/2026-12-20/sequence/), misses included | 10 | 33.17 | 48.34 | 20.92–120.03 |
| Same, first four moving frames only | 8 | 29.74 | 36.84 | 20.92–89.30 |
| [19 November centred warm-up at 4](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/) | 10 | 19.17 | 23.18 | **6.56–55.80** |

The ten sequence records report 1,407–5,625 forward attempts and
685–1,944 derivative attempts per fit. They include non-stage work such as
the [single-frequency frontier](../../../../solvers/bem_inverse/runner.py#L241)
when reached. The 19 November figures are **cold fits**. They cannot price
a carried fit at 4 directly.

For one full stage with recovered material, no cache and no rejected trial,
the [loop](../../../../solvers/bem_inverse/fit_stage.py#L242) starts with F + J.
Each accepted move adds F for C11 and J for C12, including the final rebuild
under the [default setting](../../../../solvers/bem_inverse/policy.py#L69).
Each additional physics-tested trial adds F. Geometry refusals before
physics still take time. An optional terminal skip would save one J.

| Work before any additional retry | Forward solves including material | Reciprocal calls | Rough fit seconds |
|---|---:|---:|---:|
| One fresh linearisation, e.g. forecast preparation | 38 | 19 | 0.44 |
| One accepted correction and rebuild | 76 | 38 | 0.88 |
| Two accepted corrections and rebuilds | 114 | 57 | 1.32 |

The estimates multiply [charged calls](../../../../solvers/bem_inverse/work.py#L32)
by the median seconds per call in the ten first full stages at 4. That is
0.147 s per 19 mixed calls, ranging from 0.138 to 0.294 s. This averages
different kinds of work, including stage overhead. It excludes sensor time
and is neither a measurement of the proposed methods nor a deadline.
A single EKF update still needs a fresh linearisation at its forecast unless
a matching one is available. An unchanged full correction after a cheap
forecast still costs a fit.

For a turn at 30°/s, **as an illustration**, limiting motion to 5° needs
at least six complete scans per second, or 0.167 s between scans. Even a
15° target requires two per second. Neither angle is a general recovery
limit. For deformation use the maximum normal speed and tolerable normal
displacement instead. Each scan must be short enough to avoid appreciable
within-scan motion. Without overlap, acquisition, transfer, prediction and
correction must fit inside the interval. With overlap, the slowest stage
sets throughput and total latency still matters. Timestamp scans, record
queue growth, missed deadlines and worst latency before claiming real time.

## Two proposed tests

Both are proposals only. Use existing TG-002 data and the same recovered
contrast, slider, real frequencies and localization none. Keep truth outside
the estimator. Count invalid states and dependent gaps as failures. Score
missing plus extra area over true area without aligning the result.

1. **Change only the predicted start on [07's turns](../07_test_tracking_a_turning_target_at_permittivity_4/plan.md).**
   Use asymmetric and hook, clean and draw 0, with 07's fitted first frames.
   Reuse frame 1, then estimate and repeat the last turn from the arm's own
   two endpoints for frames 2–5. Keep the full correction and noisy entry
   checks. Compare to saved carry. Do not supply step sizes or pivot.
   Require lower starting error on every repeated step (2 and 4), fewer
   total work units per sequence, and no loss of a baseline pass at 5%.
   Report frame 5 separately even on failure. At most 16 new fits.
   At the old 6.56–55.80 s scale this is roughly 2–15 minutes plus setup,
   with possible overruns. Recalculate from 07's actual times when available.

2. **Change only the predictor on 09’s planned smooth deformation.**
   Use one sequence with equal time intervals and a fitted start, sharing
   frames 0 and 1. On the next eight available frames compare carry with
   the two-scan field forecast described above, each feeding its own
   endpoints forward. Use B7–B8 and C9 for that forecast. Give both arms
   the same two-step correction at full band 11 with at most four
   physics-tested trials total per frame, no later stages, normal validity
   checks and the same declared noise. Freeze the difference weights at the
   latest available scan. Log fallbacks and include their cost.
   Require at least 25% lower median starting area error, all eight forecast
   arm ends valid and within 5%, and no increase in median total latency
   including preparation. Failure on timing alone rejects a speed claim.
   Up to 16 short updates after shared initialisation. With two first-try
   steps each, 16 times 1.32 s plus up to eight fresh preparations at
   0.44 s gives about 25 s, or about 30 s with two extra F trials per update
   at the mixed-call proxy. These counts exclude initialisation and setup.
   If 09 has fewer frames, report the available count and revise the rule
   before running. The two-step budget is a shared setting, so this comparison
   cannot establish the effect of the cap itself.

The 25% threshold and short budget are my proposed decision rules. They
are choices for review. The first test checks whether the stronger
starts buy any work reduction. The second directly tests the proposed
field-driven rate in the regime where it ought to help.

## Reproduce and review

Run `/home/drdeng/miniconda3/envs/EMNerf/bin/python checks.py > checks_output.txt`
from this folder. [Script](checks.py) · [Output](checks_output.txt) ·
[Saved noisy observations](../../../../results/bem/turning_target_noise/2026-12-20/).
The environment supplies Shapely. The default Python lacked it. The script
uses 16,384 polygon samples and verifies all eight carry scores against
the saved starts. Timing and geometry checks were supplemented by the
field extrapolation comparison. All are retrospective. No GPU jobs,
solver changes, external code or new frame generation were involved.
