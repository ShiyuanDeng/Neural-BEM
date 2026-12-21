# Plan: test the user's tracking stop rule on the 07 and 09 sequences

Activity 11 of [assess_shape_tracking_ideas](../). Written 21 December 2026 by `investigator-claude` (Opus 5.5), from the coordinator's [brief](brief.md). **Not yet reviewed:** `reviewer-claude` reviews this plan, and the coordinator gives the go. No production fit runs before that.

**Status:** the checks ran on 21 December, 04:04–04:05 UTC, at commit `3db9b2d8a`, and all five passed. Records are in `results/bem/stop_rule_c4/2026-12-21/checks/`.
- **Base fit:** repeated 19 November: 2572 units, area difference 0.
- **Rule off:** repeated the saved trace bitwise up to the end of stage 3, ending at 798 units.
- **Rule on:** cut at stage 1, step 4, at 285 units, as the replay says. It ended at 684 units and 0.21% after 5.4 s on the fit clock, against 1807 units and 15.4 s for the full schedule.

Production waits for the review and the go.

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
- **What the replay cannot show:** drift. Each replayed frame starts from the saved full-schedule outline. In the real run each frame starts from the new policy's own last outline.
- **Expected cost:** at about 10–11 ms a unit with the GPU alone, 684–798 units is about 7–9 s on the fit clock. Each fit also spends about 2.9 s of setup.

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
  - **Default fits:** the policy's plan records three more optimizer keys, all off. No number changes. `RealOnlyPolicy` stays version 1.1.0, since its defaults are unchanged.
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

[`track_with_stop_rule_c4.py`](../../../../experiments/comparison/track_with_stop_rule_c4.py), launcher [`launch_stop_rule_c4.sh`](../../../../experiments/comparison/launch_stop_rule_c4.sh), tests [`test_track_with_stop_rule_c4.py`](../../../../experiments/comparison/test_track_with_stop_rule_c4.py) (12, CPU, no fit).

- **What it reuses unchanged:** 07's `fit_slot` (fit, step trace, GPU snapshots, attempt limit), 03's fit call and entry check, 06's noise entry rule and 09's forecast.
- **The swap:** it replaces only the `full` entry policy, by `replace(policy, last_full_stage=3, loss_cut_exit=True, loss_cut_ratio=.1, loss_cut_first_step=4)`, as 09's capped arm replaced `fit_units`.
- **Inputs:** frames, catalogs, noise files and frame-0 records are read from the saved runs `results/bem/turning_target_c4/2026-12-20` (07) and `results/bem/deforming_target_c4/2026-12-21` (09). Nothing is written into them. Each catalog or noise file must hash as the saved fits of that frame recorded, and each noise array must equal 07's rule.
- **Every accepted state's outline is kept:** the runner's `accepted.json` is gzipped (lossless, hash-checked) as `runner/accepted.json.gz`. The shape-change form of the user's rule can then be replayed with no fit.
- **Each record adds:**
  - the policy settings;
  - each stage's stop, steps and work units at its end;
  - setup seconds (elapsed minus fit clock);
  - the kept states' hash.

## Arms and data

Contrast 4, clean and the 1% noise draw 0, frames 1 to 5, as in 07 and 09. Each arm feeds its own answers forward.

| Arm | 07 turning | 09 deforming | Fits |
|---|---|---|---|
| **new-policy carry** (`carry_rule`) | clean: asymmetric, hook, c_shape; noisy: the same three | clean: the same three; noisy: asymmetric, hook | 30 + 25 |
| **new-policy forecast** (`forecast_rule`), frames 2–5 | not run | the same five sequences | 20 |

- **Frame 0 of every arm** is the saved carry frame 0: the cold fit's endpoint, or c_shape's given truth. It is copied with its path and hash.
- **Forecast frame 1** is the new-policy carry's frame 1, as in 09.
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

## Decision rules (fixed before any fit)

1. **Tracks as well.**
   - **Test:** on every frame 1–4 that the full-schedule carry tracked (held or corrected), the new-policy carry also ends within 5%.
   - **Where it applies:** per sequence, then a verdict for clean (6 sequences) and for noisy (5, preliminary: one draw).
   - **Count:** 39 frames — clean 23 (07: 12; 09: 11), noisy 16 (07: 10; 09: 6). A frame the new policy cannot reach, because it lost an earlier one, counts as lost.
   - **Expected from the replay:** both verdicts fail, on 09 clean asymmetric frame 3 and 07 noisy c_shape frame 4. The results report how many frames were lost and by how much.
2. **Drift.**
   - **Test:** in a sequence where both policies tracked frames 1–4, the new policy drifts if its error rises within both same-size pairs, frame 1 to 2 (5°) and frame 3 to 4 (15°). Each rise must also be larger than the full-schedule carry's rise in that pair.
   - **A check of the rule:** it reads drift for 09's capped arm on hook (+0.47 and +2.07 points against −0.01 and +0.18) and on c_shape (+0.27 and +1.68 against +0.00 and +0.04).
   - **Also reported:** the excess error over the full schedule, frame by frame.
3. **Forecast with the new policy (09).** Rule 1 is applied against the full-schedule forecast's tracked frames (frames 2–4). The results also report its starts and ends against `carry_rule` and against 09's forecast + cap. Reported, not decided.
4. **Speed.** Hand-over work units decide; seconds are reported for GPU-alone fits. Medians per group (clean and noisy × 5° and 15° steps) are set against the full schedule and against 09's cap (247 units; 2.4–3.8 s on frames 1–4). Reported, not decided.

**After the run, with no fit:**
- Frame 1 of every carry sequence starts from the saved frame-0 outline. Up to its first cut it must therefore repeat the saved trace: a check on all 11 sequences.
- **The shape-change form of the user's rule is replayed on the kept outlines.** A step's shape change is the area error between its outline and the previous one. The rule fires from step 4 when that change is below 10% of the previous step's. Reported only. The loss cut already ended these stages, so the replay can show only whether the shape form would fire earlier or at the same step.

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

## Budget and run

- **Fits:** 75 production fits and 3 check fits: 78 attempt tickets.
  - 07's attempt limit in the driver refuses a 120th; any rerun needs the coordinator's OK.
  - **Estimated time:** about 10–12 s a fit with setup, about 15 minutes in all, plus GPU waits.
- **GPU:** one fit at a time, `--wait-for-free-gpu`; never stop another user's job.
- **Launcher:** detached, with a memory guard, as in 09.

```bash
# tests (CPU)
PYTHONPATH=solvers:.:pytest/bem_inverse python -m pytest -q pytest/bem_inverse
PYTHONPATH=solvers:. python -m pytest -q experiments/comparison/test_track_with_stop_rule_c4.py
# checks, then production after the go (EMNerf environment, repository root)
setsid nohup experiments/comparison/launch_stop_rule_c4.sh results/bem/stop_rule_c4/2026-12-21 --checks --wait-for-free-gpu \
    > results/bem/stop_rule_c4/2026-12-21/checks.log 2>&1 < /dev/null &
setsid nohup experiments/comparison/launch_stop_rule_c4.sh results/bem/stop_rule_c4/2026-12-21 --production --wait-for-free-gpu \
    > results/bem/stop_rule_c4/2026-12-21/production.log 2>&1 < /dev/null &
```

**Outputs:**
- **Raw records:** `results/bem/stop_rule_c4/2026-12-21/`, as `checks/`, `turning/<data set>/sequence/...`, `deforming/...` and `attempts/`.
- **This folder:** the plan, the replay, then `summarise_results.py` and its output, `results.md` and `figures/`.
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
  - a review before the freeze.
- **Mine:**
  - **Names:** `last_full_stage`, `loss_cut_exit`, `loss_cut_ratio`, `loss_cut_first_step` and the stop name `small_loss_cut`.
  - **Placement and version:** the cut sits after the Jacobian rebuild, as the brief places it beside `plain_progress_exit`. Testing before the rebuild would save 38 units at every cut, 1 to 3 cuts a fit in the replay, but would touch the terminal-linearisation path; not done. No version bump.
  - **Checks:** the check frame (09 clean asymmetric frame 1, where the cut lands mid-stage) and the identity tolerances.
  - **Records:** the gzipped states.
  - **Rules:** the drift rule (same-size pairs) and the 39-frame count.
  - **Scope:** no forecast on 07.
