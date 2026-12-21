# Plan: test the user's tracking stop rule on the 07 and 09 sequences

Activity 11 of [assess_shape_tracking_ideas](../). Written 21 December 2026 by `investigator-claude` (Opus 5.5), from the coordinator's [brief](brief.md). **Reviewed with fixes:** `reviewer-claude`'s [review](review_plan_reviewer_claude.md) (`85fcdda37`) held the plan on one must-fix, the drift rule. The coordinator decided every item; the fixes are listed under [Review fixes](#review-fixes). No production fit runs before the coordinator checks this version and gives the go.

**Status:** the checks ran on 21 December, 04:04–04:05 UTC, at commit `3db9b2d8a`, and all five passed. Records are in `results/bem/stop_rule_c4/2026-12-21/checks/`.
- **Base fit:** repeated 19 November: 2572 units, area difference 0.
- **Rule off:** repeated the saved trace bitwise up to the end of stage 3, ending at 798 units.
- **Rule on:** cut at stage 1, step 4, at 285 units, as the replay says. It ended at 684 units and 0.21% after 5.4 s on the fit clock, against 1807 units and 15.4 s for the full schedule.

**Production** ran on 21 December, 04:18–04:58 UTC, after the go at `3f9fa6d68`: see [results.md](results.md).

These check fits ran under the driver before the no-inheritance arm was added. That change adds an arm and record keys, not a fit path. The code check run just before production confirms the solvers are the same as when these fits ran ([Checks](#checks-before-production), item 6). Production waits for the go.

## Question

The user found the full schedule "overkill" for tracking and chose a policy for tracking fits (brief, "The user's words"):
1. **Stages 1 to 3 only:** `full_1_M11`, `full_2_M15`, `full_3_M19`. No band-25+ stages and no frontier.
2. **The 10% loss cut, inside each of those stages:** from accepted step 4 on, end the stage when the step just accepted cut the loss by less than 10% of what the previous accepted step cut. Keep that step's state; the next stage starts as usual.
3. Every other stop is unchanged: no decreasing step, tiny step, gradient, the noise level (which still ends the whole fit), 22 steps, unit quotas, the 120 s wall.

Cold fits keep the default schedule.

Questions, on 07's turns and 09's deformation at contrast 4:
1. Does a carried fit under this policy track every frame the full-schedule carry tracked?
2. Does it drift: do its errors build up frame by frame, as 09's capped arm did?
3. What does a frame cost: work units and seconds at hand-over, against the full schedule and 09's cap?
4. With a forecast start (09 only), does it hold more frames, or hold them closer?

## Expected values: replay on the saved traces

My own [replay_loss_cut.py](replay_loss_cut.py) reads the 70 saved tracking fits of 07 and 09 (carry, and 09's forecast frames 2–5). Its full output is [replay_loss_cut_output.md](replay_loss_cut_output.md). It imports no solver code and no activity-10 code.

**Where the rule fires (52 tracked fits; each stage read from its saved trace):**

| Stage | Rule fires | Fires before the stage's last step | Steps saved, median (range) | Units saved, median (range) | Area error at the cut minus at the stage end, largest |
|---|---|---|---|---|---|
| `full_1_M11` | 47 | 30 | 2.5 (1–6) | 171 (57–665) | 0.02 points |
| `full_2_M15` | 21 | 5 | 1 (1–2) | 57 (57–114) | 0.00 points |
| `full_3_M19` | 6 | 2 | 5 (1–9) | 361 (209–513) | 0.15 points |

This repeats the coordinator's replay: 30 stage-1 runs cut short by a median of 2.5 steps, 5 in stage 2 and 2 in stage 3 (5.70 against 5.62% median). A cut at the stage's last step saves no step. The first cut that saves a step is exact; later stages then start from a state no saved fit had, so their rows are approximate.

**Hand-over, tracked fits, median (range).** Rows are exact for 12 of 15 clean 5° fits and 9 of 12 noisy 5° fits, and approximate for the rest:

| Group | Fits | Full schedule: units · area % | Stages 1–3, no cut | Stages 1–3 with the cut |
|---|---|---|---|---|
| clean 5° | 15 | 1826 · 0.06 | 684 · 0.24 | 684 (570–798) · 0.24 (0.06–0.53) |
| clean 15° | 16 | 2642 · 0.25 | 1054 · 0.76 | 798 (741–1995) · 0.76 (0.23–5.64) |
| noisy 5° | 12 | 798 · 0.26 | 684 · 0.39 | 684 (570–798) · 0.39 (0.08–1.07) |
| noisy 15° | 9 | 1197 · 0.75 | 969 · 1.03 | 798 (741–1197) · 1.03 (0.48–5.75) |

- **Most of the saving comes from dropping stages 4 and later.** The cut itself changes the state very little: in stage 1 it ends within 0.02 points of the stage end.
- **Two tracked frames go above 5% in the replay:**
  - 09 clean asymmetric frame 3: 4.14% under the full schedule (at the wall), 5.64% replayed;
  - 07 noisy c_shape frame 4: 3.00% under the full schedule, 5.75% replayed.
- **What the replay cannot show:** drift. Each replayed frame starts from the saved full-schedule outline. In the real run each frame starts from the new policy's own last outline. The no-inheritance arm (below) fits the replayed case exactly on the clean sequences.
- **Expected cost:** at about 10–11 ms a unit with the GPU alone, 684–798 units is about 7–9 s on the fit clock. Each fit also spends about 2.9 s of setup. In 09, asymmetric fits on frames 3 to 5 ran at 43–87 ms a unit, and two forecast fits at 2.4–3.3 s a unit (median 11 ms). The new policy may meet the same slowness: the replay's 1995 units on 09 clean asymmetric frame 3 would take about 86 s at 43 ms a unit.
- **The cut's net saving counts the rebuild it throws away.** A cut ends its stage after the accepted step's Jacobian rebuild (38 units). The next stage has more modes and builds its own, so that rebuild is spent and not reused. The replay's units saved already count it, since a cut stage ends at row k's units + 38. The results report each cut's net saving the same way, against the steps it skipped.

## Code

### The two opt-in settings (in `solvers/bem_inverse/`, off by default)

The coordinator approved this general opt-in change. Nothing in it is dataset-specific.

- **The 10% loss cut:** `loss_cut_exit` (default `False`), `loss_cut_ratio` (0.1) and `loss_cut_first_step` (4). They are fields of `BackendConfig` and `CumulativePolicy`, the policy passing them to every stage.
  - **Where it sits in the chain:** a C12 stop test in [`fit_stage`](../../../../solvers/bem_inverse/fit_stage.py#L461) of the [information chain](../../../reference/inverse_information_chain.md). It runs after the accepted step's commit, callback and Jacobian rebuild, next to `plain_progress_exit`.
  - **The check:** [`checks.small_loss_cut`](../../../../solvers/bem_inverse/checks.py#L362) compares the last two loss cuts in the stage's history.
  - **On a cut,** the stage returns normally with stop `small_loss_cut` and keeps the step's state. A step that reaches the loss tolerance (the noise level) still stops as `loss_tolerance`, so the noise stop still ends the fit.
  - **Not on the default path.**
- **Stages 1 to 3: a new field.** [`RealOnlyPolicy.last_full_stage`](../../../../solvers/bem_inverse/real_only_policy.py#L50) (default `None`) ends the schedule after that whole-catalog stage, with no frontier and no tail.
  - **Why a new field:** the existing settings cannot express "stages 1 to 3". `fixed_bands=()` fails, because cleanup at stage 4 and the frontier both index `fixed_bands`. `fixed_band` holds one band in every stage. A low `frontier_top` still runs stages 4–6.
  - **The stages kept are unchanged,** including the noisy cleanups. This is a schedule choice of the policy (the runner's queue, C12 continuation), not on the default path.
- **Records:**
  - **Default fits:** their records gain four keys, all off: `last_full_stage` and the three loss-cut settings, in `plan.json` and `run.json`. No number changes. `RealOnlyPolicy` stays version 1.1.0, since its defaults are unchanged.
  - **Reopening an older run:** `runs.open_run` refuses a run whose saved settings differ. The review found the saved `run.json` files it checked already lack the earlier `warmup` field, so nothing newly breaks.
  - **New-policy fits:** the plan's change list names both settings.
- **Docs:** one paragraph in C12 of the [information chain](../../../reference/inverse_information_chain.md) names both opt-in exits.

**Tests** ([test_loss_cut_exit.py](../../../../pytest/bem_inverse/test_loss_cut_exit.py), CPU, on the scalar stage fixture):
- **Off:** identical stage records, with or without other loss-cut values.
- **On, ratio 0.1, 0.5 and 0.9:** stops at the first step that meets the rule (7, 6 and 4). Its history is the off run's history up to that step, and it keeps that step's curve and loss.
- **Never before the first step:** at ratio 0.9 every step meets the rule, and the stop lands on the first step allowed (2, 3, 4, 6).
- **The loss tolerance still wins.**
- **Invalid values are refused.**
- **`last_full_stage`:** keeps the first operations record for record and drops the rest, on clean and noisy data, under both schedules. The defaults are unchanged.

The whole `pytest/bem_inverse` folder passes on the CPU (216 passed, 12 GPU skips), including the saved control-path reference.

### The driver

[`track_with_stop_rule_c4.py`](../../../../experiments/comparison/track_with_stop_rule_c4.py), launcher [`launch_stop_rule_c4.sh`](../../../../experiments/comparison/launch_stop_rule_c4.sh), tests [`test_track_with_stop_rule_c4.py`](../../../../experiments/comparison/test_track_with_stop_rule_c4.py) (14, CPU, no fit).

- **What it reuses unchanged:** 07's `fit_slot` (fit, step trace, GPU snapshots, attempt limit), 03's fit call and entry check, 06's noise entry rule and 09's forecast.
- **The swap:** it replaces only the `full` entry policy, by `replace(policy, last_full_stage=3, loss_cut_exit=True, loss_cut_ratio=.1, loss_cut_first_step=4)`, as 09's capped arm replaced `fit_units`.
- **Inputs:** frames, catalogs, noise files and frame-0 records are read from the saved runs `results/bem/turning_target_c4/2026-12-20` (07) and `results/bem/deforming_target_c4/2026-12-21` (09). Nothing is written into them. Each catalog or noise file must hash as the saved fits of that frame recorded, and each noise array must equal 07's rule.
- **Every accepted state's outline is kept:** the runner's `accepted.json` is gzipped (lossless, hash-checked) as `runner/accepted.json.gz`. The shape-change form of the user's rule can then be replayed with no fit.
- **The no-inheritance arm** fits each clean frame 2–4 under the same policy, starting from the saved full-schedule carry outline and contrast of the previous frame. It records that saved record's path and hash. A test checks it never starts from this run's own records.
- **Each record adds:**
  - the policy settings;
  - each stage's stop, steps and work units at its end;
  - setup seconds (elapsed minus fit clock);
  - the kept states' hash;
  - `solver_diff_sha256`: the hash of `git diff d0551a5fd -- solvers`, taken at fit time, working tree included. HEAD at fit time is already in each record as `commit`.

## Arms and data

Contrast 4, clean and the 1% noise draw 0, frames 1 to 5, as in 07 and 09. Carry and forecast feed their own answers forward. The no-inheritance arm does not: each frame starts from the saved full-schedule outline, so it is the reference that drift is measured against (decision rule 2).

| Arm | 07 turning | 09 deforming | Fits |
|---|---|---|---|
| **new-policy carry** (`carry_rule`) | clean: asymmetric, hook, c_shape; noisy: the same three | clean: the same three; noisy: asymmetric, hook | 30 + 25 |
| **new-policy forecast** (`forecast_rule`), frames 2–5 | not run | the same five sequences | 20 |
| **no inheritance** (`no_inheritance`), frames 2–4 | clean: asymmetric, hook, c_shape | clean: asymmetric, hook, c_shape | 9 + 9 |

- **Frame 0 of every arm** is the saved carry frame 0: the cold fit's endpoint, or c_shape's given truth. It is copied with its path and hash.
- **Forecast frame 1** is the new-policy carry's frame 1, as in 09.
- **No-inheritance frame 1** would repeat the new-policy carry's frame 1 (same start), so it is not fitted. Its drift is 0 by construction.
- **A frame whose predecessor has no usable state is unavailable:** no fit.
- **Comparators,** from saved records, with no new fit:
  - full-schedule carry (07, 09);
  - full-schedule forecast (09);
  - 09's capped and forecast + cap arms;
  - cold (07, 09).
- **Forecast on 07: not run.**
  - It would be cheap: 24 more fits, about 5 minutes.
  - It would not be a fair test of this policy: no full-schedule forecast ran on 07's turns, so its reading would mix the policy with the forecast's first test on turns.
  - It can follow as its own activity if wanted.

## Readings

As in 07 and 09: held, corrected, missed, no usable state, from the unrounded area error (5% line). Per frame:
- **hand-over cost:**
  - work units at the end of the fit;
  - fit-clock seconds with the GPU alone;
  - setup seconds, stated apart;
- **area error at hand-over:**
  - against the full-schedule carry's (and forecast's) on the same frame;
  - against the saved cold fit's;
- **where each of stages 1 to 3 ended and why** (`small_loss_cut`, no decreasing step, noise level, quota, wall);
- **inherited error:** the start error minus the step's own size.

Frame 5 (the 45°-sized step) is reported apart, with no rule.

**Fits stopped by the 120 s wall are read as recorded.** They are rerun only with the coordinator's OK, as the attempt rule already says.

## Decision rules (fixed before any fit)

1. **Tracks as well.**
   - **Test:** on every frame 1–4 that the full-schedule carry tracked (held or corrected), the new-policy carry also ends within 5%.
   - **Where it applies:** per sequence, then a verdict for clean (6 sequences) and for noisy (5, preliminary: one draw).
   - **Count:** 39 frames — clean 23 (07: 12; 09: 11), noisy 16 (07: 10; 09: 6). A frame the new policy cannot reach, because it lost an earlier one, counts as lost.
   - **Comparator frames decided by the wall:** a loss on these is read with that in mind.
     - 09 clean asymmetric frame 3: the full schedule reached 4.14% only when the 120 s wall stopped it.
     - 07 clean hook frames 3 and 4: corrected only on reruns that also stopped at the wall (1.45% and 2.02%). The first tries missed (5.24% and 9.27%).
   - **Expected from the replay:** both verdicts fail, on 09 clean asymmetric frame 3 and 07 noisy c_shape frame 4. The results report how many frames were lost and by how much. The clean failure is against the marginal, wall-decided comparator above.
2. **Drift (clean sequences: a verdict).**
   - **Reference:** the no-inheritance fit of the same frame, which starts from the saved full-schedule carry outline and so inherits none of the new policy's error.
   - **Drift per frame:** the new-policy carry's end area error minus that frame's no-inheritance end (frames 2–4).
   - **Test:** a clean sequence drifts if either holds:
     - drift exceeds 0.25 points on at least 2 of frames 2 to 4; or
     - a frame ends above 5% while its no-inheritance fit ends within 5%.
   - **Where it applies:** every clean sequence with usable outlines, missed frames included. A frame the carry cannot reach, because it lost an earlier one, counts as ending above 5%.
   - **How the rule reads on known cases, before any fit** ([check_drift_rule.py](check_drift_rule.py), [output](check_drift_rule_output.md)):
     - **The replay, no drift by construction:** as its own no-inheritance reference it differs by 0, so the rule reads no drift on all 6 clean sequences. The floor also clears the scatter that made the first rule fire: the clean replay's frame 1-to-2 rises are +0.001 to +0.22 points (largest 07 hook).
     - **09's capped arm, which drifted:** its exact reference is carry's saved trace at 247 units, since carry's frame starts from the saved outline and a capped fit hands over that row. The rule reads drift on capped hook (+0.46, +0.89, +2.12 points on frames 2–4) and c_shape (+0.20, +0.38, +2.92; frame 4 at 5.70% against 2.78%). It also reads drift on capped asymmetric (+0.62, +0.79, +9.69).
   - **Noisy sequences: no verdict.** The end minus the replay's end for that frame is reported, labelled approximate: the replay stands in for a no-inheritance fit, exact only up to a frame's first step-saving cut.
   - **Also reported:** the excess error over the full schedule, frame by frame, and the same differences for `forecast_rule` against the no-inheritance arm, with no verdict.
3. **Forecast with the new policy (09).** Rule 1 is applied against the full-schedule forecast's tracked frames (frames 2–4). The results also report its starts and ends against `carry_rule` and against 09's forecast + cap. Reported, not decided.
4. **Speed.** Hand-over work units decide; seconds are reported for GPU-alone fits. Medians per group (clean and noisy × 5° and 15° steps) are set against the full schedule and against 09's cap, like frames with like:
   - frames 1–4: capped 247 units, 2.4–3.8 s;
   - frame 5: capped up to 5.0 s;
   - forecast + cap: up to 13.3 s (clean asymmetric frame 4).

   Reported, not decided.

**After the run, with no fit:**
- Frame 1 of every carry sequence starts from the saved frame-0 outline. Up to its first cut it must therefore repeat the saved trace: a check on all 11 sequences.
- **How well the replay predicted the no-inheritance arm:** both start from the same saved outline, so on the 18 clean frames the replay's end is set against the fit's. This gives a measured size for the replay's approximation, which the noisy drift reading relies on.
- **The shape-change form of the user's rule is replayed on the kept outlines.** A step's shape change is the area error between its outline and the previous one. The rule fires from step 4 when that change is below 10% of the previous step's. Reported only. The loss cut already ended these stages, so the replay can show only whether the shape form would fire earlier or at the same step.

## What this cannot show

- **One arm tests both parts of the policy.** As the brief asks, each new-policy fit runs stages 1–3 and the 10% cut together. The split between the two comes only from the replay's "Stages 1–3, no cut" column and the rule-off check fit. In clean 15° steps, for example, the replay's median falls from 2642 units to 1054 with stages 1–3 alone, and to 798 with the cut.
- **"Stage <4":** the plan follows the brief's reading of the user's "stage <4" as "stages 1–3 only". That reading is the coordinator's, recorded in the brief.
- **Noisy drift:** measured against the replay, not against fits, so it is approximate and has no verdict. The noisy verdicts rest on one noise draw.

## Checks before production

Run with `--checks`. They stop at the first failure.
1. **`checks/code` (no fit):**
   - Under `solvers/`, only the five opt-in files differ from 09's production commit `d0551a5fd`. The diff is hashed into the record.
   - The benchmark and every imported `experiments` module do not differ.
   - 07's driver, 09's driver and 03's fit wrapper hash as their saved records say.
2. **`checks/inputs` (no fit):**
   - Every frame-1–5 catalog or noise file of the 11 sequences hashes as the saved fits of that frame recorded.
   - Every noise array equals 07's rule.
   - Every frame 0 is usable.
3. **`checks/base` (1 GPU fit):** 07's base check: the default cold fit of asymmetric repeats 19 November exactly (stages, outcome, area error; 2572 units). It shows the default path is unchanged on the GPU after the solver change.
4. **`checks/rule_off` (1 GPU fit):**
   - **Fit:** 09 clean asymmetric frame 1, carried from the saved frame-0 outline, with stages 1–3 only and the rule off.
   - **Test:** it must repeat the saved full-schedule trace up to the end of stage 3, with the same rows (stage, step, units). Loss must agree to 1e-10 relative and area error to 1e-4 (09's tolerance; bitwise is recorded and expected). It then ends `COMPLETED_SCHEDULE` at 798 units, the saved stage-3 end.
5. **`checks/rule_on` (1 GPU fit):**
   - **Fit:** the same frame and start, under the full policy.
   - **Test:** the replay puts the first cut at stage 1, step 4 of 6 (area error 0.6647%). Stage 1 must repeat the saved rows up to step 4, then stop `small_loss_cut` at 247 + 38 = 285 units.
   - Production frame 1 of that sequence is the same fit and is compared with it.
6. **`checks/code_at_go/<launch time>.json` (no fit), just before production:**
   - The launcher's `--production` mode reruns the code check (item 1) at each launch, against `PINNED_COMMIT`, the commit the go names.
   - These paths must not differ from that commit, working tree included: `solvers/`, the benchmark, every imported `experiments` module, this driver and its launcher.
   - The solvers diff hash must equal the one `checks/code` recorded at `3db9b2d8a`, when the identity fits ran.
   - It records HEAD and the solvers diff hash. If it fails, nothing fits.

## Budget and run

- **Fits:** 93 production fits (75 carry and forecast, 18 no inheritance) and the 3 check fits already run: 96 attempt tickets. The coordinator approved 96 and said to stop before 120.
  - 07's attempt limit in the driver refuses a 120th; any rerun needs the coordinator's OK.
  - **Estimated time:** about 10–12 s a fit with setup, about 18 minutes in all, plus GPU waits. Slow asymmetric fits, like 09's, could add up to two minutes each, since the 120 s wall bounds each one.
- **GPU:** one fit at a time, `--wait-for-free-gpu`; never stop another user's job.
- **Launcher:** detached, with a memory guard, as in 09.

```bash
# tests (CPU)
PYTHONPATH=solvers:.:pytest/bem_inverse python -m pytest -q pytest/bem_inverse
PYTHONPATH=solvers:. python -m pytest -q experiments/comparison/test_track_with_stop_rule_c4.py
# checks, then production after the go (EMNerf environment, repository root)
setsid nohup experiments/comparison/launch_stop_rule_c4.sh results/bem/stop_rule_c4/2026-12-21 --checks --wait-for-free-gpu \
    > results/bem/stop_rule_c4/2026-12-21/checks.log 2>&1 < /dev/null &
PINNED_COMMIT=<the commit the go names> setsid nohup experiments/comparison/launch_stop_rule_c4.sh \
    results/bem/stop_rule_c4/2026-12-21 --production --wait-for-free-gpu \
    > results/bem/stop_rule_c4/2026-12-21/production.log 2>&1 < /dev/null &
```

**Outputs:**
- **Raw records:** `results/bem/stop_rule_c4/2026-12-21/`, as `checks/`, `turning/<data set>/sequence/...`, `deforming/...` and `attempts/`.
- **Committed size:** a fit commits about 370 KB (stages, endpoint, record, configuration, start, trace and its kept states). The run is about 35 MB, as 09's run was (35 MB). The kept states are about 85 KB a fit, about 8 MB of the 35. The review's 6 MB estimate counted 75 fits.
- **This folder:** the plan, the replay, the drift-rule check, then `summarise_results.py` and its output, `results.md` and `figures/`.
- Code, records and results are committed and pushed by path, failed runs included.

## Who chose what

- **The user:** the policy (stages 1–3; the 10% loss cut from step 4; every other stop unchanged), "so lets do 10% loss cut ig?"; contrast 4; tracking fits only.
- **The coordinator (brief):**
  - the opt-in change in `solvers/` and its approval;
  - the arms and data;
  - the budget: about 75 fits, ask before 120;
  - the identity checks;
  - keeping every accepted outline;
  - the readings;
  - a review before the freeze;
  - from the review: the drift rule's form (no-inheritance reference, 0.25-point floor on 2 of frames 2–4, or a frame lost that its no-inheritance fit holds); the 18 no-inheritance fits, 96 in all; noisy drift reported against the replay with no verdict; all 8 review notes; the code check again at the pinned commit.
- **Mine:**
  - **Names:** `last_full_stage`, `loss_cut_exit`, `loss_cut_ratio`, `loss_cut_first_step` and the stop name `small_loss_cut`.
  - **Placement and version:** the cut sits after the Jacobian rebuild, as the brief places it beside `plain_progress_exit`. Testing before the rebuild would save 38 units at every cut, 1 to 3 cuts a fit in the replay, but would touch the terminal-linearisation path; not done. No version bump.
  - **Checks:** the check frame (09 clean asymmetric frame 1, where the cut lands mid-stage) and the identity tolerances.
  - **Records:** the gzipped states.
  - **Rules:** the 39-frame count. My first drift rule (same-size pairs) was replaced, as the review asked.
  - **Drift details:** a carry frame it cannot reach counts as above 5%; no no-inheritance fit on frame 1; the capped arm's reference is carry's trace at 247 units.
  - **Scope:** no forecast on 07.

## Review fixes

From `reviewer-claude`'s [plan review](review_plan_reviewer_claude.md) (`85fcdda37`), as the coordinator decided (`378699e9f`).

- **Must-fix 1, drift rule:** resolved by the coordinator's choice, option (c) with (b)'s floor.
  - The no-inheritance arm was added to the driver, with a test: 18 fits, 96 tickets in all.
  - Rule 2 was rewritten: drift is a frame's end minus its no-inheritance end; a clean sequence drifts above 0.25 points on 2 of frames 2–4, or when it loses a frame its no-inheritance fit holds. It applies to every clean sequence with usable outlines, missed frames included.
  - Before any fit, [check_drift_rule.py](check_drift_rule.py) shows the rule reads no drift on the replay and drift on 09's capped hook and c_shape.
  - Noisy sequences: the end minus the replay's end, approximate, with no verdict.
- **Note 1, one arm tests both parts:** added under [What this cannot show](#what-this-cannot-show), with the "stage <4" reading.
- **Note 2, wall-decided comparators:** named in rule 1 (09 clean asymmetric frame 3; 07 clean hook frames 3 and 4).
- **Note 3, time and the wall:** under Readings, wall-stopped fits are read as recorded and rerun only with the coordinator's OK. The asymmetric slowness is added to the expected cost, and the time estimate under Budget allows for it.
- **Note 4, record keys:** Records now say default fits gain four keys, all off, and note `runs.open_run`.
- **Note 5, pin the code:** check 6, `checks/code_at_go`, reruns the code check against `PINNED_COMMIT` at each production launch. Every fit record adds `solver_diff_sha256`; HEAD is already in `commit`.
- **Note 6, committed data:** under Outputs: about 35 MB in all, of which about 8 MB is kept states (the review's 6 MB counted 75 fits).
- **Note 7, speed comparator:** rule 4 now compares like frames: capped frames 1–4, capped frame 5, forecast + cap.
- **Note 8, the thrown-away rebuild:** under Expected values. The replay's units saved already count the 38-unit rebuild, and the results report each cut's net saving with it.
