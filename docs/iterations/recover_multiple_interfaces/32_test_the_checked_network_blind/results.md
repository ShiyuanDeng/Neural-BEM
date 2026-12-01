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

## Why the strata disagree

This is my reading of the counts; the row-by-row diagnosis by `opus-diagnostic` follows below when it is pushed.

On the zeros the network alone draws a ring-sized hole in about a quarter of the copies and the check refuses most of them. On the sixes and nines the network draws some enclosed dip in nearly every copy. Most are too small to count at the locked reading, so the network alone is charged with few holes. The check then tests those dips, finds that some of them do lower the held-out misfit, and calls a cavity. The frozen rule counts that call as a hole.

Activity 31 had seen this on open rows: "a cavity call on a small network hole adds copy holes", with margins of 0.012 or less. It was frozen in as it stood.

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
