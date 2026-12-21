# Results: the user's tracking stop rule on the 07 and 09 sequences

Activity 11 of [assess_shape_tracking_ideas](../). Written 21 December 2026 by `investigator-claude` (Opus 5.5). **Not yet reviewed.**

Plan: [plan.md](plan.md), reviewed with fixes, frozen at `3f9fa6d68`. Every number below comes from [summarise_results_output.md](summarise_results_output.md), which [summarise_results.py](summarise_results.py) writes from the saved records with no fit. The figures are drawn by [plot_results.py](plot_results.py).

## Answer

The new policy runs stages 1–3 only, with the 10% loss cut from step 4.
- **Cost:** a tracked frame costs about a third of the full schedule's work units: a median of 684–798 units, against 1864–2719 on clean data.
- **Time:** 6–8 s on the fit clock, plus about 2.9 s of setup.
- **Clean frames:** it keeps 21 of the 23 frames the full schedule tracked. Both lost frames are ones the full schedule reached only when the 120 s wall stopped it.
- **Noisy frames:** it keeps all 16, from one noise draw.
- **Drift:** 2 of the 6 clean sequences drift by the plan's rule, 07 hook and 09 asymmetric. Each of the other four has at most one frame above the 0.25-point floor, unlike 09's cap, which drifted on all three clean sequences.
- **The two parts of the policy:**
  - Dropping stages 4 on does most of the saving: 56% fewer units on the fits where both parts can be measured.
  - The 10% cut saves a further 5% of the full schedule's units and changes the end error by a median of 0 points (largest +0.15).

## Run

- **Production:** 21 December 2026, 04:18–04:58 UTC, launched with `PINNED_COMMIT=3f9fa6d68`, one GPU fit at a time with `--wait-for-free-gpu`. Records are in `results/bem/stop_rule_c4/2026-12-21/` (37 MB).
- **Code check before production** (`checks/code_at_go/2026-12-21T041828Z.json`): passed.
  - No difference from the pinned commit in the solvers, the benchmark, the imported `experiments` modules, the driver or the launcher.
  - The solvers are the same as when the identity checks ran.
  - HEAD moved through six other agents' commits during the run. All 89 fit records carry the same solvers diff hash (`b47398d9c2a2…`).
- **Checks before the go:** all five passed on 21 December, 04:04–04:05 UTC ([plan, Status](plan.md)).
- **Fits:**
  - All 93 production slots have a record: 89 fits and 4 unavailable (their previous frame had no usable state).
  - Attempt tickets: 92 in all (3 check fits and 89 fits), under the 96 approved.
  - Every fit had the GPU alone.
- **Outcomes:** 78 completed the schedule, 3 reached the noise level, 3 stopped at the wall and 5 failed numerically.
  - **Wall-stopped** (read as recorded, not rerun):
    - 09 clean asymmetric frame 3, forecast: 7.71%, 131.8 s;
    - 09 noisy asymmetric frame 4, forecast: no usable state;
    - 07 noisy asymmetric frame 5, carry: 45.28%.
  - **Numerical failures:** all five are on 09 frame 5, the 45°-sized step. The carry fits on clean c_shape and noisy hook failed at the same unit counts as the saved full-schedule fits (247 and 361).
- **Slow fits:** as the review warned, asymmetric was slow. 09 clean asymmetric frames 3 and 4 (carry) took 44.7 s for 1026 units and 81.2 s for 741 units, 44 and 110 ms a unit, against a median of 10 ms over all 89 fits.

## Fits that start where a saved fit started

Carry frame 1 and every no-inheritance fit start from the outline the saved full-schedule fit of that frame started from.
- **Identity:** all 29 repeat the saved rows exactly up to the end of their first cut stage: stage, step, units, loss and area error.
- **The replay:** it predicted all 29 ends within 0.001 points, including the 14 rows it had labelled approximate. The cut changes the state so little that the later stages hardly differ. So the replay is a good stand-in for a no-inheritance fit, which the noisy drift reading relies on.

## Rule 1: does the new-policy carry track as well?

Frames 1–4 that the full-schedule carry tracked ([figure](figures/ends_by_frame.png)):

| Data | Frames | Lost | Verdict |
|---|---|---|---|
| clean | 23 | 2 | **does not track as well** |
| noisy | 16 | 0 | tracks as well (preliminary: one noise draw) |

- **07 clean hook frame 4:** 8.34%, against 2.02% for the full schedule.
  - The full schedule's frame 4 was corrected only on a rerun stopped by the wall; the first try missed at 9.27%.
  - The no-inheritance fit of this frame ends at 2.97%. So the frame is lost to drift: the new policy's frame 3 ended at 3.67% (the full schedule's at 1.45%), and frame 4 started from that outline.
- **09 clean asymmetric frame 3:** 11.75%, against 4.14% for the full schedule, which reached that only when the wall stopped it.
  - The no-inheritance fit also misses, at 5.64%, as the replay said. So the policy loses this frame even without inherited error, and inheritance makes it worse.
- **Against the replay:** it expected 09 clean asymmetric frame 3 and 07 noisy c_shape frame 4 to be lost.
  - The first was lost.
  - The second held, at 1.30% against the full schedule's 3.00%. Its start came from the new policy's own frame 3, not the saved one.
  - Instead 07 clean hook frame 4 was lost, which no replay could show.
- **Where the new policy did better than the full schedule:**
  - 07 noisy c_shape frames 3 and 4 (0.49 and 1.30% against 0.75 and 3.00%);
  - 07 noisy hook frame 2 (1.11 against 1.89%);
  - 07 noisy hook frame 3, which ends at 5.00%, just above the line, where the full schedule had no usable state.

## Rule 2: drift (clean sequences)

Drift is the new-policy carry's end minus the no-inheritance fit's end on the same frame ([figure](figures/drift_clean.png)):

| Sequence | New carry, frames 2–4 % | No inheritance % | Drift, points | Verdict |
|---|---|---|---|---|
| 07 asymmetric | 0.51, 0.64, 1.54 | 0.30, 0.70, 0.79 | +0.21, −0.05, +0.76 | no drift |
| 07 hook | 0.54, 3.67, 8.34 | 0.53, 3.72, 2.97 | +0.01, −0.05, +5.37 | **drift:** loses frame 4, which its no-inheritance fit holds |
| 07 c_shape | 0.12, 0.47, 1.22 | 0.07, 0.27, 1.25 | +0.06, +0.20, −0.03 | no drift |
| 09 asymmetric | 0.45, 11.75, 28.99 | 0.25, 5.64, 23.34 | +0.20, +6.11, +5.65 | **drift:** 2 frames over 0.25 points |
| 09 hook | 0.23, 0.48, 1.09 | 0.24, 0.45, 0.95 | −0.00, +0.02, +0.14 | no drift |
| 09 c_shape | 0.13, 0.31, 0.96 | 0.06, 0.23, 0.67 | +0.06, +0.08, +0.29 | no drift |

- **Two sequences drift,** both at the 15° steps of the harder shape in each set.
  - **09 asymmetric:** the drift lies on frames 3 and 4, which the no-inheritance fit also misses (5.64 and 23.34%). The full schedule misses frame 4 too.
  - **07 hook:** a single frame is lost, frame 4.
- **The other four** each have at most one frame above the floor: 07 asymmetric frame 4 (+0.76 points) and 09 c_shape frame 4 (+0.29). Every other frame is within 0.21 points.
  - Before the run, the same rule read drift on all three of 09's capped clean sequences ([check](check_drift_rule_output.md)).
  - On those sequences the capped arm drifted by up to +2.12 points (hook) and +2.92 (c_shape). The new policy drifted by at most +0.14 and +0.29.
- **Noisy, approximate, no verdict:** the new-policy end minus the replay's end ranges from −4.46 to +0.58 points.
  - The largest rise is 07 noisy asymmetric frame 4 (+0.58).
  - The two large negatives are frames where the new policy did better than a fit from the saved outline: 07 noisy c_shape frame 4 (−4.46) and 07 noisy hook frame 3 (−2.69).
  - 09 noisy hook rises by +0.00, +0.06 and +0.19.

## Rule 3: the new-policy forecast (09)

- **Clean:** it lost 1 of the 8 frames the full-schedule forecast tracked: asymmetric frame 3, at 7.71% against 2.12%. That fit stopped at the wall.
- **Noisy:** it lost none of 5.
- **Against the new-policy carry:** the forecast starts much closer but ends in the same place.
  - On hook and c_shape, frames 2–4, its ends equal the carry's within 0.04 points. For example, hook frame 4 starts at 3.22% against 22.54%, and ends at 1.11% against 1.09%.
  - The ends are set by the schedule, not by the start.
  - The forecast reads "held" on frames 2 and 4 (start within 5%), where carry reads "corrected".
  - On asymmetric frame 3 it ends lower than carry, 7.71 against 11.75%, but both miss.
- **Against 09's forecast + cap:** on hook and c_shape, frames 3–4, it ends 2–4 points lower (0.31–1.11% against 2.22–4.78%), at about three times the units (798–855 against 247).
- **Frame 5 (reported apart):** the forecast lowers hook's end from 31.61% to 8.32% (clean) and from 32.57% to 8.28% (noisy). It still misses.

## Rule 4: cost of a frame

Medians over the frames the full-schedule carry tracked, every arm on the same frames ([figure](figures/cost_by_frame.png)). Seconds are on the fit clock with the GPU alone; setup is extra, about 2.9 s a fit:

| Group | New carry: units · s | Full carry: units · s | 09 capped: units · s | 09 forecast + cap: units · s | New forecast (09): units · s |
|---|---|---|---|---|---|
| clean 5° | 684 · 6.3 | 1864 · 17.6 | 247 · 2.6 | 247 · 2.5 | 627 · 6.3 |
| clean 15° | 798 · 8.4 | 2719 · 27.0 | 247 · 2.9 | 247 · 3.1 | 798 · 8.0 |
| noisy 5° | 684 · 6.2 | 798 · 6.7 | 247 · 2.6 | – | 684 · 7.0 |
| noisy 15° | 798 · 7.9 | 1197 · 12.9 | 247 · 3.5 | – | 770 · 8.5 |

- **Clean data:** the new policy uses 2.7 times fewer units than the full schedule on 5° steps and 3.4 times fewer on 15° steps. Time falls in proportion.
- **Noisy data:** the full schedule already stopped early at the noise level, so the saving is smaller: 1.2 and 1.5 times.
- **Against 09's cap:** the new policy costs about three times the cap's 247 units. With setup, it takes 9–11 s a frame against the cap's 5.4–6.4 s.
- **Frame 5:** no carry fit tracks the 45°-sized step under either policy, as in 07 and 09. Cold recovers 07's asymmetric and hook (clean and noisy) and 09's clean hook. See the summary for each fit's cost.

**The two parts, measured on the 29 fits that share a saved start.**
- **Why this split is exact:** the saved trace up to the end of stage 3 is what stages 1–3 alone give. The rule-off check repeated it bitwise.
- **Dropping stages 4 on:** the full schedule spent 58,721 units; stages 1–3 alone, 25,631 (56% less). Median end error rises by +0.137 points.
- **Adding the 10% cut:** 22,705 units, a further 5% of the full schedule's units, or 11% of stages 1–3 alone. Median end error change: 0.000 points; the largest is +0.15, on 09 clean asymmetric frame 3.
- **The rebuild a cut throws away is counted:**
  - A cut at a stage's last accepted step saves nothing. Its 38-unit rebuild costs the same as the failed trial that ended the saved stage, so those cuts show 0 units saved.
  - A cut k steps early saves k × 57 units in its own stage. The later stages start from a slightly different state and may cost a little more or less. For example, on 07 clean hook frame 3 the cut saved 171 units in stage 1, stage 2 spent 38 more, and the net saving was 133.

**Which stop ended each stage** (all 89 fits):
- **Stage 1:** the cut ended 68 of 89 runs.
- **Stage 2:** the cut ended 38, no decreasing step 44.
- **Stage 3:** no decreasing step ended 68, the cut 9.

## Readings reported without a rule

- **Inherited error** (start error minus the step's own size): mostly within ±0.1 points under both policies, even when a hand-over was 0.5–1.5% off. Errors do not simply add to the step. The exceptions are frames where tracking was already failing:
  - 07 clean hook frame 4: +0.22 points, against +0.03 for the full schedule;
  - 07 noisy hook frame 4: +0.84;
  - 09 clean asymmetric frame 4: +6.62, against +0.05.
- **The shape-change form of the user's rule**, replayed on the kept outlines: it never stops sooner in practice.
  - In stages that reached step 4, it fired at the same step as the loss cut 74 times, and did not fire by the stage's end 57 times.
  - It fired earlier once: 09 clean asymmetric frame 3, no-inheritance fit, stage 3, at step 6 of 13. The area error there was 5.89% against 5.64% at the stage end, 399 units sooner.

## What this cannot show

- **One arm tests both parts of the policy.** The split above rests on the 29 fits that share a saved start, and on the rule-off check.
- **Noisy results come from one noise draw.** Noisy drift is measured against the replay, not against fits. The replay's accuracy on the 29 shared-start fits (0.001 points) suggests that reference is close.
- **Both clean losses are on comparator frames the full schedule reached only at the wall.** A loss there is the policy's, but the full schedule's own pass was marginal.
- **One contrast (4), three shapes, 5° and 15° steps.** Frame 5 (45°) is reported apart, with no rule.

## Evidence

- Summary: [summarise_results_output.md](summarise_results_output.md), with a frame-by-frame table for every sequence.
- Figures: [ends_by_frame](figures/ends_by_frame.png), [cost_by_frame](figures/cost_by_frame.png), [drift_clean](figures/drift_clean.png) (PDFs beside them).
- Records: `results/bem/stop_rule_c4/2026-12-21/`: `checks/`, `turning/…` and `deforming/…`. Each fit's accepted outlines are kept in `runner/accepted.json.gz`.
- Before the run: [plan](plan.md), [review](review_plan_reviewer_claude.md), [replay](replay_loss_cut_output.md), [drift-rule check](check_drift_rule_output.md).
