# Results: tracking a smoothly deforming target at permittivity 4

Run 21 December 2026 by `investigator-claude` (Opus 5.5), as the [plan](plan.md) says, after opus-diagnostic's [review](review_opus_diagnostic.md) and the coordinator's go. **Reviewed with fixes:** reviewer-claude's [results review](review_results_reviewer_claude.md) (`5db660db9`), all four must-fix items and all 13 notes, as the coordinator decided. How each was resolved: [Review fixes](#review-fixes).

- Checks: 01:42–02:07 UTC. Production: 02:07:51–02:57:01 UTC, commit `d0551a5fd`, every slot exit 0.
- Raw records: `results/bem/deforming_target_c4/2026-12-21/`, commit `a27179aa7`.
- The tables come from [summarise_results.py](summarise_results.py), and the other numbers from the same records. The script's full output, with one row per fit, is [summarise_results_output.md](summarise_results_output.md). No fit ran for this report.

## Answers

1. **Carrying does not track every deformation step.** On hook and c_shape, clean, it tracked every 5°- and 15°-sized step, ending within 0.52%, and missed only the 45°-sized fifth step. On asymmetric it got through frame 3 only at the 120 s wall (4.14%). It then stalled at frame 4 (23.4%, no better than its start). Under noise, asymmetric lost frame 3; hook tracked frames 1–4.
2. **The forecast starts much closer and gets within 5% sooner on hook and c_shape, but hands the frame over at about the same time.**
   - It passes rule 2 on clean hook, clean c_shape and noisy hook, but not on asymmetric. So the clean verdict is not met.
   - Within each fit it was within 5% at a median 48 against 133 work units (hook) and 76 against 247 (c_shape).
   - It hands the frame over only 0.8% (hook) and 8% (c_shape) sooner. On noisy hook it **gets within 5% sooner during the fit; does not hand the frame over sooner** (1197 against 1140 units).
3. **The cap hands frames over in about 6 s, but drifts.** Verdict, clean: not met (hook only). Noisy, preliminary: both pass, asymmetric trivially.
   - Each capped fit stopped at 247 units: 2.4–3.8 s on the fit clock on frames 1–4 (up to 5.0 s on frame 5), plus about 2.9 s of setup, against 12–32 s plus setup for carry on its tracked frames. Setup is half of the 6 s; a tracker that stays running may not pay it every frame, as noted for 07.
   - It handed over every frame carry tracked on hook only. It lost asymmetric frame 3 (18.1%) and c_shape frame 4 (5.70%). Its end errors grow frame by frame.
4. **Forecast + cap passes rule 4 on all three clean sequences:** it starts 27–56% closer and loses none of the cap's hand-overs. It adds one, c_shape frame 4 at 4.78%. On hook its ends equal the cap's within 0.2 points. It hands over every frame carry tracked on hook and c_shape, at 247 units a frame, but not asymmetric frame 3 (8.50%). It is the only arm that handed over every tracked frame of hook and c_shape within the cap, on clean data, with 0.2 to 0.4 points to spare at frame 4 and errors growing each frame.
5. **Against 07's turns of the same step size:**
   - Hook and c_shape were tracked as well as or better than in 07.
   - Asymmetric was tracked worse: 07 corrected its 15° steps at 133 units.
   - Cold recovered every frame 1–4 of all three cases. So asymmetric's frame-4 failure comes from the step from the carried start, not from the outline. Whether carry's 4.14% frame-3 outline made it worse is not shown: the frame-3 step from a 0.11% start was already hard.
   - Frame 5 of asymmetric and c_shape beat cold too: there, step and outline cannot be told apart.

## What ran

- **Settings,** as planned: `modal_muller` + `slider`, real data only, recovered contrast, localization none, the 120 s fit wall. Carried fits enter the full catalog at `full_1_M11`, stored band 192. Capped arms use `fit_units=259`. Noisy fits are told each frequency's noise level.
- **Counts:**
  - 95 attempt tickets: the base check and 94 production fits. The plan allowed 98.
  - Three slots had no predecessor and so no fit: noisy asymmetric carry frames 4 and 5, and its forecast frame 5.
  - No reruns.
  - Two noisy frame-0 cold fits were reused from 07, as planned.
- **Code:** 85 tickets record HEAD `3abda5d32`, another agent's commit. No code path differs from `d0551a5fd`, and the records carry `d0551a5fd`'s driver hash. The catalogs carry two earlier driver hashes (`59a603a7e`, `b34657afd`) and production a third. Between them, only the frame-0 branch of the catalog code changed.
- **GPU alone** for all 94 fits. So seconds are comparable everywhere.
- **Identity checks** (capped frame 1 against carry's frame-1 trace) passed on all five sequences: 5 equal rows, area difference 0, stop at 247 units with `TRIAL_SOLVE_CAP`.
- **Checks before the run,** all passed:
  - base fit repeated 19 November exactly;
  - frame-0 control matched the sealed catalog to 1.1e-15;
  - 15 catalogs qualified;
  - each step's size equals 07's turn to 9e-14;
  - the forecast repeated the plan's table;
  - realised noise 0.72–1.41%.
- **Forecast time:** 0.33 s each, with one thread on the CPU. It is added to the forecast arms' seconds.

**Failures and irregularities:**
- **Four fits ran past the 120 s wall** on the fit clock: clean asymmetric carry frame 3 (123.7 s) and forecast frames 3, 4 and 5 (234.4, 189.6 and 140.9 s). The wall is checked between calls, so long calls overran it.
  - Forecast frames 4 and 5 used only 58 units in that time.
  - Clean asymmetric forecast + cap frame 4 took 13.3 s for 247 units, against 2.4–3.8 s for capped frames 1–4, up to 5.0 s for capped frame 5, and up to 6.0 s for the other forecast + cap fits, apart from asymmetric frame 5 (7.2 s).
  - All are on the stretched asymmetric frames. **Not diagnosed.**
  - **The slow fits follow the start outline, not the GPU** (reviewer-claude's evidence, not a diagnosis). The median over all 94 fits is 11.3 ms per work unit. On clean asymmetric frames 3 to 5, in run order: cold 8–9 ms per unit and capped 12–15, but carry 43–52, forecast 87, 3270 and 2429, and forecast + cap 12, 54 and 29. Slow and normal fits alternate, and every snapshot shows the GPU alone, so sharing the GPU is unlikely to be the cause.
  - Within a stage, trace seconds are shared out by work units. So the 62 s at the forecast frame-4 trace's first row is a share of 190 s, not a measured time.
- **No usable state:** the outline the fit returned crosses itself (65.3%, 12.3% and 20.2% if filled): clean asymmetric carry frame 5, noisy asymmetric carry frame 3, and noisy asymmetric forecast frame 4. Each would read as a miss in any case.
- **The optimizer stalled from the carried start.** At clean asymmetric frame 4, carry's stages stopped one after another with "no decreasing step" (15 accepted steps in 1712 units). It ended at 23.38% from a 23.34% start.
- **`NUMERICAL_FAILURE`** ended most frame-5 fits (every c_shape arm; hook carry and forecast, clean and noisy) and cold asymmetric frame 5. All ten ended above 5% (6.7% to 385%). Cold hook frame 5 ended with `COMPLETED_SCHEDULE`, not `NUMERICAL_FAILURE`.
- **Forecast fallbacks** (the slider refused the forecast, so the fit started from the last outline), all on asymmetric, and one zero move:
  - clean forecast frame 4;
  - clean forecast + cap frames 4 and 5;
  - noisy forecast frame 4;
  - clean forecast frame 5, no move: frame 4 accepted no step, so both inputs were its frame-3 outline and the move was 0 mm. The slider did not refuse it.
- **Two driver hashes in the catalogs.** Asymmetric frames 1–2 carry one, the rest another: the driver changed during the checks run (forecast check only; see `b34657afd`).

## Readings by frame (clean)

End area error %, with the reading: c = corrected, h = held, m = missed, n = no usable state (the returned outline crosses itself). Start errors and work are in the [full output](summarise_results_output.md).

| Case | Frame (step) | Carry | Cold | Forecast | Capped | Forecast + cap |
|---|---|---|---|---|---|---|
| asymmetric | 1 (8.2%) | 0.06 c | 0.03 c | shared | 0.66 c | shared |
| | 2 (8.2%) | 0.11 c | 0.03 c | 0.19 h | 1.26 c | 1.29 h |
| | 3 (23.3%) | 4.14 c, wall | 0.04 c | 2.12 c, wall | 18.05 m | 8.50 m |
| | 4 (23.3%) | 23.38 m | 0.06 c | 23.37 m, fell back | 33.02 m | 26.53 m, fell back |
| | 5 (46.7%) | n | 385 m | 65.74 m, no move | 69.14 m | 70.26 m, fell back |
| hook | 1 (7.6%) | 0.21 c | 0.01 c | shared | 0.55 c | shared |
| | 2 (7.6%) | 0.20 c | 0.07 c | 0.20 h | 1.02 c | 1.02 h |
| | 3 (22.6%) | 0.34 c | 0.02 c | 0.31 c | 2.70 c | 2.72 c |
| | 4 (22.6%) | 0.52 c | 0.01 c | 0.56 h | 4.77 c | 4.58 c |
| | 5 (61.4%) | 10.39 m | 0.18 c | 9.99 m | 38.79 m | 29.18 m |
| c_shape | 1 (8.5%) | 0.00 c | 0.00 c | shared | 0.21 c | shared |
| | 2 (8.5%) | 0.00 c | 0.00 c | 0.00 h | 0.48 c | 0.47 h |
| | 3 (25.3%) | 0.01 c | 0.01 c | 0.01 c | 4.02 c | 2.22 c |
| | 4 (25.3%) | 0.05 c | 0.02 c | 0.01 h | 5.70 m | 4.78 c |
| | 5 (68.9%) | 63.74 m | 327 m | 32.98 m | 73.54 m | 34.01 m |

Noisy (1%, draw 0):

| Case | Frame | Carry | Forecast | Capped |
|---|---|---|---|---|
| asymmetric | 1 | 0.18 c | shared | 0.69 c |
| | 2 | 0.24 c | 0.25 h | 1.33 c |
| | 3 | n | 1.48 c | 17.97 m |
| | 4 | unavailable | n, fell back | 32.93 m |
| | 5 | unavailable | unavailable | 70.94 m |
| hook | 1 | 0.51 c | shared | 0.76 c |
| | 2 | 0.51 c | 0.51 h | 1.18 c |
| | 3 | 0.74 c | 0.74 c | 2.76 c |
| | 4 | 1.12 c | 0.95 h | 4.90 c |
| | 5 | 33.25 m | 6.73 m | 37.30 m |

Figures, one filmstrip and one trace figure per case and data set:
- clean: [asymmetric](figures/sequence_clean_asymmetric.png) ([traces](figures/trace_clean_asymmetric.png)), [hook](figures/sequence_clean_hook.png) ([traces](figures/trace_clean_hook.png)), [c_shape](figures/sequence_clean_c_shape.png) ([traces](figures/trace_clean_c_shape.png));
- noisy: [asymmetric](figures/sequence_d0_asymmetric.png) ([traces](figures/trace_d0_asymmetric.png)), [hook](figures/sequence_d0_hook.png) ([traces](figures/trace_d0_hook.png)).

![Clean asymmetric](figures/sequence_clean_asymmetric.png)

## Rule 1: does carry track?

No sequence passes all five frames. The largest step tracked before the first miss:
- **Clean hook, clean c_shape and noisy hook:** the 15°-sized steps (frames 1–4). Each missed the 45°-sized step.
- **Clean asymmetric:** frame 3, a 15°-sized step, but only at the wall (4.14%). It missed the repeated 15°-sized step at frame 4.
- **Noisy asymmetric:** the 5°-sized steps. It had no usable state at frame 3.

## Rule 2: forecast against carry (frames 2–5)

| Sequence | Start: frames 2 and 4 lower; median forecast · carry | Accuracy kept | First within 5%, median units | Stays within 5% | **Gets within sooner** | Handed over, median units | Total work, frames 2–5 |
|---|---|---|---|---|---|---|---|
| clean asymmetric | no (frame 4 fell back: 23.37 · 23.34); 19.4 · 23.3% | yes | ∞ · ∞ | ∞ · ∞ | **no** | ∞ · ∞ | 4622 · 7854 |
| clean hook | yes; 9.0 · 22.6% | yes | 48 · 133 | 48 · 133 | **yes** | 2330 · 2348 | 8898 · 8632 |
| clean c_shape | yes; 10.4 · 25.3% | yes | 76 · 247 | 76 · 247 | **yes** | 2216 · 2415 | 5991 · 6561 |
| noisy asymmetric | not comparable (carry unavailable at frame 4); 19.3% · carry had no state | yes | ∞ · ∞ | ∞ · ∞ | **no** | ∞ · ∞ | – |
| noisy hook | yes; 9.1 · 22.6% | yes | 48 · 133 | 48 · 133 | **yes** | 1197 · 1140 | 6213 · 3439 |

∞: the median frame never got within 5%. Medians over frames 2–5, so frame 5's miss counts as ∞ in both arms.

- **Verdict, clean:** the forecast gets within 5% sooner on hook and c_shape, not on asymmetric. So rule 2's clean verdict (all three sequences) is not met.
- **Handed over:**
  - clean: 19 units sooner on hook (0.8%) and 199 on c_shape (8%). Total work over frames 2–5 was 3% higher on hook and 9% lower on c_shape. Both arms run the whole schedule, so the frame is handed over at about the same time.
  - noisy hook: the forecast **gets within 5% sooner during the fit; does not hand the frame over sooner.** Its total work was higher, mostly from a 3078-unit frame 5 against carry's 361.
- **The three departures from 08's tests** (plan, rule 2) apply: total work and handed-over time are reported, not decided, and work units decide speed. This is our choice. Seconds agree here, since every fit had the GPU alone. For example, the clean hook and c_shape forecast fits on frames 2 to 4 took 11.7–32.8 s plus 0.33 s for the forecast, against 12.8–32.4 s for carry on the same frames.
- **On asymmetric** the forecast was better where it ran: frame 3 ended at 2.12% against carry's 4.14% (both at the wall). Under noise it corrected frame 3 (1.48%) where carry had no usable state. At frame 4 the slider refused it.

## Rule 3: the cap against carry (frames 1–5)

- **Verdict, clean: not met (hook only). Noisy, preliminary: both pass, asymmetric trivially.**
- **Hands over every carry pass:** clean hook, noisy hook, and noisy asymmetric (trivially).
  - Lost: clean asymmetric frame 3 (18.05%) and clean c_shape frame 4 (5.70%).
  - Noisy asymmetric passes only trivially: carry tracked frames 1–2, and the cap handed those over.
- **Cost.** 247 units a frame (3 or 4 accepted steps; only 1 for forecast + cap at asymmetric frame 5). 2.4–3.8 s on the fit clock on frames 1–4 and up to 5.0 s on frame 5, plus 2.8–2.9 s of setup: 5.2–6.7 s on frames 1–4 (median 5.65 s), 5.2–7.9 s over all frames. c_shape frame 5's capped and forecast + cap fits stopped by `NUMERICAL_FAILURE` at 247 units, not by the cap. Carry on its tracked frames took 1484–2719 units and 12.4–32.4 s, plus about 2.9 s of setup. The exception is asymmetric frame 3: 2851 units and 123.7 s, at the wall.
- **Setup is half of "about 6 s".** Every fit entering the full catalog spent 2.8 to 3.0 s outside the fit clock, against 0.39 to 0.47 s for cold fits. A tracker that stays running may not pay it every frame, as noted for 07.
- **Drift.** The cap's end errors grow frame by frame while carry's stay small:
  - hook: 0.55, 1.02, 2.70, 4.77% (carry 0.21–0.52%);
  - c_shape: 0.21, 0.48, 4.02, 5.70% (carry 0.00–0.05%).

## Rule 4: forecast + cap against the capped arm (frames 2–5)

| Case | Median start: forecast + cap · capped | Frames 2 and 4 lower | Keeps every capped hand-over | Hands over where capped does not | **Helps** |
|---|---|---|---|---|---|
| asymmetric | 22.2 · 30.2% (27% lower)¹ | yes¹ | yes | none | **yes** |
| hook | 10.3 · 22.8% (55% lower) | yes | yes | none | **yes** |
| c_shape | 11.3 · 25.5% (56% lower) | yes | yes | frame 4 (4.78 · 5.70%) | **yes** |

¹ Asymmetric frames 4 and 5 fell back: the slider refused the forecast, so each started from the arm's own last outline. Frame 4's lower start (28.7 against 37.0%) is the arm's frame-3 outline, not a forecast. The start rule passes at 26.7%, against the 25% needed.

**Verdict, clean: forecast + cap passes rule 4 on all three sequences.** Rule 4 tests only a closer start and no lost hand-over. The end errors show a smaller effect:
- **hook:** its ends equal the cap's within 0.2 points (1.02 against 1.02, 2.72 against 2.70, 4.58 against 4.77%). It hands over no frame the cap does not.
- **asymmetric:** the cap hands over only frame 2, and forecast + cap does too (1.29 against 1.26%).
- **c_shape:** the one hand-over it adds, frame 4, ends at 4.78%, 0.22 points under the line.
- **Against carry** (rule 3), forecast + cap hands over every carry pass on hook and c_shape. Their end errors are 0.21–4.78% at 247 units a frame.
- **On asymmetric** it misses frame 3 (8.50%), though it is closer than the cap alone (18.05%).
- **Its end errors still grow,** roughly doubling each frame: hook 0.55, 1.02, 2.72, 4.58%; c_shape 0.21, 0.47, 2.22, 4.78%. The records do not show that it would hold another 15°-sized step. It ran on clean data only.

## Rule 5: frame 5, the 45°-sized step

- **No tracking arm ended within 5%** on any frame-5 sequence. Only cold hook did (0.18%).
- **The forecast lowered frame 5's end error:** clean hook 9.99% against carry's 10.39%, c_shape 32.98% against 63.74%, noisy hook 6.73% against 33.25%.
- **Forecast + cap** ended at 29.18% (hook) and 34.01% (c_shape), against the capped arm's 38.79% and 73.54%.

## Comparison 2: carry against cold

- **Cold recovered every frame 1–4 of all three cases,** at 0.00–0.07%. It took 1985–3807 units and 17–35 s, plus 0.4 s of setup. It was within 5% after 178–1366 units.
- **Carry on its tracked frames** was within 5% after 76–247 units, except asymmetric frame 3 (2584). Its whole fit cost 1484–2719 units, 0.62 to 1.07 times cold's work units. Carry cost more than cold on asymmetric frame 3 (1.07) and hook frame 4 (1.02).
- **At frame 5,** cold recovered hook (0.18%) and missed asymmetric (385%) and c_shape (327%).

## Comparison 3: clean against 1% noise

- **Hook.** Noise changed little: carry tracked frames 1–4 (0.51–1.12%) and missed frame 5. The noisy fits stopped at the noise level after 570–1197 units, against 1807–2719 clean.
- **On hook only, the forecast and cap readings matched the clean ones.** The forecast was within 5% at a median 48 units under both. The cap's ends were 0.76–4.90%.
- **Asymmetric under noise** lost frame 3 for carry: no usable state, whereas clean carry reached 4.14% at the wall. The forecast corrected it (1.48%).

## Comparison 5: deformation against 07's turns, with cold beside carry

| Case | Frame | Carry here: end, first within 5% (units) | Carry in 07 | Cold here | Cold in 07 |
|---|---|---|---|---|---|
| asymmetric | 3 | 4.14%, 2584 (wall) | 0.11%, 133 | 0.04% | 0.02% |
| | 4 | 23.38%, never | 0.19%, 133 | 0.06% | 0.02% |
| | 5 | no usable state | no usable state | 385% | 0.02% |
| hook | 3 | 0.34%, 133 | 1.45%, 247 | 0.02% | 0.01% |
| | 4 | 0.52%, 133 | 2.02%, 190 | 0.01% | 0.17% |
| | 5 | 10.39% | 43.65% | 0.18% | 0.15% |
| c_shape | 3 | 0.01%, 247 | 0.07%, 247 | 0.01% | 38.15% |
| | 4 | 0.05%, 247 | 0.17%, 247 | 0.02% | 46.86% |
| | 5 | 63.74% | 19.97% | 327% | 64.48% |

Frames 1 and 2 match 07 in every case (first within 5% at 76 units). The full table, with the noisy rows, is in the [output](summarise_results_output.md).

- **Hook and c_shape** were tracked as well as or better than in 07's turns. They ended closer on frames 3 and 4, and hook was within 5% sooner.
- **Asymmetric was tracked worse.** Cold recovered asymmetric frames 3 and 4, so these frames are not too hard in themselves. By the plan's reading, the frame-4 failure comes from the step from the carried start, not from the outline. Whether carry's 4.14% frame-3 outline made it worse is not shown: the frame-3 step from a 0.11% start was already hard.
  - Carry's frame-4 start was 23.34% off, against a 23.29% step, so the 4.14% outline added almost nothing to the start error.
  - Frame 3 first got within 5% at 2584 units and was cut short at the wall, where 07's turn of the same size took 133 units.
  - No fit ran frame 4 from a better frame-3 outline. The forecast arm fell back to its own 2.12% outline but accepted no step before the wall: 58 units in 190 s.
- **Frame 5:**
  - hook: cold recovered it and carry missed, so the step is the cause;
  - asymmetric and c_shape: cold also missed, so step and outline cannot be told apart.
- **The plan's limit was too broad.** It said c_shape's cold fits missed every 07 frame. Here cold recovered c_shape frames 1–4, so the limit holds only for frame 5.

## Comparison 6: the raw coefficient rate against the registered forecast, from carry's outlines

The start area error % that each predictor would give, built from the carry arm's last two fitted outlines (no fit):

| Sequence | Frame 2 | Frame 3 | Frame 4 | Frame 5 |
|---|---|---|---|---|
| clean asymmetric: raw · registered | 0.78 · 0.92 | 15.29 · 15.37 | self-crossing · refused | self-crossing · refused |
| clean hook | 0.42 · 0.55 | 14.97 · 15.04 | 2.24 · 3.03 | 39.54 · 40.34 |
| clean c_shape | 0.44 · 0.48 | 16.74 · 16.75 | 3.94 · 4.15 | 44.06 · 44.52 |
| noisy asymmetric | 0.84 · 0.97 | 15.30 · 15.36 | – | – |
| noisy hook | 0.65 · 0.76 | 14.88 · 14.95 | 2.66 · 3.24 | 39.46 · 40.06 |

- **The raw rate started as close or slightly closer** on every frame where both gave an outline: by 0.01 to 0.80 points.
- **Both failed on asymmetric frames 4 and 5,** from carry's frame-3 outline. The raw rate's outline self-crosses; the slider refuses the registered one.
- **The forecast arm's own starts** were within 0.1 points of the registered forecast from carry's outlines.
- **08's concern did not appear here:** raw differences also count points sliding along the outline. A likely reason is that each carried fit starts from the previous outline, so its parametrisation carries over. On these frames the user's raw rate is as good a predictor as the registered one. No fit used it.

## Comparison 7: the cap sweep, from carry's traces

The columns are hand-over points, the reading chosen here: the area error % of the last accepted row at or below each unit count. The caps that give them are 12 units higher: 202, 259, 316 and 373. The plan said "a cap of 190, 247, 304 and 361". ✗: above 5%.

| Sequence | Frame | ≤190 | ≤247 | ≤304 | ≤361 | Capped arm's own end |
|---|---|---|---|---|---|---|
| clean asymmetric | 3 | 18.04 ✗ | 17.26 ✗ | 16.77 ✗ | 15.96 ✗ | 18.05 |
| clean asymmetric | 4 | 23.34 ✗ | 23.34 ✗ | 23.34 ✗ | 23.33 ✗ | 33.02 |
| clean hook | 3 | 1.80 | 1.81 | 1.81 | 1.81 | 2.70 |
| clean hook | 4 | 2.67 | 2.65 | 2.66 | 2.66 | 4.77 |
| clean c_shape | 3 | 8.56 ✗ | 3.64 | 2.25 | 2.25 | 4.02 |
| clean c_shape | 4 | 5.42 ✗ | 2.78 | 2.74 | 2.76 | 5.70 |
| noisy hook | 4 | 2.90 | 2.88 | 2.88 | 2.88 | 4.90 |

Frames 1 and 2 are within 5% at every value, and frame 5 above it at every value. The full sweep is in the [output](summarise_results_output.md).

- **With carry's starts,** a hand-over at 247 units (cap 259) would hand over every frame carry tracked on hook and c_shape. 190 (cap 202) would lose c_shape frames 3 and 4. Asymmetric frames 3 and 4 fail at every value up to 361.
- **The capped arm ended worse** than carry's trace at 247 units (c_shape frame 4: 5.70% against 2.78%), because it starts from its own earlier capped outline. So the cap lost c_shape frame 4 to drift. These traces cannot show whether a larger cap would stop the drift.

## Conclusions

- **Carrying the last answer tracks small smooth deformations on two of three cases,** as it tracked turns in 07. It is not robust: on asymmetric, one 15°-sized stretch step stalled it. Cold recovered the same frame, so a carried start can be worse than a cold one.
- **A forecast from the last two outlines starts much closer:** 0.5–4.2% against 7.6–25.3% on the repeated steps of hook and c_shape. It is then within 5% after at most two accepted steps. It saves little time while the full schedule runs after it.
- **The time saving comes from the cap:** 247 units, about 6 s a frame, half of it setup. The cap alone drifts. **Forecast + cap passed rule 4 on every clean sequence.** It is the only arm that handed over every tracked frame of hook and c_shape within the cap, on clean data, with 0.2 to 0.4 points to spare at frame 4 and errors growing each frame. On hook its ends equal the cap's within 0.2 points.
- **The 45°-sized step was lost by every tracking arm,** even with the forecast. Bigger steps need more frequent frames; a cold fit recovered only hook's.
- **The user's raw coefficient rate** gave starts as good as the registered forecast on these fitted outlines.

## What this cannot show

As the plan says: non-affine or area-changing deformation, other step sizes, motion during a scan, forecast + cap under noise, other noise draws and cases. Also:
- why carry stalled at asymmetric frame 4, and why some asymmetric fits ran long (not diagnosed; the slow-fit evidence is under Failures);
- whether a larger cap would stop the cap's drift. The sweep reads carry's traces, not the capped arm's.

## Evidence

- Plan: [plan.md](plan.md). Plan review: [review_opus_diagnostic.md](review_opus_diagnostic.md). Results review: [review_results_reviewer_claude.md](review_results_reviewer_claude.md), with its [recount](review_results_recount_reviewer_claude.py) and [output](review_results_recount_reviewer_claude_output.txt).
- Driver and tests: [`track_deforming_target_c4.py`](../../../../experiments/comparison/track_deforming_target_c4.py), [`test_track_deforming_target_c4.py`](../../../../experiments/comparison/test_track_deforming_target_c4.py), launcher [`launch_deforming_target_c4.sh`](../../../../experiments/comparison/launch_deforming_target_c4.sh).
- Raw records: `results/bem/deforming_target_c4/2026-12-21/` (checks, frames, sequences, attempts, `launch.state`).
- Summary: [summarise_results.py](summarise_results.py), [output](summarise_results_output.md). Figures: [plot_tracking.py](plot_tracking.py), `figures/`.
- Commits: plan and driver `d0551a5fd`; records `a27179aa7`; this report `972a3634d`; results review `5db660db9`; review fixes in the commit after it.

## Review fixes

reviewer-claude's [results review](review_results_reviewer_claude.md) (`5db660db9`), applied 21 December 2026 by `investigator-claude`. The coordinator accepted every item with the reviewer's wording. Wording, numbers and one figure label changed; no fit ran.

Must fix:
1. **Rule 3's verdict:** added "Verdict, clean: not met (hook only). Noisy, preliminary: both pass, asymmetric trivially." to Rule 3 and Answer 3. The hand-over list now reads "clean hook, noisy hook, and noisy asymmetric (trivially)".
2. **Forecast + cap's verdict:** Answer 4 and the Conclusions use the reviewer's sentences in place of "beats the cap alone" and "the best candidate". Rule 4 gains a footnote on the asymmetric fallbacks at frames 4 and 5, and the per-case end errors under its verdict.
3. **"No usable state":** now "the outline the fit returned crosses itself (65.3%, 12.3% and 20.2% if filled)", in Failures and the readings legend.
4. **Frame-4 stall:** Answer 5 and Comparison 5 no longer name carry's frame-3 outline as the cause. Both use the reviewer's sentence; Comparison 5 adds the three supporting facts.

Notes:
1. **Slow fits:** the ms-per-unit evidence and the trace-seconds caveat sit beside the "Not diagnosed" item in Failures; What this cannot show points to it.
2. **Capped times and steps:** "2.4–3.8 s" now covers frames 1–4 only, with frame 5 up to 5.0 s and forecast + cap up to 6.0 s (13.3 s at asymmetric frame 4). I added asymmetric frame 5's 7.2 s from the reviewer's recount output, which the note's range left out. Steps are 3 or 4 (1 at forecast + cap asymmetric frame 5). c_shape frame 5's `NUMERICAL_FAILURE` stops are named. Rule 3's totals are corrected to 5.2–6.7 s (frames 1–4, median 5.65 s) and 5.2–7.9 s overall.
3. **Setup:** Rule 3, Answer 3 and the Conclusions say setup is half of the 6 s (2.8–3.0 s against 0.39–0.47 s cold), and that a tracker that stays running may not pay it every frame, as noted for 07.
4. **`NUMERICAL_FAILURE`:** "except cold hook" replaced: all ten ended above 5% (6.7% to 385%); cold hook frame 5 ended with `COMPLETED_SCHEDULE`.
5. **Rule 2, noisy asymmetric start:** now "not comparable (carry unavailable at frame 4)". The verdict (no) is unchanged.
6. **Zero move:** clean asymmetric forecast frame 5 added to the fallback list as "no move: frame 4 accepted no step", and marked in the readings table.
7. **Comparison 7:** the caption names the columns as hand-over points, the reading chosen, with the caps 202, 259, 316 and 373 and the plan's 190–361; the first bullet names both.
8. **Comparison 2:** "about two thirds to all" replaced by "0.62 to 1.07", with the two frames where carry cost more.
9. **Comparison 3:** "the forecast and cap readings matched the clean ones" now says hook only.
10. **Conclusions:** "more frequent frames or a full fit" replaced by "more frequent frames; a cold fit recovered only hook's".
11. **Code provenance:** one line added to What ran: 85 tickets at `3abda5d32`, no code path different from `d0551a5fd`, and the catalogs' two earlier driver hashes. I matched those hashes to the driver at `59a603a7e` and `b34657afd`. Their diffs to `d0551a5fd` touch the catalog code only in its frame-0 branch, so frames 1–5 were generated by the same code.
12. **Rule 2 seconds:** carry's range is now 12.8–32.4 s on frames 2 to 4.
13. **Figure label:** the capped row now reads "carry, capped at 259 units (stops at 247)". The forecast + cap row had the same wording and now reads "forecast, capped at 259 units (stops at 247)". [plot_tracking.py](plot_tracking.py) redrew the five filmstrips; the trace figures are unchanged.
