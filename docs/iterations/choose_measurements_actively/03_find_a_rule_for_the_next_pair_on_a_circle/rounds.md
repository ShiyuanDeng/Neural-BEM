# Rounds: find a rule for the next sensor pair on a circle

One entry a round: what was tried, what happened, the cause, the one change that follows. Failed rounds stay in.
Plan: [`plan.md`](plan.md). Fits and the search for second states: [`fits.md`](fits.md) by `investigator-fits`.
Raw outputs: `results/active_sensing/2026-12-26_next_pair_on_a_circle/`.

## Round 0, the practice check (26 December, 03:00 to 03:45 UTC)

**Tried.** Two start pairs `(0,18), (36,54)` (transmitters at 0 and 180 degrees, receiver 90 degrees on), 64 development shapes (seeds 0 to 63), 32 starts a shape, 5 frequencies, the fixed noise size. Pools counted two ways; the rules' scores set against `investigator-fits`' ceiling (each of 136 candidate pairs added, refitted, scored with the truth).

**What happened.**

1. **A mirror twin** (`investigator-fits`' finding, confirmed by the coordinator). A pair's data do not change when the body is mirrored in the line through the ring's centre and the middle of the pair: the mirror swaps transmitter and receiver. That line depends on `(i + j) mod 72` only. My two start pairs share it (18 and 90), so every shape had an exact second answer. Seed 0: the mirrored truth gives the two pairs' data to 6e-15, area ratio exactly 1, image distance 1.13.
2. **E2's test of "two answers" cannot see it.** After the two pairs, by the 1.3 area line 1 of 64 shapes had two answers; by image distance 0.5 or more, 63 of 64. No shape was without a passing state. The answer's area error had a median of 1.14 (a body in the wrong place counts 2); a fit started from the truth, 0.39.
3. **The ceiling says there is something to gain.** First 8 shapes, mirrored start, area error after one added pair: before 1.08; best pick 0.051; median pick 0.136; mean pick 0.191. The best pick is a pair 10 degrees wide in 5 of 8 shapes.
4. **The user's formula, triggered by the twin, did no better than a median pair there.** Area error at each rule's pick on the same 8 shapes: plain information gain 0.110; held version 0.140; the user's formula 0.160; raw gap 0.245; a truth-based linear pick 0.098. Rank correlation of any score with the ceiling's order: 0.2 to 0.36.
5. **Close pairs are the informative ones.** A truth-based linear look on 64 shapes: the best pair to add is 5 to 25 degrees wide in 59 of 64 shapes and sits on the body's side of the ring (median 28 degrees off its direction). The best single fixed pair reaches 0.77 to 0.87 of the per-shape best in predicted area error.
6. Speed: 33 starts of one shape take 0.45 s on the GPU alone. Shared by nine processes it was far slower.

**Corrected at 04:15 UTC: items 3 and 4 were mostly luck in the noise.** The "best pick" was the lowest of 136 noisy outcomes. `investigator-fits` scored the picks again on fresh noise (see round 1): the pair that is best on one noise draw is an average pair on the next. On 16 mirrored shapes the user's formula is +0.013 [-0.035, +0.068] from the median pick, information gain -0.030 [-0.063, +0.002] (`round0/rules_against_ceiling_two_wide.txt`); neither is a solid number, and the 64-shape run of the mirrored start replaces them.

**Faults of mine, kept here.**

- The first launch died at once: the fitter ran out of GPU memory at 2176 fits a call (folder `round0_rules_failed_memory`). `investigator-fits` fixed the cause at 03:25.
- The second launch ran at 512 fits a call and took 18 minutes for its second step. I stopped it at 03:31 to relaunch with the fixed fitter, believing that step was written. It was fitted but not yet written, so that step is lost (folder `round0_rules_stopped_after_first_step` holds the first step only). The relaunch is `round0_mirrored_start`.

**Cause.** For the formula's poor pick on the mirrored start: wrong target. Any pair with another mirror line removes the twin, so separating the twins as far as possible buys nothing; the pair that separates them most is a wide one, and the wide ones are the least informative about the outline. For the rare trigger by area: the test, not the formula; two pairs already fix the area (linear spread of log area 0.12) while the place and the outline are loose.

**The one change that follows.** The main start has no shared mirror line: `(0,2), (24,26)`. "Two answers" is judged by image distance, with the area ratio beside it. The mirrored start stays a separate case with its own table and is never pooled with the main one.

Evidence: `round0_rules_stopped_after_first_step/rows.jsonl` (counts after two pairs), `round0_rules_stopped_after_first_step/against_ceiling_two_wide.json`, `round0/` (ceiling and pools, `investigator-fits`), `checks/blind.json`.
