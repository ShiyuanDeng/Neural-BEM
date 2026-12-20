# Review of the results: tracking under measurement noise

`reviewer-claude`, 20 December 2026, for the coordinator.
What I reviewed: [results.md](results.md) at `a2601f579` (`opus-diagnostic`). Also:
- the first pass (`6432ce531`) and the rule change (`4043a28c4`, `7d76d7918`);
- the raw run `results/bem/turning_target_noise/2026-12-20/`;
- the four slides `figures/slide_sequence_noisy_*.png`.

I ran no fit and no forward solve.

## Verdict: fix (say it at the top and on the slides)

- **The entry-rule change is mechanical, not a rule bent to rescue a result.**
  - The code crops the start before the first full stage under declared noise, and only then.
  - In all 16 carried fits of both draws, the crop accounts for the whole entry difference, to the last bit.
- **Every reading, both draws, recounts.**
- **The change is disclosed fully in its own section, but not at the top.** Under the rule as first coded, draw 0 reads "tracking does not hold" on both cases. A reader of the opening paragraph or a slide does not learn this.

## The entry rule

**What the code does:**

- `RealOnlyPolicy._release` sets `clean = cleanup_band if noisy or band == fixed_bands[0]`, and `_explicit_cleanup` puts a `cleanup` step before every stage that has one.
  - Under declared noise, every full-catalog stage gets the crop, `full_1_M11` included.
  - On clean data the first crop comes before `full_4_M25`, since `fixed_bands[0]` is 25. So activity 03's clean fits never met it at entry.
- The runner applies `cleanup` before the stage starts. It crops to band 64, pads back to 192, and does not refit. The stage's first accepted state is therefore the cropped start.

**What the records show** (my own crop, which zeroes every coefficient above band 64):

| Check | Result in all 16 carried fits (2 draws × 2 cases × frames 1–4) |
|---|---|
| Runner's configuration against the start | identical: difference 0 |
| First accepted state against the cropped start | identical: difference 0 |
| First accepted state against the uncropped start | equal, in every fit, to the start's largest coefficient above band 64 |

- At frame 1 the start is the truth, at band 8 or 10, so the crop changes nothing and the old test passed.
- From frame 2 on, the start is a fitted band-192 outline. The crop removes 5.6 × 10⁻¹⁰ to 2.4 × 10⁻⁵ of it, and nothing else differs.

**Why the new rule stays exact:**

- It keeps a tolerance of exactly zero, and it still needs all of these:
  - the exact configuration;
  - the saved returned outline;
  - a valid polygon;
  - a finite positive contrast.
- It can admit no change other than the policy's own crop. The validity and area rules did not change.

**The rescore of frame 2 is a rescore:**

- On both cases the record keeps the first pass's attempt and seconds.
- The scored outline is the one the first pass saved (`returned_outline.json`).
- It is valid, and its area error is that of its own last stage: 0.1452% and 0.0960%.

**Timing:**

- The rule was written after asymmetric frame 2 ended at 06:48:13, and was on disk by 06:51:04.
- It was used before frames 3 and 4 were fitted, and from the start of draw 1.
- Draw 1 needed it on all six fits from frame 2 on, so it is not a one-off.
- The first-pass records are kept: `record_before_cleanup_rule.json`, and the four "missing predecessor" records.

## What recounts

My [script](review_results_recount_reviewer_claude.py) and its [output](review_results_recount_reviewer_claude_output.txt) share no code with the driver or `summarise_results.py`.

- **Every slot of both draws:** start and end area error, reading, stop, seconds and contrast match all four tables.
  - Each carried start equals its predecessor's answer, and its contrast is carried.
  - The residual-to-noise ranges match.
- **Carried arm:** 16 of 16 corrected. All stopped at `NOISE_DISCREPANCY_REACHED`, with no wall stop.
  - Ends 0.096% to 0.519% in draw 0 and 0.096% to 0.529% in draw 1.
  - The largest gap between draws is 0.038 points.
  - Ends are 2.0 to 184.9 times activity 03's clean ends. From frame 1 to frame 4 they grow 4.4 to 5.0 times.
  - Contrasts 13.294 to 13.306.
- **Cold arm:** 20 of 20 missed, all at `NUMERICAL_FAILURE`, contrasts 0.16 to 0.41.
- **Noise:** frame 0 of each draw equals the shared `n1d0` and `n1d1` arrays. The realised levels are 0.73% to 1.30% in draw 0 and 0.79% to 1.29% in draw 1, and each slide's subtitle range matches its case and draw.
- **Counts:** 37 tickets, as the results list them (1, 14, 4 and 18).
- **The GPU was shared:** a second process over 1 GB shows in 1 of draw 0's snapshots and all 18 of draw 1's.

## Must fix

1. **Put the deviation in the opening paragraph and on the slides.**
   - Under the plan's rule as coded, draw 0 read "no usable state" at frame 2 on both cases, so "tracking does not hold". The change turned that into 8 of 8 corrected.
   - It is mechanical, and the evidence is clean, but the headline depends on it.
   - **Opening paragraph, add:** "In the first pass, frame 2 read 'no usable state' because activity 03's exact entry test did not allow for the policy's band-64 crop at entry. The test now allows that crop and nothing else (difference 0 in all 16 carried fits). Frame 2 was rescored without a refit, and frames 3–4 and draw 1 ran under the new test. See 'Plan deviation'."
   - **Each slide's footnote:** "Entry test allows the policy's band-64 noise crop (exact); draw 0 frame 2 rescored, no refit."

## Notes

1. **"In all six carried fits from frame 2 on"** counts draw 0 only. Draw 1's six carried fits from frame 2 on meet it too. Say "all twelve". Also say that the difference before the crop equals the start's largest coefficient above band 64 in every case; that is the strongest evidence.
2. **Three first-pass cold fits ran with the new driver file before it was committed**: hook frames 2–4, driver `3e0eabcd`, committed at 06:52:03. The rule cannot change a usable fit, so their readings do not depend on it. "Changed after seeing the frame-2 result" could say "after asymmetric's frame 2".
3. **The opening's "181% to 577%"** is draw 0 only; with draw 1 the range is 176.6% to 576.8%.
4. **The asymmetric slide's title says "within 0.49%"**, but the largest end is 0.483%. "0.48%" is closer.
5. **The slides do not overstate otherwise.**
   - They say: one turn sequence, one case, frame 0 given, the start not turned, two draws, preliminary.
   - Cell values, the cold contrasts and the clean trace from activity 03 all recount.
   - "Steps of up to 15°" is right for the steps run (5°, 5°, 15°, 15°).
