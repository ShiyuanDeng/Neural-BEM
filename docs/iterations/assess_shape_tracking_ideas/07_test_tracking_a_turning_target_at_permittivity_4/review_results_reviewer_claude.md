# Review of the results: tracking a turning target at permittivity 4

`reviewer-claude`, 21 December 2026, for the coordinator.
What I reviewed: [results.md](results.md) at `30a2bf28e` (`investigator-claude`). Also:
- the raw run `results/bem/turning_target_c4/2026-12-20/` at `7629eafba`;
- the plan with its changes during the run (`afb93ce08`), and `coordinator_decisions.json`;
- the figures `sequence_clean_hook`, `trace_clean_hook` and `sequence_d0_hook`.

I ran no fit and no forward solve.

## Verdict: fix (three items, all wording; every number recounts)

My [script](review_results_recount_reviewer_claude.py) and its [output](review_results_recount_reviewer_claude_output.txt) share no code with the driver, `summarise_results.py` or `plot_tracking.py`. It recounts:
- every cell of the four reading tables, both arms, clean and noisy;
- the work tables, the "within 5%" figures and the reruns table;
- the counts and the checks.

All match, to the rounding shown. Three statements need fixing:
- the opening does not say that clean hook's 15° readings come from reruns;
- one fit leaves 5% again after first reaching it, which the results do not report;
- "the 45° step was lost in all six" counts a step that noisy hook never reached.

## What recounts

- **Readings.**
  - Clean carried: asymmetric, hook and c_shape each read corrected, corrected, corrected, corrected, then lost at 45°.
  - Noisy carried:
    - asymmetric: corrected on frames 1 to 4, missed at 45°;
    - hook: corrected, corrected, no usable state, unavailable, unavailable;
    - c_shape: corrected on frames 1 to 4, no usable state at 45°.
  - Cold: corrected on every frame of asymmetric and hook, clean and noisy; missed on every c_shape frame.
  - Each carried start equals the previous answer, with the contrast carried. Frame 0 of the fitted arm equals the cold frame-0 endpoint, and the archived frame 0 equals the saved fit's last stage.
- **Traces.** I checked each trace's area errors wherever an outline exists:
  - its first row against the start (cropped to band 64 under noise);
  - each stage's last row against the stage outline in `stages.json`;
  - its last row against the returned outline.

  All agree to within 5 × 10⁻¹⁶, and work units and seconds rise in every trace.
- **Within 5%.**
  - On every 5° step, the carried fit is within 5% after 1 accepted step, at 76 units; with the GPU alone, that took 0.65 to 0.80 s.
  - On the 15° steps it takes 2, 3 or 4 steps (133 to 247 units), except noisy c_shape at 40°: 25 steps, 2356 units.
  - Cold fits take 177 to 201 units on clean asymmetric, 167 to 198 on noisy asymmetric, 565 to 722 on clean hook, and 591 to 1286 on noisy hook.
  - Cold over carried is 1.33 to 8.68.
- **Work.** "Cheaper on every moving frame" holds only for c_shape, clean and noisy.
- **Stops.**
  - Contrasts of tracked carried fits: 3.9991 to 4.0014.
  - Noisy tracked carried fits stop at the noise level after 627 to 1368 units, except c_shape at 40°.
- **Time per unit, GPU alone.** 7.6 to 11.4 ms per unit for 19 fits, and 19.3 to 70.2 ms for the 9 that struggled.
- **GPU alone.** 28 of the 61 fits in use, by my own rule (no compute process but the driver's own, before or after). That equals the records.
- **Counts and checks.**
  - 70 tickets: 2 base, 52 first pass, 6 reruns, 10 noisy c_shape.
  - Both base checks match exactly.
  - Frame-0 control: 1.1 × 10⁻¹⁵. Frames: worst 1.8 × 10⁻¹³, 88 to 90 s each.
  - Noise: 0.72% to 1.41%. Truths: 10 of 10 equal.
  - Activity 03's carried ends: asymmetric 0.019% to 0.108%, hook 0.0006% to 0.022%.
- **The noisy c_shape base mismatch is where the wall fell.** Stage by stage:
  - the first seven stages, warm-up to `full_2_M15`, repeat the saved fit exactly: same steps and same final loss;
  - `full_3_M19` stopped after 20 of its 22 steps when the wall fell at 120.1 s.

  So the coordinator's reading holds. The results could add this comparison: it is stronger than "both stopped at the wall".
- **Noisy hook frame 3, rerun.**
  - The returned outline crosses itself.
  - Stage ends fall from 8.19% to 5.45% and stay valid up to `full_5_M31`.
  - From `full_6_M37` to `full_15_M91` the outline is self-crossing at 5.11%.
  - No accepted state was ever within 5%.
  - The entry is the start after the band-64 crop, exactly.

## Must fix

1. **Say at the top that clean hook's 15° readings come from reruns, and which wall stops were not rerun.**
   - Under the first tries, on a shared GPU, clean hook missed both 15° steps at the wall: 5.24% after 1910 units, and 9.27% after 457 units. Its largest tracked step would then be 5°.
   - The reruns, with the GPU alone, read corrected, but both stopped at the wall again: 1.45% after 4734 units, and 2.02% after 3062. Their readings depend on how much work the wall allowed.
   - The opening, Answers 1 and 3, and the clean hook figure do not say this. The figure shows "22.6 → 1.4% corrected" with no rerun or wall mark.
   - The reruns covered last-answer fits only. Six cold fits also stopped at the wall on a shared GPU and were kept:
     - clean c_shape, frames 1 to 5;
     - noisy c_shape, frame 0.

     The Reruns section should say so. "The cold fit missed every c_shape frame" rests on these for clean frames 1 to 5. Supporting evidence: the noisy c_shape cold fits with the GPU alone all failed numerically at 43% to 64%, and so did the archived clean frame 0, at 44%.
   - **Add to the opening:** "Clean hook's 15° steps were corrected only on reruns with the GPU alone, and both reruns stopped at the 120 s wall; the first tries, on a shared GPU, missed."
   - **Add to the clean hook figure:** a rerun-and-wall mark on frames 3 to 5.
2. **Report when each fit stays within 5%, as the plan asks. Correct "the rest of a clean fit is refinement".**
   - The plan's "Real time" rule asks for both the first time within 5% and the time after which the fit stays within 5%. The results give only the first.
   - The two agree in every tracked fit but one: clean hook frame 3, the rerun.
     - It reached 4.45% at 247 units (3.8 s).
     - It went back above 5% in `full_5_M31` to `full_7_M43`: 1881 to 2263 units, 42 to 54 s, peaking at 5.24%.
     - It stayed within 5% only from 57.6 s.

     The trace figure shows this, but the text does not.
   - **Fix:**
     - add the stays-within time, or one sentence naming this exception;
     - change "The rest of a clean fit is refinement" to "In all but one fit, the rest of a clean fit is refinement."
3. **"The 45° step was lost in all six" should be five.**
   - Noisy hook's carried arm stopped at frame 3 and never reached the 45° step; frames 4 and 5 are unavailable.
   - Write "in all five sequences that reached it".
   - "Comparisons 1: it lost every 45° step" is right as written.

## Notes

1. **Comparison 2 cannot separate fitted from given frame 0.** No case ran both ways, so "the fitted start made no visible difference" mixes case with start. Write "all three tracked 5° and 15° steps; this activity did not run any case both ways".
2. **Comparison 3 mixes contrast with the start and the wall.** Hook's larger ends at contrast 4 (0.30% to 2.02%, against 0.001% to 0.022% at 13.3) also follow from two other differences:
   - its fitted frame 0 at 0.18% (at 13.3 frame 0 was exact);
   - two 15° fits that stopped at the wall.

   Say so before attributing the difference to contrast.
3. **The sub-second times exclude setup, and within a stage they are estimates.**
   - The 0.65 to 0.80 s is the runner's fit clock.
   - Each carried fit with the GPU alone spent another 0.8 to 3.2 s on setup (elapsed minus fit seconds), most near 3 s. Cold fits show 0.4 s, probably because their weak-contrast start had already started the GPU backend before the clock began. A tracker that stays running would likely pay this once.
   - Within a stage, a step's time is placed by its share of work units. Work and time should say both.
4. **"177 to 201 units on asymmetric"** in the opening is clean only; noisy asymmetric is 167 to 198.
5. **Mark every rerun in its table.** The clean note names hook frames 3 to 5, but clean c_shape frame 5 is a rerun too. The noisy asymmetric frame-5 cell is not marked.
6. **The noisy hook figure** writes "no usable state" inside the frame 4 and 5 panels, which are unavailable; their captions say so correctly. Use "unavailable" in the panels too.
7. **Noisy hook frame 3:** "its last accepted state was already at 5.11%" could say "no accepted state was within 5%; the outline crossed itself from `full_6_M37` on".
