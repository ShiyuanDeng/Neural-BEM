# Blind test of the fine mesh on ten fresh rings

Run on 1 December 2026 by `investigator-claude`, who wrote the code and ran every fit, freeze and score. W7 reviewed read-only: it cleared the method lock before the release, the endpoint and call freezes before any label was opened, and the final arithmetic. [Plan](plan.md), pushed at `904bfa836` and clarified at `b2c571295`, both before the cohort was drawn.

## Answer

**Keep the original 64-node schedule.**

- **Clean rows:** the fine mesh succeeds on 7 of 10 scenes and the original on 6 of 10. One gain, no loss.
- **5% noise:** both succeed on 5 of 10. One gain and one loss.
- **Spurious holes:** none from either arm, in any of the 40 filled-copy calls.
- **Exact paired evidence:** with one discordant scene the two-sided exact sign test is 1.0. There is no evidence against equal success of the two arms.
- **Cost:** the fine mesh took 3.5 times the fit time.

The plan's rule returns row 6: "an observed improvement on these ten scenes; not evidence for a wider advantage". That improvement is one scene of ten, it is matched by a loss under noise, and the single gained map is no closer to the truth. At 3.5 times the cost I recommend keeping the original.

Ten source scenes, each seen four ways. They are the next ten qualifying zeros in archive order, not a random sample.

![Each fresh ring with the map each arm selected, clean rows](figures/fine_mesh_test.png)

*Clean rows. Dashes mark the ring's air region. "Error" is the contrast error of the selected map.*

## The cohort

Scenes **183, 188, 192, 194, 215, 246, 271, 294, 296 and 305**, the next ten qualifying zeros from index 158. Two zeros, 269 and 297, failed the ring tests and were passed over. The builder checked that all ten lie above index 157 and outside every earlier cohort.

Hole radii at the wall level run from 0.34 m (scene 215) to 0.56 m (scene 305). Every true scene replays its released fields to 2.0e-6 or better; every copy agrees with a dense solve to 1.3e-6 or better.

## What was run

| Step | Record |
|---|---|
| Plan and seven-row verdict | `904bfa836`, clarified `b2c571295` |
| Method lock, cleared by W7 before the build | `0b00cb016`, [lock](../../../../results/multiple_interfaces/2026-12-01_test_the_fine_mesh/method_lock.json), SHA-256 `400e318e…451e5fd` |
| Forty anonymous inputs released | `5d6327f15`, [manifest](../../../../results/multiple_interfaces/2026-12-01_test_the_fine_mesh/release_manifest.json), SHA-256 `a74e9dce…567a96` |
| 160 blind fits; endpoint hashes pushed before any held-back replay | `454d7e75e`, SHA-256 `c50e81e9…d20003c` |
| Signed calls, receipts and my freeze, cleared by W7 before labels | `ee0189ca5`, [freeze](../../../../results/multiple_interfaces/2026-12-01_test_the_fine_mesh/freeze.json), SHA-256 `f2d1ea59…fb990a` |
| Cohort opened and scored | [Cohort](../../../../results/multiple_interfaces/2026-12-01_test_the_fine_mesh/cohort_source.json) · [Per observation](../../../../results/multiple_interfaces/2026-12-01_test_the_fine_mesh/scores/per_observation.csv) · [Summary](../../../../results/multiple_interfaces/2026-12-01_test_the_fine_mesh/scores/summary.json) |

All 160 fits returned a usable scene. None failed and none was rerun. Both arms use the pinned centred start, 11 moves per stage, a 160-unit work cap and the unchanged cavity rule with the 1.15 ceiling. The only differences: 64 against 128 nodes per curve, with clearance tested at each arm's own resolution.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python -B -m experiments.revise_ring_schedule.schedule_fit --schedule nodes128 --input "$OBS" --input-sha256 "$SHA" \
    --hypothesis nested --output "$OUT/outer_plus_nested"     # or --schedule original; and --hypothesis outer_only
```

## The paired comparison

A scene succeeds when its ring is found and its filled copy is kept solid.

| | Clean | 5% noise |
|---|---|---|
| Original succeeds | 6 of 10 | 5 of 10 |
| Fine mesh succeeds | 7 of 10 | 5 of 10 |
| Both succeed | 188, 192, 194, 215, 246, 294 | 192, 194, 246, 294 |
| Neither succeeds | 183, 271, 296 | 183, 188, 271, 296 |
| **Gains:** fine mesh only | 305 | 305 |
| **Losses:** original only | none | 215 |
| Two-sided exact sign test on gains and losses | 1.0 | 1.0 |
| Rings misplaced, either arm | 0 | 0 |
| Copies kept solid, each arm | 10 of 10 | 10 of 10 |
| Spurious holes, each arm | 0 | 0 |
| Failed selections | 0 | 0 |

**Verdict by the plan's rule: row 6.** The fine mesh has no spurious hole (rows 1 and 2 do not apply). Clean, it has more gains than losses, one against none. Noisy, its gains equal its losses, which counts as no deterioration and not as a gain. The exact test is far above 0.05.

**The gain, scene 305.** It has the largest hole of the ten, 0.56 m. The original's nested fit lowered the held-back misfit from 0.84 to 0.79, short of the one-tenth test. The fine mesh reached 0.76 and passed. Its hole overlaps the true one by 0.43, and its contrast error is 0.98 against 0.97 for the original: the call changed, the map did not get better.

**The loss, scene 215 under noise.** The fine mesh's core came out at 1.27, above the 1.15 ceiling. The original's was 1.06.

**The shared misses.** Scenes 183, 271 and 296 are missed by both arms in both conditions, and scene 188 by both under noise.

| Scene | Rows | Fitted core, original / fine | Only test that failed | Hole overlap of the unselected nested map | Held-back gain |
|---|---|---|---|---|---|
| 183 | Clean | 1.42 / 1.45 | The 1.15 ceiling | 0.53 / 0.56 | 0.08 / 0.10 |
| 183 | Noisy | 1.42 / 1.44 | The ceiling and the half-host test | 0.46 / 0.48 | 0.08 / 0.09 |
| 271 | Clean | 1.16 / 1.20 | The 1.15 ceiling | 0.67 / 0.68 | 0.21 / 0.22 |
| 271 | Noisy | 1.15 / 1.17 | The 1.15 ceiling | 0.68 / 0.70 | 0.22 / 0.24 |
| 296 | Clean | 1.26 / 1.26 | The 1.15 ceiling | 0.54 / 0.54 | 0.32 / 0.32 |
| 296 | Noisy | 1.17 / 1.17 | The 1.15 ceiling | 0.55 / 0.55 | 0.32 / 0.32 |
| 188 | Noisy | 1.153 / 1.158 | The 1.15 ceiling | 0.64 / 0.64 | 0.30 / 0.32 |

On the clean rows of these three scenes the ceiling is the sole rejection in both arms, and the nested map that was not selected has its hole in the right place, overlap 0.53 to 0.68. Under noise that still holds for scenes 271 and 296 and for scene 188; scene 183 also fails the half-host test there. So in these misses the geometry is found and the fitted core value is a little too high. The air ceiling decides them, not the mesh.

This is a reason to check, on open scenes, how well the core value is estimated once the geometry is accepted. No threshold was tuned on this cohort and no further fit was run for it.

## Image error, paired with cost

| | Original | Fine mesh |
|---|---:|---:|
| Mean contrast error of the selected map, clean | 0.675 | 0.657 |
| The same, 5% noise | 0.697 | 0.686 |
| Mean contrast error of the always-outer map, clean / noisy | 0.707 / 0.710 | 0.707 / 0.710 |
| Fit-ledger time, 80 fits | 204 s | 715 s |
| Work units | 7,861 | 8,217 |
| Fits ending at the 160-unit work cap, on a valid scene | 9 | 12 |
| Fits ending a stage at the 11-move limit | 77 | 78 |
| Training-row replays, 80 | 2.0 s | 7.3 s |
| Held-back replays for the calls, 80 | 2.3 s | 7.9 s |
| Replays at 256 nodes, fine mesh only, 80 | — | 28.3 s |
| **Fit-ledger time ratio** | 1 | **3.5** |
| Summed time of all rows above | 209 s | 758 s |

One CPU thread per fit, four fits at a time. The times are sums over fits and replays, not elapsed time: with four fits in parallel the wall time was about a quarter. Means are over the 20 observations of a condition.

- The fine mesh's selected maps are slightly closer to the truth on average, by 0.018 clean and 0.010 noisy, from the unrounded rows. Most of it comes from two rings both arms found: scene 246, 0.41 against 0.67 clean, and scene 194, 0.68 against 0.75.
- The outer-only fits of the two arms are the same to three digits. The mesh matters only for the nested fit.
- The boundary solver's held-back misfit and my pixel replay of the same map differ by at most 0.012 over the 160 maps, by W7's recount.

## Clearance at the fine mesh's own resolution

Eight of the fine mesh's twelve YES calls would be NO with clearance at 64 nodes: scene 188 clean, 194 both, 246 noisy, 294 both and 305 both. All eight are rings, and all eight are found by the hole rule. Their fitted curves are 0.06 to 0.09 m apart against a 64-node requirement of 0.12 to 0.13 m. Replaying them at 256 nodes changes the held-back misfit by about 1e-9 at most, below 1.04e-9. In six of the eight the original also finds the ring, with its own wider-gap endpoint. So the finer mesh needs its own clearance test to count its rings, and with it it finds about what the original finds.

## Reading it

- **No advantage worth the cost.** One scene gained clean, one gained and one lost under noise, no exact evidence, 3.5 times the fit time.
- **No safety problem either.** Neither arm drew a hole in any filled copy: 20 of 20 kept solid for each arm, 40 across the two.
- **Over three blind cohorts the original schedule has found 12 of 20 rings clean** (2 of 5, 4 of 5, 6 of 10) with no spurious hole in 40 copy observations. That pooling was not planned; it is a description.
- **What limits it now is the air ceiling.** Of the original's nine missed ring observations here, seven fail the 1.15 test, six of them on that test alone, with a clear held-back gain. Changing that test would be a change of rule and would need its own blind test, with the filled copies watched closely: in three scenes here, 183, 296 and 305, the copy's nested fit ended with a core at 1.00 in both arms and both conditions. All six such observations per arm fail both held-back gain tests. In five of them that is the only failure; the clean copy of scene 296 also fails the 0.10 m radius test, at 0.092 m for the original and 0.053 m for the fine mesh.

## Next decision

1. **Mesh:** keep 64 nodes. This closes the question raised in activity 18.
2. **If more rings are wanted,** the lead is the fitted core value, not the mesh or the schedule. A first step that needs no new blind cohort: on the open scenes, check how the core estimate behaves once the geometry is accepted. Any change to the 1.15 test is a rule change; I would test one prespecified alternative blind on fresh zeros, with spurious holes as the first safety row.
3. **Otherwise** the result to carry forward is the original schedule and rule: about six rings in ten found on centred zeros of this release, with no spurious hole so far.

## Failures and departures

- No fit, replay or selection failed. Twenty-one fits ended at the work cap on a valid last accepted scene, as the rule allows.
- After W7's review I changed the freeze's headline count to use each arm's deciding call. The signed call files were not touched.
- No other departure from the plan.

## Limits

- Ten consecutive qualifying zeros of one release, all centred digits, one supplied topology, one centred start, one noise draw per observation. Not a random sample; the exact test speaks to this pairing only.
- I ran the fits and the scoring. Blindness rests on the sealed file, the anonymous inputs, the pushed freezes and W7's checks.
- A clean ring row is the released row; I did not match rows against the archive.
- Scenes 183 to 305 are open now and must not be reused as a blind test.
- Nothing here changes activities 12 to 18. No CYLINDER reserve case was touched.

## Evidence

- Code: [blind side](../../../../experiments/test_fine_mesh/fine_mesh.py), [custodian side](../../../../experiments/test_fine_mesh/score_fine_mesh.py), [figure](../../../../experiments/test_fine_mesh/plot_fine_mesh.py); they reuse the [activity 18 pipeline](../../../../experiments/validate_ring_schedule/blind_batch.py).
- Calls with every margin: `calls_original.json` and `calls_nodes128.json` under `results/multiple_interfaces/2026-12-01_test_the_fine_mesh/`. Fit receipts and accepted moves: `cases/` there.
- Each receipt, `result.json`, holds the fitted scene, which reproduces its map exactly; so does the last accepted row of the trial history. Do not rebuild a map from `checkpoint.json`: in seven fits that ended at the work cap it stops one accepted move before the endpoint. The original map files are in `maps.tar.gz`, the forty inputs in `inputs.tar.gz`, the full trial histories in `trial_histories.tar.gz`, all committed.
- **To check a fresh checkout:**

```bash
cd results/multiple_interfaces/2026-12-01_test_the_fine_mesh
for a in inputs maps trial_histories; do tar xzf $a.tar.gz; done
cd - && python experiments/validate_ring_schedule/verify_evidence.py \
    --root results/multiple_interfaces/2026-12-01_test_the_fine_mesh
```

  I ran it on a copy made from the committed files alone: 40 inputs, 166 frozen files and 320 endpoint files checked, all 160 trial histories present, no mismatch.
