# Review: activity 09 plan, tracking a smoothly deforming target

Written 21 December 2026 by `opus-diagnostic` (Opus 5.5), at the coordinator's request.
It reviews [plan.md](plan.md), its [geometry check](check_deformation_geometry.py) and
[output](check_deformation_geometry_output.txt) at `50cc15c1c`, written by investigator-claude. The
driver, launcher and tests landed at `59a603a7e` during this review. I read the driver only where it
answers a question the plan leaves open. This is not a code review.
**No fit, no forward solve and no GPU use.** I ran one CPU check: [script](review_opus_diagnostic_checks.py),
[output](review_opus_diagnostic_checks_output.txt).

## Verdict: fix, then go

The stretch is correct, and the forecast is 08's rank 3 step by step. The cap of 260 units comes
correctly from 07's traces. Every code path the plan names exists and works as described; one route
needs naming (note 4). The fit count adds up. Three items need fixing in the plan text first. None needs a fit or new code.
The coordinator should also decide on one extra arm (must-fix 2).

## Must fix

**1. Rule 2 departs from 08's tests without saying so. As written, it can call the forecast a help
that no tracker would see.** The plan says the rule comes "from 08's tests 1 and 2". It differs in
three ways:
- **It drops test 1's work check:** strictly fewer total work units over frames 2 to 5 in every
  sequence. Test 1 calls a win only if accuracy, both times *and* work pass.
- **It drops test 2's latency check:** "avoid increasing median total latency".
- **It decides speed in work units.** Test 1 used seconds where both fits had the GPU alone, and left
  the claim unresolved otherwise.

Both forecast and carry run the whole schedule. So "first within 5%" and "stays within 5%" are times
only the scorer can see. The frame is handed over at the end of the schedule in both arms. 07 found
"a whole clean fit costs about the same either way". 08's headline says a cheap forecast "does little
for latency if we still run the entire schedule". Rule 2 can therefore pass while the
handed-over time does not change at all.

**Fix:** list the three deviations and why. For forecast against carry, report the handed-over time
and the total work over frames 2 to 5, both already recorded. Either decide on them, as 08 did, or
word the verdict as "the forecast gets within 5% sooner during the fit; it does not hand the frame
over sooner". Choosing work units over seconds is reasonable, since GPU load does not change them.
Say that it is a choice.

**2. Two reasons for leaving arms out do not hold, and the arm closest to the user's goal is one
of them.**
- **"Forecast with the cap: two changes at once."** Against carry, yes. Against the capped arm,
  which this plan already runs, it is one change: the start. That is exactly 08's test 2 design:
  every arm gets the same short correction, and the predictor is the only difference. It is also the
  only arm here that tests what the user asked: a forecast that cuts the work per frame and so moves
  towards real time. Cost: 12 clean fits of about 2 to 3 s each on the fit clock, plus setup. That is
  about 3 minutes, and the total becomes 88 planned fits.
- **"Capped under noise: the cap's lever is clean data."** 07's noisy carried fits stopped at 627 to
  1,368 units: 2.4 to 5.3 times the cap. So the cap still has a lever under noise. On 07's noisy
  traces a 260-unit cap would have handed over 0.77% to 2.26% on asymmetric and hook frames 1 and 2,
  and on asymmetric frames 3 and 4. It would have failed noisy c_shape at 40° (6.29%), which carry
  corrected. Noisy capped fits for asymmetric and hook would be 10 fits.

**Fix:** correct both reasons. Put the two arms to the coordinator, with forecast plus cap first. If
both are added, the plan comes to 98 fits, under the 120 limit but above the brief's "about 80". If
forecast plus cap is added, it needs a decision rule. Suggested: compare it with the capped arm
frame by frame, on the same handed-over rule as rule 3, plus rule 2's start criterion.

**3. Comparison 3, deformation against turns, mixes up step size with how hard each frame is.**
In 07 every frame is the same outline turned, so only the step changes. Here the frames themselves
get harder:
- by frame 5 the outline is stretched 3.1 to 5.9 times in x/y;
- its narrowest gap falls to 13.8–16.1 mm, about 0.3 of the shortest background wavelength (49 mm
  at 2.5 GHz, checked);
- frame 4 is already 59–66% from frame 0.

A carry miss at frame 4 or 5 may come from the outline, not the step.

**Fix:** read the cold arm beside carry in comparison 3, which the plan already runs on every
frame. Where cold recovers a frame and carry misses it, the step is the cause. Where both miss, the
two causes cannot be separated. That is always the case for c_shape, whose cold fits missed every
07 frame. Say this in the plan's "What this cannot show".

## Notes

1. **The cap's margin is one accepted step.** On 07's clean 15° frames, three of six were still above
   5% after three accepted steps (190 units: hook 3 at 5.16%, c_shape 3 at 5.03%, c_shape 4 at 5.73%).
   Each was within 5% only at the fourth (247 units). Hook 3 would have been handed over at 4.45%. Here
   the capped arm starts each frame from its own capped outline, 0.4–4.5% off on 07's evidence against
   0.004–2.0% for carry. So frames 3 and 4 may need one step more. Two suggestions:
   - Say this in the plan.
   - After the run, with no fit, report from the carry arm's traces the error a cap of 190, 247, 304
     and 361 units would have handed over on each frame. My check does this for 07 (section 2). It
     shows how much the verdict depends on the value 260.
2. **How the ledger stops.** Modal Müller uses `nodal_resolution_profile='fixed'`, so the runner does
   not use strict dispatch ([runner.py](../../../../solvers/bem_inverse/runner.py#L136)). Calls are then
   reserved one at a time, each with the 12-unit end reserve ([work.py](../../../../solvers/bem_inverse/work.py#L89)).
   So the ledger stops before the first **call**, not batch, that would leave less than the reserve.
   - The smallest cap that keeps four accepted steps is 259, not 260.
   - With 260, one more derivative call runs after the fourth step, and the fit stops at 248 units.
   - The plan's arithmetic still holds: four accepted steps if no trial is refused.
   - The other cap claims check out:
     - stage quotas are fixed at 1500 and 304 units, whatever `fit_units` is ([real_only_policy.py](../../../../solvers/bem_inverse/real_only_policy.py#L62)), so a capped fit is the carried fit cut short;
     - the state accepted before the stop is kept ([fit_stage.py](../../../../solvers/bem_inverse/fit_stage.py#L447));
     - the runner returns it with `TRIAL_SOLVE_CAP`.
3. **The frame-1 identity check needs a rule.** "Its trace must equal the carry arm's frame-1 trace up
   to the cap" gives no tolerance and no action on failure. Suggested: the same accepted rows, units
   and outcome; area errors within 1e-4, as in the base check. A failure stops the run as a code fault,
   as for the forecast check.
4. **How the cap reaches the runner.** The plan says the capped policy "passes through 07's
   `fit_slot`". Neither 07's nor 03's `fit_slot` takes a policy: `one_fit` builds it from the entry
   name. The driver at `59a603a7e` swaps out `starts.policy` during capped calls only
   ([driver](../../../../experiments/comparison/track_deforming_target_c4.py#L190)). That works, because
   `one_fit` looks up `policy` when it is called. Say so in the plan.
5. **The generator check is stronger in the driver than in the plan, and still has one gap.** The
   driver also checks that `solvers/` and `experiments/benchmark/` do not differ from `afb93ce08`. The
   generator also imports `experiments/cleaned_interface/benchmark.py`, which holds the antenna ring and
   frequencies; add it to that check. None of the three has changed since `afb93ce08` (checked). The
   90 s frame-0 control from 07 would still be the most direct check.
6. **Fit error barely changes the forecast at 07's level.** I ran the plan's forecast on 07's fitted
   carry outlines and on 07's truths (turns, not this stretch). The two start errors differ by at most
   0.8 percentage points, except hook frames 4 and 5, where the fits did better (14.0% against 20.7%,
   51.3% against 54.0%). So the plan's
   table on truths is a fair guide to start errors with fitted inputs. On turns the forecast beats
   carry only modestly, and loses at asymmetric frame 5 (52.4% against 46.8%). That fits 08's "straight
   extrapolation distorts a turn"; a stretch is the motion this forecast suits.
7. **Comparison 5 should give both predictors the same inputs.** On these truths the raw coefficient
   rate does as well as the registered forecast: 0.38–0.85% against 0.48–0.91% at frame 2. That is
   because the stretch keeps the truth's own parameter. Only fitted outlines can separate the two, as
   the plan intends. Score the registered forecast from the carry arm's outlines too, not only from the
   forecast arm's own history. Then both predictors start from the same outlines.
8. **Setup time for the cap.** The capped fit's 2 to 3 s is the runner's fit clock. 07's carried fits
   spent another 0.8 to 3.2 s on setup, as long as a capped fit. Report setup beside the capped arm's
   handed-over seconds, as 07 did.
9. **c_shape's first forecast uses the given truth.** At frame 2 its older outline is the given
   frame 0. That fits 07's convention, but say so beside "it never reads the truth".
10. **Wording.**
    - "The fifth step is the size that every 07 sequence lost": every one that reached it, five of six.
    - "08's rank 4 ... is not a single change against carry": it changes only the start. The real
      reasons are new code around B7–B8 and one extra derivative build per frame.
    - "Seconds ... do not decide, as the work units do not charge the forecast's 0.2 s" reads
      backwards. The seconds include the forecast; the work units do not.
11. **The forecast's 0.2 s depends on load.** The geometry check reproduced every number. With no
    thread limits, on a loaded CPU, each forecast took 0.8 to 2.4 s. The launcher's single-thread
    settings should give the plan's figure. It is recorded per fit in any case.

## What I checked

**The deformation rule** ([output §1](review_opus_diagnostic_checks_output.txt)):
- **Map:** the coefficient form `cosh(s)·c + sinh(s)·conj(c_-n)` equals the point map, x times e^s and
  y times e^-s about the centroid, to 1e-15.
- **Composition:** two stretches equal one with the summed s to 1e-16.
- **Area and centroid:** area is kept to 1e-12, the centroid to 3e-13 mm.
- **Step size:** every step's area error equals 07's turn at every frame on the path, to 1e-13. It
  holds because the stretch keeps area and two stretches commute.
- **Rerun:** the plan's geometry check reproduces its saved output, except for timings, both at
  `50cc15c1c` and after `59a603a7e`.
- **Inside the ring:** the antenna ring has a 0.30 m radius ([acquisition](../../../../experiments/cleaned_interface/benchmark.py#L125)),
  so frame 5's farthest points (109–146 mm) are well inside.
- **The rejected bend:** its numbers are right: smallest speed 6.6–19.2% of the mean at frame 5.

**The forecast against 08.** It matches 08's rank 3 and test 2's second arm step by step:
- equal-arc labels;
- a cyclic start chosen by least point RMS (the cross-correlation peak gives exactly that);
- each matched move projected on the latest outward normals;
- the move fitted at band 11 in the slider's own basis. That basis is
  [`normal_basis`](../../../../solvers/bem_inverse/continuation/geometry.py#L152): a constant, then
  cosines, then sines, in normalised arclength from t = 0, in metres
  ([slider](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92)). The forecast's
  basis, order and units are the same.
- the move applied through `prepare` and `geometry_update`, with the slider's area, speed and
  crossing checks;
- the fitted contrast carried, and any fallback logged.

08 also asks to reject ambiguous matches. That does not matter for these three unsymmetric cases.

**The cap's source** ([output §2](review_opus_diagnostic_checks_output.txt)):
- **Step cost:** every first-stage step in 07's carried traces was accepted. The rows sit at 19, 76,
  133, 190 and 247 units: one forward catalog, then 57 units a step.
- **First within 5%:** 76 to 247 units on all twelve clean 5° and 15° frames. The plan's numbers are
  right.
- **What 260 units would have handed over:** 0.37% to 4.45% on those twelve frames.

**Code paths.** Everything the plan names exists and does what it says:
- `one_fit('full')` enters at `full_1_M11` with stored band 192
  ([check_truth_band_starts.py](../../../../experiments/comparison/check_truth_band_starts.py#L62));
- the noise rule is `SeedSequence(0, spawn_key=(i, f))`, with i = 13 for asymmetric and 19 for hook
  ([07 driver](../../../../experiments/comparison/track_turning_target_c4.py#L106));
- the 120 s wall, the refusal of a 120th attempt, the GPU snapshots and the launcher's
  `--wait-for-free-gpu` are all there;
- the links to `fit_stage.py#L474` and `work.py#L89` point at the cap's raise and catch;
- 07's frame records carry `generator_sha256`.

**Budget.** The count is right:
- **Fits:** 1 + 57 + 18 = 76, or 78 if the two noisy frame-0 fits are refitted.
- **Time:** from 07's GPU-alone seconds I estimate 55 to 60 minutes, close to the plan's hour.
- **Upper bound:** the 2.8-hour bound is 78 fits at the wall plus setup. The catalogs take 15 × 89 s,
  about 22 minutes, on the CPU.
- **Extra arms:** the two arms in must-fix 2 would add about 5 minutes.

**The decision rules against 08:**

| 08's requirement | Plan's rule 2 |
|---|---|
| Strictly lower start on frames 2 and 4 (test 1) | Kept |
| Median start at least 25% lower (test 2) | Kept |
| Keep every carry pass, gaps count as failures (test 1) | Kept |
| Both trace times: medians finite and strictly lower (test 1) | Kept, in work units |
| Seconds where both had the GPU alone, else unresolved (test 1) | Reported, not decided |
| Strictly fewer total work units over frames 2–5 (test 1) | **Dropped** |
| No increase in median total latency (test 2) | **Dropped** |
| Same short correction in every arm (test 2) | Full schedule; the cap is a separate arm |

The plan's 260-unit cap is better supported than 08's two accepted steps. In 07, after two steps
(133 units), four of six clean 15° frames were still above 5% (5.3–8.4%).

## Reproduce

```bash
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python \
    docs/iterations/assess_shape_tracking_ideas/09_test_tracking_a_smoothly_deforming_target/review_opus_diagnostic_checks.py
```

Read-only and CPU-only. It reads 07's saved records and the sealed truths. It writes nothing but its
standard output.
