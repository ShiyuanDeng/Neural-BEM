# Results: our rule against six evenly spaced pairs that stay put, on one scene

Run on 26 December 2026, 13:10 to 13:31 UTC, by `investigator-pairs`. Plan: `plan.md`. Scene: seed 1282.

**One scene is an example. It is no evidence about the average**; the average is the confirmation of activity 03.

## The answer

With the scene's noise, every measurement kept and every fit started from circles only, the two sides end close.
The even fixed ring is a little better at 4 and 5 pairs, our rule is better at 6 pairs and leaves less area unsure.
The differences in error are 0.003 to 0.010 of the true area.

- The rule's picks, made again from these fits, are **the same as the saved ones**: 30-32, 38-40, 18-20. Its
  answers are the saved run's too. So on this scene the carried answer of the old run changed nothing.
- On the fixed ring the sixth pair did not lower the error (0.053, then 0.056).
- Without noise two pairs already give the exact shape, so pairs 3 to 6 have nothing to add there (the check below).

Videos, in `figures/`: `fixed_ring_against_rule_with_noise.mp4` (side by side) and `fixed_side_with_noise.mp4`.

## With noise (the run that counts)

Data: the saved noisy data of the confirmation run (`Case.measure`). At every count all pairs so far are fitted
together from the same 308 circles (32 of the shape's start bank, 276 on a grid), and from nothing else. The answer is
the valid end of lowest misfit M. "M of the truth" is the noise's own misfit on the same pairs.

Counts 1 to 3 have the same pairs on both sides, so one fit serves both.

| Pairs | 95% line | Side | Newest pair | M | M of the truth | Area error | Image error |
|---|---|---|---|---|---|---|---|
| 1 | 18.3 | both | 0-2 | 20.2 | 9.0 | 2.35 | 1.38 |
| 2 | 31.4 | both | 24-26 | 8.9 | 18.0 | 0.348 | 0.670 |
| 3 | 43.8 | both | 48-50 | 19.6 | 24.9 | 0.104 | 0.328 |
| 4 | 55.8 | fixed | 12-14 | 30.8 | 34.3 | 0.054 | 0.234 |
| 4 | 55.8 | rule | 30-32 | 28.2 | 32.1 | 0.061 | 0.247 |
| 5 | 67.5 | fixed | 36-38 | 36.0 | 39.9 | 0.053 | 0.230 |
| 5 | 67.5 | rule | 38-40 | 35.7 | 39.4 | 0.056 | 0.235 |
| 6 | 79.1 | fixed | 60-62 | 42.2 | 47.7 | 0.056 | 0.236 |
| 6 | 79.1 | rule | 18-20 | 42.9 | 48.6 | 0.046 | 0.216 |

- With one pair no circle start ends under the 95% line, and the answer is far off. From two pairs on the answer
  passes and lies below the truth's misfit, as a best fit should.
- From two pairs on 105 to 165 of the 308 starts end under the line. They lie close together: the farthest is 0.14 in
  image distance from the answer (fixed side, 5 pairs), elsewhere 0.001 or less. The search found no second answer.

### What is still unsure

200 refits a count. A refit is the measured data plus one more draw of the known noise, fitted from its own 32 circles
and from nothing else; one end is kept as in `video_sample.py`. The draw of a pair and a refit's circles are the same
on both sides and at every count. Unsure area: what 5% to 95% of the refits cover, over the true area.

| Pairs | Fixed, all 200 | Fixed, two halves | Rule, all 200 | Rule, two halves |
|---|---|---|---|---|
| 1 | 6.65 | 5.78, 6.61 | as fixed | |
| 2 | 0.606 | 0.585, 0.598 | as fixed | |
| 3 | 0.467 | 0.489, 0.434 | as fixed | |
| 4 | 0.412 | 0.415, 0.399 | 0.384 | 0.421, 0.351 |
| 5 | 0.363 | 0.354, 0.352 | 0.332 | 0.333, 0.318 |
| 6 | 0.357 | 0.335, 0.359 | 0.298 | 0.299, 0.295 |

- **Stable at every count** by the plan's line (the two halves within a quarter of their mean). The largest gaps are
  18% (rule, 4 pairs), 13% (1 pair) and 12% (3 pairs); elsewhere 7% or less.
- At 4 pairs the two sides differ by less than the rule's own two halves do, so they are not told apart there. At 5
  and 6 pairs every half of the rule lies below every half of the fixed ring.
- The fixed ring flattens: 0.36 at 5 and at 6 pairs. The rule goes on falling, to 0.30.
- From two pairs on at most 3 of 200 refits end above twice the 95% line (a refit has twice the noise), too few to
  move a 5%-to-95% band. With one pair 78 of 200 do; that count shows a fit that has not settled.

## Without noise (a finished check, fixed side only)

The user asked for it at 13:20 UTC and took it back at 13:30. Data: the clean table at the pairs. `ETA` is only the
weight, so M is in units of the noise a receiver would have. "Zero" is M of 0.01 or less (the coordinator's line).

| Pairs | Lowest M | Area error | Image error | Starts with M <= 0.01, of 308 | Spread of area error among those |
|---|---|---|---|---|---|
| 1 | 18.4 | 2.34 | 1.36 | 0 | none reach zero |
| 2 | 1e-12 | 3e-7 | 6e-4 | 116 | one answer |
| 3 | 9e-14 | 6e-8 | 2e-4 | 120 | one answer |
| 4 | 2e-13 | 5e-8 | 2e-4 | 122 | one answer |
| 5 | 9e-13 | 9e-8 | 3e-4 | 140 | one answer |
| 6 | 7e-15 | 7e-9 | 9e-5 | 138 | one answer |

- From two pairs on every start that reaches zero gives the same shape (image distance between them at most 6e-6).
- With one pair no circle start reaches zero: 152 ends stop at the fitter's step limit and 169 are not valid shapes.
  So this fitter does not show the many exact answers that one pair must have.
- The coordinator repeated this table. The rule's side and the video were not made without noise.

## Limits

- One scene, one noise draw of it. Differences of 0.003 to 0.010 in area error are small beside what another draw
  could change: at 3 pairs the refits leave 0.47 of the true area unsure.
- The fixed order is one even ring of 10-degree pairs; other even rings were not tried.
- The unsure area depends on how one end of a refit is kept and on its 32 circles; it is the same rule on both sides.
- Every true shape lies inside the family the fit can draw, as in activity 03.

## Slips and stopped work

- A check of the zero limit on development shapes was stopped when the coordinator set the limit; two shapes (seeds 0
  and 1) had been fitted and are kept (`fixed_0000.json`, `fixed_0001.json`, made with an older limit).
- In a message I gave 157 not-valid ends at one pair without noise; the file says 169.
- No frozen file of activity 03 was changed. Seeds from 1512 on were not opened.

## Evidence

- Code: `experiments/choose_next_pair/even_ring.py` (fits, picks, refits), `video_even_ring.py` (videos).
- Results: `results/active_sensing/2026-12-26_next_pair_on_a_circle/even_ring/`: `fixed_1282_with_noise.json` and
  `rule_1282_with_noise.json` (every end of every start), `*_refits.npz/json/log`, `fixed_1282.json` (no noise).
- Commands: in `plan.md`; the videos: `python -m experiments.choose_next_pair.video_even_ring fixed [rule] --work <folder>`.
- Frames looked at: stills at 1, 4.5, 13, 20, 31 s (fixed side) and 1, 22, 31 s (side by side), and one frame pulled
  from each finished file.
