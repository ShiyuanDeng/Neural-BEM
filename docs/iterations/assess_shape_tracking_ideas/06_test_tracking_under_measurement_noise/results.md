# Tracking a turning target under 1% measurement noise

**Preliminary: two cases, one turn sequence, two noise draws. Reviewed 20 December 2026; every reading recounts.** [Results review](review_results_reviewer_claude.md) Written 20 December 2026 by `opus-diagnostic` (Opus 5.5, Herdr w6:p2). [Plan](plan.md) · [Plan review](review_reviewer_claude.md)

With 1% noise on every frame, carrying the last fit corrected all 8 moving frames of draw 0 on both cases. Every end stayed within 0.52% area error, about ten times inside the 5% line. Draw 1, with fresh noise, gave the same reading: 8 of 8 corrected, every end within 0.53%. The ends are 2 to 185 times larger than on clean data (activity 03: 0.001% to 0.11%), and are largest at the 40° frame. Each carried fit stopped once its misfit reached the declared noise. The cold centred fit missed every frame (176.6% to 576.8%), as it did on clean data.

**The headline depends on a change to the entry test.**

- **As first coded,** the test read draw 0 as "tracking does not hold" on both cases. Frame 2 read "no usable state", and frames 3 and 4 went unfitted.
- **Why it failed:** the test came from activity 03 and did not allow for the policy's band-64 crop at entry. Under declared noise, that crop runs before every full-catalog stage, the first included.
- **The change is mechanical.** The test now allows that crop and nothing else, still with zero tolerance. In all 16 carried fits, the first state equals the cropped start exactly (difference 0).
- **What was redone:** draw 0's frame 2 was rescored from its saved outline, with no refit. Frames 3 and 4, and all of draw 1, ran under the new test.

See [Plan deviation](#plan-deviation-the-entry-rule-under-noise).

As in activity 03, frame 0 was given exactly, and each start is only the previous answer, not turned. So these readings test pose lag plus the noise, not error in the first outline.

## Draw 0

![Asymmetric under 1% noise: outlines of draw 0, area errors of both draws](figures/slide_sequence_noisy_asymmetric_d0.png)

The two slides are slide-ready. They show draw 0's outlines and both draws' area errors. Each cell shows **start → end area error (%)**: C corrected, M missed. Beside each arm is activity 03's clean result for the same frame.

### Asymmetric

| Frame | Pose | Previous fit, 1% noise | Previous fit, clean (03) | Cold, 1% noise | Cold, clean (03) |
|---:|---:|---|---|---|---|
| 0 | 0° | 0 → 0 given | 0 → 0 given | 136.509 → 185.806 M | 136.509 → 185.497 M |
| 1 | 5° | 8.223 → 0.097 C | 8.223 → 0.019 C | 138.747 → 181.919 M | 138.747 → 182.029 M |
| 2 | 10° | 8.218 → 0.145 C | 8.224 → 0.032 C | 140.708 → 201.363 M | 140.708 → 201.983 M |
| 3 | 25° | 23.292 → 0.220 C | 23.288 → 0.108 C | 144.495 → 184.373 M | 144.495 → 185.328 M |
| 4 | 40° | 23.294 → 0.445 C | 23.292 → 0.068 C | 144.988 → 181.009 M | 144.988 → 181.468 M |

### Hook

![Hook under 1% noise: outlines of draw 0, area errors of both draws](figures/slide_sequence_noisy_hook_d0.png)

| Frame | Pose | Previous fit, 1% noise | Previous fit, clean (03) | Cold, 1% noise | Cold, clean (03) |
|---:|---:|---|---|---|---|
| 0 | 0° | 0 → 0 given | 0 → 0 given | 202.815 → 576.845 M | 202.815 → 578.879 M |
| 1 | 5° | 7.632 → 0.119 C | 7.632 → 0.001 C | 202.846 → 508.567 M | 202.846 → 628.326 M |
| 2 | 10° | 7.548 → 0.096 C | 7.632 → 0.003 C | 203.055 → 550.506 M | 203.055 → 553.128 M |
| 3 | 25° | 22.557 → 0.175 C | 22.567 → 0.008 C | 205.813 → 561.592 M | 205.813 → 556.711 M |
| 4 | 40° | 22.581 → 0.519 C | 22.567 → 0.022 C | 207.303 → 567.567 M | 207.303 → 624.844 M |

### How the fits stopped

In both draws, every carried fit stopped at the noise level (`NOISE_DISCREPANCY_REACHED`), and every cold fit ended in numerical failure at a candidate state, as on clean data. No fit reached the 120 s wall. Each carried fit's final residual was 0.86 to 2.03 times the realised noise, frequency by frequency. The stop rule works on the whole catalog's loss, so one frequency can sit above it. The cold fits' residuals were 61 to 178 times the noise. The carried fits ended at contrast 13.294 to 13.306 (true 13.3), and the cold fits at 0.16 to 0.41. Draw 0:

**Asymmetric**

| Frame | Arm | Stop | Fit s | Contrast | Final residual / realised noise (min–max over 19 frequencies) |
|---:|---|---|---:|---:|---|
| 0 | cold | NUMERICAL_FAILURE | 22.6 | 0.3404 | 76.58–127.96 |
| 1 | previous | NOISE_DISCREPANCY_REACHED | 16.0 | 13.3044 | 0.88–1.05 |
| 1 | cold | NUMERICAL_FAILURE | 28.4 | 0.2765 | 65.85–107.37 |
| 2 | previous | NOISE_DISCREPANCY_REACHED | 13.1 | 13.3044 | 0.96–1.40 |
| 2 | cold | NUMERICAL_FAILURE | 25.4 | 0.4096 | 77.36–113.83 |
| 3 | previous | NOISE_DISCREPANCY_REACHED | 25.1 | 13.3004 | 0.87–1.04 |
| 3 | cold | NUMERICAL_FAILURE | 24.7 | 0.2825 | 77.84–115.63 |
| 4 | previous | NOISE_DISCREPANCY_REACHED | 31.8 | 13.3045 | 0.96–1.41 |
| 4 | cold | NUMERICAL_FAILURE | 24.1 | 0.2842 | 74.88–119.14 |

**Hook**

| Frame | Arm | Stop | Fit s | Contrast | Final residual / realised noise (min–max over 19 frequencies) |
|---:|---|---|---:|---:|---|
| 0 | cold | NUMERICAL_FAILURE | 16.7 | 0.1613 | 76.08–177.53 |
| 1 | previous | NOISE_DISCREPANCY_REACHED | 6.4 | 13.2974 | 0.95–1.27 |
| 1 | cold | NUMERICAL_FAILURE | 35.8 | 0.1645 | 74.75–147.29 |
| 2 | previous | NOISE_DISCREPANCY_REACHED | 11.9 | 13.2995 | 0.95–1.23 |
| 2 | cold | NUMERICAL_FAILURE | 24.5 | 0.1658 | 65.60–122.33 |
| 3 | previous | NOISE_DISCREPANCY_REACHED | 34.7 | 13.2952 | 0.94–1.30 |
| 3 | cold | NUMERICAL_FAILURE | 27.7 | 0.1636 | 74.06–154.10 |
| 4 | previous | NOISE_DISCREPANCY_REACHED | 43.8 | 13.3059 | 0.96–2.03 |
| 4 | cold | NUMERICAL_FAILURE | 24.7 | 0.1774 | 69.51–140.58 |

The two frame-2 residuals were computed after the rescore, from the returned outline. That took forward solves only, no fit.

## Draw 1

Draw 1 repeats draw 0 with fresh noise on every frame (frame 0 from the shared `n1d1` arrays). It ran with the cleanup entry rule from the start. Every moving frame was again corrected. Frame by frame, each end lies within 0.04 points of draw 0, and the largest is 0.529% (hook, 40°). Its fits took about twice as long, because another job shared the GPU (see below). [Asymmetric, draw 1](figures/slide_sequence_noisy_asymmetric_d1.png) · [Hook, draw 1](figures/slide_sequence_noisy_hook_d1.png)

**Asymmetric**

| Frame | Pose | Previous fit, 1% noise | Previous fit, clean (03) | Cold, 1% noise | Cold, clean (03) |
|---:|---:|---|---|---|---|
| 0 | 0° | 0 → 0 given | 0 → 0 given | 136.509 → 190.241 M | 136.509 → 185.497 M |
| 1 | 5° | 8.223 → 0.096 C | 8.223 → 0.019 C | 138.747 → 182.160 M | 138.747 → 182.029 M |
| 2 | 10° | 8.223 → 0.141 C | 8.224 → 0.032 C | 140.708 → 200.881 M | 140.708 → 201.983 M |
| 3 | 25° | 23.295 → 0.246 C | 23.288 → 0.108 C | 144.495 → 176.550 M | 144.495 → 185.328 M |
| 4 | 40° | 23.281 → 0.483 C | 23.292 → 0.068 C | 144.988 → 180.080 M | 144.988 → 181.468 M |

**Hook**

| Frame | Pose | Previous fit, 1% noise | Previous fit, clean (03) | Cold, 1% noise | Cold, clean (03) |
|---:|---:|---|---|---|---|
| 0 | 0° | 0 → 0 given | 0 → 0 given | 202.815 → 576.057 M | 202.815 → 578.879 M |
| 1 | 5° | 7.632 → 0.114 C | 7.632 → 0.001 C | 202.846 → 522.229 M | 202.846 → 628.326 M |
| 2 | 10° | 7.562 → 0.115 C | 7.632 → 0.003 C | 203.055 → 509.567 M | 203.055 → 553.128 M |
| 3 | 25° | 22.529 → 0.175 C | 22.567 → 0.008 C | 205.813 → 557.681 M | 205.813 → 556.711 M |
| 4 | 40° | 22.563 → 0.529 C | 22.567 → 0.022 C | 207.303 → 568.076 M | 207.303 → 624.844 M |

How the fits stopped in draw 1:

**Asymmetric**

| Frame | Arm | Stop | Fit s | Contrast | Final residual / realised noise (min–max over 19 frequencies) |
|---:|---|---|---:|---:|---|
| 0 | cold | NUMERICAL_FAILURE | 56.6 | 0.3436 | 79.35–129.05 |
| 1 | previous | NOISE_DISCREPANCY_REACHED | 40.3 | 13.2997 | 0.86–1.03 |
| 1 | cold | NUMERICAL_FAILURE | 92.3 | 0.2799 | 79.02–147.45 |
| 2 | previous | NOISE_DISCREPANCY_REACHED | 24.2 | 13.3051 | 0.86–1.45 |
| 2 | cold | NUMERICAL_FAILURE | 60.1 | 0.4138 | 72.86–126.48 |
| 3 | previous | NOISE_DISCREPANCY_REACHED | 46.7 | 13.2986 | 0.88–1.05 |
| 3 | cold | NUMERICAL_FAILURE | 56.1 | 0.3068 | 74.31–132.99 |
| 4 | previous | NOISE_DISCREPANCY_REACHED | 42.6 | 13.2997 | 0.96–1.41 |
| 4 | cold | NUMERICAL_FAILURE | 55.1 | 0.2796 | 77.56–122.06 |

**Hook**

| Frame | Arm | Stop | Fit s | Contrast | Final residual / realised noise (min–max over 19 frequencies) |
|---:|---|---|---:|---:|---|
| 0 | cold | NUMERICAL_FAILURE | 40.2 | 0.1615 | 79.98–148.21 |
| 1 | previous | NOISE_DISCREPANCY_REACHED | 13.1 | 13.2975 | 0.92–1.36 |
| 1 | cold | NUMERICAL_FAILURE | 68.9 | 0.1657 | 61.14–127.05 |
| 2 | previous | NOISE_DISCREPANCY_REACHED | 17.5 | 13.2937 | 0.97–1.28 |
| 2 | cold | NUMERICAL_FAILURE | 55.0 | 0.1672 | 72.28–120.96 |
| 3 | previous | NOISE_DISCREPANCY_REACHED | 26.0 | 13.2960 | 0.94–1.39 |
| 3 | cold | NUMERICAL_FAILURE | 58.2 | 0.1630 | 68.36–155.93 |
| 4 | previous | NOISE_DISCREPANCY_REACHED | 37.5 | 13.3055 | 0.95–1.93 |
| 4 | cold | NUMERICAL_FAILURE | 53.0 | 0.1769 | 80.97–136.98 |

## Plan deviation: the entry rule under noise

**What happened.** In the first pass, frame 2 of the previous arm read "no usable state" on both cases. The frames after it were then unavailable. Both fits had in fact stopped at the noise level, and their last stages were at 0.15% (asymmetric) and 0.10% (hook) area error.

**Cause.**
- The test came from activity 03's driver. It asks the fit's first accepted state to equal the supplied start exactly.
- Under declared noise, `RealOnlyPolicy` crops the stored outline to band 64 and pads it back before **every** full-catalog stage, the first included ([policy](../../../../solvers/bem_inverse/policy.py#L193): "Remove stored high Cartesian harmonics before this release").
- Activity 03's clean fits do not crop at entry, so they never met this case.
- The frame-1 start is the truth, which has no harmonics above band 8, so it passed. From frame 2 on, the start is a fitted band-192 outline with tiny harmonics above band 64.

**Change** ([`4043a28c4`](../../../../experiments/comparison/track_turning_target_noisy.py)). An entry is now also accepted when both of these hold:
- the runner received the exact start: configuration difference 0;
- the first state equals that start after the band-64 crop, also with difference 0.

The outline the fit returned is then scored by the unchanged validity and area rules. A test covers the rule and the two cases it refuses. In all twelve carried fits from frame 2 on (both draws), the configuration difference is 0, and the first state equals the cropped start with difference 0. In every case, the difference from the uncropped start equals that start's largest coefficient above band 64. That is the strongest evidence that the crop explains the whole difference. The crop removed between 5.6 × 10⁻¹⁰ and 2.4 × 10⁻⁵ of the outline, in the driver's coefficient-gap units. At frame 1 the start is the truth, with no harmonics above band 10, so the crop changes nothing.

**What was redone.**
- **Frame 2** of both cases was rescored from its saved outline. There was no refit (`--rescore`).
- **Frames 3 and 4** of the previous arm had no fit in the first pass, so they were fitted with the new rule: attempts 16 to 19.
- **Kept:** the first-pass records, as `record_before_cleanup_rule.json` and `record_missing_predecessor_before_cleanup_rule.json`, and the first-pass commit `6432ce531`.
- The rule was changed after asymmetric's frame 2, but before frames 3 and 4 were fitted. Draw 1 ran with the rule from the start, and needed it on all six fits from frame 2 on.
- Three first-pass cold fits (hook frames 2 to 4) ran with the new driver file (`3e0eabcd`) before it was committed at 06:52. The rule cannot change a usable fit, so their readings do not depend on it.

**For the plan's wording.** The plan said the previous arm enters "with stored band 192". Under noise, the policy drops the stored harmonics above band 64 at entry, as above.

## Settings, checks and counts

- **Run.**
  - Draw 0 ran on 20 December 2026: the first pass from 06:46:40 to 06:52:35 UTC, and the dependent frames from 06:52:55 to 06:55:25.
  - Draw 1 ran from 06:55:53 to 07:11:02 UTC, with the cleanup rule from the start.
  - One fit at a time on the RTX 5090. From 06:54 another agent's job (`occ_fit.py`) shared the GPU. A second process of over 1 GB appears in the GPU snapshot before 1 of draw 0's fits and all 18 of draw 1's. Draw 1's fits took about twice as long, but none reached the wall.
  - [Raw run](../../../../results/bem/turning_target_noise/2026-12-20/) · [Launcher state](../../../../results/bem/turning_target_noise/2026-12-20/launch.state)
- **Attempts.** 37 of the 40 allowed: the base check, 18 for draw 0 (14 in the first pass, 4 after the rule change) and 18 for draw 1. Every slot exited 0. [Tickets](../../../../results/bem/turning_target_noise/2026-12-20/attempts/)
- **Checks.**
  - The centred cross base check repeated its saved 19 November stages, outcome and area error exactly (difference 0) in 17.6 s.
  - The eight frame catalogs of activity 03 matched their qualification hashes.
  - Draw 0's frame-0 noise equals the shared arrays `results/_shared/noise/n1d0/` bit for bit. Draw 1's frame-0 noise was checked the same way against `n1d1/`, inside the driver, before use. Its realised noise was 0.79% to 1.29%.
  - Realised noise in draw 0 was 0.73% to 1.30% per frequency. [Checks](../../../../results/bem/turning_target_noise/2026-12-20/checks/)
- **Fit settings.**
  - Fixed: `modal_muller` and `slider`, real data only, recovered contrast, localization none, the 120 s wall.
  - Previous arm: `one_fit('full', …)` entering at `full_1_M11`.
  - Cold arm: the centred 65 mm circle, the weak-scatterer contrast, then the default warm-up, ladder and full stages.
  - Every fit was given each frequency's noise standard deviation, so the policy's noise weighting, cleanup and discrepancy stop applied.
- **Code.**
  - The driver, launcher and tests: [`track_turning_target_noisy.py`](../../../../experiments/comparison/track_turning_target_noisy.py), [`launch_turning_target_noisy.sh`](../../../../experiments/comparison/launch_turning_target_noisy.sh) and [`test_track_turning_target_noisy.py`](../../../../experiments/comparison/test_track_turning_target_noisy.py), 8 tests.
  - Activity 03's driver is unchanged, and nothing under `solvers/` changed.
  - Figures: [`plot_slide_sequence.py`](plot_slide_sequence.py). Tables: [`summarise_results.py`](summarise_results.py).

## What this does and does not show

- **Shows:** on these two cases and this turn sequence, in two noise draws, 1% noise raises each carried fit's error from at most 0.11% to at most 0.53%. Every 5° and 15° step is still corrected, with a wide margin.
- **Does not show:**
  - the 45° step, which was left out, and which already failed on clean data;
  - tracking from a fitted first frame rather than a given one;
  - more noise, or other cases.
- **Drift.** The error grows by about four to five times from frame 1 to frame 4. Four frames cannot tell whether it would keep growing over a longer sequence.

## Results review resolutions · 20 December 2026

[Review](review_results_reviewer_claude.md) at `21de43061`: verdict fix. It found the entry-rule change mechanical, and every reading of both draws recounts.

1. **Must fix:** state at the top and on the slides that the headline depends on the entry-rule change. Done in the opening paragraph, and in two footnote lines on each slide.
2. **Note 1:** "all twelve" fits from frame 2 on, and the largest-coefficient evidence, added under the plan deviation.
3. **Note 2:** the three cold fits run with the uncommitted driver file are named there.
4. **Note 3:** the cold range now covers both draws (176.6% to 576.8%).
5. **Note 4:** slide titles now give the range of ends (0.10 to 0.48% for asymmetric), rounded to the nearest 0.01.
