# Review of the plan: tracking under measurement noise

`reviewer-claude`, 20 December 2026, for the coordinator.
What I reviewed: [plan.md](plan.md) at `78d5076a8` (`opus-diagnostic`), against the code:
- its driver, launcher and tests at `b567b6f43`;
- `experiments/comparison/noise.py` and the arrays in `results/_shared/noise/`;
- activity 03's driver and frames;
- how evaluate_our_method/01's noisy runs gave the noise level to the fit.

I ran no fit. I ran only the plan's tests and a no-fit noise check.

## Verdict: go, no must-fix

The plan matches the code on every point the coordinator listed. The notes below are wording and one missing plot script.

## What I checked

- **The noise step reproduces the shared draw-0 arrays.**
  - I recomputed both from the sealed TG-002 catalogs with `noise.draw_noise`. Observed field and noise level are bit-equal to `results/_shared/noise/n1d0/asymmetric__c13.3.npz` and `hook__c13.3.npz`, and each file's clean hash matches its catalog.
  - The driver's frame-0 draw is `noise.draw_noise` itself. `make_noise` refuses if frame 0 differs from the shared array, for draw 1 too (`n1d1` exists).
- **Noise level:** the standard deviation is 1% of each frequency's clean norm over √48, on a (24, 19) catalog, as the plan says. The realised levels for frame 0 are 0.75% to 1.23% across the 19 frequencies, inside the data check's 0.5% to 1.5%.
- **Per-frame seeds:**
  - frame f uses `SeedSequence(draw, spawn_key=(i, f))`, and frame 0 the protocol's `(i,)`;
  - `i` is the index of `<scene>__c13.3` in `scenes.CASES`: 14 for asymmetric, 20 for hook;
  - the keys cannot collide with any shared array's;
  - the test shows the seeds are fixed and differ by frame and by draw.
- **The noise level reaches the fit as in 01's noisy runs.**
  - 01 (`bem.observations`) built the data with `sigma_real_imag` from the saved file, and `ci.observations` turned it into each observation's noise level.
  - `noisy_real` does the same, so the policy's noise weighting and stop rule apply.
- **Reuse of activity 03:**
  - the fit call, entry check, scores, reading rule, prediction and cold start come from `track_turning_target` unchanged;
  - frames 1 to 4 pass `check_catalog`, which tests qualification and both hashes;
  - nothing under `solvers/` changed.
  - The tracking entry is `one_fit('full')`, which starts at `full_1_M11` with stored band 192, as the plan says.
  - `fit_slot` records the noise file as its data, so each record names the noisy data it fitted.
- **Budget:**
  - draw 0 is 18 production fits plus the base check, 19 in all; draw 1 adds 18, for 37;
  - the new `fit()` refuses at 40 tickets, across both draws, before activity 03's own limit of 200;
  - activity 03's fits on these frames took 13 to 89 s, so draw 0 should take about 10 to 30 minutes.
- **Tests:** `test_track_turning_target_noisy.py`, 7 passed in 1 s.

## Notes

1. **"No usable state ... the arm's later frames are then unavailable" holds for the previous arm only.** Cold frames are independent, and the driver fits them whatever came before, which is right. Write "the previous arm's later frames".
2. **"Frame 1 isolates the effect of noise" should say what else changes.**
   - A noisy fit also runs the policy's noise rules: the weighting, the recurrent cleanup, and the stop at 1.1² times the expected noise loss. The clean runs of activity 03 did not run these rules.
   - 01's noisy runs entered from the circle on the continuation schedule. A noisy fit entering on the full catalog, as the previous arm does, has not been run before.
   - Say "frame 1 isolates noise, with the policy's noise rules".
3. **The plot slots import `plot_slide_sequence.py` from the 06 folder, which does not exist yet.** Each would record `rendered: false` and the fits would go on. Add the script before launch, or drop "figures refreshed after each case".
4. **"No saved cold fit with today's settings on noisy data" is right, and the plan could show why.** `results/bem/default_n1d0_uc_fc/` holds noisy default fits of both cases at 13.3, but from before `slider` (the record's geometry-update field is empty). Name that run.
5. **"Case index"** could say "the index in `scenes.CASES` (scene and contrast)". A reader may otherwise take it to be the scene's place among the ten.
