# Can frequent measurements predict a moving boundary?

20 December 2026 · investigator-codex · [Plan](plan.md) · Revised 21 December
after the [Opus diagnostic review](review_opus_diagnostic.md) of the first
version and the [Opus](sources/opus_eit.md) and
[Sonnet](sources/sonnet_scattering.md) readings.

**For turning targets, repeat the whole rigid motion estimated from the
last two fitted outlines, including translation. For deformation,
estimate how fast the boundary moves in its normal direction.** Keep the fitted contrast and correct the forecast with
the next measured field. Measure the cost of correction separately. A cheap
forecast alone does little for latency if we still run the entire schedule.

On two saved clean sequences, repeating the rigid map gave **0.004–0.111%
starting area error** on the four repeated turns. On the two jumps from
15° to 45° it left **38.8% and 43.2%**. These are one-frame predictions
from existing fits. **Neither 03 nor 07 can test pivot estimation.** Both
rotate about a stationary area centroid. No new inverse fit ran. No required
frame interval, sensor acquisition time or sustained tracking speed is known.
The completed 07 records leave seven of the 16 proposed carry comparisons
without usable timing in seconds. [Test 1](#two-proposed-tests) needs a
matched carry run to settle the speed question.

## What is already established

- [Dynamic EIT](sources/dynamic_boundaries.md) directly answers the precedent
  question. Khambampati used Fourier series for both Cartesian coordinates
  of a moving void, with the coefficients as state. His simulated inverse
  uses a random walk with fixed conductivities. The case with expansion
  illustrates lag. Ijaz et al. report an online unscented boundary filter.
  The closest BEM precedent is the 2012 moving-cavity study. It tracks
  Fourier parameters of an ellipse with known conductivities, even as the
  cavity moves during acquisition. Vauhkonen (1998) tracks distributed
  impedance. Kim et al. (2004) estimate resistivity and consider its time
  derivatives with shape and location known. GREIT maps voltage differences
  to image changes after calibration.
- [Opus found a joint shape and material estimate](sources/opus_eit.md).
  In a tank, Liu, Smyl and Du used four current patterns per frame to
  estimate 31 level-set weights and two conductivities. Their random walk
  carries uncertainty without estimating a rate. They update five times
  per image by reusing the fourth pattern. The reported 2.10 s per state
  means 10.5 s per simulated image in Fig. 5. The experiment supports
  joint estimation on partial scans in EIT. How many paired wave readings
  would suffice here remains open.
- [Scattering](sources/scattering.md) offers a rigid-pose method using
  precomputed far fields, a radar tracker that filters positions after
  inversion, and microwave methods that detect small objects or reconstruct
  a change in permittivity. Centre tracking alone misses a turn about a
  stationary centre. I found no verified example in this reading of our
  full combination of deforming Cartesian outline, rates, fitted contrast
  and paired wave measurements. This search cannot establish novelty.
- [Sonnet's additional sources](sources/sonnet_scattering.md) distinguish
  a changing target from a fixed one probed in sequence. A 3D scattering
  search tries several orientations. A conductivity tracker can lose angle
  while retaining position. Naik et al. combine affine motion and local
  normal changes in straight-ray tomography. None compares the two
  deformation forecasts below on paired waves.
- [Prediction and contour tracking](sources/prediction.md) give separate
  precedents for predicting Fourier descriptors, evolving positions with
  velocities, estimating a time derivative at fixed geometry, and limiting
  corrections per sample. They also explain why a past window or a
  population of possible shapes costs more. Each source note gives the
  source, short quotations, page or equation locations and limits.
- [Motion models and filters](sources/motion_and_filters.md) covers the
  coordinated-turn model, interacting multiple models, low-dimensional
  contour tracking, Fourier registration, ensemble Kalman methods and
  sensitivity-based moving-horizon estimation. The source notes distinguish
  original readings from what the reviewer could independently open.

## Ranked choices for these data

Rank reflects expected usefulness for accurate outlines under a time limit.
Only carry has been fitted among these choices. Ranks 3 and 4 changed
after review. Repeating a registered shape change costs no wave solves.
With smooth motion and good fits, mapping the previous field difference
back through J can recover much the same normal displacement. It may help
when matching fails or the older fit was poor. Neither benefit has been
measured, and the field can curve sharply even at constant turn rate.

A **scan** below is the same 24 paired channels at 19 real frequencies,
both quadratures, or 456 complex readings. **F** means a full A1–A4
prediction, 19 forward solves. **J** means one B6–B8 build including
19 reciprocal derivatives **and another 19 forward solves** for fitted
contrast. **C** is the chosen correction budget, costed below. Counts
describe a port to our solver unless the row explicitly concerns another
instrument.

| Rank and method | State and needs | Cadence and work per new estimate | Place, fit and main risk |
|---|---|---|---|
| 1. Repeat estimated rigid motion | Two valid outlines, equal intervals, identifiable orientation and a repeatable turn plus shift. Carry material | One new scan per correction. Two old endpoints for rate. Registration costs no F or J, then C | Between C12 and A1. Rigid version of constant-turn prediction for 07. Symmetry, changing angular speed or deformation can invalidate the turn |
| 2. Limit Gauss–Newton corrections | Previous outline and contrast, small displacement, regularised local derivative. No rate model | One scan while motion stays in local range. For two accepted steps with no retries, 3F + 3J on today's single-stage loop | B5–C12. Immediate route to a work budget. A small accepted count alone leaves retries and later stages unbounded by that count |
| 3. Repeat registered shape change | Two outlines in a common lab frame. Match labels, retain normal rate and carry contrast | One scan per correction, two old fits for a rate. No wave solves for a forecast, then C | C12 to A1, with optional B6 projection. Useful for 09. Raw coefficient differences can measure point sliding. Straight extrapolation distorts a turn |
| 4. Predict from recent field changes | Last two matched scans, common weights, current J, smooth data trend and elapsed times. Estimate normal increments with log contrast as a nuisance | One fresh scan per interval. Prepare before arrival using up to F + J extra, then C. A valid saved tangent could remove that preparation | B7–C9, then slider before next A1. No boundary matching for the first difference. Small signals, phase curvature and noise can reverse the gain |
| 5. Extended Kalman filter (EKF) | Free deformation uses normal coordinates, rates and log contrast, with motion and noise covariances. Rigid shape space uses angle, two shifts and log contrast | One scan. Either state needs F + J for one linearisation, plus covariance work and F per checked trial. Rigid B7 uses the same 19 reciprocal calls. The rigid unscented alternative costs 9F | Predict before A1, use B5–B8, replace C9 prior handling and carry covariance at C12. Transport changing bases. A wrong motion model can cause lag |
| 6. Moving horizon | W recent scans, motion constraints, material, noise weights and a prior at window entry | One new scan. About W lots of F + J per full window linearisation, plus trials and a coupled solve. The sensitivity method prepares a nominal window before arrival | New loop around A1–B8. Allows revision of weak frames. Preparation must keep up and large innovations can invalidate the correction |
| 7. Unscented, ensemble or particle filter | Rigid shape space as in 5, or free deformation. Sigma points, sample covariance or weighted hypotheses require a prior and noise model | One scan. Rigid four-variable unscented transform costs **9F**. Free deformation at band 11 with 23 moves, 23 rates and log contrast gives 47 states and **95F** for a direct transform. N ensemble members or particles cost N F per pass. No J | A1–B5 per distinct state. Rates can be marginalised for measurement prediction. Ensembles may miss directions and particles can lose plausible modes |
| 8. Detect change or fit pose only | Reference field and noise model, or known rigid object and appropriate scattering geometry | One scan against a reference. A calibrated linear difference map like GREIT needs no new F or J. Pose libraries need offline simulation and online search | Separate detector before A1. No reliable full outline from a change alarm. The published antenna matrix and far-field identities do not transfer directly |
| Baseline. Carry and refit | One valid last outline and material. No velocity or dynamic prior | One complete scan. All stages, trials and derivatives. See measured work below | Current tracking driver. Misses can propagate. Frame 0 quality matters |

**When the turn rate changes.** A coordinated-turn model assumes nearly
constant turn rate and speed. Our rigid map also advances orientation when
the centre is fixed. An interacting multiple model filter mixes motion
hypotheses, runs a filter per mode and updates their probabilities from the
new data. With m independent EKF branches budget up to m lots of F + J
per scan before validation. Switching probabilities need calibration.

A cheaper option for the 45° jumps is to score **carry, one repeat and
three successive applications of the same rigid map** by the new scan's
[B5 loss](../../../../solvers/bem_inverse/b5_residual.py#L8). Use identical
contrast, weights, entry cleanup and resolution for all valid candidates,
then correct only the lowest-loss start. This costs at most 3F (57 forward
solves, roughly 0.44 s at the mixed-call proxy) before correction. It is
a discrete selection after arrival, without mode mixing. The factor three
was suggested after seeing the jumps. It would need independent testing
and is excluded from test 1. The [3D far-field search](sources/sonnet_scattering.md)
also includes the previous orientation among its candidates. It obtains
the others from the new data and gives no evidence for a factor of three.

**Shape space changes cost.** A template restricted to pose and log contrast
can use three rigid B6 directions and the material column. The EKF shares
[B7 reciprocal traces](../../../../solvers/bem_inverse/b7_data_jacobian.py#L20)
across all directions. Its F + J remains 38 forward and 19 reciprocal calls.
For a standard unscented transform on those four variables, 9F means **nine
catalog predictions, 171 individual forward solves**, roughly 1.32 s at the
mixed-call proxy. This assumes no extra sampled rates or noise coordinates.
It matches the two-step correction in charged calls only. Neither timing
is measured. For example, 20 ensemble members would cost 380 forward
solves per update, with no guarantee that 20 suffice. Both approaches
depend on selecting a shape space that contains the motion.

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
  needs timestamps and a measurement operator for each block. The 2012
  cavity study is a precedent for treating within-scan change explicitly.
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

**Preparing a window in advance** is another way to shorten the wait
after acquisition. [Zavala, Laird and Biegler](sources/motion_and_filters.md)
solve a nominal moving-horizon problem using a predicted measurement and
then correct its solution by sensitivity to the actual observation. This
moves computation between scans. It still needs a window model, a nominal
optimisation and its sensitivities, unlike the single field-difference step.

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

[Classical Fourier matching](sources/motion_and_filters.md) separates
the harmonic-order phase of a start shift from the common phase of a
physical turn. First-ellipse normalisation can have two equivalent ends
or an undefined axis. Discarding phase for recognition loses motion.

For live use, compare two estimates. Fix traversal direction, resample
copies, and choose a continuous start by matching to the previous curve.
Keep the actual pose for scoring. For a rigid turn jointly estimate cyclic
offset and rotation after centring. Apply the rotation and the translation
that maps the old area centroid to the latest one. For deformation project matched displacement onto the latest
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

| Target frame and actual step | Carry | Repeat raw coefficient difference | Repeat difference after equal-arc matching | Repeat rigid map |
|---|---:|---:|---:|---:|
| Asymmetric 2 · 5° | 8.22 | 2.08 | 2.19 | **0.019** |
| Asymmetric 3 · 15° | 23.29 | 17.60 | 17.70 | 16.08 |
| Asymmetric 4 · 15° | 23.29 | 12.63 | 17.77 | **0.111** |
| Asymmetric 5 · 45° | 46.75 | 48.05 | 50.74 | 38.81 |
| Hook 2 · 5° | 7.63 | 2.25 | 2.26 | **0.004** |
| Hook 3 · 15° | 22.57 | 15.54 | 15.52 | 15.18 |
| Hook 4 · 15° | 22.57 | 19.79 | 20.18 | **0.017** |
| Hook 5 · 45° | 61.43 | 50.50 | 52.31 | 43.22 |

The rigid column uses complex cross-correlation of centred equal-arc
samples to estimate rotation and cyclic offset. Rotate each point of
the latest outline relative to the **older** centroid, then add the
latest centroid. This repeats the complete old-to-latest map and also
works for pure translation. Cyclic offset only matches labels.

My first forecast rotated about the latest centroid and assumed zero
centroid shift. That built in the [03 generator's pivot](../../../../experiments/comparison/track_turning_target.py#L34).
The [07 generator](../../../../experiments/comparison/track_turning_target_c4.py#L62)
uses the same pivot. Their repeated increments favour constant-rate prediction.
The fitted centroids in the eight comparisons moved by less than three
millionths of an equal-area radius. The corrected scores agree with the
[reviewer's independent calculation](review_opus_diagnostic_checks_output.txt)
to four decimal places in percent. In the review's geometry-only check,
moving the pivot by one radius gave 38.6–58.4% error on repeated 15° turns
with the old rule and 0.000% to printed precision with the full map.
That check used exact outlines. **Neither 03 nor 07 tests pivot estimation
from fields.**

The equal-arc difference column matches cyclic labels in lab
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

### Test 1 · Repeat the rigid map on [07's turns](../07_test_tracking_a_turning_target_at_permittivity_4/plan.md)

Change only the start. Use four sequences, asymmetric and hook each clean
and on draw 0. Share 07's fitted frame 0 and carried frame 1. For frames
2–5 repeat the rigid map estimated from the arm's own last two valid
outlines at equal intervals. Carry its fitted contrast. Supply no step
angle or pivot. Keep the full correction, noisy crop, entry check and
wall unchanged. Neither 03 nor 07 can test pivot estimation because
each target rotates about its area centroid.

Compare against 07's carry arm separately in **each of the four sequences**.
Use unrounded scores. Record all 16 paired outcomes, including the two
changes in turn rate per sequence. Report frame 5 separately as well.

- **Accuracy.** Require strictly lower start error on both repeated steps
  (frames 2 and 4) in every sequence. A baseline pass means a usable state
  with final unaligned area error at most 5%. Preserve every such pass
  across frames 2–5. A missing or unusable forecast endpoint is a failure
  and dependent gaps stay in the denominator. Report a miss by both arms
  as a shared miss, never as successful tracking.
- **Latency.** Use [07's trace and timing rule](../../../../experiments/comparison/track_turning_target_c4.py#L232).
  The **first time within 5%** is the earliest accepted trace row at or
  below 5%. The **time to stay within 5%** is the earliest row from which
  every remaining row is at or below 5%. Include the initial row. Add
  measured prediction time, including registration and fallbacks, to both
  forecast times. A threshold never reached is recorded as unavailable,
  ranked slower than any finite time. A loss of validity cannot earn a
  time to stay within 5%. Within-stage times are estimates from work shares.
- **Decision on speed.** For each timing measure, compare the medians
  over frames 2–5 in each sequence, assigning positive infinity to missing
  times for this calculation. Require both forecast medians to be finite
  and strictly lower in every sequence. Compare seconds only when both
  runs had the GPU alone by 07's before-and-after rule. Follow
  [07's revised plan](../07_test_tracking_a_turning_target_at_permittivity_4/plan.md#changes-during-the-run--21-december-2026)
  for reruns, keeping first attempts visible. For a shared GPU report
  the trace work units at both thresholds. These cannot measure the
  time spent on registration. If any required
  pair lacks comparable timing, leave the speed claim unresolved and
  report the available pairs without dropping failures.
- **Work.** As a separate check require strictly fewer total ledger work
  units over frames 2–5 in **every** sequence. Count all attempts and
  retries. Registration adds time but no forward or reciprocal calls.
  Incomplete sequences cannot claim work savings from skipped fits.
  Call the test a win only if accuracy, both times and work all pass.

**Feasibility after 07 finished.** The [final carry records](../../../../results/bem/turning_target_c4/2026-12-20/)
at `7629eafba` cover 14 of 16 slots. Nine had the GPU alone and five
shared it. Noisy hook lost its usable endpoint at frame 3, leaving gaps
at frames 4 and 5. There is no carry start error to beat on that repeated
frame 4. Keep both gaps in the report. Under the rule above the saved
comparison alone cannot earn an overall win. Even a fresh carry run
could leave gaps. If so, report recovery by the forecast separately and
leave the strict comparison unresolved.

**Budget.** [The nine fits with the GPU alone](checks_output.txt#L39)
already took 733.6 s in total. The old 2–15 minute forecast budget
based on cold fits looks optimistic. Allow 16 forecast fits and, for a
timed comparison, up to 16 matched carry fits from the same shared
frame 1. Running each arm in sequence preserves its own history. At the
120 s fit wall that allocates 32 minutes per arm, 64 minutes together,
plus setup, prediction and any wall overruns. This is a planning allowance.
Neither timed threshold is an online stop rule, since only the scorer
sees truth.

### Test 2 · Compare deformation predictors on 09

**Pending data.** Activity 09 has no fixed sequence here yet. Fix one
TG-002 deformation, equal intervals, noise and a fitted first frame before
running. Share frames 0 and 1, then compare the following three ways to
start each of eight subsequent frames. Each arm feeds its own results
forward. The predictor is the only difference.

1. Carry the last answer.
2. Repeat the registered normal displacement (rank 3). Match equal-arc
   labels between the last two estimates, project their displacement on
   the latest normals and fit the band-11 normal harmonics.
3. Use the two-scan field change (rank 4) with B7–B8 and C9 as above,
   freezing weights at the latest available scan.

For both forecasts map the normal move through the same slider, carry
the fitted contrast and log any fallback to carry. Give all three arms
the same non-default correction of up to two accepted steps at full
catalog band 11 with at most four physics-tested trials total per frame,
no later stages, the same validity checks and declared noise. Include
all preparation, registration and fallback time.

Require each challenger to reduce median starting area error by at least
25% against carry, end all eight frames usable and within 5%, and avoid
increasing median total latency. Prefer field prediction over registration
only if it passes those checks, lowers median start error strictly against
registration and costs no more in median total time. Report paired errors,
time and work for every frame. Missing data cannot count as a speed win.

Budget up to 24 short updates after shared initialisation. At the mixed-call
proxy, 24 two-step corrections plus eight fresh field preparations take
about 35 s, or 42 s with two extra F trials per update. Add registration,
initialisation and setup. If 09 supplies fewer frames, revise the count and
rule before running. This comparison cannot establish the benefit of the
step cap or the behaviour of the default schedule.

The thresholds, per-sequence decision rule and short budget are proposals
for review. This study ran no additional fits.

## Review and reproducibility

The [review of the first version](review_opus_diagnostic.md) requested
four fixes. The revised [geometry check](checks.py#L106) repeats the full
motion. Ranks 3 and 4 now favour registration and test 2 includes both.
Rows 5 and 7 price rigid and deforming states separately. Test 1 now
defines both trace times and total work for each sequence. The
[reviewer confirmed all four fixes](review_opus_diagnostic.md#fixes-checked)
at `a740cd97d`, before 07 finished. The two readers then checked EIT
and searched scattering respectively. I checked the
passages used here. The readers did not repeat the diagnostic review of
the ranking, implementation or timing rules.

Run `/home/drdeng/miniconda3/envs/EMNerf/bin/python checks.py > checks_output.txt`
from this folder. [Script](checks.py) · [Output](checks_output.txt) ·
[Saved noisy observations](../../../../results/bem/turning_target_noise/2026-12-20/).
The environment supplies Shapely. The default Python lacked it. The script
uses 16,384 polygon samples and verifies all eight carry scores against
the saved starts. Timing and geometry checks were supplemented by the
field extrapolation comparison. All are retrospective. No GPU jobs,
solver changes, external code or new frame generation were involved.
