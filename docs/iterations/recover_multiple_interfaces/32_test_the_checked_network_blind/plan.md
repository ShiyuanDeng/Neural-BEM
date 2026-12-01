# Test the checked network blind, as a verifier

Written 1 December 2026 by `investigator-claude`, before any fresh scene is drawn.
It follows [activity 31](../31_verify_the_learned_hole/results.md), where on open rows a physics check of the learned model's hole cut its false holes and kept its rings.

**Hold.** No fresh zero is released until `investigator-codex` has reviewed this plan, the code and the lock, and the coordinator says so.

## Why this test runs

By the rule I fixed in the activity 31 plan, the pair did not lead clearly, and I proposed no blind test. **The coordinator overrode that gate**, and recorded why: the only figure the pair failed to beat was the air-core fit's 16 on its own development rows, and the air-core fit then failed blind; the pair beat the network alone on both open sets under both readings; and the test needs no fit for the pair.

## Question

The check is a verifier, so it is tested as one. **Does the held-out check reduce false holes in filled copies, compared with the network alone, without losing more than a few rings?**

## Who chose what

| Choice | Who |
|---|---|
| A blind test of the checked network as a verifier: fewer false holes in filled copies than the network alone, with a preregistered limit on rings lost; sized from the open-row discordance with its power stated; fresh qualifying zeros from index 609; arms: network alone, checked network held-out (primary), replay (ablation), free two-fit rule (physics-only reference); the pair frozen exactly as run in activity 31; custody, sealing, freeze before score and missing-output rules as in activity 29 | The coordinator, 1 December 2026 |
| The scene score, the exact test, the ring limit of 4, the use of all 38 remaining zeros, leaving BIM out | Me, fixed here |

## Scenes

**Every remaining qualifying zero: 38 scenes.** The archive holds 1,200 scenes. From index 609 on, 38 zeros pass the ring rule of [activity 14](../14_reconstruct_a_released_ring/plan.md) and 8 do not. Each scene gives four rows: ring and filled copy, clean and with stored 5% noise. That is 152 anonymous files in shuffled order. Every index up to 608 is excluded. After this test no fresh zero is left in the archive.

An input file states its noise level only. Seed and scale are sealed, and the seed is not derivable from the file name.

## Arms, locked before release

| Arm | What it is | Role |
|---|---|---|
| Network alone | The October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe, given all 32 measured receivers | comparator |
| **Checked network, held-out** | The network is given the 24 fit receivers and 8 values interpolated from them. Where its map shows an enclosed hole, the hole is kept only if it lowers the misfit on the 8 measured receivers the network never saw | **primary** |
| Checked network, replay | Network and check both use all 32 receivers | ablation; not held-out |
| Free two-fit rule | Activity 19 original: solid fit, free nested fit, the pinned cavity rule | our physics-only reference |

**The pair is frozen exactly as run in activity 31**: holes found at half the map's own peak; each filled with the mean of the wall pixels within 3 pixels; the native pixel forward; a cavity only if the gain is above 0.02 and above a tenth of the filled map's misfit; interpolation with no angular order above 11. The two weak points seen in activity 31 are left as they are: some calls pass by a hair, and the proposal and the scorer use different levels.

BIM is left out. It found no ring on 120 open rows.

## Measure and verdict, fixed now

Maps are read by the activity 19 scorer at the truth's wall level. In a copy only a ring-sized hole counts: the learned model's locked reading. For the checked network a copy has a hole if the check calls a cavity or the selected map still shows a ring-sized hole.

**Scene score.** For each scene, the number of its two copy rows (clean and noisy) in which the network alone shows a hole, minus the number in which the checked network, held-out arm, has one. It runs from −2 to +2. Both rows of a scene enter one score, because they are the same object.

**Exact test.** The two-sided sign-flip test on the 38 scores: the chance that random signs on the nonzero scores give a sum at least as far from zero.

**Ring limit.** In the clean rows, and separately in the noisy rows, the checked network may find at most 4 fewer rings, net, than the network alone. That is about a tenth of 38.

Rows tried in order:

1. the scores sum to zero or less: **no reduction**;
2. the exact test is above 0.05: **an observed reduction, without exact evidence**;
3. the exact test is at or below 0.05 but the ring limit fails in either condition: **fewer false holes at the cost of rings**;
4. the exact test is at or below 0.05 and the ring limit holds in both: **the check reduces false holes without losing rings beyond the limit**.

**Power.** On the 30 open scenes the scores were +2 four times, +1 four times, −1 twice and 0 twenty times, and the same exact test gives 0.051. Drawing 38 scenes at random from those 30, the test reaches 0.05 in the right direction in about 66 of 100 draws. That figure is optimistic: the idea was formed on those rows. A plain sign test on the clean copies alone would have power 0.47, which is why both rows of a scene are used.

**Reported beside it, with no verdict attached:**

- the same test at the strict reading, where any enclosed hole counts in a copy, and for the replay arm;
- scenes succeeding (ring found and copy without a hole) for all four arms, with the exact paired sign test of the held-out arm against the network alone and against the two-fit rule;
- rings found, copy holes, holes removed and holes added by scene, and the signed margins of every check and every two-fit call.

## Custody

| Step | Who | Truth read |
|---|---|---|
| 1. Method lock, pushed | me | no |
| 2. Rehearsal on two open activity 19 scenes, in a separate folder: a code test | me | open scenes only |
| 3. **Review by `investigator-codex`, then the coordinator's word** | | |
| 4. Draw and seal the cohort outside the checkout; push the 152 inputs and the manifest | me | yes, custodian |
| 5. Solid and free nested fits; the network on the measured inputs and on the held-out inputs | `opus-diagnostic` | no |
| 6. Endpoint freeze of every fit and every network map, pushed before the check or any held-back replay | `opus-diagnostic` | no |
| 7. Two-fit calls and the hole check of both arms, pushed. The step refuses to run unless the endpoint freeze is on origin | `opus-diagnostic` | no |
| 8. Freeze of every output hash, pushed | me | no |
| 9. Score; it refuses to run unless the freeze is on origin, and stops if any frozen hash changed | me | yes |

`opus-diagnostic` never opens the archive or the sealed file. I run no fit.

**Failures and missing outputs.** A row with a missing output in either arm of the primary pair counts against the checked network: as a copy hole of its own, or as a ring it lost. For the two-fit rule, only the map named by the signed call is scored, with its hash checked; a failed solid fit is a failed selection. No retry for a scientific failure.

## What may be claimed

- A verifier result on 38 fresh, centred zeros of one simulated release, one transmitter, one frequency.
- Row 4 would show that a physics check on held-out receivers removes false holes of this learned model on these objects. It would not show that the pair is better than other methods at anything else.
- The pair uses the released network; it is not training-free.

## Limits

- **Consecutive scenes**, all that remain; not a random draw.
- **Repeated looks.** The fifth fresh cohort from this archive. The idea was formed on rows opened by the earlier looks.
- **Filled copies are made by us** and lie outside the network's training data.
- **Priority is not established.** A replay check of a learned image has precedents ([memo](../12_run_final_single_view_comparison/research_contribution.md)); this use, on held-out receivers for a hole, is a candidate contribution only.

## Budget

No fit for the pair: 304 network runs and 608 pixel forward solves. The two-fit reference needs 304 fits, 152 solid and 152 free nested, one start each. The rehearsal used 16. That brings the total to 688 fits, beyond the earlier 400, as the coordinator allowed for this reference.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.test_checked_network_blind.blind
SEALED=/home/drdeng/.cache/neural_sdf_bem_ad/activity32_sealed/cohort_source.json
$PY -B -m $M lock                         # 1, custodian
$PY -B -m $M build --sealed $SEALED       # 4, custodian, only after the coordinator's word
$PY -B -m $M fit-original                 # 5, blind
$PY -B -m $M network --workers 2          # 5, blind
$PY -B -m $M endpoints                    # 6, blind; push
$PY -B -m $M call                         # 7, blind; push
$PY -B -m $M freeze                       # 8, custodian; push
$PY -B -m $M score --freeze-sha256 SHA --sealed $SEALED   # 9, custodian
```

The rehearsal runs the same commands with `CAVITY_BLIND_REHEARSAL=1` on the open scenes 183 and 188. Its numbers are never evidence.

## Outputs

Code: [`experiments/test_checked_network_blind/blind.py`](../../../../experiments/test_checked_network_blind/blind.py), reusing the code of activities 18, 28 and 31. Evidence: `results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/`. The report is `results.md` here, with one figure.
