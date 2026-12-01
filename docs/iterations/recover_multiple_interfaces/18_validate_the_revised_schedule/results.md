# Blind validation of the revised ring-fit schedule

Run on 1 December 2026 by `investigator-claude`, who wrote the code and ran every fit, freeze and score. W7 reviewed read-only, verified both freezes and recounted the results without opening the cohort. [Plan](plan.md), pushed at `af3ee7ea2` before the cohort was drawn.

## Answer

**Primary: the revised schedule is worse on this cohort.** With the cavity rule unchanged, the original schedule succeeds on 4 of 5 fresh scenes and the longer schedule `moves33` on 3 of 5, clean and at 5% noise alike. Neither drew a false hole. That is the plan's verdict row "both have none, `moves33` fewer".

**The original schedule meets the bar of activity 16 here:** at least four of five scenes clean and no false hole. It did not in activity 16, where it got 2 of 5.

**Secondary, separately labelled: yes, the 64-node clearance test refused a hole that the 128-node fit had placed correctly.** It happened in one scene of five, in both conditions. With clearance tested at 128 nodes the 128-node fit succeeds on 4 of 5 scenes clean and 5 of 5 noisy; with the frozen 64-node test, 3 and 4. No copy was called a cavity under either reading. This does not replace the primary verdict.

Five source scenes, each seen four ways. Not twenty independent specimens.

![Each fresh ring with the map each schedule selected, clean rows](figures/schedule_validation.png)

*Clean rows. Dashes mark the ring's air region. The two right columns are the secondary diagnostic.*

## The cohort

Scenes **71, 101, 136, 148 and 157**, the next five qualifying zeros from index 70. One zero, scene 126, failed the ring tests and was passed over.

| Scene | Air pixels | Hole at the wall level | Its equal-area radius | Peak | Row change when filled |
|---|---:|---:|---:|---:|---:|
| 71 | 364 | 586 | 0.43 m | 2.10 | 0.72 |
| 101 | 444 | 694 | 0.47 m | 2.32 | 0.93 |
| 136 | 289 | 485 | 0.39 m | 2.25 | 0.83 |
| 148 | 281 | 494 | 0.40 m | 2.02 | 0.86 |
| 157 | 265 | 434 | 0.37 m | 2.38 | 0.80 |

Every true scene replays its released fields to 2.0e-6 or better; every copy agrees with a dense solve to 7.2e-7 or better.

## What was run

| Step | Record |
|---|---|
| Plan and verdict rule | `af3ee7ea2` |
| Method lock, before the cohort was built | `8aa7a2fb8`, [lock](../../../../results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/method_lock.json), SHA-256 `7309e2da…5fa40e` |
| Twenty anonymous inputs released | `dc04ef7a4`, [manifest](../../../../results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/release_manifest.json), SHA-256 `134bf243…4b1868` |
| 120 blind fits; endpoint hashes pushed before any held-back replay | `41b1d5d3e`, SHA-256 `85b6b312…6f4b8f` |
| Signed calls, receipts and my freeze of every hash | `70518876e`, [freeze](../../../../results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/freeze.json), SHA-256 `05940657…4498f3` |
| Cohort opened and scored | [Cohort](../../../../results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/cohort_source.json) · [Per observation](../../../../results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/scores/per_observation.csv) · [Summary](../../../../results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/scores/summary.json) |

All 120 fits returned a usable scene; none failed and none was rerun. The blind process read the manifest and the twenty files only. I did not open the sealed file or match rows before the call freeze was pushed. W7 verified the lock, the release and both freezes, and recomputed all 80 decisions: 40 primary, and 40 secondary readings on the one set of 40 secondary fits.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python -B -m experiments.revise_ring_schedule.schedule_fit --schedule original --input "$OBS" --input-sha256 "$SHA" \
    --hypothesis nested --output "$OUT/outer_plus_nested"     # or moves33, nodes128; and --hypothesis outer_only
```

## Primary: original against `moves33`

Cavity rule unchanged, clearance at 64 nodes, ceiling 1.15.

| | Original | `moves33` |
|---|---:|---:|
| Scenes succeeding, clean | **4 of 5** | **3 of 5** |
| Scenes succeeding, 5% noise | 4 of 5 | 3 of 5 |
| Rings found, clean / noisy | 4 / 4 | 3 / 3 |
| Rings missed | 101 | 71 and 101 |
| Rings misplaced | 0 | 0 |
| Copies kept solid, clean / noisy | 5 / 5 | 5 / 5 |
| False holes, both conditions | 0 | 0 |
| Failed selections | 0 | 0 |
| Meets the activity 16 bar | Yes | No |

**The rings, clean then noisy.** Held-back misfits are the boundary solver's.

| Scene | Schedule | Call | Core | Host | Held back: outer → nested | Hole overlap | Contrast error: selected, always outer |
|---|---|---|---|---|---|---|---|
| 71 | Original | YES, YES | 1.00, 1.00 | 2.12, 2.11 | 0.62 → 0.48; 0.57 → 0.47 | 0.45, 0.46 | 0.97, 0.81; 0.98, 0.80 |
| 71 | `moves33` | NO, NO | 1.03, 1.20 | 2.42, 2.32 | 0.47 → 0.44; 0.45 → 0.46 | — | 0.75; 0.70 |
| 101 | Original | NO, NO | 1.21, 1.28 | 1.56, 1.58 | 0.77 → 0.79; 0.75 → 0.78 | — | 0.90; 0.90 |
| 101 | `moves33` | NO, NO | 1.21, 1.28 | 1.56, 1.58 | 0.75 → 0.79; 0.74 → 0.78 | — | 0.92; 0.93 |
| 136 | Original | YES, YES | 1.00, 1.00 | 1.81, 1.85 | 0.73 → 0.56; 0.74 → 0.56 | 0.65, 0.67 | 0.94, 0.90; 0.94, 0.90 |
| 136 | `moves33` | YES, YES | 1.00, 1.00 | 1.75, 1.76 | 0.69 → 0.55; 0.69 → 0.55 | 0.64, 0.65 | 0.92, 0.90; 0.93, 0.90 |
| 148 | Original | YES, YES | 1.00, 1.00 | 1.81, 1.85 | 0.81 → 0.23; 0.78 → 0.21 | 0.83, 0.86 | 0.62, 0.87; 0.58, 0.90 |
| 148 | `moves33` | YES, YES | 1.00, 1.00 | 1.81, 1.85 | 0.54 → 0.20; 0.53 → 0.19 | 0.87, 0.88 | 0.56, 0.81; 0.54, 0.80 |
| 157 | Original | YES, YES | 1.07, 1.00 | 2.10, 2.06 | 0.60 → 0.19; 0.59 → 0.13 | 0.86, 0.87 | 0.49, 0.79; 0.51, 0.78 |
| 157 | `moves33` | YES, YES | 1.02, 1.13 | 1.99, 2.13 | 0.48 → 0.29; 0.48 → 0.09 | 0.74, 0.87 | 0.70, 0.77; 0.42, 0.77 |

- **Why `moves33` lost scene 71.** The longer schedule fitted the outer-only model better: its held-back misfit fell from 0.62 to 0.47. The nested fit then gained too little over it, 0.03 clean, to pass the relative test. Noisy, the core also drifted to 1.20.
- **Scene 101 is missed by both.** It has the largest hole, 0.47 m. The nested fit stopped after 9 and 8 moves with no decreasing step, as scenes 10 and 13 did in activity 16.
- **A found ring is not always a better map.** In scenes 71 and 136 the hole is in place, but the selected map's contrast error is above the outer-only map's. In scenes 148 and 157 it is well below.
- **`moves33` has the lower mean contrast error.** Over the ten observations of a level, its selected maps average 0.52 clean and 0.49 noisy against 0.55 and 0.55 for the original, a difference of −0.03 and −0.06. Its outer fits are simply better. That is a different measure from the paired success verdict and does not change it.

**Against the always-outer baseline**, mean contrast error over ten observations: original 0.551 selected against 0.585 clean, and 0.553 against 0.591 noisy; `moves33` 0.520 against 0.550, and 0.491 against 0.549.

## Secondary: the 128-node mesh diagnostic

The same 128-node endpoints and held-back replays, called twice. Only the clearance test differs.

| | Clearance at 64 nodes, the frozen rule | Clearance at 128 nodes |
|---|---:|---:|
| Scenes succeeding, clean | 3 of 5 | 4 of 5 |
| Scenes succeeding, 5% noise | 4 of 5 | 5 of 5 |
| Copies called a cavity | 0 | 0 |
| False holes | 0 | 0 |

**The calls differ on two observations, the ring of scene 136, clean and noisy.**

| | Clean | 5% noise |
|---|---:|---:|
| Gap between the fitted curves | 0.061 m | 0.062 m |
| Required at 64 nodes | 0.122 m | 0.124 m |
| Required at 128 nodes | 0.061 m | 0.062 m |
| Slack at 128 nodes | 1e-9 m | 9e-8 m |
| Core, host | 1.00, 1.93 | 1.00, 1.91 |
| Held back: outer → nested, at 128 nodes | 0.733 → 0.586 | 0.739 → 0.568 |
| The same replayed at 256 nodes | 0.733 → 0.586 | 0.739 → 0.568 |
| Hole overlap of the nested map | 0.66 | 0.67 |

- The hole is real and in place. The fit ended just above its own closeness limit, which is half the 64-node one; both slacks are strictly positive. Replaying at 256 nodes changes the held-back misfit by less than 1e-13. That shows this eight-receiver misfit is stable for these scenes; it is not a general convergence statement for the whole solve.
- Under the frozen rule this ring is refused, although the original 64-node fit found the same ring with a wider gap.
- **Scene 101, noisy, is found only by the 128-node fit**, under both readings: overlap 0.90, contrast error 0.43 against 0.90 for the outer map. Clean, its core stays at 1.20 and it is missed.
- Three 128-node copy fits ended closer than the 64-node requirement. None has an air core, so none is a false call under either reading.

**Cost of this arm, charged once:** 40 fits, 4,713 work units and 408 s of fit time, against 4,413 units and 112 s for the original; 40 held-back replays in 3.9 s; 40 replays at 256 nodes in 14.3 s. No replay failed.

## Actual work and limits

| Schedule | Work units, 40 fits | Fit time | Fits ending at the work cap | Limits |
|---|---:|---:|---:|---|
| Original | 4,413 | 112 s | 9 | 11 moves per stage, 160 units, 64 nodes |
| `moves33` | 10,501 | 276 s | 0 | 33 moves per stage, 480 units, 64 nodes |
| `nodes128` | 4,713 | 408 s | 9 | 11 moves per stage, 160 units, 128 nodes |

One CPU thread per fit, four fits at a time. The ledger totals are W7's recount of the fit receipts. The fit caller also runs one training-row replay per fit outside the ledger: 40 forwards in 1.0 s, 1.0 s and 3.7 s for the three schedules. With those, the summed caller time is 114 s, 279 s and 413 s.

## Numerical validity

- All 120 saved scenes reproduce their maps exactly, by W7's check.
- The boundary solver's held-back misfit and my pixel replay of the same map differ by about 0.045 at most over the 120 maps.
- Every 128-node endpoint replayed at 256 nodes: no failure, and no change above 1e-13 in the held-back misfit where the call changed.

## Reading it

- **Do not adopt the longer schedule.** It ties in development and loses here. A better outer fit makes the gain test harder to pass; more moves did not make the nested fit find more rings.
- **The original schedule's result moves with the cohort:** 2 of 5 in activity 16, 4 of 5 here, 6 of 10 over both, with no false hole in any of the 20 copy observations. Pooling the two cohorts was not planned; it is a description.
- **The mesh lead held up on new data, modestly.** One of five rings was refused by the 64-node test alone, and one more ring was reached only at 128 nodes under noise. No false call appeared. Five scenes cannot fix a rate.

## Next decision

1. **`moves33`:** drop it. No further test is warranted.
2. **The clearance test.** If the user wants the 128-node fit with clearance at its own resolution as the method, that is a change to one cavity criterion. This cohort is now open and cannot confirm it. It would need its own preregistered blind test on fresh zeros against the original, with fit time about 3.7 times higher.
3. **The inner-region step.** The original rule is safe on 20 of 20 filled copies and finds 6 of 10 rings over two blind cohorts. Whether that is enough to build the step is the user's call.

## Failures and departures

- No fit, replay or selection failed. Nine original and nine 128-node fits ended at the work cap on a valid last accepted scene, as the rule allows.
- No departure from the plan after the release. Before it, three review notes changed the plan: an exclusive verdict table, an endpoint freeze before held-back replays, and failure-safe timed calls.

## Limits

- Five source scenes from one release, all centred digits, one supplied topology, one centred start, one noise draw per observation.
- I ran the fits and the scoring. Blindness rests on the sealed file, the anonymous inputs, the pushed freezes and W7's checks, not on separate people.
- A clean ring row is the released row; I did not match rows against the archive.
- The secondary reading is one prospective check of a lead found in development. It supports no rule change by itself.
- Scenes 71 to 157 are open now and must not be reused as a blind test.
- Nothing here changes activities 12 to 17. No CYLINDER reserve case was touched.

## Evidence

- Code: [blind side](../../../../experiments/validate_ring_schedule/blind_batch.py), [custodian side](../../../../experiments/validate_ring_schedule/validation.py), [figure](../../../../experiments/validate_ring_schedule/plot_validation.py), [schedule wrapper](../../../../experiments/revise_ring_schedule/schedule_fit.py).
- Calls with every margin: `calls_original.json`, `calls_moves33.json`, `calls_nodes128.json` under `results/multiple_interfaces/2026-12-01_validate_the_revised_schedule/`. Fit receipts and accepted moves: `cases/` there.
- Each receipt holds the fitted scene, which reproduces its map exactly through the solver's rasteriser. The original map files, whose bytes also carry the run time and commit and are the ones the freeze hashes, are in `maps.tar.gz`. The twenty anonymous input files are in `inputs.tar.gz`, and the full trial histories in `trial_histories.tar.gz`. All three are committed.
- **To check a fresh checkout**, with no local run folder:

```bash
cd results/multiple_interfaces/2026-12-01_validate_the_revised_schedule
for a in inputs maps trial_histories; do tar xzf $a.tar.gz; done
cd - && python experiments/validate_ring_schedule/verify_evidence.py \
    --root results/multiple_interfaces/2026-12-01_validate_the_revised_schedule
```

  It compares every hash in the release manifest, the endpoint freeze and the freeze: 20 inputs, 127 frozen files and 240 endpoint files. I ran it on a copy made from the committed files alone; it reported no mismatch.
