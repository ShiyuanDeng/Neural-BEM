# Results: the blind tests rescored by image and area error

Run on 2 December 2026, 05:29 to 05:31 UTC, by `investigator-claude`, under the [plan](plan.md) pushed at `b4f1f7716` before any score.
**Scoring only: no fit, no network run, no forward solve.** One planned run, at `46b42dc4b`. Revised the same day after the [review by `investigator-codex`](codex_review.md): wording and three number labels. The scoring code's failure handling was fixed and the run repeated; `per_row.csv` is byte-identical.

## Answer

**On image error and area error, the saved blind evidence supports one advantage, one small gain, and one clear deficit.**

1. **The advantage: the selector on cylinders (activity 12).** Its image error was the locked endpoint and stands. Its area error is also lower than both networks, BIM and both pools, under all three readings.
2. **The small gain: the physics check on filled copies (activity 32).** Against the same interpolated-input map, the image error fell wherever the held-out check filled a hole, and no ring map changed. Against the original network, the copies gain about 0.01 to 0.02 in image error and 0.02 to 0.03 in area error, and noisy rings are worse by 0.011 and 0.016.
3. **The deficit: our fits on MNIST digits.** The learned network's image error is about a third of ours on rings, and its area error about a quarter.

**The hole verdicts and the errors disagree in one place.** On sixes and nines, activity 32 counted more false holes with the check. On image and area error, against the same interpolated-input map, no copy got worse and 52 of 88 got better. Against the original network, 30 of those 88 copies have a higher image error, because of the interpolated input.

**Every recovery reading below is post hoc, with one exception:** the selector of activity 12 against each control on image error, clean and noisy apart, was the locked primary comparison. Contrast error was already a secondary number in the plans of activities 16, 18, 19 and 29, but no verdict rested on it. The all-rows lines and the boundary-fit comparison of activity 12 are exploratory, on image error too. No correction is made for the number of pairs.

![Mean image and area error of each arm in the four larger cohorts](figures/errors_by_arm.png)

## Checks

All five passed before any table was read.

| Check | Result |
|---|---|
| Saved contrast errors reproduced | 1,232 values in activities 12, 16, 18, 19 and 29; largest difference 0 |
| Saved intervals of activity 12 reproduced | 16 intervals; largest difference 0 |
| Hashes | 3,064 scored rows of arm and observation, on 2,592 distinct map files, each matched to its freeze record; each cohort file, calls file and signed selection matched |
| Truth scores 0, background scores 1 | 268 truths and copies |
| A filled copy has no hole at the truth level | 122 scenes |
| Failed or missing maps | None. The background-map rule was never used |
| CYLINDER reserve | Not read |

## Activity 12, CYLINDER: the advantage holds on area error

24 scenes. Each cell is **image error / area error at the truth level**, mean over scenes.

| Arm | Clean | 5% noise |
|---|---|---|
| **Selector** (boundary fit or network, chosen by replay) | **0.243 / 0.111** | **0.258 / 0.122** |
| Boundary fit alone | 0.321 / 0.195 | 0.325 / 0.202 |
| April network | 0.333 / 0.181 | 0.340 / 0.186 |
| October network | 0.436 / 0.306 | 0.443 / 0.305 |
| Same rule, no boundary fit | 0.424 / 0.336 | 0.431 / 0.345 |
| BIM | 0.739 / 0.855 | 0.745 / 0.852 |

- **Image error (locked):** the selector is ahead of all eight other arms in both conditions, as reported before.
- **Area error (post hoc):** the selector is ahead of seven of the eight. Against the April network the gain is +0.070 [+0.019, +0.129] clean and +0.064 [+0.016, +0.118] noisy.
- **Against its own boundary fit, area error is not shown:** +0.084 [−0.007, +0.194] clean and +0.080 [−0.005, +0.188] noisy. The two maps are the same in 18 of 24 scenes.
- **The two sensitivity readings agree** with the primary one for every pair ([tables](tables.md)).

**Added after the first look, outside the plan: the boundary fit alone.** Numbers only.

- **Its observed mean is close to the April network's, and the difference is unresolved**: image error 0.321 against 0.333 clean, +0.013 [−0.105, +0.120] in its favour; area error −0.014 [−0.144, +0.099]. No equivalence margin was set, so this does not show that the two match.
- **Its sample median is lower**: image error 0.154 against 0.351 clean; area error 0.025 against 0.157. It is the better map in 15 of 24 clean scenes and 16 of 24 noisy ones.
- A few large misses set its mean. **The selector reduced some of them**: it improved on the boundary fit in 5 clean cases, worsened 1 and tied 18; with noise 4, 2 and 18.

## MNIST digits: our fits are far behind the network

Each cell is **image error / area error at the truth level**.

**Activity 29, 20 zeros.**

| Arm | Rings, clean | Rings, noisy | Copies, clean | Copies, noisy |
|---|---|---|---|---|
| Two-fit rule | 0.770 / 0.856 | 0.772 / 0.844 | 0.424 / 0.265 | 0.427 / 0.268 |
| Air-core fit | 0.743 / 0.829 | 0.771 / 0.840 | 0.425 / 0.262 | 0.426 / 0.261 |
| **Learned network** | **0.267 / 0.239** | **0.276 / 0.244** | **0.321 / 0.154** | **0.329 / 0.154** |
| BIM | 0.922 / 1.174 | 0.933 / 1.186 | 0.923 / 1.039 | 0.915 / 1.038 |

**Activity 32, 38 zeros.**

| Arm | Rings, clean | Rings, noisy | Copies, clean | Copies, noisy |
|---|---|---|---|---|
| Two-fit rule | 0.808 / 0.964 | 0.832 / 1.001 | 0.463 / 0.281 | 0.457 / 0.273 |
| **Network alone** | **0.250 / 0.217** | **0.258 / 0.223** | 0.341 / 0.181 | 0.353 / 0.191 |
| Network, interpolated input | 0.250 / 0.217 | 0.268 / 0.232 | 0.341 / 0.181 | 0.361 / 0.200 |
| Checked network, held-out | 0.250 / 0.217 | 0.268 / 0.232 | 0.322 / 0.149 | 0.342 / 0.167 |
| Checked network, replay | 0.250 / 0.217 | 0.258 / 0.223 | **0.322 / 0.148** | **0.336 / 0.160** |

- **The network is ahead of both our fits**, on both metrics, on rings and on copies, in both cohorts. On rings our fit is the better map in 0 of 20 zeros in activity 29 and 0 of 38 zeros in activity 32.
- **A found ring is still a poor image.** This subgroup is descriptive and outside the planned pairs. Where the two-fit rule found the ring, its image error is 0.69 (activity 29) and 0.78 (activity 32). The network's on the same rows is 0.23 and 0.25.
- **On copies the gap is smaller.** Our fit has the lower image error in 10 of 40 copy rows in activity 29 and 10 of 76 in activity 32.
- **Our fits are ahead of BIM** on image error and on the primary area error, for rings and copies. At each map's own half peak, the ring result against BIM is not shown.
- **The air-core fit is not ahead of the two-fit rule**: +0.007 [−0.034, +0.044] over all rows.

## The check of activity 32, on image and area error

![What the check changes in each cell](figures/check_effect.png)

**What the check did, row by row, against the map it was given.** The held-out check is given the interpolated-input map; the replay check, the original one. A kept hole leaves that map unchanged. Only a filled hole changes it.

| Stratum, arm | Copy rows changed | Image error on them | Area error on them | Ring rows changed |
|---|---|---|---|---|
| Zeros, held-out | 63 of 76 | lower in all 63; mean drop 0.022 | lower in 60, equal in 3; mean drop 0.039 | 0 of 76 |
| Zeros, replay | 65 of 76 | lower in all 65; mean drop 0.021 | lower in 61, equal in 4; mean drop 0.037 | 1 of 76, image error lower |
| Sixes and nines, held-out | 52 of 88 | lower in all 52; mean drop 0.034 | lower in all 52; mean drop 0.053 | 0 of 88 |

**Against the original network**, given all 32 measured receivers: mean drop with its interval. Positive favours the checked arm.

| Stratum, arm | Metric | Rings, clean | Rings, noisy | Copies, clean | Copies, noisy |
|---|---|---|---|---|---|
| Zeros, held-out | image | 0.000 | **−0.011 [−0.020, −0.002]** | +0.018 [+0.013, +0.025] | +0.011 [+0.002, +0.021] |
| | area | 0.000 | −0.010 [−0.020, −0.000] | +0.032 [+0.023, +0.041] | +0.025 [+0.013, +0.037] |
| Zeros, replay | image | 0.000 | 0.000 | +0.019 [+0.013, +0.025] | +0.017 [+0.013, +0.023] |
| | area | 0.000 | 0.000 | +0.032 [+0.024, +0.042] | +0.031 [+0.023, +0.040] |
| Sixes and nines, held-out | image | 0.000 | **−0.016 [−0.024, −0.008]** | +0.020 [+0.012, +0.029] | +0.007 [−0.004, +0.018] |
| | area | 0.000 | −0.013 [−0.022, −0.004] | +0.030 [+0.019, +0.041] | +0.016 [+0.002, +0.031] |

Read by the plan's rule:

- **Copies, zeros:** the checked network is ahead of the original network on both metrics, for both arms.
- **Copies, sixes and nines:** ahead of the original network on area error only. On image error it is not shown: the noisy gain is +0.007 [−0.004, +0.018].
- **Rings:** not shown anywhere. Against the same interpolated-input map, the held-out check changed no ring map in either stratum. The replay check changed one zero ring, lowering its image error by 0.0006.
- **Against the original network, the held-out arm is worse on noisy rings**: by 0.011 on zeros and 0.016 on sixes and nines in mean image error. The cause is its input, not the check: the network is given 8 interpolated receivers. For the same reason 16 of 76 zero copies and 30 of 88 copies of sixes and nines have a higher image error than under the original network.
- **With the check alone, on the same interpolated-input maps,** rings are unchanged, copies gain 0.018 to 0.020, and no copy is worse.
- **The replay arm has no input cost.** In 38 zeros it is better than the original network in 35 scenes, equal in 3 and worse in none, on image error. It was run on zeros only, as an ablation.

**Size.** Over all rows of the zeros, the image error goes from 0.300 to 0.296 (held-out) or 0.291 (replay). The area error goes from 0.203 to 0.191 or 0.187.

### Where the hole verdict and the errors disagree

On sixes and nines, activity 32 counted **more** scored false positives with the check, 34 against 21, and called it a failed transfer.

- Of those 34, all are copy rows where the check **retained the proposed dip and signed a cavity call**. A retained dip leaves the interpolated-input map as the network drew it. Its error is unchanged.
- In the other 52 copy rows that had a proposed hole, the check filled it, and both errors fell.
- So on image and area error **no copy row is worse than the same interpolated-input map without the check, and 52 of 88 are better**.
- **Against the original network the full arm is mixed there:** 58 copies have a lower image error and 30 a higher one, and only the area error clears zero in both conditions.

The count charged a signed call. The errors charge only the map. **Under this objective the check alone did not fail on sixes and nines.** Its gain there is the same as on zeros; the interpolated input takes part of it back.

## Activities 16, 18 and 19: the selection against the solid fit

- **Activities 16 and 18: numbers only.** Five scenes each ([tables](tables.md)).
- **Activity 19, 10 zeros, the `original` schedule.** On rings, the rule's selection has a lower image error than its own solid fit in both conditions: +0.064 [+0.011, +0.128] clean and +0.026 [+0.002, +0.056] noisy. This is a post hoc gain against a component of the same method, not against another method.
- **Area error there depends on the reading.** At the truth level it is not shown. At each map's own half peak the selection is ahead: +0.548 [+0.262, +0.848] clean and +0.449 [+0.167, +0.757] noisy. The 128-node selection is ahead of its own solid fit on that reading too: +0.691 [+0.358, +1.024] and +0.512 [+0.185, +0.860].
- **Between the two schedules nothing is shown**, on either metric or reading.
- In all three cohorts the copies are unchanged by the rule: it never selected the nested map on a copy.

## What changes in the earlier claims

| Earlier claim | On image or area error |
|---|---|
| The selector has the lowest image error on cylinders (activity 12) | **Stands.** Also lower area error than every arm but its own boundary fit |
| The check reduces the network's false holes on zeros (activity 32) | A diagnostic. On the errors: a small gain on filled copies, none on rings |
| The check does not transfer to sixes and nines (activity 32) | **Not supported on the errors.** The check alone lowers both errors on their copies too |
| The two-fit rule drew no false hole in 156 copy rows | A diagnostic. Its copy maps still have a higher image error than the network's: 0.42 to 0.46 against 0.32 to 0.35 |
| Our fits decide better than BIM (activity 29) | Supported on the errors too: ahead on image error and primary area error |
| Our images of these objects are not better than the network's | **Confirmed, and by a wide margin**, on both metrics, rings and copies |

## Limits

- **Post hoc.** The recovery readings were set after unsealing, except the locked selector comparisons of activity 12. An "ahead" here describes saved evidence. A claim needs a fresh blind test.
- **Many pairs, no correction.**
- **The primary area error mixes shape and value.** It charges a right shape with a low material value as missing area. The own-half-peak reading is beside it in the [tables](tables.md). On rings that reading is worse for our fits, not better.
- **The filled copies are made by us** and lie outside the network's training data. The check's gain exists only on them. On released scenes the held-out check changed nothing against the same interpolated-input map; against the original network its noisy rings are worse.
- **The replay arm is not a held-out check.** It tests a hole on receivers the network saw.
- Simulated data, one release, one transmitter, one frequency. Clean and noisy rows of one scene are not independent.
- The boundary-fit comparison on cylinders was added after the first look. It carries no reading.

## What this points to next

**Cylinders are the place to look.** There the observed mean of our boundary fit alone is close to the best network's, its sample median is lower, and a few large misses set its mean.

Activity 34 will ask why those few cylinder fits miss, on scenes that are already open, before any sealed scene is touched.

## Evidence

| What | Where |
|---|---|
| Per-row scores, every arm | [`per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_rescore_the_blind_tests/per_row.csv) |
| Every arm mean, pair, interval and reading | [`summary.json`](../../../../results/multiple_interfaces/2026-12-02_rescore_the_blind_tests/summary.json) |
| Check record | [`checks.json`](../../../../results/multiple_interfaces/2026-12-02_rescore_the_blind_tests/checks.json) |
| The out-of-plan pairs | [`added_after_first_look.json`](../../../../results/multiple_interfaces/2026-12-02_rescore_the_blind_tests/added_after_first_look.json) |
| Full tables | [tables.md](tables.md) |
| Code | [`rescore.py`](../../../../experiments/rescore_blind_tests/rescore.py), [`plot.py`](../../../../experiments/rescore_blind_tests/plot.py) |
