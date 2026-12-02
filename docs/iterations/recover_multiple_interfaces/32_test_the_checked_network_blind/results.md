# The check cuts the network's scored false positives on zeros, and raises them on sixes and nines

Run on 1 December 2026 by `investigator-claude` (custodian: locks, cohorts, freezes, scores) and `opus-diagnostic` (blind runner: fits, network runs, endpoint freezes, checks). [Plan](plan.md), as revised after two reviews by `investigator-codex` and released by the coordinator. The two strata were run, frozen and scored apart and are never pooled. Revised on 2 December after the [final review](../30_summarise_innovation_and_advantages/codex_final_review.md): wording and numbers only; no score changed.

> **Note, 2 December 2026: this verdict is a diagnostic.** The user's objective is to judge recovery by image error or area error; hole counts and cavity calls are diagnostics only.
> The saved maps of this test were rescored on both errors in [activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md). Against the same interpolated-input map, the held-out check lowers both errors on every filled copy it changes, in both strata, and changes no ring map.
> Against the original network the full arm is mixed: copies gain a little on average; noisy rings are worse in image error by 0.011 on zeros and 0.016 on sixes and nines; and on sixes and nines only the area error clears zero in both conditions.
> The "failed transfer" below does not appear in the check-alone comparison: the added false positives are signed calls on maps the check left unchanged.

## What is counted

A **scored false positive** is a filled-copy row that counts against a method under the locked rule:

- for the network alone: its map shows a ring-sized hole at the truth's wall level;
- for the checked network: the check signs a cavity call on a hole of any size, **or** the selected map shows a ring-sized hole.

So the two arms are not charged alike. When the check says "cavity" it keeps the network's map pixel for pixel; the call itself is what is scored. The **visible ring-sized holes** in the checked network's selected maps are given beside the scored count wherever it matters.

## Answer

**On fresh zeros the verifier works.** On 38 zeros nobody had seen, the held-out check cut the learned model's scored false positives from 17 to 4 and lost two rings. The exact test is 0.017, and the ring limit holds. That is row 4 of the plan, the best one.

**On sixes and nines the checked arm scored worse and failed its reduction criterion.** On these 44 transfer scenes scored false positives rose from 21 to 34, while visible ring-sized holes in the selected maps fell from 21 to 11. That is row 1, no reduction. The evidence does not establish harm in a wider population.

| | **Zeros, the primary test** | **Transfer: sixes and nines** |
|---|---:|---:|
| Scenes | 38 | 44 |
| Scene scores: −2, −1, 0, +1, +2 | 1, 0, 26, 7, 4 | 6, 11, 19, 6, 2 |
| Sum of scores | **+13** | **−13** |
| Exact two-sided sign-flip test | **0.0166** | 0.0855 |
| Scored false positives removed, added | 15, 2 | 10, 23 |
| Scored false positives, network alone, clean and noisy | 8, 9 | 11, 10 |
| Scored false positives, checked network | 2, 2 | 17, 17 |
| Of those, cavity calls | 2, 1 | 17, 17 |
| Visible ring-sized holes in the checked network's selected maps | 1, 1 | 4, 7 |
| Rings found, network alone then checked, clean | 37, 37 | 44, 44 |
| Rings found, network alone then checked, noisy | 37, 35 | 43, 40 |
| Ring limit, and whether it holds | 4, yes | 4, yes |
| **Verdict, in the plan's words** | **the check reduces false holes without losing rings beyond the limit** | **no reduction of false holes** |

A scene's score is the number of its two filled-copy rows that are scored false positives for the network alone, minus the number for the checked network. Positive means the check removed some. The visible-hole counts are mine, from the frozen selected maps; the reviewer counted the same.

**So the check is not a general verifier.** It does what was hoped on the kind of object it was shaped on, centred zeros. On another kind its cavity calls cost more than the holes it removed. Neither result is a claim about a wider population.

![Every zero copy row where the network alone or the checked network has a scored false positive](figures/zeros_copy_holes.png)

*Zeros: each row shows the copy's truth with the ring's air region in dashes, the network's map with the holes the check tested, and the selected map, with the call, the gain and the margins. The words inside the images say "hole" where this report says "scored false positive"; the images are unchanged.*

**Recounts.** `opus-diagnostic` recounted both strata from the per-row tables with its own code and its own exact test: no difference from either score ([zeros](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/scores/recount.json), [transfer](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/recount.json)). The coordinator and the reviewer recounted as well.

## What ran, and in what order

| Step | Zeros | Transfer |
|---|---|---|
| Method lock, third version | `fb8e6ef29`, sha256 `1f29bd48…` | `fb8e6ef29`, sha256 `27523e91…` |
| Release; each manifest names its own final lock, checked before any run | `2392e49bf`, 152 files | `2392e49bf`, 176 files |
| Endpoint freeze, before any held-back comparison | `e756ae89e`, sha256 `4a7901f1…` | `721158b2b`, sha256 `0b8f001a…` |
| Checks and calls, after that freeze was on origin | `c8ce0b47b` | `72997907c` |
| Freeze of every output, no problem listed | `b0a88618e`, sha256 `390f8374…` | `8dd75d78f`, sha256 `063cbdf0…` |
| Score and unsealing | `d459a0887` | `c2892d2e0` |

The transfer stratum was scored before the zeros endpoint freeze. Its score was committed at 22:11:18 UTC, nine seconds after the last zeros fit ended. `opus-diagnostic` was told nothing of its outcome until both strata were done.

No run failed, no check failed and no output is missing in either stratum. The zeros used 304 fits for the two-fit reference, all usable; 29 stopped at the work cap on a last accepted scene. The transfer stratum used no fit. `opus-diagnostic` reports it opened no truth, archive or sealed file.

The zeros are archive indices 620 to 1197: every zero from 609 on that passes the ring rule, with 8 that do not. The transfer scenes are every six and nine that passes it: 10 of 105 sixes and 34 of 113 nines.

## Zeros in full

Readings at the truth's wall level. "Primary" counts only a ring-sized hole in a map; "strict" counts any enclosed hole. For the checked arms a cavity call counts under both.

| Method | Rings found, clean, noisy | Scored false positives, primary | The same, strict | Scenes succeeding of 38, primary |
|---|---:|---:|---:|---:|
| Network alone | 37, 37 | 8, 9 | 31, 32 | 29, 28 |
| Network on the interpolated inputs | 37, 37 | 8, 11 | 31, 33 | 29, 26 |
| **Checked network, held-out** | 37, 35 | **2, 2** | 9, 8 | **35, 33** |
| Checked network, replay | 37, 37 | 1, 2 | 8, 11 | 36, 35 |
| Free two-fit rule | 14, 15 | 0, 0 | 0, 0 | 14, 15 |

- **The two the check added** are both rows of scene 750. **The two rings it lost** are scenes 1001 and 1009 with noise.
- **Verifier-only**, the same interpolated-input maps before and after the check: sum +15, exact test 0.0043. The gain is the check's, not the changed input's.
- **Replay arm**, an ablation that is not held-out: sum +14, exact test 0.007.
- **Strict reading:** sum +46; 47 removed, 1 added.
- **The free two-fit rule** had no scored false positive in 76 copy observations and found 29 of 76 rings.

**Scenes succeeding, descriptive only, apart from the verdict.** A scene succeeds in a condition when its ring is found and its copy is not a scored false positive. Over the two conditions the held-out arm has 68 successful scene-condition pairs of 76 and the network alone 57. Paired against the network alone it gains 7 scenes and loses 1 on clean rows, exact test 0.0703; with noise it gains 8 and loses 3, test 0.2266. Against the free two-fit rule it gains 22 and loses 1 on clean rows, and gains 20 and loses 2 with noise.

## Transfer in full

| Method | Rings found, clean, noisy | Scored false positives, primary | The same, strict | Scenes succeeding of 44, primary |
|---|---:|---:|---:|---:|
| Network alone | 44, 43 | 11, 10 | 43, 44 | 33, 33 |
| Network on the interpolated inputs | 44, 40 | 11, 11 | 43, 43 | 33, 31 |
| **Checked network, held-out** | 44, 40 | **17, 17** | 27, 25 | **27, 24** |

- **The whole stratum, which carries the verdict:** sum −13, exact test 0.0855, row 1.
- **Verifier-only:** sum −12, exact test 0.12. The worse score comes with the check, not with the changed input.
- **By digit, a prespecified breakdown with no verdict of its own.** Nines, 34 scenes: sum −13, exact test 0.028; 5 removed, 18 added. Sixes, 10 scenes: sum 0; 5 removed, 5 added.
- **Rings lost with noise:** scenes 336, 439 and 992. All three were lost by the network itself when given the interpolated inputs, not by the check.
- **What the selected maps show.** Of the 34 scored false positives of the checked network, 11 are ring-sized holes visible in the selected map. The other 23 are cavity calls on smaller holes.
- **The reading matters here.** Under the strict reading the network alone has a hole of some size in 43 and 44 of the 44 copy maps, and the checked network is charged in 27 and 25: 35 removed, none added. The locked reading decides.
- **Scenes succeeding, descriptive:** against the network alone the held-out arm gains 7 and loses 13 on clean rows; with noise it gains 2 and loses 11, exact test 0.022.

## Why the checked arm scored worse on sixes and nines

**Post hoc, and not a claim.** Read from the frozen files after unsealing, by `opus-diagnostic`: [transfer_diagnosis.json](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/transfer_diagnosis.json), made by [diagnose.py](../../../../experiments/test_checked_network_blind/diagnose.py). Primary reading, held-out arm against the network alone. Corrected after the final review.

**Every added row is a cavity call.** On sixes and nines the checked arm added 23 scored false positives and removed 10.

- In all 23 added rows the check signed "cavity" where the network alone had no ring-sized hole. In 21 of them the interpolated-input map had no ring-sized hole either. In the other 2, nines 627 and 733 with noise, the network drew a ring-sized hole only when given the interpolated inputs.
- The largest proposed hole of each added row is 33 to 88 pixels, median 49. In 20 of the 23 added rows every proposed pixel lies inside the filled region; the lowest overlap is 95%. Over all 33 changed rows that holds for 26.
- They passed thinly. Gains 0.022 to 0.081, median 0.036. Absolute margins 0.0025 to 0.061; relative margins 0.0013 to 0.065, median 0.021.
- All 10 removed rows are ring-sized holes the check refused.
- On zeros the same causes ran the other way: 15 removed, 14 refused by the check and 1 by the changed input; 2 added, both on scene 750 and both a cavity call on a small hole.

**How the digits differ.** Medians per scene; the same rule made every copy.

| | Zeros | Sixes | Nines |
|---|---:|---:|---:|
| True air pixels | 320 | 83 | 82.5 |
| True hole at the wall level, pixels | 573 | 191 | 196 |
| Air centre from the object centre, in object radii | 0.08 | 0.38 | 0.35 |
| Fill value, as a share of the peak contrast | 0.83 | 0.80 | 0.82 |
| Copy rows with a cavity call | 3 of 76 | 6 of 20 | 28 of 68 |
| Of those, on a hole smaller than ring-sized | 2 | 5 | 18 |
| Median gain on a copy with a proposed hole | −0.001 | 0.011 | 0.014 |
| Median misfit of the filled map on such a copy | 0.262 | 0.175 | 0.167 |
| Median gain on a ring | 0.68 | 0.43 | 0.33 |

- **What is measured.** The true air regions of sixes and nines are about a quarter the size of the zeros'. That describes the truth, not the network's dips. On their copies the gain of keeping the network's hole is small but positive, where on zero copies it is near zero; and their filled maps fit better, which lowers the relative threshold.
- **Map level.** In the added rows the network map's own half-peak, where the proposal looks, lies above the truth's wall level by a median of 0.034. Four of the 23 added holes are ring-sized at the map's own level but not at the truth level.
- **Hypotheses, not tested.** That hole size or hole position is the cause. That filling a small loop at the surrounding wall value overshoots a copy whose true fill is about 0.8 of the peak contrast, so that a small air hole partly undoes the overshoot.

**In short:** the check has two answers, "air cavity" or "fill it". When it accepts a small dip in a filled copy, it retains the dip and signs a cavity call, and the call is scored. On zeros such dips were mostly refused. On sixes and nines they passed thinly. Activity 31 had seen this on open rows, and it was frozen in as it stood.

![All 44 scene scores of the transfer stratum, sixes and nines apart](figures/transfer_scene_scores.png)

![A sample of transfer copy rows: nine added on nines, two on sixes, three removed](figures/transfer_copy_holes.png)

*The words inside these images say "hole", "holes removed" and "holes added" where this report says "scored false positive". The subtitle of the second image says the proposed holes lie inside the filled region in every row; that holds for 20 of the 23 added rows. The images are unchanged.*

## Departures

- **Three locks.** The first two were replaced before any scene was drawn, after reviews; the plan lists the ten changes.
- **Rehearsals** on the open zeros 183 and 188, 32 fits, in separate folders. They tested the pipelines and both failure paths. Their numbers are not evidence.
- **The coordinator overrode my own gate** from activity 31 to run this test, and the plan records the reasons.
- **This report was reworded after the final review**, as its first lines say.

## Costs

Zeros: 304 fits in under 5 minutes elapsed, 304 network runs and 566 pixel forward solves; about 8 minutes on the blind side. Transfer: 352 network runs and 340 pixel solves; about 3 minutes. A row needs two solves only when its map has a proposed hole, so these are below the plan's maxima of 608 and 352. Fits in this loop and before it: 704.

## Limits

- Every remaining qualifying zero, and every qualifying six and nine, of one simulated release; one transmitter, one frequency; not random draws. No fresh zero is left in the archive.
- For zeros this was the fifth fresh look, and the idea was formed on rows opened by the earlier ones.
- The exact test assumes independent scenes and sign symmetry under no effect. The ring limit is a tolerance on what was observed.
- The two arms of the primary pair are charged differently, as "What is counted" says.
- The filled copies are made by us and lie outside the network's training data.
- The pair uses the released network; it is not training-free. Priority is not established.

## Evidence

- Code: [blind.py](../../../../experiments/test_checked_network_blind/blind.py), locked.
- Zeros: `results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/`, with [summary.json](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/scores/summary.json) and [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/scores/per_observation.csv).
- Transfer: `results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/`, with [summary.json](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/summary.json) and [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/per_observation.csv).
- Each folder holds its lock, manifest, `inputs.tar.gz`, the map archives, both freezes, the verifier calls and receipts, the signed margins of every check, and `cohort_source.json`.
