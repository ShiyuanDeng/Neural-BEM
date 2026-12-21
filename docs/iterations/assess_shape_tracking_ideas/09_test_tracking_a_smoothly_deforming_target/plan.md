# Does carrying the last fit track a smoothly deforming target at permittivity 4, and does a forecast or a cap make it faster?

Planned 21 December 2026 by `investigator-claude` (Opus 5.5, Herdr w6:p1), from the coordinator's brief. **Not yet reviewed.** No fit has run for this activity. The only computation so far is a geometry check with no forward solve: [script](check_deformation_geometry.py), [output](check_deformation_geometry_output.txt), [frames](figures/deforming_frames.png).

## Questions

At TG-002 contrast 4, on clean data, then on one 1% noise draw:

1. Does carrying the last answer track a target that **deforms smoothly in place**, from a fitted first frame?
2. Does a **forecast** of the shape change, from the arm's last two fitted outlines (activity 08's rank 3), start each frame closer and get it within 5% area error sooner?
3. Does a **cap** on the work per frame (08's rank 2) hand over every frame within 5%, at a fraction of the work?
4. How does deformation compare with [activity 07](../07_test_tracking_a_turning_target_at_permittivity_4/results.md)'s turns of the same step size?

**Why now.** In 07 the carried fit tracked every 5° and 15° step on clean data at contrast 4. It was within 5% after its first accepted step on 5° steps, and after 2 to 4 on 15° steps. The user asked for this next: "also we should experiment actual smooth deformation rather than rotating if things go well. end goal is to test whether we can workout something to detect movement in real time." Their idea for the predictor: "something that takes continuous (as in much more frequent) data and to predict gradient of current fourier coeffs, to predict the smooth change in shape". The forecast arm is the cheapest form of that idea: a rate of change from the last two fitted outlines, repeated once.

## The deforming target

**Rule, fixed before any fit.** Each frame stretches the sealed contrast-4 truth about its area centroid: every point moves away from the centroid along the lab x axis by a factor e^s, and towards it along y by e^-s. In Fourier terms the new coefficients are a fixed mix of the old ones and their mirror (`cosh(s)·c + sinh(s)·conj(c_-n)`), so the band does not change. Frame 0 is the sealed truth, untouched. The stretch grows in one direction only.

Why this rule:
- It maps the plane onto itself smoothly and one to one, so **every frame is a simple valid outline** by construction.
- It keeps the **area and the centroid exactly** (checked to 1e-9 and 3e-13 mm). There is no growth, which would trade against contrast, and no translation.
- It has **no turn**: its rotation part is zero.
- Two stretches add their s. A step's area error is therefore **the same anywhere on the path**, so each step can be sized exactly before any fit.

**Rejected after the same check:** a quadratic bend (y moved by k times x² less its mean). Its ends grow with the square of the distance from the centroid. At the larger steps they form sharp tips: the smallest speed along the outline falls to 7–19% of the mean at frame 5, against 19–43% for the stretch.

**Limit.** A stretch is an affine deformation: every frame is the same outline stretched. A non-affine deformation is not tested. Neither the fit nor the forecast uses this fact.

**Step sizes.** Each step's area error between consecutive truths equals 07's turn of the same frame and case, to the scorer's precision (bisection to 1e-12 in s). So frames 1 to 5 pair with 07's 5°, 5°, 15°, 15° and 45° steps. The fifth step is the size that every 07 sequence lost: it is where a forecast could matter most. Steps between 15° and 45° in size are not tested.

| Case | 5°-sized step: area error · s | 15°-sized step | 45°-sized step | Frame 5: x/y stretch · from frame 0 · farthest point · narrowest gap |
|---|---|---|---|---|
| asymmetric | 8.22% · 0.0650 | 23.29% · 0.1860 | 46.75% · 0.3877 | 5.93 · 91.9% · 146 mm · 13.8 mm |
| hook | 7.63% · 0.0351 | 22.57% · 0.1042 | 61.43% · 0.2896 | 3.12 · 112.4% · 109 mm · 14.6 mm |
| c_shape | 8.55% · 0.0457 | 25.29% · 0.1357 | 68.86% · 0.3821 | 4.44 · 122.1% · 145 mm · 16.1 mm |

The frames stay well inside the 300 mm antenna ring and the fit's domain. The narrowest gap between the arms falls from 25.7 to 14.6 mm (hook) and from 35.8 to 16.1 mm (c_shape) by frame 5. That is about 0.3 of the shortest wavelength in the background (49 mm at 2.5 GHz), so frame 5 may be harder for every arm.

![The 15 new frames](figures/deforming_frames.png)

## Data

- **Cases:** `asymmetric__c4`, `hook__c4` and `c_shape__c4`, as in 07.
- **Frame 0** is the sealed TG-002 contrast-4 catalog, the same as 07's frame 0.
- **Frames 1 to 5** (15 new catalogs) are generated on the stretched truths at contrast 4, exactly as in 07:
  - the benchmark generator's real branch (`campaign.generate_catalog`), unchanged;
  - the frozen CI-001 24-pair acquisition and the 19 real frequencies, both quadratures, no noise;
  - the CPU reference `nodal_kress`;
  - the N1024 vs N2048 check at 1e-8 at every frequency, keeping N2048.
- **No frame-0 control.** 07 regenerated frame 0 and matched the sealed catalog to 1.1e-15. Instead, the generator file's hash must equal the one 07's frame records carry.
- **Noise.** One draw (draw 0) at 1%, activity 06's model, as in 07:
  - frame 0 uses the shared array `results/_shared/noise/n1d0/<scene>__c4.npz`;
  - frame f uses `SeedSequence(0, spawn_key=(i, f))`, with i the case's index in `scenes.CASES` (13 asymmetric, 19 hook).
  - So 09's frame f gets **the same unit noise as 07's frame f**, scaled to 09's own clean field. This is on purpose: turn and deformation are then compared under the same draws.
  - Noise covers asymmetric and hook only, the two cases with a fitted frame 0, as in 08's test 1. c_shape's frame 0 is given.

## Arms

Every fit uses the default method, as in 07:
- `modal_muller` with `slider`, real data only;
- recovered contrast (`MaterialUnknown()`), localization `none`;
- the 120 s fit wall, on the GPU, one fit at a time.

Noisy fits are told each frequency's noise level, as in 06 and 07.

| Arm | Frame 0 | Frame 1 | Frames 2 to 5 |
|---|---|---|---|
| **Carry** (last answer) | Fitted: the cold frame-0 endpoint and contrast, as in 07. c_shape: the truth at contrast 4, labelled **given** | Carry this arm's last outline and contrast into the full catalog (`one_fit('full', …)`, entering at `full_1_M11`, stored band 192), as in 07 | The same |
| **Cold** | The saved 19 November fit (07's archive rule) | The usual fit: centred 65 mm circle, weak-scatterer contrast, warm-up, ladder and full stages | The same, independently on each frame |
| **Forecast** | Shared with carry | Shared with carry: one outline gives no rate | Start from the forecast below, built from this arm's own last two outlines; then the carry arm's fit |
| **Capped** | Shared with carry | The carry arm's fit with one setting changed: `fit_units=260` | The same, from this arm's own last outline |

Each challenger differs from carry in one thing: the forecast in its start, the capped arm in one policy setting. Each arm feeds its own results forward.

**The forecast** (08's registered normal-displacement forecast; it never reads the truth):
1. Take the arm's last two usable outlines: the older A and the latest B.
2. Sample both at 8192 points equally spaced in arclength. Shift A's starting point to the one that gives the least point RMS against B.
3. Project each matched displacement, B minus A, on B's outward normal.
4. Fit that normal move with the slider's 23 band-11 coefficients (a constant, then cosines and sines of orders 1 to 11 in B's normalised arclength), by least squares.
5. Apply the move once more to B, through the slider itself: `SliderUpdate.prepare` at update band 11 and storage band 192, then `geometry_update`. This is the step the fit's own first stage takes, with the slider's checks of area, speed and self-crossing.
6. Carry B's fitted contrast.
7. If the slider refuses the forecast, start from B, and record the fallback.

It assumes equal frame intervals. The forecast runs on the CPU, before the fit's first GPU snapshot, so it does not count against "GPU alone". Its seconds are recorded and added to the arm's times. It costs no work units.

**On the truths** (geometry check, no fit), the forecast from the two previous truths gives these start errors:

| Frame (step) | asymmetric: carry → forecast | hook | c_shape |
|---|---|---|---|
| 2 (5°-sized, repeated) | 8.22 → 0.91% | 7.63 → 0.49% | 8.55 → 0.48% |
| 3 (15°-sized after 5°) | 23.29 → 15.36% | 22.57 → 15.04% | 25.29 → 16.75% |
| 4 (15°-sized, repeated) | 23.29 → 6.93% | 22.57 → 2.94% | 25.29 → 4.15% |
| 5 (45°-sized after 15°) | 46.75 → 25.82% | 61.43 → 40.01% | 68.86 → 44.51% |

Each took 0.17 to 0.20 s on the CPU. Fitted outlines will do worse than truths. Repeated equal steps favour any forecast, as 08's review said of 03; frames 3 and 5 test a change of rate.

**The cap.** `fit_units=260` is the only change from the full-catalog policy. The ledger then stops the fit before any batch that would pass 260 units, and the runner returns the last accepted outline and its contrast, with outcome `TRIAL_SOLVE_CAP` ([`fit_stage.py`](../../../../solvers/bem_inverse/fit_stage.py#L474), [`work.py`](../../../../solvers/bem_inverse/work.py#L89)). The value comes from 07's clean carried traces, not from any 09 fit:
- an accepted step on the full catalog cost 76 units for the first and 57 for each later one;
- 07's clean carried fits were first within 5% at 76, 133, 190 or 247 units: 1 to 4 accepted steps, on every 5° and 15° step;
- 260 is 247 plus the ledger's 12-unit end reserve, plus 1. It allows four accepted steps if no trial is refused, fewer otherwise.

So the cap hands over each frame after at most 260 units, about 2 to 3 s with the GPU alone, against 1600 to 4700 units for a whole clean carried fit in 07. Up to the cap, a capped fit is the carried fit cut short. Frame 1 checks this for free: its trace must equal the carry arm's frame-1 trace up to the cap.

**Arms left out, and why.**
- **08's rank 4, a forecast from the field change:** it needs a new Jacobian solve per frame (19 forward and 19 reciprocal calls) and new code around the solver's B7–B8 steps. It is not a single change against carry.
- **Forecast with the cap:** two changes at once. It is the natural next step if both help.
- **08's rank 1, the rigid map:** there is no turn.
- **Cold under noise:** in 07 the noisy cold fits behaved like the clean ones (asymmetric and hook recovered every frame), so they add little here. **Capped under noise:** noisy carried fits already stop at the noise level, after 627 to 1368 units in 07, so the cap's lever is clean data.
- **The user's raw Fourier-coefficient rate,** as an arm: 08 found raw coefficient differences also measure points sliding along the outline. It is scored instead **after the run, with no fit**: the start error it would give, from the carry arm's saved outlines.

## What each fit records

As in 07:
- start and end area error, the reading, the final contrast and the stop reason;
- fit seconds and elapsed seconds, accepted steps and work units;
- the per-step trace (stage, step, loss, work units, area error, seconds) and each stage's outline, seconds and work;
- the GPU compute snapshots before and after the fit. **Alone** means no compute process other than the driver's own in either snapshot, graphics ignored.

Added:
- the forecast arm: the forecast's seconds, its normal move (largest and RMS), and any fallback;
- the capped arm: the cap and the units at the stop;
- every record: the frame's total stretch s and its step's area error, in place of 07's angle.

## Reading

- **Score:** 07's `area_score` in lab coordinates against each frame's truth, unaligned. Unrounded errors decide.
- **Readings,** as in 07: **held** (start and end within 5%), **corrected** (start above, end within 5%), **missed** (end above 5%), **no usable state**, and **unavailable** (no predecessor). All stay in the denominators.
- **Times,** in work units for every fit, and in seconds only for fits that had the GPU alone (07's rule):
  - **first within 5%** and **stays within 5%**, from the trace, as in 07. Only the scorer, who sees the truth, can know these times;
  - **handed over within 5%**: the fit's own end, if its end is within 5%; otherwise never. This is the time a tracker that cannot see the truth would deliver the frame. For carry it is the whole schedule; for the cap it is at most 260 units.
  - The forecast's seconds are added to the forecast arm's times.

## Decision rules, fixed before any fit

Per sequence (a case and a data set), unrounded. A missing time counts as slower than any finite time. A fit with no usable state, and every unavailable frame after it, is a failure.

1. **Carry tracks a sequence** if it reads held or corrected on all five moving frames. The largest step tracked is the largest before its first miss or gap, as in 07.
2. **The forecast helps on a sequence** if, over frames 2 to 5, all of these hold (from 08's tests 1 and 2):
   - **start:** strictly lower start error than carry on frames 2 and 4, and a median start error at least 25% lower;
   - **accuracy:** on every frame where carry reads held or corrected, the forecast does too;
   - **speed:** strictly lower median first-within-5% and median stays-within-5%, in work units.
   Seconds, with the forecast's own time added, are compared only where both fits had the GPU alone. They are reported but do not decide, as the work units do not charge the forecast's 0.2 s. **Verdict:** the forecast helps on clean data if it passes all three clean sequences. The noisy verdict is preliminary: one draw.
3. **The cap hands over** a sequence if, on every frame where carry reads held or corrected, the capped arm also ends within 5%. Its end errors frame by frame show any drift. **Verdict:** the cap works on clean data if it hands over all three clean sequences. Its work and seconds per frame are reported against carry's.
4. **Frame 5, the 45°-sized step,** is reported apart for every arm: does any arm end within 5% where carry misses?

## Comparisons

1. Forecast against carry, and cap against carry, by the rules above, frame by frame.
2. Carry against cold: readings, end errors, first within 5%, work. Descriptive, as in 07.
3. Deformation against 07's turns, per case and frame at equal step size: the carry arm's readings, start and end errors, and first within 5% in work units. Frame 0 is the same fit in both.
4. Clean against 1% noise, for carry and forecast, on asymmetric and hook.
5. After the run, no fit: the raw Fourier-coefficient forecast's start errors from the carry arm's saved outlines, beside the registered forecast's.

## Driver, tests and checks

- **Code.** A new module `experiments/comparison/track_deforming_target_c4.py` imports 07's driver and keeps its fit wrapper, step trace, GPU rule, noise rule, archive rule, entry rule, base check and slot runner. It replaces the frame truths (the stretch), the labels and the slots, and adds the forecast and the capped policy. The capped policy passes through 07's `fit_slot` with a policy that differs from the full one only in `fit_units`. The geometry check's functions move into the driver, and the check script then imports them. 07's driver stays unchanged, as its records carry its hash. Nothing under `solvers/` changes. A new launcher `launch_deforming_target_c4.sh` copies 07's, with `--wait-for-free-gpu` from the start. Plot and summary scripts in this folder adapt 07's.
- **Tests** (`experiments/comparison/test_track_deforming_target_c4.py`):
  - the stretch keeps the band, area and centroid; two stretches compose by adding s; frame 0 is the sealed truth;
  - each step's area error equals 07's turn of the same frame and case, to 1e-6;
  - the forecast reads no truth; two equal outlines give back the latest outline; a refused forecast falls back to carry and says so;
  - the capped policy equals the full one in every field but `fit_units`, with the same first stage and stored band;
  - every path and row is the contrast-4 case's; the frame seeds match 07's rule; the noisy frame-0 records of 07 are accepted for matching noise and settings and refused when one field differs;
  - the slot order is right, and the driver refuses a 120th attempt.
- **Checks before production** (no fit, except the base check):
  - The tests pass.
  - **Base check, also the timing fit (1 fit).** The cold fit of `asymmetric__c4` from the centred circle must repeat its saved 19 November stages, outcome and area error (within 1e-4), as in 07. Its seconds replace the estimate under Budget before the go.
  - **Generator check:** the catalog generator's hash equals the one in 07's frame records.
  - **Frames:** the 15 new catalogs pass N1024 vs N2048 at 1e-8, on the CPU.
  - **Truth check:** every frame truth is valid, keeps frame 0's area and centroid (1e-9 relative), and each step's area error equals 07's turn (1e-6).
  - **Forecast check:** the driver's forecast on consecutive truths repeats the geometry check's printed table (`check_deformation_geometry_output.txt`, 3 decimals in percent, so within 5e-6), and beats carry on frames 2 and 4 of every case. A failure stops the run as a code fault, not a setting to tune.
  - **Noise check:** realised noise levels between 0.5% and 1.5% on every frame.
  - **Noisy frame 0:** 07's noisy frame-0 cold fits of asymmetric and hook are reused if their noise array, data, settings and declared noise match. Both passed 07's noisy base check. If either is refused, it is fitted again: 2 more fits.

## Budget and run

- **Fits.**
  - Base check: 1.
  - Clean: carry 15, cold 15, forecast 12, capped 15 = 57. Cold frame 0 reuses the 19 November archives.
  - Noise, draw 0, asymmetric and hook: carry 10, forecast 8 = 18. Frame 0 reuses 07's noisy fits.
  - **Total: 76 planned.** Every attempt counts by ticket, failures and retries included. The driver refuses a 120th attempt. Any rerun needs the coordinator's OK.
- **Base check, run 21 December 2026 (01:42 UTC, GPU alone):** passed. `asymmetric__c4` cold repeated 19 November exactly: same 68 accepted steps, same 2572 work units, same outcome, area error difference 0. It took 21.5 s; 07's base check took 19.5 s with the same work. So 07's times below still hold, up to about 10%.
- **Time,** estimated from 07's fits with the GPU alone:
  - carried and forecast fits 17 to 27 s, up to the 120 s wall on hard steps; cold fits 19 to 60 s; capped fits about 2 to 3 s; noisy carried fits 627 to 1368 units, about 5 to 16 s; setup about 10 s a slot;
  - about 1 hour of GPU time if the GPU is free, and at most about 2.8 hours if every fit ran to the wall;
  - the 15 catalogs take about 23 minutes on the CPU, before the go.
  A time estimate never stops a running fit.
- **GPU.** One fit at a time on the RTX 5090. Every fit slot waits for a free GPU (`--wait-for-free-gpu`), and never stops another job. Snapshots before and after each fit, as in 07.
- **Order.** Clean asymmetric, hook, c_shape; within a case, frame by frame: cold, carry, forecast, capped. Then noisy asymmetric and hook: carry, forecast. Figures refresh after each case.
- **Run folder.** `results/bem/deforming_target_c4/<UTC date of the first frame>`, kept across midnight.
- **Commits.** Code, records and figures are committed locally by path after the run, failed fits included. No push: the GitHub login has expired.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
run_dir=results/bem/deforming_target_c4/<date>     # fixed at the first frame
mkdir -p "$run_dir"
python -m pytest -q experiments/comparison/test_track_deforming_target_c4.py
nohup bash experiments/comparison/launch_deforming_target_c4.sh "$run_dir" --checks --wait-for-free-gpu > "$run_dir/checks.log" 2>&1 < /dev/null &
# after review and the coordinator's go:
nohup bash experiments/comparison/launch_deforming_target_c4.sh "$run_dir" --production --wait-for-free-gpu > "$run_dir/launch.log" 2>&1 < /dev/null &
```

## Outputs

- **Raw** (`results/bem/deforming_target_c4/<date>/`), laid out as 07's: `checks/`, `frames/<scene>/<frame>/`, `clean/sequence/<scene>/<frame>/<arm>/`, `d0/sequence/…` with `d0/noise/`, `attempts/`, logs. Each forecast slot adds `forecast.json` (the two inputs' hashes, the normal move, the seconds, any fallback).
- **Figures** in this folder's `figures/`, slide-size PNG and PDF, in 07's style, for each case and data set:
  - a filmstrip, one row per arm and one column per frame, labelled by step size: truth dashed, fit solid;
  - below it, start and end area error per frame for every arm with the 5% line, and work units per frame;
  - per case, a trace figure: area error against work units for every fit, with the 5% line and the cap marked.
  Readings' definitions in a footnote; given and unavailable frames marked.
- **Report:** `results.md`, with run dates, actual settings, counts, measurements, failures and links.

## What this cannot show

- a non-affine deformation, or one that changes area;
- steps between the 15°-sized and 45°-sized ones;
- motion during a scan, or unequal frame intervals;
- the forecast and the cap together;
- more than one noise draw, or other cases.

## Who chose what

- **The user** asked for smooth deformation ("experiment actual smooth deformation rather than rotating"), set the goal ("detect movement in real time"), proposed the predictor ("predict gradient of current fourier coeffs, to predict the smooth change in shape"), and chose permittivity 4 ("use 4 as permittivity. go").
- **The coordinator** chose the question, the folder, the default settings, a deformation fixed in the lab and sized by area error against 07's steps with one larger step, the carry, cold, forecast and capped arms, clean data first, the records, readings and times, the figures, and the budget (about 80 fits, ask before 120).
- **This plan** chose, before any fit: the stretch and its step sizes, the 45°-sized fifth step, the forecast's details (from 08), the cap of 260 units, the noise cases and arms, the shared noise draws with 07, the "handed over" time, the decision thresholds (from 08), and the arms left out.
