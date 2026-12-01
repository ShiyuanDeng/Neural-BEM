# Blind replication of the ring recovery

Run on 1 December 2026 by `investigator-claude` (cohort, release, noise, freeze, scoring, report) and W7 (40 fits and the frozen cavity calls). [Plan](plan.md), pushed at `ef06463ba` before the cohort was drawn. W7's side: [method plan](plan_method.md) and [method report](results_method.md).

## Answer

The result of the open scene did not carry over in full.

- **Rings found: 2 of 5**, clean and at 5% noise alike. Three rings were missed. None was misplaced.
- **Filled copies kept solid: 5 of 5**, clean and noisy. No false hole in any of the ten copy observations.
- **Scenes succeeding** (ring found and copy kept solid): **2 of 5 clean, 2 of 5 at 5% noise.**
- Noise changed no outcome.

By the bar fixed in the plan, at least four of five scenes clean and no false hole, the inner-region step is **not yet supported for building**. The rule is safe on these copies and finds too few rings.

These are five source scenes, each seen four ways. They are not twenty independent specimens.

![Five scenes: each ring and its filled copy with the maps selected by the frozen calls](figures/ring_replication.png)

*Maps selected by the frozen cavity calls. Dashes mark the ring's air region. One colour scale.*

## The cohort

Drawn by the plan's rule from index 4 of the MNIST test archive: scenes **10, 13, 28, 55 and 69**. One zero, scene 25, failed the ring tests and was passed over.

| Scene | Air pixels | Hole at the wall level, pixels | Its equal-area radius | Wall pixels | Peak | Fill value | Row change when filled |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10 | 523 | 734 | 0.49 m | 628 | 2.01 | 1.81 | 0.93 |
| 13 | 365 | 583 | 0.43 m | 609 | 2.11 | 1.91 | 0.90 |
| 28 | 231 | 409 | 0.36 m | 709 | 2.29 | 2.11 | 0.63 |
| 55 | 210 | 411 | 0.36 m | 565 | 2.46 | 2.22 | 0.74 |
| 69 | 455 | 708 | 0.48 m | 603 | 2.49 | 2.21 | 0.72 |

For comparison, open scene 3 of activity 15 had a hole of 315 pixels, radius 0.32 m. Every true scene replays its released fields to 2.0e-6 or better, and every copy agrees with a dense solve to 9.3e-7 or better.

## What was run

| Step | Record |
|---|---|
| Plan, cavity rule and success rule fixed | `ef06463ba`; W7's pin of its code and rule, `8f193dbfb` |
| Twenty anonymous shuffled inputs released | `bf23e1547`, [manifest](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/release_manifest.json), SHA-256 `76a8956a…8c1af1` |
| W7 ran 40 fits, one each, and froze the maps before the held-back replays | `222d45212` |
| W7 froze 20 signed cavity calls with every margin | `d4c59785d`, [calls](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/cavity_calls.json), SHA-256 `c389912c…52fb272`; [receipts](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/method_receipts.json), SHA-256 `124e04e5…1d6f019` |
| I checked all 40 maps and the calls file against the receipts and froze them | `9a3316a64`, [freeze](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/freeze.json), SHA-256 `d9005e4e…2b86a` |
| The sealed cohort file was copied in and the truth read | [Cohort](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/cohort_source.json) · [Per observation](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/scores/per_observation.csv) · [Summary](../../../../results/multiple_interfaces/2026-12-01_replicate_ring_recovery/scores/summary.json) |

All 40 fits returned a usable scene: 38 completed and 2 ended on a valid last accepted scene at the work cap. No fit failed and none was rerun. W7 states it never opened labels or sealed files and matched no rows.

**The frozen rule.** YES only if the fitted core is at most 1.15 and its contrast is below half the host's; the inner curve is validly enclosed with positive clearance and an equal-area radius of at least 0.10 m; and the nested fit lowers the held-back misfit by more than 0.02 and by more than a tenth. Selected map: nested on YES, outer-only on NO.

## The rings

Each cell gives clean, then 5% noise. Held-back misfits are W7's, from its boundary solver. My pixel replay of the same maps agrees within 0.013.

| Scene | Call | Outcome | Fitted core | Fitted host | Inner radius | Held back: outer → nested | Gain | Hole overlap of the nested map |
|---|---|---|---|---|---|---|---|---|
| 10 | NO, NO | Missed | 1.00, 1.02 | 1.45, 1.46 | 0.31, 0.32 m | 0.81 → 0.80; 0.79 → 0.77 | +0.005, +0.017 | None |
| 13 | NO, NO | Missed | 1.36, 1.31 | 1.46, 1.56 | 0.29, 0.31 m | 0.67 → 0.72; 0.64 → 0.67 | −0.049, −0.027 | None; 0.50 |
| 28 | YES, YES | Found | 1.00, 1.00 | 2.03, 2.07 | 0.35, 0.36 m | 0.84 → 0.30; 0.82 → 0.33 | +0.537, +0.489 | 0.80, 0.84 |
| 55 | YES, YES | Found | 1.00, 1.00 | 1.89, 1.97 | 0.35, 0.35 m | 0.65 → 0.55; 0.68 → 0.57 | +0.109, +0.109 | 0.58, 0.58 |
| 69 | NO, NO | Missed | 1.25, 1.16 | 2.50, 2.50 | 0.36, 0.34 m | 0.95 → 0.58; 0.92 → 0.53 | +0.364, +0.387 | 0.55, 0.50 |

Hole overlap is intersection over union with the true hole at the wall level, for a map hole that passes the activity 14 rule.

**Why each ring was missed.**

- **Scene 10.** The core came out at air, but the nested fit explained the held-back receivers no better than the outer one. Both fits are poor: the misfit stays near 0.8 and the host at 1.45 against a true wall of 1.81. The nested map has no hole at the right place.
- **Scene 13.** The core stayed at 1.3 to 1.4 and the held-back misfit got worse. Air and gain both failed.
- **Scene 69.** A near miss on one test. The nested fit cut the held-back misfit from 0.95 to 0.58 and put a low region over the hole, overlap 0.5. Its core, 1.25 clean and 1.16 noisy, is above the 1.15 ceiling. The host sits at the upper bound, 2.50.

**The found rings differ in quality.** Scene 28 is clean: overlap 0.8, air 1.00, and the contrast error falls from 0.86 to 0.56. Scene 55 has the hole in place, overlap 0.58, but a weak wall, 1.53 against 2.22. Its contrast error is no better than the outer-only map's, 0.87 against 0.85.

**A pattern, not a finding.** The three missed rings have the three largest holes, 0.43 to 0.49 m in radius. No fitted inner curve grew past 0.36 m from its 0.25 m start. In scenes 10 and 13 the two fitted curves ended at the solver's minimum separation; so did scene 55's, which was found. Six scenes cannot show that hole size is the cause.

## The filled copies

All ten calls are NO, and every selected map is the outer-only one with no hole.

| Scene | Fitted core | Fitted host | Held-back gain | Gain test alone | Hole in the nested map, not selected |
|---|---|---|---|---|---|
| 10 | 1.47, 1.89 | 1.81, 1.78 | +0.042, −0.009 | Passes, fails | Yes, no |
| 13 | 1.81, 1.73 | 1.95, 1.93 | +0.003, −0.054 | Fails, fails | No, no |
| 28 | 1.58, 1.75 | 2.10, 2.15 | +0.025, +0.067 | Fails, passes | Yes, no |
| 55 | 1.83, 1.82 | 2.05, 2.05 | +0.098, +0.084 | Passes, passes | No, no |
| 69 | 1.00, 1.00 | 2.50, 2.50 | −0.906, −0.914 | Fails, fails | Yes, yes |

- **Both tests were needed.** Four copy observations pass the held-back gain test alone; the air test stopped them. On scene 69's copy the nested fit put an air core inside a host at the upper bound; the held-back misfit more than doubled and the gain test stopped it.
- So the result of activity 15 holds here: a held-back gain alone does not show a hole.

## Against the always-outer baseline

Mean contrast error over the ten observations of a noise level.

| | Clean | 5% noise |
|---|---:|---:|
| Selected by the calls | 0.624 | 0.637 |
| Always the outer-only map | 0.652 | 0.662 |

The whole difference comes from scene 28's ring. Scene 55's ring is slightly worse when selected. The other sixteen selected maps are the outer-only maps.

The outer-only fits of the rings are poor in every scene, with contrast errors of 0.85 to 0.97.

## Reading it

- **Safe, not sensitive.** On this cohort the rule never called a cavity that was not there, and it found two of five that were.
- **Scene 3 was a friendly case.** Its hole was the smallest of the six, and its fit was the best.
- **Noise at 5% is not what limits this.** Every call and every outcome is the same clean and noisy.
- **The misses are fit failures before they are rule failures** in scenes 10 and 13: the nested fit itself did not reach the ring. Scene 69 is the one case where the fit moved toward the ring and the rule said no.

## Next decision

**Recommended: do not build the inner-region step yet. Run one development round on the six open scenes, then a fresh blind cohort.**

1. Development, fits only, on scenes 3, 10, 13, 28, 55 and 69, which are all open now. Test what the three misses share: the inner start of 0.25 m against holes of 0.43 to 0.49 m, the move limit of 11 per stage, and the minimum separation of the two curves on thin walls.
2. Fix one revised schedule and one rule from that. Do not move the 1.15 ceiling for scene 69 alone.
3. Test it blind on the next five qualifying zeros after scene 69, with filled copies and noise, under the same bar.

The alternative is to stop here with the scoped statement above.

## Failures and departures

- No fit failed. Two fits ended at the work cap on a valid scene, as the rule allows.
- No departure from the plan. The fitted core values at 1.00 are at the lower bound; the hosts at 2.50 are at the upper bound.

## Limits

- Five source scenes from one release, all centred digits, one supplied topology, one start, one noise draw per observation.
- The four observations of a scene share its outer digit. Counts over scenes are the honest unit.
- The rule's thresholds came from one open scene. This cohort tested them and is now open; it must not be reused as a blind test.
- A clean ring row is the released row. Blindness of the scene identity rests on W7 not matching rows, which it states.
- Nothing here changes activities 12, 14 or 15. No CYLINDER reserve case was touched.

## Evidence

- Code: [cohort, freeze and scoring](../../../../experiments/replicate_ring_recovery/replication.py) with [two tests](../../../../experiments/replicate_ring_recovery/test_replication.py), [figure](../../../../experiments/replicate_ring_recovery/plot_replication.py).
- Fitted scenes, held-back replays and endpoint checks: `results/multiple_interfaces/2026-12-01_replicate_ring_recovery/cases/`.
