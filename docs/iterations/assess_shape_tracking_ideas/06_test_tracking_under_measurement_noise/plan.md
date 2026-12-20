# Does carrying the last fit still track a turning target under 1% noise?

Planned 20 December 2026 by `opus-diagnostic` (Opus 5.5, Herdr w6:p2), investigator, for Monday's slides.

In [activity 03](../03_test_tracking_a_turning_target_from_a_known_first_frame/results.md), carrying the last fit corrected every 5° and 15° step on clean data for asymmetric and hook. Each corrected fit ended within 0.11% area error. This activity asks whether the same steps still end within 5% when every frame carries 1% measurement noise.

## Data

- **Cases and frames.** Asymmetric and hook at contrast 13.3. Frames 0, 5°, 10°, 25° and 40°: activity 03's frames 0 to 4. The 85° frame, a 45° step, is left out.
- **Clean catalogs.** Frame 0 uses the sealed TG-002 catalog. Frames 1 to 4 reuse activity 03's qualified catalogs: 8 of its 10 frames ([frames](../../../../results/bem/turning_target/2026-12-20/frames/)). Before use, the driver checks their hashes against their qualification records. No new forward solve runs.
- **Noise.** The [protocol](../../evaluate_our_method/01_measure_clean_and_noisy_recovery/plan.md) and [`noise.draw_noise`](../../../../experiments/comparison/noise.py) apply unchanged:
  - complex Gaussian noise, added to each frequency separately;
  - its standard deviation is 1% of that frequency's clean norm, divided by √48;
  - both quadratures are kept.
- **Seeds.** Frame 0 uses the saved shared array `results/_shared/noise/n1d0/<case>__c13.3.npz`, with seed `SeedSequence(draw, spawn_key=(i,))`. Frame f uses `SeedSequence(draw, spawn_key=(i, f))`, so each frame gets its own fixed noise. Here i is the index of `<scene>__c13.3` in `scenes.CASES` (scene and contrast): 14 for asymmetric, 20 for hook.
- **Saved noise.** The noisy arrays are written once, never overwritten, beside the run's records. Each file keeps the clean hash and the expected and realised levels.
- **Draws.** Draw 0 first. Draw 1 runs only if draw 0 ends with time left and the coordinator agrees.

## Arms

As in activity 03, every fit uses:

- `modal_muller` with `slider` and real data only;
- recovered contrast and localization `none`;
- the 120 s fit wall, on the GPU.

Each fit is also told the noise level of every frequency, as the protocol's noisy runs were. The fit then weights its loss by that level and stops once the misfit is down to the noise, under the existing policy rules.

| Arm | Frame 0 | Frames 1 to 4 |
|---|---|---|
| Previous fit | Given: the exact outline at contrast 13.3. No fit | Carry this arm's last returned outline and contrast into the full catalog (`one_fit('full', …)`, entering at `full_1_M11` with stored band 192) |
| Cold fit | Fitted: the centred 65 mm circle, the weak-scatterer contrast, then the default warm-up, ladder and full stages | The same, independently on each frame |

There is no saved cold fit with today's settings on noisy data, so cold frame 0 is fitted. `results/bem/default_n1d0_uc_fc/` holds noisy default fits of both cases at 13.3, but from before `slider`: their geometry-update field is empty. The known-turn arm is left out.

The previous arm's frame-1 start is the same as in activity 03 (8.2% for asymmetric, 7.6% for hook). So frame 1 isolates the effect of noise, together with the policy's noise rules. Those rules are the noise weighting, the recurrent cleanup, and the stop at 1.1² times the expected noise loss; activity 03's clean fits did not run them. Evaluate_our_method/01's noisy fits entered from the circle on the continuation schedule, so a noisy fit entering on the full catalog has not been run before. Later frames also carry any error the noise leaves behind.

## Reading

- **Score.** Use activity 03's `area_score`, in lab coordinates against each frame's truth: missing plus extra area, over true area.
- **Per frame.** Report the start → end error and the stop reason. Read each fit as:
  - **corrected:** the end error is at most 5% and the start was above it;
  - **held:** the end error is at most 5% and the start was at most 5%;
  - **miss:** the end error is above 5%;
  - **no usable state:** the driver's validity test fails. That frame and the previous arm's later frames are then unavailable. Cold frames are independent and always fitted.
- **The answer.** Tracking holds under 1% noise on a case if the previous arm reads corrected or held on all four moving frames.
- **Comparison with activity 03.** Report each end error beside activity 03's clean end error for the same frame and arm. Say whether error grows from frame to frame. With one draw, all readings are **preliminary**.
- **Residual.** Report each fit's final misfit against the declared noise, as a check. It does not decide the reading.

## Checks, budget and run

1. **Driver.** A new module, `experiments/comparison/track_turning_target_noisy.py`, reuses activity 03's driver functions. Activity 03's driver stays unchanged. A new launcher, `launch_turning_target_noisy.sh`, copies its detached, locked, memory-guarded loop. Nothing changes under `solvers/`.
2. **Tests** (`test_track_turning_target_noisy.py`):
   - our noise step reproduces the shared n1d0 arrays for both cases exactly;
   - the frame seeds are fixed and differ by frame;
   - each realised level is near 1%;
   - the noise level reaches each observation passed to the fit;
   - the previous arm carries its own state;
   - the slot order is right.
3. **Checks before any production fit.** Rerun activity 03's centred cross base check against its saved record (1 fit). Verify the eight frame catalogs and the frame-0 noise match (no fit).
4. **Budget.**
   - Draw 0: 1 base check, 2 cold frame-0 fits and 16 moving-frame fits (2 cases × 4 frames × 2 arms), so 19 fits.
   - Draw 1: 18 more, for 37 in all.
   - The limit is 40 attempts, counted by ticket, including failures. At 25 to 90 s a fit in activity 03, draw 0 should take about 20 minutes.
   - One GPU fit at a time, with a GPU snapshot before each.
5. **Order.** Asymmetric then hook, with figures refreshed after each case.
6. **Commit.** Commit and push the noise arrays, records, logs and failed runs. Then write `results.md` and a slide-size figure in the style of activity 03's `slide_sequence_*.png`, marked preliminary:
   - a filmstrip of both arms;
   - the area error per frame, with the 5% line and activity 03's clean previous-fit trace in grey.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
run_dir=results/bem/turning_target_noise/2026-12-20
python -m pytest -q experiments/comparison/test_track_turning_target_noisy.py
nohup bash experiments/comparison/launch_turning_target_noisy.sh "$run_dir" --checks > "$run_dir/checks.log" 2>&1 < /dev/null &
nohup bash experiments/comparison/launch_turning_target_noisy.sh "$run_dir" --draw 0 > "$run_dir/launch_d0.log" 2>&1 < /dev/null &
```

**Who chose what.** The coordinator chose the cases, frames, noise protocol, arms, draws, fit budget and review order. This plan fixes the frame seeds, the fitted cold frame 0, the reading rules and the comparison with activity 03, before any noisy fit.

## Resolutions of the plan review

[Review](review_reviewer_claude.md) at `7269993d6`: go, notes only. Notes 1, 2, 4 and 5 are applied above as wording. For note 3, the plot script [`plot_slide_sequence.py`](plot_slide_sequence.py) was committed at `78de8fc0f`, before the draw-0 launch. The coordinator gave the go for draw 0, and for draw 1 if draw 0 ends cleanly, within the 40-attempt limit.
