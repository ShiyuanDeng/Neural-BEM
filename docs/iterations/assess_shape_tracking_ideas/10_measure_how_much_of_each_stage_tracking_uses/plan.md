# How much of each stage does a tracking fit use?

Activity 10 of [assess_shape_tracking_ideas](../). This is a reading of saved records only: no fit, no GPU and no change under `solvers/`.

## Why

The user's words (21 December 2026):

> "tracking using all stages with the same stop policy is overkill. Use the statistics of ran cases to determine how many iterations at each stages were acc used, then let me know and I'll settle a new policy"

The user sets the new policy. This activity reports the evidence and, at most, lists options with their evidence. It settles nothing.

## Questions

1. **Schedule.** Which stages does a carried fit run, in order? For each, what are its limits and stop rules: step limit, unit quota, progress exit, the 120 s wall and the 13412-unit cap? Read from the code and checked against the records.
2. **Use per stage.** Across fits, for each stage:
   - accepted steps (median, max) against the stage's limit;
   - work units and seconds;
   - the stop that ended the stage;
   - how many fits skip the stage or take 0 steps in it.
3. **"Actually used", two ways**, defined below before counting:
   - a. with the truth;
   - b. without it.
4. **Splits:**
   - step size (5°, 15° and 45°-sized; 09's stretch steps are matched to these);
   - clean or noisy;
   - case.

   Missed fits and fits with no usable state are listed apart, not dropped.
5. **Plain answer.** For each stage: steps allowed against steps that mattered (median, max). Also, how much work (units and seconds) the fit spends after it is first within 5%, and after it has settled.
6. **Replay** (added; see below). Where would simple truth-free stop rules hand over, and at what area error, against the full schedule?

## Records used

Contrast 4 is the main set. Contrast 13.3 is reported apart.

| Activity | Run folder | Tracking arms read | Data |
|---|---|---|---|
| 07 | `results/bem/turning_target_c4/2026-12-20/` | `previous` (carry), frames 1–5 | clean, d0 |
| 09 | `results/bem/deforming_target_c4/2026-12-21/` | `previous`, frames 1–5; `forecast`, frames 2–5 | clean, d0 |
| 03 | `results/bem/turning_target/2026-12-20/` | `sequence`: `previous` and `known_turn`, frames 1–5; `moves`: single moves of the true start | clean |
| 06 | `results/bem/turning_target_noise/2026-12-20/` | `previous`, frames 1–4 | d0, d1 |

**What a tracking fit is.** Any arm that starts from a previous or predicted outline and runs the full-catalog schedule (`entry: full`, first stage `full_1_M11`):
- **Frame 0 is left out.** It is a cold fit or the given truth.
- **09's forecast frame 1 is counted once, as carry.** It is the same fit (`shared_record`).
- **03's `moves` arm counts as tracking.** It starts from the true outline moved by a fixed turn or shift, so it is reported as its own group.

**Which records.**
- Each slot's kept `record.json` is used.
- Twelve 07 slots have a `record_first_try.json`. There the kept record (the rerun) is used and the first try is not counted. The output lists those slots.

**Per-step records.**
- 07 and 09 keep each fit's per-step trace (`trace`) and per-stage details (`stages_file`).
- 03 and 06 keep only each stage's accepted steps, final loss, contrast and end area error. So at contrast 13.3 there are no per-stage units, seconds or stop reasons, and no per-step counts.

**Other arms, apart from the main tables.**
- **09's `capped` and `forecast_capped`** were already cut at 247 units (`fit_units=259`). They get one line.
- **Cold fits** get one reference table. Their schedule starts from the circle: `warmup_real`, `ladder_1_real` to `ladder_4_real`, then `full_*`.

## Definitions (fixed before counting)

**Groups.** Each fit takes its group from the record's `reading`:
- **tracked:** `held` or `corrected` (end within 5%);
- **missed:** `miss`;
- **no usable state;**
- **unavailable:** no fit ran (`missing predecessor`).

The main tables count tracked fits. Missed and no-usable-state fits get the same numbers in a table of their own. Unavailable slots are listed by name.

**Step size.**
- 07 (and 03 and 06): frames 1–2 are 5° steps, frames 3–4 15° steps, frame 5 a 45° step.
- 09: the record's `turn_of_07_deg`.
- 03 `moves`: the move's name (turn 5, 15 or 45; shift 1, 2, 4 or 8 mm).

**Work and seconds.**
- **Work units** are the runner's ledger. Per stage they are `stage_units` in the stages file. The frontier measurement after `full_6_M37` costs 2 units, outside any stage.
- **Seconds** are the runner's fit clock (setup excluded):
  - per stage, the `seconds` in the stages file;
  - per step, the trace's seconds, placed within a stage by share of units.

  Seconds are given only for fits with `gpu_alone` true. 03 and 06 records carry no such flag, so they get no seconds.

**a. With the truth.** Area error is the record's score: missing plus extra area over the true area, with no alignment. One trace row is one accepted state, and row 0 of each stage is its entry.
- **End of stage:** the area error at the stage's last row.
- **First within 5%:** the first row with area error ≤ 0.05. A held fit gives `full_1_M11` step 0.
- **Stays within 5%:** the first row from which every later row is ≤ 0.05.
- **Settled:** the first row with area error ≤ final + 0.001, a margin of 0.1 percentage points. The final error is the last row's, which equals the record's `area_error`.
- **Steps that mattered (with truth):** a stage's accepted steps at or before the settled row.

**b. Without the truth.** These use only what a running tracker sees.
- **Useful step:** an accepted step whose loss is more than 1% below the previous row of the same stage, that is (L_prev − L)/L_prev > 0.01. Entry rows are not steps; a cleanup at entry is not a step.
- **Per stage:** the number of useful steps, and the stage's last useful step (0 if none).
- **Per fit:** the last useful step anywhere ("loss settled"), and the work after it.

**After a point.**
- Work after = the fit's final work units minus the units at that row.
- Seconds after = the fit seconds minus the trace seconds at that row (GPU-alone fits only).

**At contrast 13.3** only stage ends exist:
- (a) uses stage-end area errors;
- (b) is replaced by the loss cut from one stage end to the next, against the same 1%.

## Replay of simple stop rules (added at the coordinator's request, 21 December)

**Why.** The user's point: running the whole schedule on any fit other than a cold start is overkill, and it misstates the time. The coordinator asked for a replay on the saved traces, with no fit.

**What is replayed.** A few truth-free rules decide where a fit hands its outline over. For each rule and every carried and forecast fit of 07 and 09, the output gives:
- the hand-over time:
  - work units;
  - seconds for fits with the GPU alone;
  - setup (elapsed minus fit seconds), stated apart;
- the area error at hand-over;
- both of these beside the full schedule's.

Missed and no-usable-state fits are included and marked. These are options for the user, not a chosen policy.

**What a replay can and cannot show.**
- **A rule can only end the fit early.** The hand-over state is a saved accepted state, so the replay is exact for that frame, apart from setup and the 12-unit endpoint reserve.
- **A rule that ends one stage early and then goes on cannot be replayed.** The next stage would start from an outline no saved fit has.
- **Each frame's replay starts from the saved start.** That start came from the full-schedule predecessor. In a real sequence the next frame would start from the earlier hand-over, so drift along the sequence is not captured. 09's capped arms ran that for real and are cited for drift.
- **Check:** 09's `capped` frame 1 starts from the same frame-0 outline as carry frame 1. Its saved endpoint (247 units) is compared with carry frame 1's trace at the same row.

**Rules** (fixed here, before any counting; during the code reading one trace was seen, clean hook frame 2):
- **Step stall S(k, ε):** hand over at the first accepted step at which each of the last k steps of the current stage cut the loss by less than ε (relative). Values: k = 1 or 2, ε = 1% or 10%; four rules.
- **Stage stall G(ε):** hand over at the end of the first stage whose loss falls by less than ε from its entry row to its last row. A stage with 0 steps falls by 0. Values: ε = 10%, 50% or 90%; three rules.
- **Fixed stages F(n):** hand over at the end of stage n: n = 1 (`full_1_M11`) or n = 3 (`full_3_M19`, the last 1500-unit band); two rules.
- **If a rule never fires,** the hand-over is the fit's end, as run.

**Reference: the full schedule as run.** For noisy fits it already includes the noise stop: the fit ends once the loss reaches 1.1² times the declared noise loss. The output says where that stop falls against the replayed rules, in units and area error, and which noisy fits never reached it.

## Outputs

All outputs are in this folder:
- `count_stage_use.py` reads the records and writes every table to `count_stage_use_output.md`. It also checks the records against the code's limits: quota per stage, cap 13412, wall 120 s.
- `figures/area_error_against_work.png` (and `.pdf`): area error against work units for the carried fits of 07 and 09, with stage entries marked and the 5% line, in the slide palette of 07's figures.
- `results.md`: the answers, and options for the user with their evidence.

**Command**, from the repository root:

```
CUDA_VISIBLE_DEVICES= OPENBLAS_NUM_THREADS=1 ~/miniconda3/envs/EMNerf/bin/python docs/iterations/assess_shape_tracking_ideas/10_measure_how_much_of_each_stage_tracking_uses/count_stage_use.py
```

## Budget

One CPU thread, read-only, under a minute. No fit runs. No driver of 03, 06, 07 or 09 is edited, and no `results/` folder is written.

## Choices

- **The user's:** the question, and that the user decides the policy.
- **The coordinator's brief:** the records, the two "used" readings, the 5% line, the 0.1-point margin, the 1% loss cut, seconds only with the GPU alone, and running at once without a go.
- **The coordinator's addition:** the stop-rule replay. Its rule values were set by opus-diagnostic in this plan.
