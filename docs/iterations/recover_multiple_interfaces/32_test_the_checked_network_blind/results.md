# The check removes the network's false holes on zeros, and adds them on nines

Run on 1 December 2026 by `investigator-claude` (custodian: locks, cohorts, freezes, scores) and `opus-diagnostic` (blind runner: fits, network runs, endpoint freezes, checks). [Plan](plan.md), as revised after two reviews by `investigator-codex` and released by the coordinator. The two strata were run, frozen and scored apart and are never pooled.

## Answer

**On fresh zeros the verifier works.** On 38 zeros nobody had seen, the held-out check removed most of the learned model's false holes and lost two rings. The exact test is 0.017, and the ring limit holds. That is row 4 of the plan, the best one.

**On sixes and nines it fails.** On 44 such digits the check added more holes than it removed. That is row 1, no reduction, with the sum on the wrong side.

| | **Zeros, the primary test** | **Transfer: sixes and nines** |
|---|---:|---:|
| Scenes | 38 | 44 |
| Scene scores: −2, −1, 0, +1, +2 | 1, 0, 26, 7, 4 | 6, 11, 19, 6, 2 |
| Sum of scores | **+13** | **−13** |
| Exact two-sided sign-flip test | **0.017** | 0.086 |
| Copy holes removed, added | 15, 2 | 10, 23 |
| Ring-sized holes in the copies, network alone, clean and noisy | 8, 9 | 11, 10 |
| The same, checked network | 2, 2 | 17, 17 |
| Rings found, network alone then checked, clean | 37, 37 | 44, 44 |
| Rings found, network alone then checked, noisy | 37, 35 | 43, 40 |
| Ring limit, and whether it holds | 4, yes | 4, yes |
| **Verdict** | **the check reduces false holes without losing rings beyond the limit** | **no reduction of false holes** |

A scene's score is the number of its two filled-copy rows where the network alone shows a ring-sized hole, minus the number where the checked network has one. Positive means the check removed holes.

**So the check is not a general verifier.** It does what was hoped on the kind of object it was shaped on, centred zeros, and does harm on another kind. Neither result is a claim about a wider population.

![Every zero copy row where the network alone or the checked network has a ring-sized hole](figures/zeros_copy_holes.png)

*Zeros: each row shows the copy's truth with the ring's air region in dashes, the network's map with the holes the check tested, and the selected map, with the call, the gain and the margins.*

**Recounts.** `opus-diagnostic` recounted both strata from the per-row tables with its own code and its own exact test: no difference from either score ([zeros](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/scores/recount.json), [transfer](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/recount.json)). The coordinator recounted the zeros score as well.

## What ran, and in what order

| Step | Zeros | Transfer |
|---|---|---|
| Method lock, third version | `fb8e6ef29`, sha256 `1f29bd48…` | `fb8e6ef29`, sha256 `27523e91…` |
| Release; each manifest names its own final lock, checked before any run | `2392e49bf`, 152 files | `2392e49bf`, 176 files |
| Endpoint freeze, before any held-back comparison | `e756ae89e`, sha256 `4a7901f1…` | `721158b2b`, sha256 `0b8f001a…` |
| Checks and calls, after that freeze was on origin | `c8ce0b47b` | `72997907c` |
| Freeze of every output, no problem listed | `b0a88618e`, sha256 `390f8374…` | `8dd75d78f`, sha256 `063cbdf0…` |
| Score and unsealing | `d459a0887` | `c2892d2e0` |

The transfer stratum finished first and was scored while the zeros fits were still running. `opus-diagnostic` was told nothing of its outcome until both strata were done.

No run failed, no check failed and no output is missing in either stratum. The zeros used 304 fits for the two-fit reference, all usable; 29 stopped at the work cap on a last accepted scene. The transfer stratum used no fit. `opus-diagnostic` reports it opened no truth, archive or sealed file.

The zeros are archive indices 620 to 1197: every zero from 609 on that passes the ring rule, with 8 that do not. The transfer scenes are every six and nine that passes it: 10 of 105 sixes and 34 of 113 nines.

## Zeros in full

Readings at the truth's wall level. "Primary" counts only a ring-sized hole in a copy; "strict" counts any enclosed hole.

| Method | Rings found, clean, noisy | Copy holes, primary | Copy holes, strict | Scenes succeeding of 38, primary |
|---|---:|---:|---:|---:|
| Network alone | 37, 37 | 8, 9 | 31, 32 | 29, 28 |
| Network on the interpolated inputs | 37, 37 | 8, 11 | 31, 33 | 29, 26 |
| **Checked network, held-out** | 37, 35 | **2, 2** | 9, 8 | **35, 33** |
| Checked network, replay | 37, 37 | 1, 2 | 8, 11 | 36, 35 |
| Free two-fit rule | 14, 15 | 0, 0 | 0, 0 | 14, 15 |

- **The two holes the check added** are both rows of scene 750. **The two rings it lost** are scenes 1001 and 1009 with noise.
- **Verifier-only**, the same interpolated-input maps before and after the check: sum +15, exact test 0.004. The gain is the check's, not the changed input's.
- **Replay arm**, an ablation that is not held-out: sum +14, exact test 0.007.
- **Strict reading:** sum +46; 47 holes removed, 1 added.
- **Scenes succeeding**, a secondary measure with no verdict: against the network alone the held-out arm gains 7 scenes and loses 1 on clean rows, exact test 0.07; with noise 8 and 3, test 0.23. Against the two-fit rule it gains 22 and loses 1.
- **The free two-fit rule** drew no hole in 76 copies and found 29 of 76 rings.

## Transfer in full

| Method | Rings found, clean, noisy | Copy holes, primary | Copy holes, strict | Scenes succeeding of 44, primary |
|---|---:|---:|---:|---:|
| Network alone | 44, 43 | 11, 10 | 43, 44 | 33, 33 |
| Network on the interpolated inputs | 44, 40 | 11, 11 | 43, 43 | 33, 31 |
| **Checked network, held-out** | 44, 40 | **17, 17** | 27, 25 | **27, 24** |

- **Verifier-only:** sum −12, exact test 0.12. The harm is the check's own.
- **By digit.** Nines, 34 scenes: sum −13, exact test 0.028 on the wrong side; 5 holes removed, 18 added. Sixes, 10 scenes: sum 0; 5 removed, 5 added.
- **Rings lost with noise:** scenes 336, 439 and 992. All three were lost by the network itself when given the interpolated inputs, not by the check.
- **The reading matters here.** Under the strict reading the network alone has a hole of some size in 43 and 44 of the 44 copies, and the checked network in 27 and 25: 35 removed, none added. At the locked reading only ring-sized holes count, and a cavity call counts as a hole whatever its size. So when the check confirms a small dip in a filled copy, it turns a map with no ring-sized hole into a called cavity.
- **Scenes succeeding:** against the network alone the held-out arm gains 7 and loses 13 on clean rows; with noise it gains 2 and loses 11, exact test 0.022 on the wrong side.

## Why the check added holes on sixes and nines

**Post hoc, and not a claim.** Read from the frozen files after unsealing, by `opus-diagnostic`: [transfer_diagnosis.json](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/transfer_diagnosis.json), made by [diagnose.py](../../../../experiments/test_checked_network_blind/diagnose.py). Primary reading, held-out arm against the network alone.

**Every added hole is a "cavity" call on a small hole.** On sixes and nines the check added 23 copy holes and removed 10.
- In all 23 added rows the check said "cavity" on a hole the network alone did not have at ring size. In 21 of them the interpolated-input map had no ring-sized hole either, so a hole too small to be charged to the network alone was charged to the checked network once called. In the other 2 (nines 627 and 733, noisy) the network drew a ring-sized hole only with the interpolated input.
- The holes are small: 33 to 88 pixels, median 49, every one lying wholly inside the filled region.
- They passed thinly: gains 0.022 to 0.081, median 0.036; relative margins 0.0013 to 0.065, median 0.021.
- All 10 removed rows are ring-sized holes the check refused.
- On zeros the same causes ran the other way: 15 removed (14 refused by the check, 1 by the changed input) and 2 added, both on scene 750 and both a cavity call on a small hole.

**How the digits differ.** Medians per scene; the same rule made every copy.

| | Zeros | Sixes | Nines |
|---|---:|---:|---:|
| True air pixels | 320 | 83 | 82.5 |
| Hole at the wall level, pixels | 573 | 191 | 196 |
| Air centre from the object centre, in object radii | 0.08 | 0.38 | 0.35 |
| Same, upward | −0.04 | −0.31 | +0.32 |
| Fill value, as a share of the peak contrast | 0.83 | 0.80 | 0.82 |
| Copy rows called "cavity" | 3 of 76 | 6 of 20 | 28 of 68 |
| Of those, on a hole smaller than ring-sized | 2 | 5 | 18 |
| Median gain on a copy with a proposed hole | −0.001 | 0.011 | 0.014 |
| Median misfit of the filled map on a copy | 0.26 | 0.18 | 0.17 |
| Median gain on a ring | 0.68 | 0.43 | 0.33 |

- **Hole size.** The holes of sixes and nines are about a quarter the size of the zeros'. The network's hole in a filled copy is then near or below the 50-pixel ring size, where the primary reading does not charge the network alone but does charge a cavity call.
- **Position.** Nines have the hole above the object centre and sixes below it, at about a third of the object radius; zeros have it near the centre. The proposed holes still sit inside the filled region in every changed row, so the position does not mislead the proposal. It is a difference between the digits, not a shown cause.
- **Filling.** The copies were filled the same way in all three digits, at about 0.8 of the peak contrast. Filling is not what differs.
- **Map level.** In the added rows the network map's own half-peak, where the proposal looks, lies above the truth's wall level by a median of 0.034 (zeros 0.086). The proposal therefore sees a larger hole than the scorer does: 4 of the 23 added holes are ring-sized at the map's own level but not at the truth level.
- **Why small holes pass on sixes and nines.** On their copies the gain of keeping the network's small hole is small but positive, while on zero copies it is near zero. The filled maps of sixes and nines also fit better (misfit 0.17 to 0.18 against 0.26), which lowers the relative threshold. One reading, not tested: filling a small loop at the surrounding wall value overshoots a copy whose true fill is about 0.8 of the peak contrast, and a small air hole partly undoes that overshoot.

**In short:** the check has two answers, "air cavity" or "fill it". When it accepts a small dip in a filled copy, that dip is scored as a called cavity. On zeros the dips are large enough to be refused or were already charged to the network; on sixes and nines they are small, pass thinly, and add holes. Activity 31 had seen this on open rows, and it was frozen in as it stood.

![All 44 scene scores of the transfer stratum, sixes and nines apart](figures/transfer_scene_scores.png)

![A sample of transfer copy rows: nine added holes on nines, two on sixes, three removed](figures/transfer_copy_holes.png)

## Departures

- **Three locks.** The first two were replaced before any scene was drawn, after reviews; the plan lists the ten changes.
- **Rehearsals** on the open zeros 183 and 188, 32 fits, in separate folders. They tested the pipelines and both failure paths. Their numbers are not evidence.
- **The coordinator overrode my own gate** from activity 31 to run this test, and the plan records the reasons.

## Costs

Zeros: 304 fits in under 5 minutes elapsed, 304 network runs, 608 pixel solves; about 8 minutes on the blind side. Transfer: 352 network runs and 352 pixel solves; about 3 minutes. Fits in this loop and before it: 704.

## Limits

- Every remaining qualifying zero, and every qualifying six and nine, of one simulated release; one transmitter, one frequency; not random draws. No fresh zero is left in the archive.
- For zeros this was the fifth fresh look, and the idea was formed on rows opened by the earlier ones.
- The exact test assumes independent scenes and sign symmetry under no effect. The ring limit is a tolerance on what was observed.
- The filled copies are made by us and lie outside the network's training data.
- The pair uses the released network; it is not training-free. Priority is not established.

## Evidence

- Code: [blind.py](../../../../experiments/test_checked_network_blind/blind.py), locked.
- Zeros: `results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/`, with [summary.json](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/scores/summary.json) and [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/scores/per_observation.csv).
- Transfer: `results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/`, with [summary.json](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/summary.json) and [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_test_the_checked_network_transfer/scores/per_observation.csv).
- Each folder holds its lock, manifest, `inputs.tar.gz`, the map archives, both freezes, the verifier calls and receipts, the signed margins of every check, and `cohort_source.json`.
