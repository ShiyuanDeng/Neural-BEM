# Test the checked network blind, as a verifier

Written 1 December 2026 by `investigator-claude`, before any fresh scene is drawn. Revised the same day after the review by `investigator-codex`, still before any scene is drawn; the changes are listed at the end.
It follows [activity 31](../31_verify_the_learned_hole/results.md), where on open rows a physics check of the learned model's hole cut its false holes and kept its rings.

**Hold.** No fresh scene is released until `investigator-codex` has rechecked this plan, the code and the locks, and the coordinator says so.

## Why this test runs

By the rule I fixed in the activity 31 plan, the pair did not lead clearly, and I proposed no blind test. **The coordinator overrode that gate**, and recorded why: the only figure the pair failed to beat was the air-core fit's 16 on its own development rows, and the air-core fit then failed blind; the pair beat the network alone on both open sets under both readings; and the test needs no fit for the pair.

## Question

The check is a verifier, so it is tested as one. **Does the held-out check reduce false holes in filled copies, compared with the network alone, without losing more than a few rings?**

## Who chose what

| Choice | Who |
|---|---|
| A blind test of the checked network as a verifier, sized from the open-row discordance with its power stated; fresh qualifying zeros from index 609; arms: network alone, checked network held-out (primary), replay (ablation), free two-fit rule (reference); the pair frozen exactly as run in activity 31; custody as in activity 29 | The coordinator, 1 December 2026 |
| The 38 zeros stay primary and unpooled. A separate transfer stratum of sixes and nines with one enclosed hole: pixel arms only, its own verdict, digit-specific results, all fixed before selection. A verifier-only comparison on the same interpolated-input maps | The coordinator, after the review |
| The scene score, the exact test, the ring limit, the use of every qualifying scene in both strata, leaving BIM out | Me, fixed here |

## Two strata, never pooled

| | **Zeros: the primary test** | **Transfer: sixes and nines** |
|---|---|---|
| Scenes | The next 38 zeros from index 609 that pass the ring rule of [activity 14](../14_reconstruct_a_released_ring/plan.md). They are all that remain; 8 more zeros do not pass | Every six and every nine in the archive that passes the same rule with its own digit: 10 sixes of 105 and 34 nines of 113. No six or nine has been used before |
| Rows | 152: ring and filled copy, clean and with stored 5% noise | 176, made the same way |
| Arms | network alone; checked network, held-out; verifier-only; replay; free two-fit rule | network alone; checked network, held-out; verifier-only |
| Fits | 304, for the two-fit reference only | none |
| Run folder, lock, release, freezes, score | its own | its own |

**Eligibility, the same in both.** One object; exactly one enclosed region of exact background of at least 50 pixels, with room for a disc of 3 pixels radius; and the wall still closes at half its peak. The filled copy is made as before: the hole filled at the wall level, its field computed with the release's forward model and checked against a dense solve.

**Why all 44 sixes and nines.** The arms need no fit, so there is no cost reason to take fewer, and there are no open sixes or nines to size from. If the effect were as on the open zeros, 44 scenes would give power near 0.7; for these digits it is unknown. Ten sixes are too few for a result of their own.

An input file states its noise level only. Seed and scale are sealed, and the seed is not derivable from the file name. The releases refuse any other scene count.

## Arms, locked before release

| Arm | What it is |
|---|---|
| Network alone | The October 2026 SingleTX-EISP network, one transmitter, the authors' MNIST recipe, given all 32 measured receivers |
| **Checked network, held-out** | The network is given the 24 fit receivers and 8 interpolated values. Where its map shows an enclosed hole, the hole is kept only if it lowers the misfit on the 8 measured receivers the network never saw |
| Verifier-only baseline | That same interpolated-input map before the check. Comparing it with the checked map isolates the check from the changed input. No extra inference |
| Checked network, replay | Network and check both use all 32 receivers. An ablation; not held-out. Run, frozen and scored for the zeros only; the transfer stratum has no replay arm |
| Free two-fit rule | Activity 19 original: solid fit, free nested fit, the pinned cavity rule. Our physics-only reference, zeros only |

**The pair is frozen exactly as run in activity 31**: holes found at half the map's own peak; each filled with the mean of the wall pixels within 3 pixels; the native pixel forward; a cavity only if the gain is above 0.02 and above a tenth of the filled map's misfit. The two weak points seen there are left as they are: some calls pass by a hair, and the proposal and the scorer use different levels.

**The interpolation, described correctly.** The 8 held-back values are chosen as the only ones that leave eight discrete angular orders empty: 12 to 16 and −15 to −13. Orders −12 to 11 pass. The activity 31 plan said "no order above 11", which was wrong for order −12; the code is unchanged.

BIM is left out. It found no ring on 120 open rows.

## Measure and verdict, fixed now, the same rule in each stratum

Maps are read by the activity 19 scorer at the truth's wall level. In a copy only a ring-sized hole counts: the learned model's locked reading. For the checked network a copy has a hole if the check calls a cavity or the selected map still shows a ring-sized hole.

**Scene score.** For each scene, the number of its two copy rows (clean and noisy) in which the network alone shows a hole, minus the number in which the checked network, held-out arm, has one. It runs from −2 to +2.

**Exact test.** The two-sided sign-flip test on the scores: the chance that random signs on the nonzero scores give a sum at least as far from zero. It assumes the scenes are independent and that, with no effect, a score is as likely to be +s as −s.

**Ring limit.** In the clean rows, and separately in the noisy rows, the checked network may find fewer rings than the network alone by at most a tenth of the scenes, rounded: 4 for the 38 zeros and 4 for the 44 sixes and nines. This is a tolerance on what is observed. It is not a claim of non-inferiority in a population.

Rows tried in order:

1. the scores sum to zero or less: **no reduction**;
2. the exact test is above 0.05: **an observed reduction, without exact evidence**;
3. the exact test is at or below 0.05 but the ring limit fails in either condition: **fewer false holes at the cost of rings**;
4. the exact test is at or below 0.05 and the ring limit holds in both: **the check reduces false holes without losing rings beyond the limit**.

**Power, zeros.** On the 30 open scenes the scores were +2 four times, +1 four times, −1 twice and 0 twenty times, and the same exact test gives 0.051. Drawing 38 scenes at random from those 30, the copy reduction reaches 0.05 in about 66 of 100 draws, and the full verdict with the ring limit in about 60. Both are development estimates and optimistic: the idea was formed on those rows.

**Reported beside the verdict, with none attached:**

- the verifier-only comparison: the same score and test with the interpolated-input map as the baseline;
- the same test at the strict reading, where any enclosed hole counts in a copy, and for the replay arm (zeros);
- for the transfer stratum, the same numbers for sixes alone and for nines alone, with ring limits of 1 and 3;
- scenes succeeding for every arm, with exact paired sign tests of the held-out arm against each other arm; rings found, copy holes, holes removed and added by scene; the signed margins of every check and every two-fit call; and the interpolation error of every row.

## Custody, for each stratum on its own

| Step | Who | Truth read |
|---|---|---|
| 1. Method lock, pushed | me | no |
| 2. Rehearsal on two open activity 19 zeros, in separate folders: a code test | me | open scenes only |
| 3. **Recheck by `investigator-codex`, then the coordinator's word** | | |
| 4. Draw and seal the cohort outside the checkout; push the inputs and the manifest | me | yes, custodian |
| 5. The network on the measured inputs and on the held-out inputs; for the zeros, the solid and free nested fits | `opus-diagnostic` | no |
| 6. Endpoint freeze of every network map and every fit, pushed. Until then no held-back receiver is compared with anything | `opus-diagnostic` | no |
| 7. The hole check of both arms, the interpolation error, and the two-fit calls, pushed. The step refuses to run unless the endpoint freeze is on origin | `opus-diagnostic` | no |
| 8. Freeze of every output hash, pushed | me | no |
| 9. Score; it refuses to run unless the freeze is on origin, and stops if any frozen hash changed, the verifier receipts included | me | yes |

`opus-diagnostic` never opens the archive or the sealed files. I run no fit.

**Failures and missing outputs.**

- A check that raises an error is recorded for that row and arm, and the other rows and arm go on once. The failures are frozen with the outputs. An absent derived input fails that row's held-out check in the same way. A changed released input or a changed frozen file still stops the run.
- A row with a missing or failed output in either arm of a verifier pair counts against the checked network: as a copy hole of its own, or as a ring it lost.
- In the scene totals a row without an output is never counted as an observed outcome; such scenes are listed apart. In the paired scene tests they count as a failure of the checked network and a success of the other arm.
- For the two-fit rule, only the map named by the signed call is scored, with its hash checked; a failed solid fit is a failed selection.
- No retry for a scientific failure.

## What may be claimed

- A verifier result on 38 fresh, centred zeros of one simulated release, one transmitter, one frequency; and, apart from it, a transfer result on 44 sixes and nines.
- Row 4 would show that a physics check on held-out receivers removes false holes of this learned model on these objects. It would not show that the pair is better than other methods at anything else.
- The pair uses the released network; it is not training-free.

## Limits

- **Consecutive scenes**, every one that qualifies; not a random draw.
- **Repeated looks.** For zeros this is the fifth fresh cohort from this archive, and the idea was formed on rows opened by the earlier looks. After it no fresh zero is left.
- **Filled copies are made by us** and lie outside the network's training data. Sixes and nines have their hole off centre; the network has seen such digits, but not filled.
- **Priority is not established.** A replay check of a learned image has precedents ([memo](../12_run_final_single_view_comparison/research_contribution.md)); this use, on held-out receivers for a hole, is a candidate contribution only.

## Budget

No fit for the pair in either stratum: 656 network runs and 960 pixel forward solves in all. The two-fit reference on the zeros needs 304 fits, one start each. The rehearsals used 32. That brings the total to 704 fits, beyond the earlier 400, as the coordinator allowed for this reference.

## Commands

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
M=experiments.test_checked_network_blind.blind
for S in zeros transfer; do
  SEALED=/home/drdeng/.cache/neural_sdf_bem_ad/activity32_sealed/$S/cohort_source.json
  $PY -B -m $M --stratum $S lock                         # 1, custodian
  $PY -B -m $M --stratum $S build --sealed $SEALED       # 4, custodian, only after the coordinator's word
  $PY -B -m $M --stratum $S fit-original                 # 5, blind; zeros only
  $PY -B -m $M --stratum $S network --workers 2          # 5, blind
  $PY -B -m $M --stratum $S endpoints                    # 6, blind; push
  $PY -B -m $M --stratum $S call                         # 7, blind; push
  $PY -B -m $M --stratum $S freeze                       # 8, custodian; push
  $PY -B -m $M --stratum $S score --freeze-sha256 SHA --sealed $SEALED   # 9, custodian
done
```

The rehearsal runs the same commands with `CAVITY_BLIND_REHEARSAL=1` on the open zeros 183 and 188, for both pipelines. Its numbers are never evidence.

## Outputs

Code: [`experiments/test_checked_network_blind/blind.py`](../../../../experiments/test_checked_network_blind/blind.py), reusing the code of activities 18, 28 and 31. Evidence: `results/multiple_interfaces/2026-12-01_test_the_checked_network_blind/` for the zeros and `…_test_the_checked_network_transfer/` for the sixes and nines. The report is `results.md` here, with the two strata in separate sections.

## Changes after the review

Made on 1 December 2026 after `investigator-codex` reviewed the first plan and code. No scene had been drawn. The first method lock is replaced.

1. The interpolation error against the 8 measured values is now computed after the endpoint freeze is on origin. Before, it was written while the held-out inputs were made.
2. The interpolation is described correctly above. It is used as frozen in activity 31.
3. The lock now pins the pixel forward's Green function, `2D-MOM-ESI/src/mom_esi/solver.py`. The score compares the verifier receipts with their frozen hash before unsealing.
4. An error in one check no longer stops the others. It is recorded, frozen and counted against the checked network. This was tested in the rehearsal with one injected failure, without a fit.
5. In the scene totals a missing output is kept apart from observed outcomes.
6. The verifier-only comparison is added.
7. The assumptions of the exact test, the meaning of the ring limit and both power figures are stated.
8. The transfer stratum of sixes and nines is added, separate and never pooled.

Both pipelines were rehearsed again on the two open zeros after these changes and passed.

**After the recheck**, two more changes, again before any scene was drawn, with new locks:

9. An absent derived input no longer stops the check. That row's interpolation error is recorded as unavailable and its held-out check fails; the other arm and rows go on. Tested in the rehearsal by withholding one derived input before the endpoint freeze.
10. The arms are specific to each stratum throughout. The transfer stratum runs, freezes and scores three arms only, and its manifest no longer carries the fit schedules and topologies of the zeros.

These needed no fit: the zeros rehearsal was rerun from the call step on its saved fits, and the transfer rehearsal from the start.
