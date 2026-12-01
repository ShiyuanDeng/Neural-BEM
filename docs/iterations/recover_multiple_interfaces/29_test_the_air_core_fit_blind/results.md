# The air-core fit shows no advantage on fresh scenes

Run on 1 December 2026 by `investigator-claude` (custodian: lock, cohort, freeze, score) and `opus-diagnostic` (blind runner: fits, comparator maps, endpoint freeze, calls). [Plan](plan.md), as revised after the review by `investigator-codex` and released by the coordinator.

## Answer

**No advantage.** On 20 fresh zeros the air-core fit did not decide "cavity or solid" better than the learned model, nor better than our own free two-fit rule. The gain seen on the open rows of [activity 27](../27_test_the_air_core_fit/results.md) did not hold.

A scene succeeds when its ring is found and its filled copy has no hole. There are 20 clean and 20 noisy scenes.

| Method, at its locked reading | Scenes succeeding of 40 | Rings found, clean and noisy of 20 | Holes drawn in 40 copies |
|---|---:|---:|---:|
| **Air-core fit** | **21** | 12, 11 | **3** |
| Free two-fit rule | 24 | 13, 11 | 0 |
| Learned model, ring-sized copy holes | 30 | 20, 19 | 9 |
| Born iterative method | 0 | 0, 0 | 1 |

| Verdict | Against | Clean gains, losses | Exact test | Result |
|---|---|---:|---:|---|
| **External** | learned model | 2, 6 | 0.29 | **no advantage** |
| | BIM, weak evidence | 11, 0 | 0.001 | advantage with exact evidence, over a method that found no ring |
| **Internal** | free two-fit rule | 2, 4 | 0.69 | **no advantage** |
| All three | | | | no advantage |

- **"No false hole" is not claimed for the air-core fit.** It drew a hole in 3 of 40 filled copies: scene 346 clean, and scenes 498 and 608 with noise.
- **The free two-fit rule drew none**, in all 40 copies, as in every earlier blind cohort: 80 of 80 filled copies kept solid over activities 16, 18, 19 and this one. It found 25 of 40 clean rings and 22 of 40 noisy ones over the same four.
- **The learned model found 39 of 40 rings** and its image is much closer to the truth. It drew a ring-sized hole in 9 of 40 copies.

![Scenes 1 to 10, clean rows: truth, the air-core selection, the two-fit selection and the learned map](figures/blind_test_1.png)

![Scenes 11 to 20, and the two noisy copies where the air-core fit drew a hole](figures/blind_test_2.png)

*Each panel is marked at its method's locked reading. Dashes mark the ring's air region, which is filled in the copy. The three false holes of the air-core fit are framed in orange. Figures and an independent recount by `opus-diagnostic`: [recount.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/recount.json) agrees with the score on every number. The coordinator recounted the scenes and sign tests as well.*

## What ran, and in what order

| Step | Commit | Record |
|---|---|---|
| Method lock, second version after the review | `d5ef0639b` | `method_lock.json`, sha256 `c7f3396f…` |
| Release of 80 anonymous inputs; cohort sealed outside the checkout | `fe5476c81` | `release_manifest.json`, sha256 `c7248dad…` |
| 160 solid and free nested fits, 80 air-core fits, 160 comparator maps; endpoint freeze | `99b64daba` | `endpoint_freeze.json`, sha256 `0fa601c6…` |
| Calls of both of our methods, after that freeze was on origin | `be054fc04` | `calls_original.json`, `calls_air_core.json` |
| Freeze of every output, no problem listed | `d8097e312` | `freeze.json`, sha256 `0bd21af6…` |
| Score and unsealing | `d34b07558` | [summary.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/summary.json), [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/per_observation.csv) |

The scenes are archive indices 311, 312, 346, 365, 372, 407, 424, 440, 443, 459, 485, 498, 525, 545, 564, 567, 581, 592, 597 and 608. Nine zeros in that span did not pass the ring rule.

All 240 fits returned; none failed. Every endpoint was usable and carried the locked settings. No comparator map is missing. 28 of the 160 original fits stopped at the work cap on a last accepted scene; none of the 80 air-core fits did. `opus-diagnostic` reports it opened no truth, archive or sealed file.

## Every method, in full

Readings are the locked ones. For every method all 40 copies were evaluable: no selection failed and no output was missing. So "holes drawn" below are holes actually seen in a map or called by the rule.

| | Air-core | Two-fit | Learned | BIM |
|---|---:|---:|---:|---:|
| Rings found, clean | 12 | 13 | 20 | 0 |
| Rings found, 5% noise | 11 | 11 | 19 | 0 |
| Copies evaluable, clean and noisy | 20, 20 | 20, 20 | 20, 20 | 20, 20 |
| Copies with a failed selection | 0 | 0 | 0 | 0 |
| Holes drawn in copies, clean | 1 | 0 | 5 | 0 |
| Holes drawn in copies, 5% noise | 2 | 0 | 4 | 1 |
| Scenes succeeding, clean | 11 | 13 | 15 | 0 |
| Scenes succeeding, 5% noise | 10 | 11 | 15 | 0 |
| Hole overlap of the rings found | 0.71 | 0.71 | 0.90 | – |
| Image contrast error, rings | 0.76 | 0.77 | 0.27 | 0.93 |
| Image contrast error, copies | 0.43 | 0.43 | 0.32 | 0.92 |
| Seconds per row | 4.4 | 6.0 | 0.9 | 1.0 |

The learned model's time includes loading the network for each row.

**The air-core fit calls more cavities than it finds.** It called a cavity on 17 clean and 16 noisy rings, but the scorer found the hole in 12 and 11. In the others the map's hole does not match the true one at the truth's wall level.

## The decisions themselves

**Post hoc, and not a claim.** This table was added after scoring, at the coordinator's request. It counts what each method decided, before asking whether the map's hole matches the true one.

| | Called or showed a cavity on the 40 rings | On the 40 filled copies |
|---|---:|---:|
| Air-core fit | 33 | 3 |
| Free two-fit rule | 26 | 0 |
| Learned model | 39 | 9 ring-sized; 28 of any size |

Ten of the air-core fit's ring calls were scored "not found": scenes 372, 443, 485, 545 and 567, clean and noisy. In all ten the fitted host is low, 1.37 to 1.67. At the truth's wall level a wall that weak is no wall, so the map shows no hole there. Read at half its own peak, the air-core fit would have 33 rings found of 40 and 31 scenes succeeding, and the two-fit rule 26 rings and 26 scenes.

**Why the locked reading stands.** The truth-level reading was fixed for our maps in activity 14 and locked for this test before any scene was drawn. It asks for the hole and for a wall of about the right strength. The half-peak reading forgives any wall value, so a faint ring around a hole would count. Changing the reading after seeing which one helps is exactly what the lock is there to prevent. Even at half-peak the air-core fit's three false holes remain.

## Against each comparator

| Comparator | Clean: gains | Clean: losses | Noisy: gains, losses |
|---|---|---|---|
| Learned model | 312, 581 | 346, 424, 440, 443, 485, 525 | 2, 7 |
| Free two-fit rule | 581, 608 | 346, 485, 545, 567 | 2, 3 |
| BIM | eleven scenes | none | 10, 0 |

**Sensitivity of the learned model's row to how its maps are read.** The locked reading counts only a ring-sized hole in a copy.

| Reading | Scenes succeeding of 40 | Copy holes, clean and noisy | Clean gains, losses | Row |
|---|---:|---:|---:|---|
| Truth level, ring-sized hole: **locked** | 30 | 5, 4 | 2, 6 | no advantage |
| Half own peak, ring-sized hole | 27 | 6, 5 | 3, 6 | no advantage |
| Truth level, any hole | 11 | 14, 14 | 8, 3 | observed advantage, exact test 0.23 |
| Half own peak, any hole | 11 | 13, 14 | 8, 4 | observed advantage, exact test 0.39 |

So the verdict against the learned model does not hold under every reading. It depends on whether a small enclosed dip in a filled copy counts as a hole. Under no reading does the air-core fit reach exact paired evidence. The BIM row is the same under all four readings.

## The three false holes

| Scene, row | Host | Held-back misfit, solid then air-core | Absolute gain over 0.02 by | Relative gain over a tenth by |
|---|---:|---:|---:|---:|
| 346, clean | 2.13 | 0.334, 0.289 | 0.025 | 0.011 |
| 498, 5% noise | 2.26 | 0.282, 0.243 | 0.020 | 0.012 |
| 608, 5% noise | 2.48 | 0.533, 0.473 | 0.040 | 0.007 |

Each passed the relative test by about 0.01. Nine air-core rows in all lie within 0.02 of that threshold, on both sides; they are listed in [report_tables.json](../../../../results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/scores/report_tables.json), with the signed margins of every row. Both thresholds stayed fixed.

This is the caution of activity 27 come true. There, 14 of 20 open copy fits contained a hole and only the gain test refused them, the closest by 0.012. With the core forced to air, the gain test is the only guard, and its margin is too thin.

## Open rows against fresh rows

| Scenes succeeding | Open rows, of 20 | Fresh rows, of 40 |
|---|---:|---:|
| Air-core fit | 16 | 21 |
| Free two-fit rule | 11 | 24 |
| Learned model, locked reading | 11 | 30 |

The air-core fit was shaped on the open rows and fell on fresh ones. The other two rose. The learned model drew ring-sized holes in 9 of 20 open copies but in 9 of 40 fresh ones.

## Departures

- **The first plan and lock were replaced before any scene was drawn**, after the review: ten changes, listed at the end of the plan.
- **Two rehearsals** on the open scenes 183 and 188, 48 fits, in a separate folder. The first found a fault in my code (the air-core step pointed at the wrong run folder); it was fixed before the first lock. Their numbers are not evidence; the records are in `rehearsal/`.
- **A reporting script was added after the lock**, [report.py](../../../../experiments/test_air_core_fit_blind/report.py), at the reviewer's request. The locked score puts a copy whose selection failed in the same column as an observed hole. Here no selection failed, so the two counts are the same; the script reports them apart.

## Costs

240 fits, one start each: 471 s of fit time for the 160 original fits and 219 s for the 80 air-core fits. 160 comparator runs in 46 s. About six minutes elapsed for the blind side. Fits used in this loop and before it: 368 of the 400 agreed.

## Limits

- Twenty consecutive qualifying zeros of one simulated release, one transmitter, one frequency; not a random draw.
- The fourth fresh cohort from this archive. Each look is blind for its own version only.
- The filled copies are made by us and lie outside the learned model's training data.
- The claim tested is the cavity decision, not image quality.

## Evidence

- Code: [blind.py](../../../../experiments/test_air_core_fit_blind/blind.py), locked; [report.py](../../../../experiments/test_air_core_fit_blind/report.py), not locked.
- Run folder `results/multiple_interfaces/2026-12-01_test_the_air_core_fit_blind/`: the lock, the manifest, `inputs.tar.gz`, the receipts under `cases/` and `air_core/cases/`, `maps.tar.gz`, `trial_histories.tar.gz`, both call files, both freezes, `cohort_source.json` and `scores/`.
